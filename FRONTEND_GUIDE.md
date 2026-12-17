# 🎨 Business Assistant AI - Frontend Guide

## ✅ Your Frontend is Running!

**URL:** 👉 **http://localhost:5173**

The React frontend is now live and connected to your FastAPI backend!

---

## 🏗️ Tech Stack

- **Framework:** React 19.3.1
- **Build Tool:** Vite 8.3.5
- **Charts:** Recharts 3.10.1
- **Markdown:** react-markdown 10.1.0
- **Styling:** Custom CSS with CSS Variables
- **State Management:** React Hooks
- **API Proxy:** Vite dev server → http://127.0.0.1:8000

---

## 📁 Frontend Structure

```
frontend/
├── src/
│   ├── api/              # API client functions
│   ├── auth/             # Authentication logic
│   │   └── useAuth.js    # Auth hook
│   ├── charts/           # Chart components
│   ├── components/       # UI components
│   │   ├── LoginView.jsx
│   │   └── ChatWindow.jsx
│   ├── hooks/            # Custom React hooks
│   │   ├── useConversation.js
│   │   └── useDocuments.js
│   ├── storage/          # LocalStorage utilities
│   ├── styles/           # CSS files
│   │   ├── tokens.css    # Design system variables
│   │   └── app.css       # Application styles
│   ├── App.jsx           # Root component
│   ├── main.jsx          # Entry point
│   └── config.js         # Frontend configuration
├── dist/                 # Build output
├── index.html            # HTML template
├── vite.config.js        # Vite configuration
└── package.json          # Dependencies
```

---

## 🎨 Features

### 1. **Authentication**
- Login screen with role selection
- Demo accounts (sales, hr, manager, admin)
- JWT token management
- Session storage (cleared on logout)
- Role badge in header
- Automatic logout on token expiration

### 2. **Chat Interface**
- Multi-turn conversations
- Conversation history (15 most recent)
- Message persistence in browser
- Real-time answers from AI
- Markdown formatting support

### 3. **Data Visualization**
- Interactive charts using Recharts
- Chart cards with data toggles
- PNG download support
- Chart types: bar, line, pie, area

### 4. **Document Management**
- Upload documents (PDF, DOCX, TXT, MD)
- Document selection for Q&A
- File size limits (10 MB)
- Document cards in chat

### 5. **Reports**
- Generated Word reports
- Downloadable report cards
- Report history per user

### 6. **Design System**
- Warm white, black, and orange palette
- Subtle grid background
- Responsive layout
- Smooth animations

---

## 🚀 How to Use

### 1. Open the Frontend

Open your browser to: **http://localhost:5173**

### 2. Login

Use one of the demo accounts:

| Role    | Username       | Password        | Access Level |
|---------|----------------|-----------------|--------------|
| Sales   | sales.demo     | SalesDemo123!   | Sales data   |
| HR      | hr.demo        | HrDemo123!      | Employee data|
| Manager | manager.demo   | ManagerDemo123! | Department aggregates |
| Admin   | admin.demo     | AdminDemo123!   | Full access  |

### 3. Ask Questions

Try these example questions:

**Revenue Analysis:**
- "How did revenue change from November to December 2024?"
- "Show me revenue by product category"
- "What was total revenue in December?"

**Customer Analysis:**
- "Who are the top 5 customers by revenue?"
- "What customer segments exist?"
- "Which segment has the highest revenue?"

**Product Analysis:**
- "What is the product portfolio?"
- "Which products are top sellers?"

**Document Questions:**
- "What is the return policy?"
- "What factors did management report for December?"

### 4. View Charts

Charts appear automatically when relevant data is returned. You can:
- Toggle between chart and data table view
- Download charts as PNG
- View source information

### 5. Manage Conversations

- Click conversation title to view history
- Create new conversation with "New Chat"
- Delete conversations (trash icon)
- Conversations auto-save locally

---

## 🔧 Development

### Start Frontend (Development Mode)

```powershell
npm --prefix frontend run dev
```

Runs on: http://localhost:5173 with hot reload

### Build for Production

```powershell
npm --prefix frontend run build
```

Output: `frontend/dist/`

### Preview Production Build

```powershell
npm --prefix frontend run preview
```

---

## ⚙️ Configuration

### Frontend Config

**File:** `frontend/src/config.js`

```javascript
export const SHOW_DEMO_ACCOUNTS = true;
export const MAX_FILE_SIZE_MB = 10;
export const MAX_FILES_PER_CONVERSATION = 5;
```

### API Proxy

**File:** `frontend/vite.config.js`

The dev server proxies `/api/*` requests to the backend:

```javascript
server: {
  proxy: {
    "/api": {
      target: "http://127.0.0.1:8000",
      changeOrigin: true,
      rewrite: (path) => path.replace(/^\/api/, ""),
    },
  },
}
```

So `/api/ask` → `http://127.0.0.1:8000/ask`

---

## 🎨 Design System

### Color Palette

The UI uses a warm, professional color scheme:

**Primary Colors:**
- Warm White: `#FAF9F6`
- Deep Black: `#0A0A0A`
- Vibrant Orange: `#FF6B35`

**Accent Colors:**
- Dark Gray: `#1A1A1A`
- Medium Gray: `#333333`
- Light Gray: `#E5E5E5`

**Functional Colors:**
- Success: `#4CAF50`
- Warning: `#FFA726`
- Error: `#EF5350`
- Info: `#42A5F5`

### Typography

- **Font Family:** Inter, system-ui, -apple-system, sans-serif
- **Headings:** 600-700 weight
- **Body:** 400 weight
- **Sizes:** 14px (body), 16px-24px (headings)

### Layout

- **Max Content Width:** 1200px
- **Spacing Scale:** 8px base unit
- **Border Radius:** 8px-12px
- **Grid Pattern:** Subtle background grid

---

## 🐛 Troubleshooting

### Frontend won't start

```powershell
# Check Node.js version (needs v18+)
node --version

# Reinstall dependencies
cd frontend
npm install

# Clear cache and restart
npm cache clean --force
npm install
npm run dev
```

### API calls failing

1. **Check backend is running:** http://127.0.0.1:8000/docs
2. **Check browser console** for errors (F12)
3. **Verify proxy config** in `vite.config.js`

### Login not working

1. **Check backend logs** for authentication errors
2. **Verify demo accounts** in `data/policy/users.json`
3. **Clear browser storage:**
   - Open DevTools (F12)
   - Application → Local Storage → Clear
   - Application → Session Storage → Clear

### Charts not displaying

1. **Check browser console** for Recharts errors
2. **Verify data format** in API response
3. **Check CSS** for chart container sizing

### Conversation history missing

Conversations are stored in browser's LocalStorage. Check:
1. Browser storage not cleared
2. Same browser and device
3. LocalStorage enabled in browser

---

## 📊 Current Status

✅ **Frontend Running:** http://localhost:5173  
✅ **Backend Running:** http://127.0.0.1:8000  
⚠️ **Backend Issue:** Moderation service error (needs fix)

### To Test Frontend Fully:

1. **Fix backend moderation issue:**
   ```powershell
   # Enable MongoDB in .env
   MONGODB_ENABLED=true
   
   # Ingest data
   .\.venv\Scripts\python.exe -m scripts.ingest_mongodb
   ```

2. **Open frontend:** http://localhost:5173

3. **Login** with demo account

4. **Ask questions** and see the UI in action!

---

## 🔐 Security Notes

### Session Management

- **Token Storage:** `sessionStorage` (not `localStorage`)
- **Auto-logout:** On token expiration (30 minutes)
- **Conversation Isolation:** Per-user conversations
- **Logout Clears:** Token + conversation history

### File Uploads

- **Size Limit:** 10 MB per file
- **File Types:** PDF, DOCX, TXT, MD
- **Validation:** Server-side content validation
- **Scanning:** No sensitive data in uploads

---

## 🎯 Next Steps

1. ✅ **Frontend is running** on http://localhost:5173
2. ⚠️ **Fix backend** moderation issue
3. ✅ **Login** and test the UI
4. ✅ **Ask questions** and see charts
5. ✅ **Upload documents** for document Q&A
6. ✅ **Generate reports** and download them

---

## 📚 Related Documentation

- **Backend Setup:** `RUN_PROJECT.md`
- **API Docs:** http://127.0.0.1:8000/docs
- **Project Status:** `PROJECT_STATUS.md`
- **Langfuse Tracing:** `LANGFUSE_SETUP.md`

---

## 🎉 You're All Set!

Your **Business Assistant AI** now has:
- ✅ FastAPI backend running
- ✅ React frontend running
- ✅ Swagger UI for API testing
- ✅ Beautiful chat interface
- ✅ Authentication system
- ✅ Chart visualizations
- ✅ Document uploads
- ✅ Report generation

**Just fix the backend moderation issue and you're ready to go!**

---

**Last Updated:** January 19, 2026  
**Frontend Port:** 5173  
**Backend Port:** 8000  
**Status:** Running (backend needs moderation fix)
