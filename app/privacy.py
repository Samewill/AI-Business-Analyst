"""Request-scoped masking and permission-aware restoration of sensitive data."""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass
from math import isnan
from typing import Any, Mapping

from app.config import PROJECT_ROOT, Settings
from app.data_access.json_loader import JsonDataStore
from app.policy.policy import AccessPolicy

SENSITIVE_FIELDS: Mapping[str, Mapping[str, str]] = {
    "customers": {"name": "CUSTOMER"},
    "employees": {
        "employee_id": "EMPLOYEE_ID",
        "manager_id": "MANAGER_ID",
        "salary_cents": "EMPLOYEE_SALARY",
        "performance_rating": "EMPLOYEE_RATING",
        "work_email": "EMAIL",
        "phone": "PHONE",
    },
}
ANALYSIS_FIELD_ALIASES = {
    alias: (dataset, field)
    for (dataset, field), aliases in {
        ("customers", "name"): ("customer_name",),
    }.items()
    for alias in aliases
}
EMAIL_PATTERN = re.compile(
    r"(?<![\w.+-])[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}(?![\w.-])",
    re.IGNORECASE,
)
PHONE_PATTERN = re.compile(
    r"(?<!\w)(?=(?:\D*\d){8,15}\D*(?!\d))\+?\d[\d ().-]{6,}\d(?!\w)"
)
TOKEN_PATTERN = re.compile(
    r"\[((?:CUSTOMER|EMPLOYEE_[A-Z]+|EMAIL|PHONE)_(\d{3,}))\]"
)
ISO_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _looks_like_phone(value: str) -> bool:
    if ISO_DATE_PATTERN.fullmatch(value):
        return False
    digits = sum(character.isdigit() for character in value)
    has_phone_separators = any(character in value for character in "+ ().-")
    return digits <= 15 and (
        digits >= 10 or digits >= 8 and has_phone_separators
    )


@dataclass(frozen=True)
class SensitiveValue:
    """Trusted, local-only mapping for one request's opaque token."""

    dataset: str
    field: str
    value: Any


class PrivacyProtection:
    """Mask sensitive business values without changing existing authorization."""

    def __init__(
        self,
        role: str,
        policy: AccessPolicy,
        records: Mapping[str, list[dict[str, Any]]],
    ) -> None:
        self.role = role
        self.policy = policy
        self._token_values: dict[str, SensitiveValue] = {}
        self._value_tokens: dict[tuple[str, str, str], str] = {}
        self._counters: defaultdict[str, int] = defaultdict(int)
        self._text_values: list[tuple[str, str]] = []
        self._register_records(records)

    @classmethod
    def from_settings(cls, role: str, settings: Settings) -> PrivacyProtection:
        """Load sensitive values from the same configured business data source."""
        database_store: Any | None = None
        if settings.use_database:
            from app.data_access.postgres_loader import PostgresDataStore

            database_store = PostgresDataStore(
                settings.neon_database_url,
                settings.database_pool_size,
                settings.database_max_overflow,
            )
            store = database_store
        else:
            store = JsonDataStore(settings.data_dir)
        try:
            records = {
                dataset: store.get_frame(dataset).to_dict(orient="records")
                for dataset in SENSITIVE_FIELDS
            }
        finally:
            if database_store is not None:
                database_store.close()
        return cls(role, AccessPolicy(), records)

    @classmethod
    def from_default_data(cls, role: str) -> PrivacyProtection:
        """Build a protection layer for standalone callers using sample data."""
        store = JsonDataStore(PROJECT_ROOT / "data" / "sample_data")
        records = {
            dataset: store.get_frame(dataset).to_dict(orient="records")
            for dataset in SENSITIVE_FIELDS
        }
        return cls(role, AccessPolicy(), records)

    def _register_records(
        self,
        records: Mapping[str, list[dict[str, Any]]],
    ) -> None:
        for dataset, field_prefixes in SENSITIVE_FIELDS.items():
            for record in records.get(dataset, []):
                for field, prefix in field_prefixes.items():
                    value = record.get(field)
                    if value is None or (
                        isinstance(value, float) and isnan(value)
                    ):
                        continue
                    token = self._register(dataset, field, value, prefix)
                    if field in {
                        "name",
                        "employee_id",
                        "manager_id",
                        "work_email",
                        "phone",
                    }:
                        text_value = str(value).strip()
                        if len(text_value) >= 3:
                            self._text_values.append((text_value, token))

    def _register(
        self,
        dataset: str,
        field: str,
        value: Any,
        prefix: str | None = None,
    ) -> str:
        text_value = self._normalise(value)
        key = (dataset, field, text_value.casefold())
        existing = self._value_tokens.get(key)
        if existing is not None:
            return existing
        if prefix is None:
            prefix = SENSITIVE_FIELDS[dataset][field]
        self._counters[prefix] += 1
        token = f"[{prefix}_{self._counters[prefix]:03d}]"
        self._value_tokens[key] = token
        self._token_values[token] = SensitiveValue(dataset, field, value)
        return token

    def _token_for(self, dataset: str, field: str, value: Any) -> str | None:
        if value is None:
            return None
        return self._value_tokens.get(
            (dataset, field, self._normalise(value).casefold())
        )

    @staticmethod
    def _normalise(value: Any) -> str:
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return str(value)

    def mask_text(self, text: str) -> str:
        """Replace known values and common free-form contact details."""
        masked = text
        for raw, token in sorted(
            self._text_values,
            key=lambda item: len(item[0]),
            reverse=True,
        ):
            masked = re.sub(
                rf"(?<!\w){re.escape(raw)}(?!\w)",
                token,
                masked,
                flags=re.IGNORECASE,
            )

        masked = self._mask_salary_mentions(masked, redact=False)
        masked = self._mask_rating_mentions(masked, redact=False)

        def mask_email(match: re.Match[str]) -> str:
            token = self._register(
                "employees",
                "work_email",
                match.group(0),
                "EMAIL",
            )
            return token

        masked = EMAIL_PATTERN.sub(mask_email, masked)

        def mask_phone(match: re.Match[str]) -> str:
            value = match.group(0).strip()
            if not _looks_like_phone(value):
                return value
            return self._register("employees", "phone", value, "PHONE")

        return PHONE_PATTERN.sub(mask_phone, masked)

    def mask_value(self, value: Any) -> Any:
        """Recursively mask sensitive fields and known values in arbitrary data."""
        if isinstance(value, str):
            return self.mask_text(value)
        if isinstance(value, list):
            return [self.mask_value(item) for item in value]
        if isinstance(value, tuple):
            return tuple(self.mask_value(item) for item in value)
        if isinstance(value, dict):
            dataset = value.get("dataset")
            return {
                key: self._mask_field_value(dataset, key, item)
                for key, item in value.items()
            }
        return value

    def _mask_field_value(self, dataset: Any, field: Any, value: Any) -> Any:
        if isinstance(dataset, str) and isinstance(field, str):
            fields = SENSITIVE_FIELDS.get(dataset, {})
            if field in fields:
                token = self._token_for(dataset, field, value)
                if token is not None:
                    return token
            if field == "rows" and isinstance(value, list):
                return [self._mask_record(dataset, row) for row in value]
            if field == "filters" and isinstance(value, list):
                return [
                    self._mask_filter(dataset, filter_item)
                    for filter_item in value
                ]
        if isinstance(field, str) and field in SENSITIVE_FIELDS["employees"]:
            token = self._token_for("employees", field, value)
            if token is not None:
                return token
        alias = ANALYSIS_FIELD_ALIASES.get(field)
        if alias is not None:
            token = self._token_for(alias[0], alias[1], value)
            if token is not None:
                return token
        return self.mask_value(value)

    def _mask_filter(self, dataset: str, filter_item: Any) -> Any:
        if not isinstance(filter_item, dict):
            return self.mask_value(filter_item)
        field = filter_item.get("field")
        value = filter_item.get("value")
        if isinstance(field, str) and "value" in filter_item:
            token = self._token_for(dataset, field, value)
            if token is not None:
                return {
                    key: token if key == "value" else self.mask_value(item)
                    for key, item in filter_item.items()
                }
        return self.mask_value(filter_item)

    def mask_tool_output(self, tool_name: str, result: Any) -> Any:
        """Mask an MCP result before it is added to model context."""
        if tool_name == "query_business_data" and isinstance(result, dict):
            dataset = result.get("dataset")
            safe_result = dict(result)
            rows = result.get("rows")
            if isinstance(dataset, str) and isinstance(rows, list):
                safe_result["rows"] = [
                    self._mask_record(dataset, row) for row in rows
                ]
            return self.mask_value(safe_result)
        return self.mask_value(result)

    def _mask_record(self, dataset: str, record: Any) -> Any:
        if not isinstance(record, dict):
            return self.mask_value(record)
        return {
            field: self._mask_field_value(dataset, field, value)
            for field, value in record.items()
        }

    def restore_local_arguments(self, value: Any) -> Any:
        """Resolve only known, authorized tokens for local MCP execution."""
        if isinstance(value, str):
            exact = self._token_values.get(value)
            if exact is not None and self._may_access(exact):
                return exact.value
            return TOKEN_PATTERN.sub(self._restore_token_for_local_tool, value)
        if isinstance(value, list):
            return [self.restore_local_arguments(item) for item in value]
        if isinstance(value, tuple):
            return tuple(self.restore_local_arguments(item) for item in value)
        if isinstance(value, dict):
            return {
                key: self.restore_local_arguments(item)
                for key, item in value.items()
            }
        return value

    def _restore_token_for_local_tool(self, match: re.Match[str]) -> str:
        sensitive = self._token_values.get(match.group(0))
        if sensitive is None or not self._may_access(sensitive):
            return match.group(0)
        return str(sensitive.value)

    def restore_answer(self, answer: str) -> str:
        """Restore only known tokens permitted by the current role."""
        safe_answer = self._redact_raw_sensitive_values(answer)
        return TOKEN_PATTERN.sub(self._restore_authorized_token, safe_answer)

    def _redact_raw_sensitive_values(self, text: str) -> str:
        safe_text = text
        for raw in sorted(
            (item[0] for item in self._text_values),
            key=len,
            reverse=True,
        ):
            safe_text = re.sub(
                rf"(?<!\w){re.escape(raw)}(?!\w)",
                "[REDACTED]",
                safe_text,
                flags=re.IGNORECASE,
            )
        safe_text = self._mask_salary_mentions(safe_text, redact=True)
        safe_text = self._mask_rating_mentions(safe_text, redact=True)
        safe_text = EMAIL_PATTERN.sub("[REDACTED]", safe_text)
        return PHONE_PATTERN.sub(
            lambda match: (
                "[REDACTED]"
                if _looks_like_phone(match.group(0))
                else match.group(0)
            ),
            safe_text,
        )

    def _restore_authorized_token(self, match: re.Match[str]) -> str:
        sensitive = self._token_values.get(match.group(0))
        if sensitive is None or not self._may_access(sensitive):
            return match.group(0)
        return str(sensitive.value)

    def _may_access(self, sensitive: SensitiveValue) -> bool:
        return self.policy.can_access_field(
            self.role,
            sensitive.dataset,
            sensitive.field,
        )

    def _mask_rating_mentions(self, text: str, *, redact: bool) -> str:
        ratings = {
            self._normalise(item.value): token
            for token, item in self._token_values.items()
            if item.dataset == "employees"
            and item.field == "performance_rating"
        }
        for rating, token in ratings.items():
            pattern = re.compile(
                rf"(?i)(\bperformance\s+rating\b|\brating\b)"
                rf"(\s+(?:of|is)\s*|[:=]\s*|\s+)({re.escape(rating)})(?!\d)"
            )
            replacement = "[REDACTED]" if redact else token
            text = pattern.sub(
                lambda match, value=replacement: (
                    match.group(1) + match.group(2) + value
                ),
                text,
            )
        return text

    def _mask_salary_mentions(self, text: str, *, redact: bool) -> str:
        salaries = {
            token: item.value
            for token, item in self._token_values.items()
            if item.dataset == "employees" and item.field == "salary_cents"
        }
        for token, value in salaries.items():
            normalized = self._normalise(value)
            variants = {normalized}
            if isinstance(value, (int, float)):
                variants.add(f"{int(value):,}")
            for variant in sorted(variants, key=len, reverse=True):
                pattern = re.compile(
                    rf"(?i)(\bsalary(?:_cents)?\b[^\d]{{0,24}})"
                    rf"(?:\$?{re.escape(variant)})(?!\d)"
                )
                replacement = "[REDACTED]" if redact else token
                text = pattern.sub(
                    lambda match, item=replacement: match.group(1) + item,
                    text,
                )
        return text

    def mask_message(self, message: Any) -> Any:
        """Sanitize message content and any tool-call payload before reuse."""
        update: dict[str, Any] = {
            "content": self.mask_value(getattr(message, "content", "")),
        }
        if hasattr(message, "tool_calls"):
            update["tool_calls"] = self.mask_value(message.tool_calls)
        if hasattr(message, "invalid_tool_calls"):
            update["invalid_tool_calls"] = self.mask_value(
                message.invalid_tool_calls
            )
        if hasattr(message, "additional_kwargs"):
            update["additional_kwargs"] = self.mask_value(
                message.additional_kwargs
            )
        if hasattr(message, "response_metadata"):
            update["response_metadata"] = self.mask_value(
                message.response_metadata
            )
        if hasattr(message, "usage_metadata"):
            update["usage_metadata"] = self.mask_value(message.usage_metadata)
        return message.model_copy(update=update)

    def persistence_values(
        self,
        question: str,
        answer: str,
        tool_results: list[dict[str, Any]],
        retrieved_chunks: list[dict[str, Any]],
    ) -> tuple[str, str, list[dict[str, Any]], list[dict[str, Any]]]:
        """Create a masked-only copy suitable for conversation persistence."""
        return (
            self.persistence_text(question),
            self.persistence_text(answer),
            self._anonymize_tokens(self.mask_value(tool_results)),
            self._anonymize_tokens(self.mask_value(retrieved_chunks)),
        )

    def persistence_text(self, text: str) -> str:
        """Mask sensitive text and remove request-specific token identities."""
        return self._anonymize_tokens(self.mask_text(text))

    @staticmethod
    def _anonymize_tokens(value: Any) -> Any:
        if isinstance(value, str):
            return TOKEN_PATTERN.sub(
                lambda match: f"[{match.group(1).rsplit('_', 1)[0]}_REDACTED]",
                value,
            )
        if isinstance(value, list):
            return [PrivacyProtection._anonymize_tokens(item) for item in value]
        if isinstance(value, tuple):
            return tuple(
                PrivacyProtection._anonymize_tokens(item) for item in value
            )
        if isinstance(value, dict):
            return {
                key: PrivacyProtection._anonymize_tokens(item)
                for key, item in value.items()
            }
        return value
