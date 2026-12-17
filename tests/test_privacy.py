"""Tests for request-local business-data masking and restoration."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from uuid import uuid4

from langchain_core.messages import AIMessage, ToolMessage
from mcp.types import CallToolResult, TextContent, Tool

from app.conversation_store import ConversationStore
from app.graph import answer_question
from app.policy.policy import AccessPolicy
from app.privacy import PrivacyProtection

CUSTOMER = {
    "customer_id": "C001",
    "name": "Jordan Example",
    "region": "North",
    "segment": "Enterprise",
}
EMPLOYEE = {
    "employee_id": "E001",
    "department": "HR",
    "job_title": "Analyst",
    "hire_date": "2021-01-01",
    "manager_id": "E002",
    "salary_cents": 9750000,
    "performance_rating": 4,
    "work_email": "jordan@example.test",
    "phone": "0821234567",
}


def _privacy(role: str = "hr", **records: list[dict[str, Any]]) -> PrivacyProtection:
    return PrivacyProtection(
        role,
        AccessPolicy(),
        {
            "customers": records.get("customers", [CUSTOMER]),
            "employees": records.get("employees", [EMPLOYEE]),
        },
    )


def test_masks_customer_and_employee_sensitive_attributes() -> None:
    privacy = _privacy()

    customer_token = privacy.mask_text("Show Jordan Example's sales.")
    assert customer_token == "Show [CUSTOMER_001]'s sales."

    employee_result = privacy.mask_tool_output(
        "query_business_data",
        {
            "dataset": "employees",
            "rows": [EMPLOYEE],
        },
    )
    row = employee_result["rows"][0]
    assert row["employee_id"] == "[EMPLOYEE_ID_001]"
    assert row["manager_id"] == "[MANAGER_ID_001]"
    assert row["salary_cents"] == "[EMPLOYEE_SALARY_001]"
    assert row["performance_rating"] == "[EMPLOYEE_RATING_001]"
    assert row["work_email"] == "[EMAIL_001]"
    assert row["phone"] == "[PHONE_001]"
    assert row["department"] == "HR"
    assert privacy.mask_text("Revenue 9750000.") == "Revenue 9750000."
    assert (
        privacy.mask_text("Employee salary is 9750000 cents.")
        == "Employee salary is [EMPLOYEE_SALARY_001] cents."
    )
    assert (
        privacy.mask_text("Performance rating: 4.")
        == "Performance rating: [EMPLOYEE_RATING_001]."
    )
    product_result = privacy.mask_tool_output(
        "query_business_data",
        {
            "dataset": "products",
            "rows": [{"product_id": "P001", "name": "Sample Desk"}],
        },
    )
    assert product_result["rows"][0]["name"] == "Sample Desk"


def test_masks_email_and_phone_values_in_free_text() -> None:
    privacy = _privacy("sales")

    masked = privacy.mask_text(
        "Contact external@example.test or call +1 (202) 555-0144."
    )

    assert "external@example.test" not in masked
    assert "[EMAIL_" in masked
    assert "+1 (202) 555-0144" not in masked
    assert "[PHONE_" in masked


def test_masks_document_text_and_resolves_only_known_tokens_locally() -> None:
    privacy = _privacy("sales")
    customer_token = privacy.mask_text("Jordan Example")

    documents = privacy.mask_tool_output(
        "search_documents",
        {"results": [{"text": "Jordan Example is a customer."}]},
    )
    arguments = {
        "filters": [
            {"field": "name", "operator": "eq", "value": customer_token}
        ]
    }

    assert "Jordan Example" not in documents["results"][0]["text"]
    assert "[CUSTOMER_001]" in documents["results"][0]["text"]
    assert (
        privacy.restore_local_arguments(arguments)["filters"][0]["value"]
        == "Jordan Example"
    )
    assert privacy.restore_local_arguments("[CUSTOMER_999]") == "[CUSTOMER_999]"


def test_masks_sensitive_filter_values_in_model_tool_arguments() -> None:
    privacy = _privacy("hr")
    arguments = {
        "dataset": "employees",
        "filters": [
            {
                "field": "salary_cents",
                "operator": "eq",
                "value": EMPLOYEE["salary_cents"],
            }
        ],
    }

    masked = privacy.mask_value(arguments)

    assert masked["filters"][0]["value"] == "[EMPLOYEE_SALARY_001]"
    assert (
        privacy.restore_local_arguments(masked)["filters"][0]["value"]
        == EMPLOYEE["salary_cents"]
    )


def test_restoration_is_limited_by_existing_field_policy() -> None:
    hr_privacy = _privacy("hr")
    employee_tokens = hr_privacy.mask_tool_output(
        "query_business_data",
        {"dataset": "employees", "rows": [EMPLOYEE]},
    )["rows"][0]
    assert (
        hr_privacy.restore_answer(
            f"{employee_tokens['work_email']} {employee_tokens['salary_cents']}"
        )
        == "jordan@example.test 9750000"
    )

    sales_privacy = _privacy("sales")
    sales_employee_tokens = sales_privacy.mask_tool_output(
        "query_business_data",
        {"dataset": "employees", "rows": [EMPLOYEE]},
    )["rows"][0]
    assert (
        sales_privacy.restore_answer(sales_employee_tokens["work_email"])
        == "[EMAIL_001]"
    )
    customer_token = sales_privacy.mask_text("Jordan Example")
    assert sales_privacy.restore_answer(customer_token) == "Jordan Example"


def test_unknown_tokens_are_not_restored() -> None:
    privacy = _privacy("sales")

    assert privacy.restore_answer("[CUSTOMER_999] [EMAIL_999]") == (
        "[CUSTOMER_999] [EMAIL_999]"
    )


def test_mappings_are_isolated_between_requests() -> None:
    first = _privacy(
        "sales",
        customers=[{**CUSTOMER, "name": "Jordan Example"}],
    )
    second = _privacy(
        "sales",
        customers=[{**CUSTOMER, "name": "Taylor Sample"}],
    )

    token = "[CUSTOMER_001]"
    assert first.restore_answer(token) == "Jordan Example"
    assert second.restore_answer(token) == "Taylor Sample"


def test_concurrent_requests_keep_independent_mappings() -> None:
    async def restore_for_customer(name: str) -> str:
        privacy = _privacy(
            "sales",
            customers=[{**CUSTOMER, "name": name}],
        )
        await asyncio.sleep(0)
        return privacy.restore_answer("[CUSTOMER_001]")

    async def run_concurrently() -> list[str]:
        return await asyncio.gather(
            restore_for_customer("Jordan Example"),
            restore_for_customer("Taylor Sample"),
        )

    assert asyncio.run(run_concurrently()) == [
        "Jordan Example",
        "Taylor Sample",
    ]


def test_persistence_replaces_request_tokens_with_nonrestorable_markers() -> None:
    first = _privacy(
        "sales",
        customers=[{**CUSTOMER, "name": "Jordan Example"}],
    )
    second = _privacy(
        "sales",
        customers=[{**CUSTOMER, "name": "Taylor Sample"}],
    )

    persisted = first.persistence_text("[CUSTOMER_001] was queried.")

    assert persisted == "[CUSTOMER_REDACTED] was queried."
    assert second.restore_answer(persisted) == persisted


def test_persisted_conversation_contains_no_sensitive_values(
    tmp_path: Path,
) -> None:
    privacy = _privacy("hr")
    answer = privacy.restore_answer(
        "Salary [EMPLOYEE_SALARY_001]; performance rating "
        "[EMPLOYEE_RATING_001]"
    )
    question, answer, results, chunks = privacy.persistence_values(
        "Show Jordan Example's salary.",
        answer,
        [
            {
                "tool_name": "query_business_data",
                "success": True,
                "result": {"dataset": "employees", "rows": [EMPLOYEE]},
            }
        ],
        [{"text": "Email jordan@example.test or call 0821234567."}],
    )
    store = ConversationStore(tmp_path / "conversations.sqlite3")
    conversation_id = uuid4()
    store.append_turn(
        conversation_id,
        question,
        answer,
        results,
        chunks,
    )

    history = store.load_recent_turns(conversation_id, max_turns=1)
    evidence, retrieved = store.load_recent_evidence(conversation_id, max_turns=1)
    persisted = str(history) + str(evidence) + str(retrieved)
    for sensitive_value in (
        "Jordan Example",
        "jordan@example.test",
        "0821234567",
        "9750000",
    ):
        assert sensitive_value not in persisted
    assert "[EMPLOYEE_SALARY_REDACTED]" in persisted
    assert "[EMPLOYEE_RATING_REDACTED]" in persisted


class _FakeModel:
    def __init__(self) -> None:
        self.responses = [
            AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "query_business_data",
                        "args": {"dataset": "customers", "fields": ["name"]},
                        "id": "customer-query",
                        "type": "tool_call",
                    }
                ],
            ),
            AIMessage(content="Customer name: [CUSTOMER_001]."),
        ]
        self.invocations: list[list[Any]] = []

    def bind_tools(self, _tools: list[dict[str, Any]]) -> _FakeModel:
        return self

    async def ainvoke(self, messages: list[Any]) -> AIMessage:
        self.invocations.append(list(messages))
        return self.responses.pop(0)


class _FakeToolClient:
    user_context = SimpleNamespace(role="sales")

    def __init__(self) -> None:
        self.calls: list[tuple[str, dict[str, Any]]] = []

    async def call_tool(
        self,
        tool_name: str,
        arguments: dict[str, Any],
    ) -> CallToolResult:
        self.calls.append((tool_name, arguments))
        return CallToolResult(
            content=[
                TextContent(
                    type="text",
                    text=json.dumps(
                        {
                            "dataset": "customers",
                            "rows": [CUSTOMER],
                            "total_matches": 1,
                            "returned_rows": 1,
                        },
                    ),
                )
            ],
            isError=False,
        )


def test_graph_masks_question_tool_results_and_persisted_history() -> None:
    privacy = _privacy("sales")
    client = _FakeToolClient()
    client.privacy_protection = privacy
    model = _FakeModel()
    tool = Tool(
        name="query_business_data",
        description="Query permitted business data.",
        inputSchema={"type": "object", "properties": {}},
    )

    result = asyncio.run(
        answer_question(
            "Show sales for Jordan Example.",
            model,
            [tool],
            client,
            max_retries=0,
            history=[("user", "Earlier, Jordan Example asked about sales.")],
        )
    )

    first_prompt = "\n".join(str(message.content) for message in model.invocations[0])
    assert "Jordan Example" not in first_prompt
    assert "[CUSTOMER_001]" in first_prompt
    assert "Jordan Example" not in str(model.invocations[1][-1].content)
    assert "[CUSTOMER_001]" in model.invocations[1][-1].content
    assert '"customer_id": "C001"' in model.invocations[1][-1].content
    assert result["final_answer"] == "Customer name: Jordan Example.\n\nSources: query_business_data."
    assert "Jordan Example" not in result["persisted_question"]
    assert "Jordan Example" not in result["persisted_answer"]
    assert "Jordan Example" not in json.dumps(result["persisted_tool_results"])
    assert "Jordan Example" not in json.dumps(result["workflow_trace"])
    assert any(isinstance(message, ToolMessage) for message in model.invocations[1])
