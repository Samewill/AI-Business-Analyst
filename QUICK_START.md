# ⚡ Quick Start Guide

## 🎉 Your Business Assistant AI is Running!

Both backend and frontend are live. Here's what you have:

---

## 🌐 Access Your Application

### Frontend (React UI)
👉 **http://localhost:5173**

Beautiful chat interface with:
- Login screen
- Multi-turn conversations
- Interactive charts
- Document uploads
- Report downloads

### Backend (FastAPI)
👉 **http://127.0.0.1:8000/docs**

Swagger UI with:
- Interactive API testing
- Endpoint documentation
- Schema exploration

---

## 🔐 Demo Accounts

| Username       | Password        | Role    | Access Level          |
|----------------|-----------------|---------|----------------------|
| sales.demo     | SalesDemo123!   | Sales   | Sales data only      |
| hr.demo        | HrDemo123!      | HR      | Employee data        |
| manager.demo   | ManagerDemo123! | Manager | Department summaries |
| admin.demo     | AdminDemo123!   | Admin   | Full access          |

---

## ⚠️ Current Status

### ✅ Working:
- Frontend UI running on port 5173
- Backend API running on port 8000
- Authentication (login/logout)
- Swagger API docs
- Database connections

### ⚠️ Needs Fix:
**Moderation Service Error**

The AI can't answer questions yet due to a moderation configuration issue.

**Quick Fix (2 minutes):**

```powershell
# 1. Edit .env file
# Change: MONGODB_ENABLED=false
# To: MONGODB_ENABLED=true

# 2. Run ingestion
.\.venv\Scripts\python.exe -m scripts.ingest_mongodb

# 3. Backend will auto-reload, then test!
```

---

## 🚀 What to Do Now

### Option 1: Explore the UI (Even Without Fix)
1. Open http://localhost:5173
2. Login with any demo account
3. See the beautiful interface
4. Try asking a question (will show moderation error for now)

### Option 2: Fix Moderation (2 minutes)
1. Follow the "Quick Fix" above
2. Refresh the frontend
3. Ask real questions!
4. See charts and data

### Option 3: Test the API Directly
1. Open http://127.0.0.1:8000/docs
2. Use `/auth/login` endpoint
3. Copy the access token
4. Try other endpoints (once fixed)

---

## 💡 Example Questions to Try

Once the backend is fixed, try:

**Revenue:**
- "How did revenue change from November to December 2024?"
- "Show me revenue by product category"

**Customers:**
- "Who are the top 5 customers?"
- "What customer segments exist?"

**Documents:**
- "What is the return policy?"
- "What factors did management report?"

---

## 📊 What You'll See

### Chat Interface
- Clean, professional design
- Warm white, black, and orange colors
- Subtle grid background
- Smooth animations

### Features
- Real-time AI responses
- Interactive charts (bar, line, pie)
- Conversation history
- Role badges
- Document uploads
- Report downloads

---

## 🛠️ Running Processes

### Check Status

```powershell
# Backend server logs
# Check the terminal where server is running

# Frontend server logs  
# Check the terminal where npm run dev is running

# Or check processes
Get-Process | Where-Object {$_.ProcessName -like "*python*" -or $_.ProcessName -like "*node*"}
```

### Restart if Needed

**Backend:**
```powershell
# Stop: Ctrl+C in backend terminal
# Start:
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

**Frontend:**
```powershell
# Stop: Ctrl+C in frontend terminal
# Start:
npm --prefix frontend run dev
```

---

## 📚 Documentation

- **Frontend Guide:** `FRONTEND_GUIDE.md`
- **Backend Guide:** `RUN_PROJECT.md`
- **Project Status:** `PROJECT_STATUS.md`
- **Langfuse Setup:** `LANGFUSE_SETUP.md`

---

## 🎨 Design Preview

The UI features:
- **Login Screen** - Role selection with demo accounts
- **Chat Window** - Clean message interface
- **Charts** - Interactive data visualizations
- **Sidebar** - Conversation history
- **Header** - User info and logout
- **Role Badge** - Visual role indicator

---

## ⚡ TL;DR

**What's Running:**
- ✅ Backend: http://127.0.0.1:8000
- ✅ Frontend: http://localhost:5173
- ✅ Swagger: http://127.0.0.1:8000/docs

**What to Do:**
1. Open http://localhost:5173
2. Login (any demo account)
3. Explore the UI
4. Fix moderation (see above)
5. Ask questions and enjoy!

---

## 🎉 You Did It!

Your AI business assistant is running with a beautiful React frontend and powerful FastAPI backend. Just fix that one moderation issue and you're good to go!

**Need Help?**
- Check `PROJECT_STATUS.md` for detailed status
- Check `FRONTEND_GUIDE.md` for UI documentation
- Check backend terminal for error logs
- Check frontend console (F12) for UI errors
