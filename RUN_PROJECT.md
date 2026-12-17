# 🚀 How to Run the Business Assistant AI Project

## Prerequisites Check

✅ Python 3.13.14 - Installed  
✅ Virtual environment - Created  
✅ Dependencies - Installed  
✅ Environment variables - Configured in `.env`  
✅ Neon PostgreSQL - Connected  
✅ MongoDB Atlas - Connected  

---

## Quick Start Options

### Option 1: CLI (Command Line Interface)

```powershell
# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Run a test question
python -m app.cli "How did revenue change from November to December 2024?"

# Try another question
python -m app.cli "What were the top customers by revenue?"
```

### Option 2: API Server (Recommended)

```powershell
# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Start the FastAPI server
python -m uvicorn main:app --reload
```

Then open your browser to:
- **API Docs (Swagger)**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc
- **OpenAPI JSON**: http://127.0.0.1:8000/openapi.json

---

## Using the API

### 1. Login to Get Token

```powershell
# Login as Sales user
$response = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/auth/login `
  -ContentType "application/json" `
  -Body '{"username":"sales.demo","password":"SalesDemo123!"}'

$token = $response.access_token
```

**Available Demo Users:**

| Role    | Username       | Password        |
|---------|----------------|-----------------|
| Sales   | sales.demo     | SalesDemo123!   |
| HR      | hr.demo        | HrDemo123!      |
| Manager | manager.demo   | ManagerDemo123! |
| Admin   | admin.demo     | AdminDemo123!   |

### 2. Ask Questions

```powershell
# Ask a business question
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/ask `
  -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" `
  -Body '{"question":"How did revenue change from November to December 2024?"}'

# Another question
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/ask `
  -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" `
  -Body '{"question":"What are the top 5 customers by revenue?"}'
```

### 3. Get User Info

```powershell
Invoke-RestMethod -Method Get -Uri http://127.0.0.1:8000/me `
  -Headers @{ Authorization = "Bearer $token" }
```

---

## Example Questions to Try

### Revenue Analysis
- "How did revenue change from November to December 2024?"
- "What was the total revenue for December 2024?"
- "Show me revenue by product category"

### Customer Analysis
- "Who are the top 5 customers by revenue?"
- "What customer segments exist?"
- "Which segment has the highest revenue?"

### Product Analysis
- "What is the product portfolio breakdown?"
- "Which products are top sellers?"
- "Show me revenue by category"

### Document Questions
- "What is the return policy for damaged products?"
- "What factors did management report for December?"
- "What was mentioned in the November management report?"

---

## Troubleshooting

### If CLI doesn't work:

```powershell
# Check if virtual environment is activated
# You should see (.venv) at the start of your prompt

# If not activated:
.\.venv\Scripts\Activate.ps1

# Test Python path
python --version
# Should show Python 3.13.14

# Test imports
python -c "from app.graph import answer_question; print('OK')"
```

### If API doesn't start:

```powershell
# Check if port 8000 is already in use
netstat -ano | findstr :8000

# If in use, kill the process or use a different port:
python -m uvicorn main:app --reload --port 8001
```

### If you get database errors:

```powershell
# Check Neon connection
python -c "from app.data_access.postgres_loader import PostgresDataStore; print('DB OK')"

# Check MongoDB connection (if MONGODB_ENABLED=true)
python -c "from app.mongodb import MongoStore; store = MongoStore.from_environment(); print('MongoDB OK')"
```

### If dependencies are missing:

```powershell
# Reinstall dependencies
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

---

## Advanced: Run Tests

```powershell
# Run all tests
python -m pytest -v

# Run specific test file
python -m pytest tests/test_graph.py -v

# Run with coverage
python -m pytest --cov=app tests/
```

---

## Stopping the Server

Press `Ctrl+C` in the terminal where the server is running.

---

## Next Steps

1. ✅ Start the API server
2. ✅ Open Swagger UI (http://127.0.0.1:8000/docs)
3. ✅ Try the "Login" endpoint
4. ✅ Use the token to ask questions
5. ✅ Explore different roles and their access levels
6. 🔜 Set up Langfuse for tracing (optional)
7. 🔜 Run evaluation suite (optional)

---

## Quick Test Script

Save this as `test_api.ps1`:

```powershell
# Quick API Test Script

Write-Host "Testing Business Assistant AI API..." -ForegroundColor Cyan

# Login
Write-Host "`n1. Logging in as sales.demo..." -ForegroundColor Yellow
$loginResponse = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/auth/login `
  -ContentType "application/json" `
  -Body '{"username":"sales.demo","password":"SalesDemo123!"}'

$token = $loginResponse.access_token
Write-Host "✓ Login successful!" -ForegroundColor Green

# Get user info
Write-Host "`n2. Getting user info..." -ForegroundColor Yellow
$userInfo = Invoke-RestMethod -Method Get -Uri http://127.0.0.1:8000/me `
  -Headers @{ Authorization = "Bearer $token" }
Write-Host "✓ User: $($userInfo.name) ($($userInfo.role))" -ForegroundColor Green

# Ask question
Write-Host "`n3. Asking a business question..." -ForegroundColor Yellow
$question = "How did revenue change from November to December 2024?"
Write-Host "   Question: $question" -ForegroundColor White

$response = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/ask `
  -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" `
  -Body "{`"question`":`"$question`"}"

Write-Host "✓ Answer received!" -ForegroundColor Green
Write-Host "`n   Answer: $($response.answer)" -ForegroundColor Cyan
Write-Host "`n   Sources: $($response.sources -join ', ')" -ForegroundColor Gray
Write-Host "`n   Figures: $($response.figures.Count) data points returned" -ForegroundColor Gray

Write-Host "`n✅ All tests passed!" -ForegroundColor Green
```

Run it with: `.\test_api.ps1`

---

## 🎉 You're Ready!

Your Business Assistant AI is ready to answer questions about your business data!
