# ngrok Setup Guide

## What is ngrok?

**ngrok** creates a secure tunnel from a public URL to your local development server. This allows Google Apps Script (running in Google's cloud) to send webhooks to your local FastAPI server.

---

## Step 1: Install ngrok

### Option A: Download from Website

1. Go to: **https://ngrok.com/download**
2. Download for Windows
3. Extract `ngrok.exe` to a folder (e.g., `C:\ngrok\`)
4. Add to PATH or use full path

### Option B: Using Chocolatey (if installed)

```powershell
choco install ngrok
```

### Option C: Using Scoop (if installed)

```powershell
scoop install ngrok
```

---

## Step 2: Create Free Account (Optional but Recommended)

1. Go to: **https://dashboard.ngrok.com/signup**
2. Sign up with email or Google
3. Get your **authtoken** from: https://dashboard.ngrok.com/get-started/your-authtoken

### Add authtoken:

```powershell
ngrok config add-authtoken YOUR_AUTH_TOKEN_HERE
```

**Benefits of account:**

- Longer session duration
- Custom subdomains (paid plans)
- No request limits

---

## Step 3: Start Your Services

### Terminal 1: Start Docker (PostgreSQL + Redis)

```powershell
docker-compose up -d
```

### Terminal 2: Start FastAPI Server

```powershell
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Terminal 3: Start Celery Worker

```powershell
celery -A workers.celery_app worker --loglevel=info --pool=solo
```

---

## Step 4: Start ngrok Tunnel

### Terminal 4: Start ngrok

```powershell
ngrok http 8000
```

**Output will look like:**

```
ngrok

Session Status                online
Account                       your@email.com (Plan: Free)
Version                       3.0.0
Region                        United States (us)
Latency                       -
Web Interface                 http://127.0.0.1:4040
Forwarding                    https://abc123def456.ngrok-free.app -> http://localhost:8000

Connections                   ttl     opn     rt1     rt5     p50     p90
                              0       0       0.00    0.00    0.00    0.00
```

**Copy the HTTPS URL:** `https://abc123def456.ngrok-free.app`

---

## Step 5: Update Google Apps Script

1. Open your Google Sheet
2. Extensions → Apps Script
3. Update the `CONFIG` section:

```javascript
const CONFIG = {
  WEBHOOK_URL: "https://abc123def456.ngrok-free.app/v1/webhooks/lead", // ← Paste ngrok URL
  TENANT_ID: "gym-001",
  // ... rest of config
};
```

4. **Save** the script

---

## Step 6: Test the Integration

### Option A: Test Function in Apps Script

1. Function dropdown → Select **`testWebhook`**
2. Click **▶️ Run**
3. Check Execution log for success

### Option B: Submit Google Form

1. Fill out your form
2. Submit
3. Watch terminal logs:
   - FastAPI logs: POST /v1/webhooks/lead
   - Celery logs: qualification job running
   - Google Sheets: Lead logged

---

## Monitoring ngrok Traffic

### Web Interface

Open in browser: **http://127.0.0.1:4040**

You'll see:

- All incoming requests
- Request/response details
- Status codes
- Payload inspection
- Replay requests

This is SUPER helpful for debugging!

---

## Common Issues & Solutions

### ❌ "ngrok not found"

**Solution:** Add ngrok to PATH or use full path:

```powershell
C:\ngrok\ngrok.exe http 8000
```

### ❌ "Failed to complete tunnel connection"

**Solution:**

- Check your internet connection
- Restart ngrok
- Try different region: `ngrok http 8000 --region=eu`

### ❌ ngrok URL changes every restart

**Problem:** Free plan generates random URLs

**Solutions:**

1. Keep ngrok running (don't restart)
2. Upgrade to paid plan for custom subdomain
3. Update Google Apps Script each time you restart

### ❌ "ERR_NGROK_6024: Connection timed out"

**Solution:**

- Verify FastAPI is running on port 8000
- Check firewall settings
- Try: `ngrok http 127.0.0.1:8000`

### ❌ Google Apps Script shows 403 Forbidden

**Problem:** ngrok free plan shows warning page

**Solution:** Click "Visit Site" button on ngrok warning page, then try again

---

## Alternative: Skip ngrok for Testing

If you just want to test WITHOUT ngrok:

1. Deploy FastAPI to a free service:

   - **Railway.app** (recommended, easy)
   - **Render.com**
   - **Fly.io**
   - **Heroku**

2. Use that production URL in Google Apps Script

---

## Production Deployment (No ngrok needed)

For production, deploy your FastAPI to:

### Option 1: Railway (Easiest)

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Deploy
railway up
```

### Option 2: Render

1. Connect GitHub repo
2. Add environment variables
3. Deploy (automatic)

### Option 3: Docker on VPS

- AWS EC2
- Google Cloud Run
- Digital Ocean
- Any VPS with Docker

---

## Quick Start Commands

```powershell
# Terminal 1: Start database
docker-compose up -d

# Terminal 2: Start FastAPI
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Terminal 3: Start Celery
celery -A workers.celery_app worker --loglevel=info --pool=solo

# Terminal 4: Start ngrok
ngrok http 8000

# Copy the HTTPS URL from ngrok output
# Update Google Apps Script CONFIG.WEBHOOK_URL
# Test!
```

---

## ngrok Free Plan Limits

- ✅ HTTPS tunnels
- ✅ Random subdomain
- ✅ 40 connections/minute
- ✅ Web interface (localhost:4040)
- ❌ Custom subdomains
- ❌ Reserved domains
- ❌ IP whitelisting

For most testing, **free plan is sufficient**.

---

## Next Steps

1. Download ngrok: https://ngrok.com/download
2. Start your services (Docker, FastAPI, Celery)
3. Run: `ngrok http 8000`
4. Copy the HTTPS URL
5. Update Google Apps Script
6. Test!

Want me to create a startup script that launches everything at once?
