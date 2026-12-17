# 🔷 Google Gemini as Fallback - Setup Guide

## ✅ What We Changed

### LLM Configuration:
- **Primary:** Groq (llama-3.3-70b-versatile) with 8000 tokens
- **Fallback:** Google Gemini 2.0 Flash (NEW!)

### Benefits of Gemini as Fallback:
✅ **Free Tier:** 1,500 requests/day, 1 million tokens/min  
✅ **Fast:** Optimized for speed with Gemini 2.0 Flash  
✅ **Reliable:** Google's infrastructure  
✅ **Smart:** Latest Gemini 2.0 model with excellent reasoning  
✅ **Generous Limits:** Much higher than Groq free tier  

---

## 🚀 Quick Setup (3 Steps)

### Step 1: Get Your Free Gemini API Key (2 minutes)

1. **Visit:** https://aistudio.google.com/apikey
2. **Sign in** with your Google account
3. **Click "Get API Key"** or "Create API Key"
4. **Select or create a project**
5. **Copy your API key** (starts with `AIza...`)

**That's it!** Google gives you a free API key with generous limits.

---

### Step 2: Add API Key to `.env`

Open your `.env` file and replace this line:

```env
INCEPTION_API_KEY=your-gemini-api-key-here
```

With your actual Gemini API key:

```env
INCEPTION_API_KEY=AIzaSyC...your-actual-key-here
```

**Full configuration in `.env` should look like:**

```env
# Primary LLM: Groq
GROQ_API_KEY=your-groq-api-key-here
GROQ_MODEL=llama-3.3-70b-versatile
GROQ_MAX_TOKENS=8000

# Fallback LLM: Gemini
INCEPTION_API_KEY=AIzaSyC...your-actual-key-here
INCEPTION_BASE_URL=https://generativelanguage.googleapis.com
INCEPTION_MODEL=gemini-2.0-flash-exp
INCEPTION_MAX_RETRIES=2
INCEPTION_BACKOFF_BASE_SECONDS=1
INCEPTION_BACKOFF_MAX_SECONDS=8
LLM_CALL_TIMEOUT_SECONDS=30
```

---

### Step 3: Restart Backend

```powershell
# Stop current server (Ctrl+C in backend terminal)

# Start again:
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

---

## ✨ How It Works

### Normal Operation (Groq Working):
```
User Question → Groq (Primary) → Answer ✅
```

### Fallback Scenario (Groq Fails):
```
User Question → Groq (Rate Limit) ❌ → Gemini (Fallback) → Answer ✅
```

### Fallback Triggers:
- ⚡ Groq rate limit exceeded (429 error)
- 🔌 Groq connection timeout
- 🛑 Groq server error (500, 502, 503, 504)
- ⚠️ Groq unavailable

---

## 📊 Comparison: Groq vs Gemini

| Feature | Groq (Primary) | Gemini (Fallback) |
|---------|----------------|-------------------|
| **Model** | Llama 3.3 70B | Gemini 2.0 Flash |
| **Speed** | ⚡⚡⚡ Very Fast | ⚡⚡ Fast |
| **Quality** | ⭐⭐⭐⭐ Excellent | ⭐⭐⭐⭐⭐ Excellent |
| **Free Tier** | 30 req/min | 1,500 req/day |
| **Tokens/Request** | 8,000 | 1,000,000 |
| **Rate Limits** | Low (free tier) | Very High |
| **Cost (Paid)** | $0.59/M tokens | $0.075/M tokens |

---

## 🎯 Available Gemini Models

You can change the model in `.env` by updating `INCEPTION_MODEL`:

### Gemini 2.0 (Recommended):
```env
# Fastest (recommended for fallback)
INCEPTION_MODEL=gemini-2.0-flash-exp

# Best quality
INCEPTION_MODEL=gemini-2.0-pro-exp
```

### Gemini 1.5 (Stable):
```env
# Fast and stable
INCEPTION_MODEL=gemini-1.5-flash

# Best balance
INCEPTION_MODEL=gemini-1.5-pro

# Large context (2M tokens!)
INCEPTION_MODEL=gemini-1.5-pro-002
```

**Recommendation:** Stick with `gemini-2.0-flash-exp` for best fallback performance!

---

## 🧪 Testing Your Setup

### Test 1: Verify Groq Primary

```powershell
# Get token
$token = (Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/auth/login -ContentType "application/json" -Body '{"username":"sales.demo","password":"SalesDemo123!"}').access_token

# Ask question
$result = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/ask -Headers @{ Authorization = "Bearer $token" } -ContentType "application/json" -Body '{"question":"How many orders?"}'

# Check which model answered
Write-Host "Provider: $($result.metadata.llm_provider)"
Write-Host "Model: $($result.metadata.llm_model)"
```

Expected output: `Provider: groq`, `Model: llama-3.3-70b-versatile`

---

### Test 2: Trigger Gemini Fallback

To test fallback, temporarily disable Groq in `.env`:

```env
# Comment out Groq key
# GROQ_API_KEY=gsk_...
```

Restart backend and run same test. Expected output:
- `Provider: gemini`
- `Model: gemini-2.0-flash-exp`

**Don't forget to re-enable Groq after testing!**

---

## 💰 Cost Breakdown

### Free Tier:
- **Groq:** 30 requests/minute, 14,400 requests/day
- **Gemini:** 1,500 requests/day, 1M tokens/minute
- **Combined:** Up to 15,900 requests/day for free!

### With Fallback Strategy:
1. ✅ Most requests → Groq (fast, cheap)
2. ⚠️ Rate limited? → Gemini (still free!)
3. 💰 Need more? → Upgrade Groq ($0.59/M) or Gemini ($0.075/M)

**Best Practice:** Keep both free tiers → upgrade Groq if needed → use Gemini as safety net

---

## 🔧 Troubleshooting

### "Invalid API Key" Error

**Check:**
```env
# Gemini keys start with: AIza...
INCEPTION_API_KEY=AIzaSyC...
```

**Not:**
```env
# Wrong! (Inception key format)
INCEPTION_API_KEY=sk-...
```

---

### "Quota Exceeded" Error

**Gemini Free Tier Limits:**
- 1,500 requests per day
- Resets daily

**Solution:**
- Wait for reset (next day)
- Or upgrade to paid tier: https://ai.google.dev/pricing

---

### Gemini Not Being Used as Fallback

**Check backend logs for:**
```
Primary LLM provider unavailable; trying fallback provider=gemini
```

**If not seeing this:**
1. Groq is working (no fallback needed) ✅
2. Check `INCEPTION_API_KEY` is set correctly
3. Restart backend after changing `.env`

---

### Backend Logs Show Errors

Common issues:

**`google.api_core.exceptions.PermissionDenied`**
→ API key invalid or not enabled

**`google.api_core.exceptions.ResourceExhausted`**
→ Rate limit reached, fallback working as intended

**`ModuleNotFoundError: No module named 'langchain_google_genai'`**
→ Run: `.\.venv\Scripts\pip.exe install langchain-google-genai`

---

## 📝 Files Modified

```
app/gemini_client.py       - NEW: Gemini client builder
app/llm_factory.py         - Updated to use Gemini instead of Inception
app/llm_fallback.py        - Updated logging for Gemini
app/config.py              - Updated log messages
.env                       - Added Gemini configuration
```

---

## 🎉 Summary

✅ **Groq as Primary** (fast, 8000 tokens)  
✅ **Gemini as Fallback** (reliable, 1M tokens/min free)  
✅ **langchain-google-genai installed**  
✅ **Code updated and ready**  

**Next Steps:**
1. Get Gemini API key from https://aistudio.google.com/apikey
2. Add to `.env` as `INCEPTION_API_KEY`
3. Restart backend
4. Test and enjoy! 🚀

---

## 🔗 Helpful Links

- **Get Gemini API Key:** https://aistudio.google.com/apikey
- **Gemini Pricing:** https://ai.google.dev/pricing
- **Gemini Models:** https://ai.google.dev/models/gemini
- **Gemini Docs:** https://ai.google.dev/docs
- **Rate Limits:** https://ai.google.dev/docs/rate_limits

---

## 💡 Pro Tips

1. **Monitor Usage:** Check your API usage at https://aistudio.google.com
2. **Set Spending Alerts:** Configure in Google Cloud Console
3. **Test Fallback:** Periodically test that fallback works
4. **Choose Right Model:** Use `gemini-2.0-flash-exp` for speed, `gemini-2.0-pro-exp` for quality
5. **Upgrade Smartly:** Upgrade Groq first (cheaper), keep Gemini free as safety net

---

## 🚨 Important Notes

- The `.env` file reuses `INCEPTION_API_KEY` for the Gemini key (for backward compatibility)
- Gemini 2.0 Flash Exp is experimental but very fast and capable
- Free tier is more than enough for development and testing
- Fallback happens automatically - no code changes needed per request

**You're all set! Your AI assistant now has a powerful, reliable fallback. Happy coding! 🎊**
