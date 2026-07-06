# 📋 Understanding Errors When Creating Applicants

## Error: "Could not create applicant: Internal server error"

This error appears when you try to create an applicant with data that conflicts with existing records.

### Root Cause

The database requires **UNIQUE values** for three fields:
- **Aadhar Number** - Must be 12 unique digits
- **PAN** - Must be 10 unique characters  
- **Applicant ID** - Must be a unique identifier

If you try to create an applicant with any of these values that already exist in the database, the creation fails.

---

## How to Fix It

### Option 1: Check What's Already Stored

```bash
# See all existing Aadhar numbers
mysql -u root -p loan_approval_system << 'SQL'
SELECT applicant_id, name, aadhar FROM applicants;
SQL
```

### Option 2: Use Completely Unique Values

When filling out the "New Application" form in Streamlit:

1. **Applicant ID:**  
   Use something unique like: `APP-{your-name}-{timestamp}`  
   Example: `APP-JOHN-20260704` or `CUST-2024-12345`

2. **PAN (10 characters exactly):**  
   Create a unique ID like: `{INITIALS}{5 digits}{1 letter}`  
   Example: `JOHN12345X` or `ALICE99999Z`  
   ❌ Don't use: `ABCDE1234F` (already in seed data)

3. **Aadhar (12 digits exactly):**  
   Use a unique 12-digit number  
   Example: `888777666555` or `111222333444`  
   ❌ Don't use: `123456789012` (already in seed data)

4. **Location:**  
   Any value is fine - doesn't need to be unique

### Example of Good Values:

```
Applicant ID: APP-USER-20260704-001
Name: Your Name
Age: 30
PAN: YOUR12345A
Aadhar: 444555666777
Location: Your City
```

---

## Seed Data (Already in Database)

These values are already used, so DO NOT reuse them:

| Applicant ID | Name | Aadhar | PAN |
|---|---|---|---|
| APP-001 | Rajesh Kumar | 123456789012 | ABCDE1234F |
| APP-002 | Priya Sharma | 234567890123 | BCDEF2345G |
| APP-003 | Amit Patel | 345678901234 | CDEFG3456H |
| APP-004 | Sunita Das | 456789012345 | DEFGH4567I |
| APP-005 | Vikram Singh | 567890123456 | EFGHI5678J |
| SUCCESS_001 | Success User | 555666777888 | NEWPAN5678 |
| NEW_APP_001 | Alice Johnson | 999888777666 | XYZPQ9876K |

---

## Why This Happens

The database enforces **referential integrity** to ensure data consistency. This means:
- No two applicants can have the same Aadhar number
- No two applicants can have the same PAN
- No two applicants can have the same Applicant ID

This protects the database from duplicate records and ensures each applicant is uniquely identifiable.

---

## Best Practices

1. **Use Timestamps**: Include current date/time in your IDs
   - `APP-2026-07-04-001` or `CUST-20260704-123456`

2. **Use Initials**: Base PAN on user initials
   - For "John Doe": `JOHN12345A` or `JD12345678`

3. **Use Phone or Email**: Derive from unique personal data
   - PAN from phone: `9876543210` (take 10 digits from phone)

4. **Use UUIDs**: Generate random unique IDs
   - But keep them short enough to enter (8-12 chars)

---

## Testing Flow

1. Open Streamlit: http://localhost:8501
2. Go to "New Application"
3. **Clear all default values**
4. **Enter unique values** following the guide above
5. Fill in the loan details
6. Click "Submit"
7. ✅ Applicant should be created successfully

---

## Example Workflow

**First Application:**
```
Applicant ID: APP-001-MYTEST
Name: Alice Smith
Age: 30
PAN: ALICE12345
Aadhar: 111222333444
```
Result: ✅ SUCCESS

**Second Application:**
```
Applicant ID: APP-002-MYTEST
Name: Bob Johnson
Age: 35
PAN: BOBJOHN123
Aadhar: 555666777888
```
Result: ✅ SUCCESS (different values from first)

**Third Application (WRONG):**
```
Applicant ID: APP-003-MYTEST
Name: Charlie Brown
Age: 40
PAN: ALICE12345  ← ❌ REUSED FROM FIRST
Aadhar: 999888777666
```
Result: ❌ FAILS - "PAN already exists"

---

## Summary

✅ **DO:**
- Use unique values for Applicant ID, PAN, and Aadhar
- Include timestamp or running number in IDs
- Check existing values before entering new ones
- Use exactly 10 characters for PAN and 12 digits for Aadhar

❌ **DON'T:**
- Reuse values from seed data or previous applications
- Use default demo values from the form
- Create multiple applicants with the same Aadhar
- Use same PAN for different applicants

---

## If Error Persists

Check what's already in the database:

```bash
# Count total applicants
mysql -u root -p loan_approval_system -e "SELECT COUNT(*) FROM applicants;"

# See all Aadhar numbers
mysql -u root -p loan_approval_system -e "SELECT aadhar, COUNT(*) as count FROM applicants GROUP BY aadhar HAVING count > 1;"

# Clear seed data if needed (caution: loses test data)
# mysql -u root -p loan_approval_system -e "DELETE FROM applicants WHERE id <= 5;"
```

**Happy lending!** 🏦
