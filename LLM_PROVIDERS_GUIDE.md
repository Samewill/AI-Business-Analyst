# 🤖 Alternative LLM Providers Guide

Since Inception doesn't accept new users, here are your best alternatives.

---

## ⭐ **Option 1: OpenAI GPT-4** (Recommended)

### Why Choose OpenAI?
- ✅ Your code already supports it (uses `ChatOpenAI`)
- ✅ Most reliable and well-documented
- ✅ Excellent performance on business questions
- ✅ $5 free credit for new accounts
- ✅ Pay-as-you-go pricing

### Setup Steps:

**1. Get API Key:**
- Go to https://platform.openai.com/signup
- Sign up (free account)
- Navigate to https://platform.openai.com/api-keys
- Click "Create new secret key"
- Copy the key (starts with `sk-`)

**2. Update `.env`:**
```env
# Replace Inception with OpenAI
INCEPTION_API_KEY=sk-your-openai-key-here
INCEPTION_BASE_URL=https://api.openai.com/v1
INCEPTION_MODEL=gpt-4-turbo
INCEPTION_MAX_RETRIES=2
INCEPTION_BACKOFF_BASE_SECONDS=1
INCEPTION_BACKOFF_MAX_SECONDS=8
LLM_CALL_TIMEOUT_SECONDS=30

# Keep Groq as fallback
GROQ_API_KEY=your-groq-key
GROQ_MODEL=llama-3.3-70b-versatile
```

**3. Restart Backend:**
```powershell
# Stop current server (Ctrl+C)
# Start again:
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

**4. Test:**
Open http://localhost:5173 and ask a question!

### Pricing:
- **GPT-4 Turbo:** ~$0.01 per request
- **GPT-3.5 Turbo:** ~$0.001 per request (cheaper option)
- **Free Tier:** $5 credit (expires after 3 months)

### Recommended Models:
```env
# Best performance (more expensive)
INCEPTION_MODEL=gpt-4-turbo

# Good performance (cheaper)
INCEPTION_MODEL=gpt-4o-mini

# Budget option
INCEPTION_MODEL=gpt-3.5-turbo
```

---

## 🔥 **Option 2: Anthropic Claude** (Excellent Alternative)

### Why Choose Claude?
- ✅ Very capable reasoning
- ✅ Great at following instructions
- ✅ Similar pricing to OpenAI
- ✅ $5 free credit

### Setup Steps:

**1. Get API Key:**
- Go to https://console.anthropic.com
- Sign up
- Create API key

**2. Install Package:**
```powershell
.\.venv\Scripts\pip.exe install langchain-anthropic
```

**3. Modify Code:**

Create `app/anthropic_client.py`:
```python
"""Anthropic Claude chat client."""

from pydantic import SecretStr
from langchain_anthropic import ChatAnthropic

from app.config import ConfigurationError, Settings


def build_anthropic_client(settings: Settings) -> ChatAnthropic:
    """Create a LangChain chat client for Anthropic Claude."""
    api_key = settings.inception_api_key  # Reuse same env var
    if not api_key:
        raise ConfigurationError(
            "INCEPTION_API_KEY is required (used for Anthropic)."
        )
    return ChatAnthropic(
        model="claude-3-5-sonnet-20241022",
        api_key=SecretStr(api_key),
        temperature=0,
        max_retries=0,
        timeout=settings.llm_call_timeout_seconds,
        max_tokens=1024,
    )
```

**4. Update `app/llm_factory.py`:**
```python
# Add import at top
from app.anthropic_client import build_anthropic_client

# In build_chat_model function, replace:
inception_model = (
    ChatModelAdapter(build_anthropic_client(settings))  # Changed this line
    if settings.inception_api_key
    else None
)
```

**5. Update `.env`:**
```env
INCEPTION_API_KEY=sk-ant-your-anthropic-key-here
# Other settings stay the same
```

---

## 💰 **Option 3: Groq (Paid Tier)** (Cheapest)

### Why Choose Groq?
- ✅ Already configured!
- ✅ Extremely cheap ($0.05-$0.50 per million tokens)
- ✅ Very fast inference
- ✅ No code changes needed

### Setup Steps:

**1. Upgrade Account:**
- Go to https://console.groq.com/settings/billing
- Add payment method
- Choose pay-as-you-go plan

**2. Or Get New Key:**
- Create new Groq account with different email
- Get new API key
- Update in `.env`

**3. That's It!**
Your code already works with Groq.

### Pricing:
- **Llama 3.3 70B:** $0.59/million tokens (extremely cheap!)
- **Mixtral 8x7B:** $0.27/million tokens
- **Gemma 7B:** $0.10/million tokens

---

## 🌐 **Option 4: OpenRouter** (Access to Many Models)

### Why Choose OpenRouter?
- ✅ Access to 100+ models through one API
- ✅ OpenAI-compatible
- ✅ Pay only for what you use
- ✅ Free models available

### Setup Steps:

**1. Get API Key:**
- Go to https://openrouter.ai
- Sign up
- Get API key

**2. Update `.env`:**
```env
INCEPTION_API_KEY=sk-or-your-openrouter-key
INCEPTION_BASE_URL=https://openrouter.ai/api/v1
INCEPTION_MODEL=openai/gpt-4-turbo  # Or any model they offer
```

**3. Available Models:**
- `openai/gpt-4-turbo`
- `anthropic/claude-3.5-sonnet`
- `meta-llama/llama-3.1-70b`
- `google/gemini-pro`
- Many free models!

---

## 🆓 **Option 5: Use Free/Open Models**

### Local Models (Ollama):
Run models locally (free but slower):

**1. Install Ollama:**
```powershell
winget install Ollama.Ollama
```

**2. Pull a Model:**
```powershell
ollama pull llama3.1:8b
```

**3. Update `.env`:**
```env
INCEPTION_BASE_URL=http://localhost:11434/v1
INCEPTION_MODEL=llama3.1:8b
INCEPTION_API_KEY=ollama  # Dummy key
```

---

## 📊 **Comparison Table:**

| Provider | Cost | Speed | Quality | Free Tier | Setup Difficulty |
|----------|------|-------|---------|-----------|------------------|
| **OpenAI GPT-4** | $$$ | Fast | ⭐⭐⭐⭐⭐ | $5 credit | Easy ✅ |
| **Anthropic Claude** | $$$ | Fast | ⭐⭐⭐⭐⭐ | $5 credit | Medium |
| **Groq (Paid)** | $ | Very Fast | ⭐⭐⭐⭐ | None | Easy ✅ |
| **OpenRouter** | $$ | Fast | ⭐⭐⭐⭐ | Some free | Easy ✅ |
| **Ollama (Local)** | Free | Slow | ⭐⭐⭐ | Unlimited | Hard |

---

## 🎯 **My Recommendation:**

### **Use OpenAI GPT-4** because:
1. ✅ **No code changes needed** - works out of the box
2. ✅ **$5 free credit** - enough for lots of testing
3. ✅ **Best documentation** - easy to troubleshoot
4. ✅ **Reliable** - won't hit rate limits like Groq
5. ✅ **Production-ready** - when you're ready to deploy

---

## 🚀 **Quick Start: Switch to OpenAI Now**

**1. Get OpenAI API Key:**
- Visit: https://platform.openai.com/api-keys
- Sign up and create key

**2. Update `.env`:**
```env
INCEPTION_API_KEY=sk-your-openai-key-here
INCEPTION_BASE_URL=https://api.openai.com/v1
INCEPTION_MODEL=gpt-4-turbo
```

**3. Restart Backend:**
```powershell
# If server is running, stop it (Ctrl+C)
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

**4. Test:**
```powershell
# Open frontend
start http://localhost:5173

# Or test API
$token = (Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/auth/login -ContentType "application/json" -Body '{"username":"sales.demo","password":"SalesDemo123!"}').access_token

Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/ask -Headers @{ Authorization = "Bearer $token" } -ContentType "application/json" -Body '{"question":"How many completed orders are there?"}'
```

---

## 🔧 **Troubleshooting:**

### "Invalid API Key"
- Check key starts with `sk-`
- Verify no extra spaces in `.env`
- Make sure OpenAI account has credits

### "Rate Limit Exceeded"
- OpenAI free tier has limits
- Add payment method for higher limits
- Or use Groq as fallback

### "Model Not Found"
- Check model name spelling
- Use `gpt-4-turbo` not `gpt-4`
- See available models: https://platform.openai.com/docs/models

---

## 💡 **Best Practice:**

Use **OpenAI as primary** and **Groq as fallback**:

```env
# Primary (OpenAI)
INCEPTION_API_KEY=sk-your-openai-key
INCEPTION_BASE_URL=https://api.openai.com/v1
INCEPTION_MODEL=gpt-4-turbo

# Fallback (Groq)
GROQ_API_KEY=your-groq-key
GROQ_MODEL=llama-3.3-70b-versatile
```

This gives you:
- ✅ High-quality responses from GPT-4
- ✅ Automatic fallback if OpenAI fails
- ✅ Cost optimization (Groq is cheaper)
- ✅ High availability

---

## 📞 **Need Help?**

**OpenAI:**
- Docs: https://platform.openai.com/docs
- Pricing: https://openai.com/api/pricing
- Status: https://status.openai.com

**Anthropic:**
- Docs: https://docs.anthropic.com
- Console: https://console.anthropic.com

**Groq:**
- Console: https://console.groq.com
- Pricing: https://groq.com/pricing

**OpenRouter:**
- Dashboard: https://openrouter.ai/dashboard
- Models: https://openrouter.ai/models

---

## ✨ **Summary:**

**For immediate use:**
👉 **OpenAI GPT-4** - Just add API key to `.env` and restart!

**For budget-conscious:**
👉 **Groq Paid Tier** - Upgrade your existing account

**For maximum access:**
👉 **OpenRouter** - Access to 100+ models

**Choose OpenAI if you want the easiest setup with best results!** 🚀
