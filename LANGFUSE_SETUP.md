# Langfuse Integration Setup Guide

## Overview

This project already has **Langfuse 5.1.0** integrated for tracing and observability of your AI agent's workflow. This guide will help you get it running.

## What's Already Integrated

✅ **Langfuse SDK** - Version 5.1.0 in `requirements.txt`
✅ **Tracing Module** - `evaluation/langfuse_setup/tracing.py`
✅ **LangGraph Callbacks** - Automatic workflow tracing
✅ **Privacy Masking** - Sensitive data is masked before sending to Langfuse
✅ **Docker Compose** - Self-hosted Langfuse with PostgreSQL and Redis
✅ **Environment Configuration** - `.env` variables for easy setup

## Setup Options

You have **two options** for running Langfuse:

### Option 1: Self-Hosted (Recommended for Privacy)
Run Langfuse locally using Docker Compose

### Option 2: Cloud Hosted
Use Langfuse Cloud at https://cloud.langfuse.com

---

## Option 1: Self-Hosted Setup (Local Docker)

### Step 1: Start Langfuse Services

```powershell
# Start PostgreSQL, Redis, and Langfuse
docker compose -f docker-compose.langfuse.yml up -d

# Check if services are running
docker ps
```

You should see three containers:
- `postgres:16-alpine`
- `redis:7-alpine`
- `langfuse-server:latest`

### Step 2: Access Langfuse UI

Open your browser to: **http://localhost:3000**

### Step 3: Create API Keys

1. Sign up/login at http://localhost:3000
2. Go to **Settings** → **API Keys**
3. Click **Create new API key**
4. Copy both the **Public Key** (starts with `pk-lf-`) and **Secret Key** (starts with `sk-lf-`)

### Step 4: Configure Environment Variables

Your `.env` file should have these settings (already configured):

```env
TRACING_ENABLED=true
LANGFUSE_PUBLIC_KEY=pk-lf-your-actual-key-here
LANGFUSE_SECRET_KEY=sk-lf-your-actual-secret-here
LANGFUSE_HOST=http://localhost:3000
```

**Important:** Replace `pk-lf-your-key` and `sk-lf-your-key` with your actual keys from Step 3.

### Step 5: Verify Installation

```powershell
# Test that Langfuse is accessible
python -c "from langfuse import Langfuse; print('Langfuse installed correctly!')"
```

---

## Option 2: Cloud Setup

### Step 1: Create Langfuse Cloud Account

1. Go to https://cloud.langfuse.com
2. Sign up for a free account
3. Create a new project

### Step 2: Get API Keys

1. In your Langfuse Cloud dashboard, go to **Settings** → **API Keys**
2. Click **Create new API key**
3. Copy both keys (Public and Secret)

### Step 3: Configure Environment Variables

Update your `.env` file:

```env
TRACING_ENABLED=true
LANGFUSE_PUBLIC_KEY=pk-lf-your-cloud-public-key
LANGFUSE_SECRET_KEY=sk-lf-your-cloud-secret-key
LANGFUSE_HOST=https://cloud.langfuse.com
```

---

## Running Your Application with Langfuse

### Test with CLI

```powershell
# Activate your virtual environment
.\.venv\Scripts\Activate.ps1

# Ask a question - traces will appear in Langfuse
python -m app.cli "How did revenue change from November to December 2024?"
```

### Test with API

```powershell
# Start the API server
python -m uvicorn main:app --reload

# In another terminal, make a request
$token = (Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/auth/login `
  -ContentType "application/json" `
  -Body '{"username":"sales.demo","password":"SalesDemo123!"}').access_token

Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/ask `
  -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" `
  -Body '{"question":"What were total sales in December 2024?"}'
```

### View Traces

1. Open Langfuse UI (http://localhost:3000 or https://cloud.langfuse.com)
2. Navigate to **Traces**
3. You should see your agent's execution flow with:
   - User questions
   - Tool calls (MCP servers)
   - LLM responses
   - Execution time
   - Metadata (role, conversation ID, provider)

---

## What Gets Traced

The integration automatically captures:

✅ **LangGraph Workflow** - All nodes and edges in your agent graph
✅ **Tool Calls** - MCP server invocations (business data, document search)
✅ **LLM Interactions** - Inception and Groq model calls
✅ **Metadata** - Role, case ID, provider, conversation ID
✅ **Performance** - Execution time per step
✅ **Errors** - Failed tool calls and retries

### Privacy & Masking

**Sensitive data is automatically masked** before sending to Langfuse:
- Customer names
- Employee information
- Credit card numbers (Luhn-validated)
- Email addresses
- Phone numbers
- API keys and secrets

The masking logic is in `app/tracing/mask.py` and uses a fail-closed approach.

---

## Disabling Langfuse

To disable tracing without changing code:

```env
TRACING_ENABLED=false
```

The application will work identically, just without sending traces.

---

## Advanced Features

### Evaluation Integration

The project includes evaluation support:

```powershell
# Run evaluation with Langfuse tracing
python -m evaluation.evaluate --live
```

This will:
- Create a Langfuse dataset with test cases
- Run experiments with tagged traces
- Send scores and metrics
- Compare runs over time

### Custom Trace Metadata

The `build_workflow_trace()` function supports custom metadata:

```python
from evaluation.langfuse_setup.tracing import build_workflow_trace

trace = build_workflow_trace(
    state,
    role="sales",
    case_id="test-001",
    user_id="user-123",
    conversation_id="conv-456",
    provider="groq",
    fallback_happened=False,
    moderation_status="ok"
)
```

---

## Troubleshooting

### Issue: "Langfuse is not installed"

```powershell
pip install langfuse==5.1.0
```

### Issue: Docker containers won't start

```powershell
# Check if ports are already in use
netstat -ano | findstr :3000
netstat -ano | findstr :5432
netstat -ano | findstr :6379

# Stop and restart
docker compose -f docker-compose.langfuse.yml down
docker compose -f docker-compose.langfuse.yml up -d
```

### Issue: No traces appearing in UI

1. Verify `TRACING_ENABLED=true` in `.env`
2. Check that API keys are correct
3. Verify `LANGFUSE_HOST` matches your setup
4. Check application logs for errors:

```powershell
# Look for Langfuse-related errors
python -m app.cli "test question" 2>&1 | Select-String "langfuse"
```

### Issue: "RuntimeError: Langfuse tracing requires public and secret keys"

Make sure both `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` are set in `.env` (not empty).

---

## Docker Management

### Useful Commands

```powershell
# Start services
docker compose -f docker-compose.langfuse.yml up -d

# View logs
docker compose -f docker-compose.langfuse.yml logs -f langfuse

# Stop services
docker compose -f docker-compose.langfuse.yml down

# Stop and remove volumes (CAUTION: deletes all data)
docker compose -f docker-compose.langfuse.yml down -v

# Restart a specific service
docker compose -f docker-compose.langfuse.yml restart langfuse
```

---

## Testing the Integration

### Run the Test Suite

```powershell
# Test tracing setup
python -m pytest tests/test_tracing_setup.py -v

# Test Langfuse experiments
python -m pytest tests/test_langfuse_experiments.py -v
```

### Manual Verification

1. Enable tracing: `TRACING_ENABLED=true`
2. Run a question: `python -m app.cli "test question"`
3. Check Langfuse UI for the trace
4. Verify masked data doesn't contain sensitive info

---

## Next Steps

1. ✅ Choose self-hosted or cloud
2. ✅ Start Langfuse services (if self-hosted)
3. ✅ Configure API keys in `.env`
4. ✅ Run a test question
5. ✅ View traces in Langfuse UI
6. ✅ Run evaluation with `--live` flag
7. ✅ Monitor your agent's performance over time

---

## Resources

- **Langfuse Docs**: https://langfuse.com/docs
- **LangGraph Integration**: https://langfuse.com/docs/integrations/langchain/tracing
- **Self-Hosting Guide**: https://langfuse.com/docs/deployment/self-host
- **Python SDK**: https://langfuse.com/docs/sdk/python

---

## Support

If you encounter issues:
1. Check the troubleshooting section above
2. Review Langfuse logs: `docker compose -f docker-compose.langfuse.yml logs langfuse`
3. Check application logs for tracing errors
4. Verify all environment variables are set correctly
