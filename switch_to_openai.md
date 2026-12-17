# ⚡ Quick Switch to OpenAI GPT-4

## 🎯 **3 Simple Steps to Get Your App Working:**

### Step 1: Get OpenAI API Key (2 minutes)

1. Go to: **https://platform.openai.com/signup**
2. Sign up (free account gets $5 credit)
3. Go to: **https://platform.openai.com/api-keys**
4. Click "**Create new secret key**"
5. Copy the key (starts with `sk-`)

---

### Step 2: Update `.env` File (1 minute)

Open `.env` and replace the Inception settings with:

```env
# Replace these lines:
INCEPTION_API_KEY=sk-your-openai-key-here
INCEPTION_BASE_URL=https://api.openai.com/v1
INCEPTION_MODEL=gpt-4-turbo
```

Your full `.env` should look like:

```env
# OpenAI (Primary)
INCEPTION_API_KEY=sk-your-actual-openai-key-here
INCEPTION_BASE_URL=https://api.openai.com/v1
INCEPTION_MODEL=gpt-4-turbo
INCEPTION_MAX_RETRIES=2
INCEPTION_BACKOFF_BASE_SECONDS=1
INCEPTION_BACKOFF_MAX_SECONDS=8
LLM_CALL_TIMEOUT_SECONDS=30

# Groq (Fallback)
GROQ_API_KEY=your-groq-key
GROQ_MODEL=llama-3.3-70b-versatile
GROQ_MAX_TOKENS=1024

# Other settings...
MISTRAL_API_KEY=your-mistral-key
AS_OF_DATE=2025-01-15
DATA_DIR=tests/fixtures/business_data
USE_DATABASE=true
MONGODB_ENABLED=false
# ... rest of your config
```

---

### Step 3: Restart Backend (30 seconds)

```powershell
# Stop current server if running (press Ctrl+C in backend terminal)

# Start it again:
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

---

## ✅ **Test It Works:**

### Option A: Use Frontend

1. Open: **http://localhost:5173**
2. Login with: `sales.demo` / `SalesDemo123!`
3. Ask: **"How many completed orders are there?"**
4. Get instant answer! 🎉

### Option B: Test API

```powershell
# Get token
$token = (Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/auth/login -ContentType "application/json" -Body '{"username":"sales.demo","password":"SalesDemo123!"}').access_token

# Ask question
$result = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/ask -Headers @{ Authorization = "Bearer $token" } -ContentType "application/json" -Body '{"question":"How many completed orders?"}

# See answer
Write-Host $result.answer
```

---

## 💰 **Cost Estimate:**

With OpenAI's $5 free credit, you can:
- Ask **~500 business questions**
- Test thoroughly
- Build demos
- Develop features

After free credit:
- **GPT-4 Turbo:** ~$0.01 per question
- **GPT-4o Mini:** ~$0.001 per question (10x cheaper!)
- **GPT-3.5 Turbo:** ~$0.0005 per question (20x cheaper!)

💡 **Tip:** Start with `gpt-4-turbo` for best quality. Switch to `gpt-4o-mini` if you need to save money.

---

## 🚨 **Common Issues:**

### "Invalid API key"
✅ Make sure key starts with `sk-`
✅ Check no spaces before/after key in `.env`
✅ Verify you copied the full key

### "Rate limit reached"
✅ OpenAI free tier: 3 requests/minute
✅ Add payment method for higher limits: https://platform.openai.com/account/billing

### Still using Groq?
✅ Check backend logs show "Using OpenAI"
✅ Restart backend after changing `.env`
✅ Verify `INCEPTION_API_KEY` is set

---

## 🎯 **Model Comparison:**

### For Your Business Assistant:

**gpt-4-turbo** (Recommended)
- ✅ Best accuracy for business questions
- ✅ Excellent at following instructions
- ✅ Good at structured data
- 💰 ~$0.01 per question

**gpt-4o-mini** (Budget Option)
- ✅ Very good accuracy
- ✅ 10x cheaper
- ✅ Faster responses
- 💰 ~$0.001 per question

**gpt-3.5-turbo** (Ultra Budget)
- ⚠️ Lower accuracy
- ✅ 20x cheaper
- ✅ Very fast
- 💰 ~$0.0005 per question

---

## 🔄 **Fallback Behavior:**

Your app is configured to use:
1. **Primary:** OpenAI GPT-4 (new!)
2. **Fallback:** Groq Llama 3.3 (if OpenAI fails)

This means:
- ✅ Best quality from OpenAI
- ✅ Automatic fallback if OpenAI is down
- ✅ Never lose service
- ✅ Cost-effective

---

## 📊 **What to Expect:**

### Before (Groq Only):
- ⚠️ Rate limits every few requests
- ⚠️ Retries and delays
- ⚠️ Timeouts

### After (OpenAI Primary):
- ✅ Fast responses
- ✅ No rate limit issues
- ✅ High-quality answers
- ✅ Reliable service

---

## 🎉 **You're Done!**

After these 3 simple steps:
1. ✅ No more rate limit errors
2. ✅ Fast, reliable responses
3. ✅ Better answer quality
4. ✅ Production-ready setup

**Total time:** ~5 minutes  
**Cost:** Free for first $5 worth  
**Benefit:** Fully working AI assistant!

---

## 📚 **Next Steps:**

Once your app is working with OpenAI:

1. **Customize responses** - Adjust temperature, prompts
2. **Add features** - Document search, charts, reports
3. **Monitor usage** - Check OpenAI dashboard
4. **Optimize costs** - Switch to cheaper models if needed
5. **Deploy** - Your app is production-ready!

---

## 💡 **Pro Tips:**

1. **Monitor spending:** https://platform.openai.com/usage
2. **Set spending limits:** Prevent surprise bills
3. **Use cheaper models for testing:** Switch to `gpt-3.5-turbo` during development
4. **Cache responses:** Save money on repeated questions
5. **Keep Groq as fallback:** Best of both worlds!

---

**Need the full guide?** See `LLM_PROVIDERS_GUIDE.md` for all options.

**Ready?** Get your OpenAI key and update `.env` now! 🚀
