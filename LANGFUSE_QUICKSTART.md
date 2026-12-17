# Langfuse Quick Start Guide

## 🚀 Fast Setup (5 minutes)

### Option A: Automated Setup (Recommended)

```powershell
# Run the setup script
.\scripts\setup_langfuse.ps1
```

The script will:
- ✅ Check Docker installation
- ✅ Start Langfuse services (PostgreSQL, Redis, Langfuse UI)
- ✅ Help you configure API keys
- ✅ Update your .env file
- ✅ Test the installation

---

### Option B: Manual Setup

#### Step 1: Start Langfuse

```powershell
# Start services in background
docker compose -f docker-compose.langfuse.yml up -d

# Check status
docker ps
```

#### Step 2: Get API Keys

1. Open http://localhost:3000
2. Sign up / Create account
3. Settings → API Keys → Create new API key
4. Copy both keys (pk-lf-... and sk-lf-...)

#### Step 3: Update .env

```env
TRACING_ENABLED=true
LANGFUSE_PUBLIC_KEY=pk-lf-your-actual-key
LANGFUSE_SECRET_KEY=sk-lf-your-actual-secret
LANGFUSE_HOST=http://localhost:3000
```

---

## ✅ Test Your Setup

### Quick Test

```powershell
# Run the test script
python scripts/test_langfuse.py
```

### Test with a Real Question

```powershell
# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Ask a question
python -m app.cli "How did revenue change from November to December 2024?"

# Check traces at http://localhost:3000
```

---

## 🎯 What You'll See in Langfuse

Once configured, every question generates a trace showing:

- **Question** - The user's input
- **Agent Steps** - Each node in the LangGraph workflow
- **Tool Calls** - MCP server invocations (business data, document search)
- **LLM Calls** - Model requests and responses
- **Execution Time** - Performance metrics
- **Metadata** - Role, provider, conversation ID

---

## 📊 Common Use Cases

### 1. Debug a Failed Question

```powershell
python -m app.cli "your failing question"
```

Then in Langfuse UI:
1. Go to **Traces**
2. Find your latest trace
3. Expand each step to see what went wrong
4. Check tool call arguments and responses

### 2. Compare Model Performance

Run the same question with different providers:

```powershell
# With Groq
python -m app.cli "test question"

# Switch to Inception in .env, then:
python -m app.cli "test question"
```

View both traces in Langfuse and compare latency, accuracy, and cost.

### 3. Monitor API Usage

Start the API server with tracing:

```powershell
python -m uvicorn main:app --reload
```

Each API call creates a trace with:
- User role
- Conversation ID
- Tool calls
- Response time

### 4. Run Evaluation

```powershell
# Run evaluation with tracing
python -m evaluation.evaluate --live

# View results in Langfuse
# Navigate to: Datasets → Experiments
```

---

## 🔧 Useful Commands

### Docker Management

```powershell
# Start Langfuse
docker compose -f docker-compose.langfuse.yml up -d

# Stop Langfuse
docker compose -f docker-compose.langfuse.yml down

# View logs
docker compose -f docker-compose.langfuse.yml logs -f langfuse

# Restart (after config changes)
docker compose -f docker-compose.langfuse.yml restart langfuse

# Stop and delete data (CAUTION!)
docker compose -f docker-compose.langfuse.yml down -v
```

### Enable/Disable Tracing

```powershell
# Enable
$env:TRACING_ENABLED = "true"

# Disable
$env:TRACING_ENABLED = "false"

# Or edit .env file
```

### Test Integration

```powershell
# Run test suite
python -m pytest tests/test_tracing_setup.py -v
python -m pytest tests/test_langfuse_experiments.py -v

# Quick functionality test
python scripts/test_langfuse.py
```

---

## 🐛 Troubleshooting

### "Langfuse is not installed"

```powershell
pip install langfuse==5.1.0
```

### No traces appearing

1. Check `.env`: `TRACING_ENABLED=true`
2. Verify API keys are set (not empty)
3. Confirm Langfuse is running: http://localhost:3000
4. Check logs: `docker compose -f docker-compose.langfuse.yml logs langfuse`

### Port conflicts

```powershell
# Check what's using ports 3000, 5432, or 6379
netstat -ano | findstr :3000
netstat -ano | findstr :5432
netstat -ano | findstr :6379

# Stop the conflicting service or change ports in docker-compose.langfuse.yml
```

### Docker not starting

```powershell
# Ensure Docker Desktop is running
docker --version

# Try restarting Docker Desktop
# Then retry: docker compose -f docker-compose.langfuse.yml up -d
```

### API Keys not working

1. Ensure keys start with `pk-lf-` and `sk-lf-`
2. Check for extra spaces in .env file
3. Regenerate keys in Langfuse UI if needed
4. Restart your application after changing .env

---

## 📚 Next Steps

After basic setup:

1. **Read the full guide**: `LANGFUSE_SETUP.md`
2. **Explore traces**: Run various questions and see the workflow
3. **Set up evaluation**: Use datasets and experiments
4. **Monitor production**: Use for real user interactions
5. **Optimize costs**: Track token usage per provider

---

## 🔗 Resources

- **Project Docs**: `LANGFUSE_SETUP.md` (detailed guide)
- **Langfuse Docs**: https://langfuse.com/docs
- **LangGraph Integration**: https://langfuse.com/docs/integrations/langchain/tracing
- **Self-Hosting**: https://langfuse.com/docs/deployment/self-host

---

## 💡 Tips

- **Privacy**: Sensitive data is automatically masked before sending to Langfuse
- **Cost**: Self-hosted is free; cloud has free tier
- **Performance**: Tracing adds ~10-50ms overhead per request
- **Storage**: Traces are kept in PostgreSQL; monitor disk usage for self-hosted
- **Disable**: Set `TRACING_ENABLED=false` to disable without code changes

---

## ✨ Summary

```powershell
# One-command setup
.\scripts\setup_langfuse.ps1

# Test it works
python scripts/test_langfuse.py

# Try a question
python -m app.cli "test question"

# View traces
# → http://localhost:3000
```

That's it! You now have full observability into your AI agent's execution.
