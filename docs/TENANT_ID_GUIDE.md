# How to Get Tenant ID

## What is tenant_id?

Your system is **multi-tenant**, meaning it can handle multiple gyms/fitness centers. Each gym is a "tenant" with a unique `tenant_id`.

**tenant_id** is stored in the `tenants` table and acts as a unique identifier for each business using your Lead-to-Tour system.

---

## Option 1: Use Existing Tenant (If Already Created)

If you've already created a tenant, get the ID from your database:

### Query the database:

```sql
SELECT id, name FROM tenants WHERE is_active = true;
```

### Or check in Python:

```python
from db.session import engine
from sqlalchemy import text

with engine.connect() as conn:
    result = conn.execute(text("SELECT id, name FROM tenants WHERE is_active = true"))
    for row in result:
        print(f"Tenant ID: {row.id}, Name: {row.name}")
```

---

## Option 2: Create a New Tenant

Use the provided script to create a tenant:

### Run the script:

```bash
python scripts/create_tenant.py
```

This will:

1. Prompt you for the tenant name (e.g., "Fitness First Mumbai")
2. Create a new tenant in the database
3. Return the `tenant_id` (UUID format)

### Example output:

```
Enter tenant name: Fitness First Mumbai
✅ Tenant created successfully!
Tenant ID: a1b2c3d4-e5f6-7890-abcd-ef1234567890
Name: Fitness First Mumbai
```

---

## Option 3: Create Tenant Manually

If you want to create a tenant manually in your database:

```sql
INSERT INTO tenants (id, name, is_active, settings, created_at, updated_at)
VALUES (
    'gym-001',  -- Custom ID (or use gen_random_uuid() for auto-generation)
    'Fitness First Mumbai',  -- Tenant name
    true,  -- Active status
    '{"timezone": "Asia/Kolkata", "max_daily_tours": 50}'::jsonb,  -- Settings (optional)
    NOW(),
    NOW()
);
```

Then use `'gym-001'` as your `TENANT_ID` in the Google Apps Script.

---

## Quick Setup for Testing

For testing purposes, you can use a simple tenant_id like:

```javascript
TENANT_ID: 'gym-001',  // In FormToWebhook.gs
```

Just make sure this tenant exists in your database!

---

## Where to Use tenant_id

Once you have your tenant_id, update it in:

1. **Google Apps Script** (`FormToWebhook.gs`):

   ```javascript
   TENANT_ID: 'your-tenant-id-here',
   ```

2. **Test Payloads** (when testing webhook directly):

   ```json
   {
     "tenant_id": "your-tenant-id-here",
     "phone": "+919876543210",
     ...
   }
   ```

3. **Environment Variables** (if you want a default):
   ```env
   DEFAULT_TENANT_ID=gym-001
   ```

---

## Multi-Tenant Setup

If you're managing multiple gyms:

| Gym                  | tenant_id        | Google Form | Apps Script TENANT_ID |
| -------------------- | ---------------- | ----------- | --------------------- |
| Fitness First Mumbai | `gym-mumbai-001` | Form #1     | `gym-mumbai-001`      |
| Fitness First Delhi  | `gym-delhi-001`  | Form #2     | `gym-delhi-001`       |
| Fitness First Pune   | `gym-pune-001`   | Form #3     | `gym-pune-001`        |

Each gym gets:

- Unique tenant_id
- Separate Google Form
- Separate Apps Script with their tenant_id
- Data isolated per tenant

---

## Next Steps

**Run the tenant creation script:**

```bash
python scripts/create_tenant.py
```

Then copy the returned `tenant_id` to your Google Apps Script configuration.
