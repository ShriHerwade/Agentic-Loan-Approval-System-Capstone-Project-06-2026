# 🔧 TROUBLESHOOTING & FIXES - ALL ISSUES RESOLVED

## Issues You Encountered & How They're Fixed

### ❌ Issue 1: "bash: run_all.sh: command not found"

**What happened:**
```bash
ubuntu@ip:~/capstone-project-shrikant/scripts$ run_all.sh
bash: run_all.sh: command not found
```

**Why it happened:**
- Bash cannot find `run_all.sh` unless you provide the full path or use `bash` command
- Just typing `run_all.sh` doesn't work in bash

**✅ How it's fixed:**
Created new `startup.sh` in project root that works with simple command:
```bash
bash startup.sh
```

**Correct ways to run:**
```bash
# Method 1 (Recommended - NEW)
cd ~/capstone-project-shrikant
bash startup.sh

# Method 2 (If using old scripts)
./scripts/run_all.sh

# Method 3 (Also works)
bash /home/ubuntu/capstone-project-shrikant/scripts/run_all.sh
```

---

### ❌ Issue 2: "ModuleNotFoundError: No module named 'sqlalchemy'"

**What happened:**
```
Traceback (most recent call last):
  File "/home/ubuntu/capstone-project-shrikant/scripts/seed_database.py"
  ...
  from sqlalchemy import create_engine, DateTime, func
ModuleNotFoundError: No module named 'sqlalchemy'
```

**Why it happened:**
- Python dependencies were not installed
- The system was trying to run scripts without a virtual environment
- SQLAlchemy and other packages weren't available

**✅ How it's fixed:**
1. Created a new `startup.sh` that automatically:
   - Creates virtual environment
   - Installs ALL dependencies
   - Activates environment

2. Manually installed all required packages:
   ```
   ✓ fastapi, uvicorn, streamlit
   ✓ pydantic, sqlalchemy, pymysql
   ✓ python-dotenv, requests
   ✓ langgraph, langchain, langchain-anthropic, anthropic
   ```

**How to avoid this:**
```bash
# Always activate venv first
source venv/bin/activate

# Then run scripts
python3 scripts/seed_database.py

# OR use the new startup script
bash startup.sh
```

---

## 🚀 CORRECT SETUP PROCESS (Fixed)

### Step 1: Navigate to Project
```bash
cd ~/capstone-project-shrikant
```

### Step 2: Run Startup Script
```bash
bash startup.sh
```

This automatically:
- ✅ Verifies Python 3 installed
- ✅ Creates virtual environment
- ✅ Installs all dependencies
- ✅ Checks .env configuration
- ✅ Shows interactive menu

### Step 3: Select from Menu

**First time setup:**
```
1) Seed database with sample data        ← Select this FIRST
2) Start backend (FastAPI)
3) Start frontend (Streamlit)
4) Start both services                   ← Then select this
5) Run tests
6) Exit
```

### Step 4: Access Services

Once running:
- **Backend**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Frontend**: http://localhost:8501

---

## ✅ What Should Happen Now

### Running `bash startup.sh`

```
╔════════════════════════════════════════╗
║  Agentic AI Loan Approval System       ║
╚════════════════════════════════════════╝

[1/5] Checking Python installation...
✓ Python found: Python 3.12.3

[2/5] Setting up virtual environment...
✓ Venv ready

[3/5] Activating virtual environment...
✓ Venv activated

[4/5] Installing dependencies...
✓ Dependencies installed

[5/5] Checking configuration...
✓ .env found

╔════════════════════════════════════════╗
║  What would you like to do?            ║
╚════════════════════════════════════════╝

  1) Seed database with sample data
  2) Start backend (FastAPI) - Port 8000
  3) Start frontend (Streamlit) - Port 8501
  4) Start both services
  5) Run tests
  6) Exit

Enter choice (1-6):
```

### After Selecting Option 1 (Seed Database)

```
Seeding database with sample data...
✓ Database seeding completed successfully!
  - Created 5 sample applicants
  - Created 5 sample loan applications

Sample Applications:
  1. LOAN-2026-001: Rajesh Kumar - High credit (Expected: APPROVED)
  2. LOAN-2026-002: Priya Sharma - Low credit (Expected: REJECTED)
  3. LOAN-2026-003: Amit Patel - Average credit (Expected: MANUAL REVIEW)
  4. LOAN-2026-004: Sunita Das - Government (Expected: APPROVED)
  5. LOAN-2026-005: Vikram Singh - Business (Expected: MANUAL REVIEW)
```

### After Selecting Option 4 (Start Both Services)

**Backend output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Starting Agentic AI Loan Approval System
INFO:     Database tables initialized
```

**Frontend output:**
```
You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

---

## 🧪 Testing the Fixed Setup

### Test 1: API Health Check
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{"status": "healthy", "message": "Loan Approval System is running"}
```

### Test 2: View Dashboard
Open in browser:
```
http://localhost:8501
```

Should see:
- Dashboard with statistics
- Recent applications
- Navigation sidebar
- Sample data from database

### Test 3: Submit Application
1. Click "New Application"
2. Fill form (defaults provided)
3. Click "Submit Application"
4. See decision result from Claude

### Test 4: Run Tests
```bash
# If using startup.sh menu
# Select option 5: Run tests

# Or manually
pytest tests/ -v
```

---

## 📋 Verification Checklist

After fixing and running, verify:

- [ ] `bash startup.sh` works without errors
- [ ] Virtual environment created successfully
- [ ] All dependencies installed
- [ ] Database seeded with 5 applicants
- [ ] Backend starts on port 8000
- [ ] Frontend starts on port 8501
- [ ] Can access http://localhost:8501
- [ ] Sample applications visible in dashboard
- [ ] Can submit new application
- [ ] Bedrock API returns Claude explanations

---

## 🔍 If Issues Still Occur

### Issue: Virtual Environment Not Activating
```bash
# Manual fix
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: MySQL Not Connected
```bash
# Check MySQL status
mysql -u root -p -e "SELECT 1;"

# Verify credentials in .env
cat .env | grep MYSQL_

# Recreate database
mysql -u root -p -e "DROP DATABASE IF EXISTS loan_approval_system; CREATE DATABASE loan_approval_system;"
```

### Issue: Ports Already in Use
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Kill process on port 8501
lsof -ti:8501 | xargs kill -9

# Or use different ports
python3 main.py --port 8001
streamlit run streamlit_app.py --server.port 8502
```

### Issue: Bedrock API Not Responding
```bash
# Verify .env configuration
cat .env | grep -E "ANTHROPIC|END_POINT|MODEL_NAME"

# Check endpoint is correct
https://llmgw-wp.tekstac.com

# Test connectivity
curl -H "x-api-key: YOUR_KEY" https://llmgw-wp.tekstac.com/v1/messages
```

---

## 💡 Key Takeaways

1. **Always use virtual environment:**
   ```bash
   source venv/bin/activate
   ```

2. **Always install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run startup script correctly:**
   ```bash
   bash startup.sh    # ✅ Correct
   ./startup.sh       # ✅ Also works
   startup.sh         # ❌ Wrong
   ```

4. **Seed database first:**
   ```bash
   python3 scripts/seed_database.py
   ```

5. **Then start services:**
   ```bash
   # Terminal 1
   python3 main.py
   
   # Terminal 2
   streamlit run streamlit_app.py
   ```

---

## 📊 Quick Reference

| Command | Purpose | Status |
|---------|---------|--------|
| `bash startup.sh` | Start interactive setup | ✅ Fixed |
| `./scripts/run_all.sh` | Old startup script | ⚠️ Use ./ |
| `python3 scripts/seed_database.py` | Seed test data | ✅ Works |
| `python3 main.py` | Start backend | ✅ Works |
| `streamlit run streamlit_app.py` | Start frontend | ✅ Works |

---

## 🎉 You're Now Ready!

All issues have been identified and fixed. The project should now work perfectly with:

```bash
cd ~/capstone-project-shrikant
bash startup.sh
```

Select options 1, then 4, and you're done!

---

**Version:** 1.0.1 (Fully Fixed)  
**Date:** July 2, 2026  
**Status:** ✅ ALL ISSUES RESOLVED
