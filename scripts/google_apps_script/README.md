# Google Apps Script Setup Guide

This script automatically sends Google Form submissions to your Lead-to-Tour webhook.

## Quick Setup (5 minutes)

### Step 1: Open Apps Script Editor

1. Open your Google Sheet (the one linked to your form)
2. Click **Extensions** → **Apps Script**
3. You'll see a code editor with `function myFunction() { }`

### Step 2: Add the Script

1. Delete any existing code in the editor
2. Open the file: `scripts/google_apps_script/FormToWebhook.gs`
3. Copy **ALL** the code
4. Paste it into the Apps Script editor

### Step 3: Configure Your Settings

Update the `CONFIG` object at the top of the script:

```javascript
const CONFIG = {
  // Your webhook URL
  WEBHOOK_URL: "https://your-domain.com/v1/webhooks/lead", // ← CHANGE THIS

  // Your tenant ID
  TENANT_ID: "gym-001", // ← CHANGE THIS

  // Column mapping (leave as-is unless your sheet structure is different)
  COLUMNS: {
    TIMESTAMP: 1,
    NAME: 2,
    PHONE: 3,
    EMAIL: 4,
    LOCATION: 5,
    FITNESS_GOAL: 6,
    PREFERRED_TIME: 7,
    SOURCE: 8,
  },

  MAX_RETRIES: 3,
  RETRY_DELAY_MS: 2000,
};
```

**Important:**

- **WEBHOOK_URL**: Your production webhook endpoint
  - For testing locally: `http://localhost:8000/v1/webhooks/lead`
  - For production: `https://yourdomain.com/v1/webhooks/lead`
- **TENANT_ID**: Must match the `tenant_id` in your database

### Step 4: Save the Script

1. Click the **💾 Save** icon (or Ctrl+S)
2. Name your project: **"Lead Form to Webhook"**
3. Click **OK**

### Step 5: Install the Trigger

1. In the function dropdown (top), select **`setupTrigger`**
2. Click **▶️ Run**
3. A popup appears: **"Authorization required"** → Click **Review permissions**
4. Choose your Google account
5. Click **Advanced** → **Go to Lead Form to Webhook (unsafe)** ⚠️ (This is safe - it's your own script)
6. Click **Allow**
7. Wait for execution to complete
8. Check the **Execution log** (bottom) - you should see: `"Trigger installed successfully!"`

### Step 6: Test the Integration

**Option A: Test Function**

1. In the function dropdown, select **`testWebhook`**
2. Click **▶️ Run**
3. Check the Execution log - you should see:
   ```
   Testing webhook with payload: {...}
   ✅ TEST SUCCESS!
   Response: {"lead_id": "...", "status": "..."}
   ```

**Option B: Real Form Submission**

1. Open your Google Form
2. Fill it out with test data
3. Submit
4. Check:
   - Your Google Sheet → New row appears with "Webhook Status" column showing "SUCCESS"
   - Your Lead-to-Tour logs → Lead qualification job triggered
   - Your "Leads" Google Sheet (the one for logging) → Lead logged

---

## Troubleshooting

### ❌ "Exception: Request failed for https://... returned code 404"

**Problem:** Webhook URL is wrong or server is not running

**Solutions:**

- For local testing: Make sure FastAPI is running (`uvicorn main:app --reload`)
- Check your `WEBHOOK_URL` in the CONFIG
- If testing locally from Google Apps Script, you need to expose your local server (use ngrok or similar)

### ❌ "Exception: DNS error"

**Problem:** Cannot reach webhook URL

**Solutions:**

- If using `localhost`, Google Apps Script cannot reach it (it runs in Google's cloud)
- Use a public URL (deploy to Render, Heroku, Railway, etc.) or use ngrok for testing

### ❌ "Webhook failed after 3 attempts"

**Problem:** Server returned error or timeout

**Solutions:**

- Check your server logs for errors
- Verify payload format matches webhook expectations
- Check tenant_id exists in your database

### ❌ No trigger fires when I submit the form

**Problem:** Trigger not installed correctly

**Solutions:**

- Re-run `setupTrigger` function
- Go to **Triggers** (clock icon ⏰ on left sidebar) - you should see:
  - Function: `onFormSubmit`
  - Event type: `From spreadsheet → On form submit`
- If missing, run `setupTrigger` again

---

## Advanced Features

### Manual Sync Existing Rows

If you have existing form responses and want to send them to the webhook:

1. Function dropdown → Select **`syncExistingRows`**
2. Click **▶️ Run**
3. This will send ALL rows in your sheet to the webhook
4. Check Execution log for results

**Warning:** This sends EVERY row, including old submissions. Use carefully!

### View Logs

1. Click **Executions** (▶️ icon on left sidebar)
2. See all script runs with timestamps
3. Click any execution → View full logs

### Modify Column Mapping

If your sheet columns are in a different order, update `CONFIG.COLUMNS`:

```javascript
COLUMNS: {
  TIMESTAMP: 1,    // Column A
  NAME: 2,         // Column B
  PHONE: 3,        // Column C
  EMAIL: 4,        // Column D
  LOCATION: 5,     // Column E
  FITNESS_GOAL: 6, // Column F
  PREFERRED_TIME: 7, // Column G
  SOURCE: 8        // Column H
}
```

---

## Testing with ngrok (Local Development)

If you want to test with your local FastAPI server:

1. Install ngrok: https://ngrok.com/download
2. Start your FastAPI server:
   ```bash
   uvicorn main:app --reload
   ```
3. In a new terminal, run:
   ```bash
   ngrok http 8000
   ```
4. Copy the ngrok URL (e.g., `https://abc123.ngrok.io`)
5. Update `WEBHOOK_URL` in CONFIG:
   ```javascript
   WEBHOOK_URL: "https://abc123.ngrok.io/v1/webhooks/lead";
   ```
6. Save and test!

---

## Production Checklist

Before going live:

- [ ] Updated `WEBHOOK_URL` to production domain
- [ ] Updated `TENANT_ID` to match your tenant
- [ ] Ran `setupTrigger` successfully
- [ ] Tested with `testWebhook` function
- [ ] Tested with real form submission
- [ ] Verified lead appears in your Lead-to-Tour system
- [ ] Verified qualification job runs
- [ ] Verified booking happens (if qualified)
- [ ] Verified data logged to Sheets

---

## Support

If you encounter issues:

1. Check Execution log in Apps Script
2. Check your FastAPI logs
3. Check Celery worker logs
4. Verify database has the tenant_id
5. Test webhook directly with curl/Postman first

**Common column mappings if your sheet is different:**

- If "How did you hear about us?" is before "Preferred Time", swap those column numbers
- If you added extra fields, add them to the payload in `onFormSubmit()`
