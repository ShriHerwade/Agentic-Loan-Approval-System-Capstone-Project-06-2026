# 👤 Manual Review Guide - Approve/Reject Applications

## Overview

When loan applications are flagged for **"manual_review"** status by the AI agents, they need human approval or rejection. This guide explains how to review and make final decisions on these applications.

---

## Accessing Manual Review

### 1. Open Streamlit Dashboard
```
http://localhost:8501
```

### 2. Click "Manual Review" in Sidebar
- Top navigation: Dashboard → **Manual Review** → Search Application → Settings

### 3. View Pending Applications
The manual review page shows all applications waiting for human decision:
- Lists applications with status = "manual_review"
- Shows key information: Applicant name, loan ID, amount, credit score, risk score

---

## What is "Manual Review"?

An application gets flagged for manual review when:
- The AI agents cannot make a clear decision (score is borderline)
- Risk factors are conflicting (good credit but high debt ratio)
- Additional context or judgment is needed
- The case doesn't fit standard approval/rejection rules

**Examples:**
- Credit score 680 with high debt ratio
- Income recently changed
- Employment type doesn't fit standard categories
- Multiple risk factors pointing in different directions

---

## How to Review Applications

### Step 1: Open Application
Click on the application card to expand the full details:
```
📋 LOAN-XXXXX - Applicant Name
```

You'll see:
- **Applicant Name** and **Loan ID**
- **Loan Amount** (requested)
- **Credit Score** (0-900)
- **Risk Score** (0-100, from AI agents)
- **Employment Type** (salaried, self-employed, business, government)

### Step 2: Review Details
Read through the information:
- Is the applicant creditworthy?
- Is the loan amount reasonable for their income?
- Do any risk factors stand out?

### Step 3: Make a Decision

**Option A: Approve the Application** ✅

1. Click on the "Approval notes" text box
2. Enter why you're approving (optional but recommended):
   ```
   Example: "Good credit score, stable employment, DTI within limits despite recent income change"
   ```
3. Click the **"✅ Approve"** button
4. Application status changes to **APPROVED**
5. Notes are saved in audit log

**Option B: Reject the Application** ❌

1. Click on the "Rejection reason" text box
2. Enter why you're rejecting (recommended):
   ```
   Example: "Debt-to-income ratio exceeds 50%, insufficient income to service loan"
   ```
3. Click the **"❌ Reject"** button
4. Application status changes to **REJECTED**
5. Reason is saved in audit log

---

## Decision Criteria

### ✅ Approve If:
- Credit score ≥ 650
- Debt-to-Income ratio < 50%
- Employment is stable
- Income sufficient for loan amount
- No fraud indicators detected
- Overall risk score < 60

### ❌ Reject If:
- Credit score < 500
- Debt-to-Income ratio > 60%
- Recent bankruptcy or defaults
- Income insufficient for loan amount
- Fraud indicators present
- Overall risk score > 75

### ⏳ May Need Manual Review If:
- Credit score 500-700 (borderline)
- Debt-to-Income ratio 50-65% (at limit)
- Recent employment change
- Conflicting signals (good credit, high debt)
- Application contains inconsistencies

---

## Database Schema - What Gets Updated

When you approve or reject:

### `loan_applications` Table
```sql
UPDATE loan_applications 
SET status = 'approved'  -- or 'rejected'
WHERE loan_id = 'LOAN-XXXXX';
```

### `audit_logs` Table
New record created:
```sql
INSERT INTO audit_logs (action, loan_id, details, created_at)
VALUES ('MANUAL_APPROVAL', 123, 'Manual approval by human reviewer. Notes: ...', NOW());
```

### `decision_history` Table
Already populated from AI agents' first decision

---

## Workflow Example

### Application 1: Borderline Case
```
Applicant: John Doe
Loan Amount: $300,000
Credit Score: 680
Risk Score: 45
Debt-to-Income: 42%
Employment: Salaried

Analysis:
- Credit score is borderline but acceptable
- DTI is within limits
- Stable employment
- Risk score moderate

Action: ✅ APPROVE
Notes: "Credit score acceptable, DTI within limits, stable income"
```

### Application 2: Concerning Case
```
Applicant: Jane Smith
Loan Amount: $500,000
Credit Score: 580
Risk Score: 68
Debt-to-Income: 65%
Employment: Self-employed

Analysis:
- Credit score is low (below 600)
- DTI exceeds recommended 50%
- Self-employed income may be variable
- High risk score from AI agents

Action: ❌ REJECT
Reason: "Credit score below acceptable threshold, DTI exceeds 60%, recent defaults on record"
```

---

## Tips for Reviewers

### ✅ DO:
- Read the application details carefully
- Document your reasoning in notes/reason field
- Consider the applicant's full financial picture
- Be consistent with your criteria
- Check audit trail for any flags

### ❌ DON'T:
- Approve without reviewing details
- Ignore high risk scores from AI agents
- Make decisions based on limited information
- Approve/reject without documented reasons
- Approve applicants with fraud indicators

---

## What Happens After Decision

### If Approved ✅
1. Status changes to: `APPROVED`
2. Applicant can proceed with loan
3. Audit log records your approval
4. Dashboard shows updated approval stats

### If Rejected ❌
1. Status changes to: `REJECTED`
2. Applicant is notified
3. Audit log records your rejection with reason
4. Dashboard shows updated rejection stats

---

## Viewing Your Decisions

### See All Your Manual Reviews
```sql
SELECT action, loan_id, details, created_at 
FROM audit_logs 
WHERE action IN ('MANUAL_APPROVAL', 'MANUAL_REJECTION')
ORDER BY created_at DESC;
```

### Dashboard Statistics
- Dashboard page shows:
  - Total applications reviewed
  - Approved count
  - Rejected count
  - Manual review count (remaining)

---

## Common Questions

### Q: What if I make a mistake?
**A:** Your decision is logged in the audit trail. Contact the administrator if a decision needs to be reversed.

### Q: How long should review take?
**A:** 2-5 minutes per application. Read details, check criteria, make decision, document reasoning.

### Q: What if I'm unsure?
**A:** Document your concerns in the notes/reason field. Request additional analysis or defer to a senior reviewer.

### Q: Can I see previous decisions?
**A:** Yes! Check the audit_logs table or search by applicant name in the Search Application page.

---

## API Endpoints (For Reference)

### Approve Endpoint
```bash
PATCH /api/v1/loan/{loan_id}/approve
Body: {"notes": "Your approval notes"}
Response: Updated loan application
```

### Reject Endpoint
```bash
PATCH /api/v1/loan/{loan_id}/reject
Body: {"reason": "Your rejection reason"}
Response: Updated loan application
```

---

## Audit Trail Example

```
Audit Log Entry:
Action: MANUAL_APPROVAL
Loan ID: 123
Timestamp: 2026-07-04 10:30:00
Details: "Manual approval by human reviewer. Notes: Credit score acceptable, 
         DTI within limits, stable income"
```

---

## Summary

✅ **Manual Review Process:**
1. Open "Manual Review" page in Streamlit
2. Click on pending application card
3. Review applicant details and risk scores
4. Enter approval notes or rejection reason
5. Click Approve or Reject button
6. Decision is saved to database with audit trail

Your human judgment combined with AI analysis ensures fair and accurate lending decisions! 🏦
