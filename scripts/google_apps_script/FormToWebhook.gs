/**
 * Google Apps Script: Form Submission to Webhook
 *
 * This script automatically sends form responses to your Lead-to-Tour webhook
 *
 * SETUP INSTRUCTIONS:
 * 1. Open your Google Sheet (the one linked to your form)
 * 2. Click Extensions → Apps Script
 * 3. Delete any existing code
 * 4. Copy and paste this entire script
 * 5. Update the CONFIG section below with your details
 * 6. Click Save (💾)
 * 7. Click Run → Select "setupTrigger" → Authorize the script
 * 8. Test by submitting your form
 */

// =====================================
// CONFIGURATION - UPDATE THESE VALUES
// =====================================

const CONFIG = {
  // Your webhook URL (e.g., https://your-domain.com/v1/webhooks/lead or http://localhost:8000/v1/webhooks/lead for testing)
  WEBHOOK_URL: "http://127.0.0.1:8000/Webhooks/ingest_lead_v1_webhooks_lead_post",

  // Your tenant ID (must match your system's tenant_id)
  TENANT_ID: "33662779-ca49-43e6-8dde-56925a196c59",

  // Column mapping (adjust if your sheet columns are different)
  // These are 1-based column numbers in your sheet
  COLUMNS: {
    TIMESTAMP: 1, // A: Timestamp
    NAME: 2, // B: Full Name
    PHONE: 3, // C: Phone Number
    EMAIL: 4, // D: Email Address
    LOCATION: 5, // E: Location/City
    FITNESS_GOAL: 6, // F: Fitness Goal
    PREFERRED_TIME: 7, // G: Preferred Time
    SOURCE: 8, // H: Source
  },

  // Retry settings
  MAX_RETRIES: 3,
  RETRY_DELAY_MS: 2000,
};

// =====================================
// MAIN TRIGGER FUNCTION
// =====================================

/**
 * Triggered automatically when a new form response is submitted
 * This is an installable trigger set up by setupTrigger()
 */
function onFormSubmit(e) {
  try {
    Logger.log("Form submission detected");

    // Get the submitted row data
    const row = e.range.getRow();
    const sheet = e.source.getActiveSheet();
    const rowData = sheet
      .getRange(row, 1, 1, sheet.getLastColumn())
      .getValues()[0];

    Logger.log("Row data: " + JSON.stringify(rowData));

    // Extract form data
    const payload = {
      tenant_id: CONFIG.TENANT_ID,
      phone: normalizePhone(rowData[CONFIG.COLUMNS.PHONE - 1]),
      email: normalizeEmail(rowData[CONFIG.COLUMNS.EMAIL - 1]),
      name: rowData[CONFIG.COLUMNS.NAME - 1] || "",
      location: rowData[CONFIG.COLUMNS.LOCATION - 1] || "",
      fitness_goal: rowData[CONFIG.COLUMNS.FITNESS_GOAL - 1] || "",
      preferred_time: rowData[CONFIG.COLUMNS.PREFERRED_TIME - 1] || "",
      source: rowData[CONFIG.COLUMNS.SOURCE - 1] || "google-form",
    };

    Logger.log("Payload: " + JSON.stringify(payload));

    // Validate required fields
    if (!payload.phone || !payload.email || !payload.name) {
      Logger.log("ERROR: Missing required fields");
      addWebhookStatusToSheet(sheet, row, "FAILED: Missing required fields");
      return;
    }

    // Send to webhook with retry logic
    const result = sendToWebhookWithRetry(payload);

    if (result.success) {
      Logger.log("Webhook success: " + JSON.stringify(result.response));
      addWebhookStatusToSheet(
        sheet,
        row,
        "SUCCESS: Lead ID " + result.response.lead_id
      );
    } else {
      Logger.log("Webhook failed: " + result.error);
      addWebhookStatusToSheet(sheet, row, "FAILED: " + result.error);
    }
  } catch (error) {
    Logger.log("ERROR in onFormSubmit: " + error.toString());
    console.error(error);
  }
}

// =====================================
// WEBHOOK FUNCTIONS
// =====================================

/**
 * Send data to webhook with retry logic
 */
function sendToWebhookWithRetry(payload) {
  for (let attempt = 1; attempt <= CONFIG.MAX_RETRIES; attempt++) {
    try {
      Logger.log("Webhook attempt " + attempt + " of " + CONFIG.MAX_RETRIES);

      const options = {
        method: "post",
        contentType: "application/json",
        payload: JSON.stringify(payload),
        muteHttpExceptions: true,
      };

      const response = UrlFetchApp.fetch(CONFIG.WEBHOOK_URL, options);
      const statusCode = response.getResponseCode();
      const responseText = response.getContentText();

      Logger.log("Status Code: " + statusCode);
      Logger.log("Response: " + responseText);

      if (statusCode >= 200 && statusCode < 300) {
        return {
          success: true,
          response: JSON.parse(responseText),
        };
      } else {
        Logger.log("HTTP error " + statusCode + ": " + responseText);
        if (attempt < CONFIG.MAX_RETRIES) {
          Utilities.sleep(CONFIG.RETRY_DELAY_MS);
        }
      }
    } catch (error) {
      Logger.log("Attempt " + attempt + " failed: " + error.toString());
      if (attempt < CONFIG.MAX_RETRIES) {
        Utilities.sleep(CONFIG.RETRY_DELAY_MS);
      }
    }
  }

  return {
    success: false,
    error: "Failed after " + CONFIG.MAX_RETRIES + " attempts",
  };
}

// =====================================
// UTILITY FUNCTIONS
// =====================================

/**
 * Normalize phone number (remove spaces, dashes, etc.)
 */
function normalizePhone(phone) {
  if (!phone) return "";
  return phone.toString().replace(/[\s\-\(\)]/g, "");
}

/**
 * Normalize email (trim and lowercase)
 */
function normalizeEmail(email) {
  if (!email) return "";
  return email.toString().trim().toLowerCase();
}

/**
 * Add webhook status to sheet (optional - adds a new column)
 */
function addWebhookStatusToSheet(sheet, row, status) {
  try {
    const statusColumn = sheet.getLastColumn() + 1;

    // Add header if this is the first status update
    if (row === 2) {
      // First data row
      sheet.getRange(1, statusColumn).setValue("Webhook Status");
    }

    sheet
      .getRange(row, statusColumn)
      .setValue(status + " (" + new Date().toLocaleString() + ")");
  } catch (error) {
    Logger.log("Could not add status to sheet: " + error.toString());
  }
}

// =====================================
// SETUP FUNCTION (RUN ONCE)
// =====================================

/**
 * Run this function ONCE to set up the automatic trigger
 *
 * HOW TO RUN:
 * 1. In Apps Script editor, select "setupTrigger" from dropdown
 * 2. Click Run (▶️)
 * 3. Authorize the script when prompted
 * 4. Check Execution log for "Trigger installed successfully"
 */
function setupTrigger() {
  // Delete existing triggers to avoid duplicates
  const triggers = ScriptApp.getProjectTriggers();
  triggers.forEach((trigger) => {
    if (trigger.getHandlerFunction() === "onFormSubmit") {
      ScriptApp.deleteTrigger(trigger);
    }
  });

  // Create new form submit trigger
  const sheet = SpreadsheetApp.getActiveSpreadsheet();
  ScriptApp.newTrigger("onFormSubmit")
    .forSpreadsheet(sheet)
    .onFormSubmit()
    .create();

  Logger.log("Trigger installed successfully!");
  Logger.log("Webhook URL: " + CONFIG.WEBHOOK_URL);
  Logger.log("Tenant ID: " + CONFIG.TENANT_ID);
}

// =====================================
// TESTING FUNCTION
// =====================================

/**
 * Test the webhook with sample data
 *
 * HOW TO TEST:
 * 1. Select "testWebhook" from dropdown
 * 2. Click Run (▶️)
 * 3. Check Execution log for results
 */
function testWebhook() {
  const testPayload = {
    tenant_id: CONFIG.TENANT_ID,
    phone: "+919876543210",
    email: "test@example.com",
    name: "Test User",
    location: "Mumbai",
    fitness_goal: "Weight loss and muscle gain",
    preferred_time: "Morning 6-8 AM",
    source: "google-form-test",
  };

  Logger.log("Testing webhook with payload: " + JSON.stringify(testPayload));

  const result = sendToWebhookWithRetry(testPayload);

  if (result.success) {
    Logger.log("✅ TEST SUCCESS!");
    Logger.log("Response: " + JSON.stringify(result.response));
  } else {
    Logger.log("❌ TEST FAILED!");
    Logger.log("Error: " + result.error);
  }
}

// =====================================
// MANUAL SYNC FUNCTION (Optional)
// =====================================

/**
 * Manually sync existing rows to webhook
 * Use this if you want to send existing form responses
 *
 * WARNING: This will send ALL rows in the sheet!
 */
function syncExistingRows() {
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
  const lastRow = sheet.getLastRow();

  if (lastRow < 2) {
    Logger.log("No data rows to sync");
    return;
  }

  Logger.log("Syncing " + (lastRow - 1) + " rows...");

  for (let row = 2; row <= lastRow; row++) {
    const rowData = sheet
      .getRange(row, 1, 1, sheet.getLastColumn())
      .getValues()[0];

    const payload = {
      tenant_id: CONFIG.TENANT_ID,
      phone: normalizePhone(rowData[CONFIG.COLUMNS.PHONE - 1]),
      email: normalizeEmail(rowData[CONFIG.COLUMNS.EMAIL - 1]),
      name: rowData[CONFIG.COLUMNS.NAME - 1] || "",
      location: rowData[CONFIG.COLUMNS.LOCATION - 1] || "",
      fitness_goal: rowData[CONFIG.COLUMNS.FITNESS_GOAL - 1] || "",
      preferred_time: rowData[CONFIG.COLUMNS.PREFERRED_TIME - 1] || "",
      source: rowData[CONFIG.COLUMNS.SOURCE - 1] || "google-form",
    };

    if (!payload.phone || !payload.email || !payload.name) {
      Logger.log("Row " + row + ": Skipped (missing required fields)");
      continue;
    }

    const result = sendToWebhookWithRetry(payload);

    if (result.success) {
      Logger.log(
        "Row " + row + ": SUCCESS - Lead ID " + result.response.lead_id
      );
      addWebhookStatusToSheet(
        sheet,
        row,
        "SYNCED: Lead ID " + result.response.lead_id
      );
    } else {
      Logger.log("Row " + row + ": FAILED - " + result.error);
      addWebhookStatusToSheet(sheet, row, "SYNC FAILED: " + result.error);
    }

    // Small delay to avoid rate limiting
    Utilities.sleep(500);
  }

  Logger.log("Sync complete!");
}
