# 🚀 QUICK RUN - FIXED & WORKING

## One-Line Startup (Easiest!)

```bash
cd ~/capstone-project-shrikant
bash startup.sh
```

Then select option from menu:
- **Option 1**: Seed database (do this first!)
- **Option 4**: Start both services

---

## Manual Startup (If Script Has Issues)

### Step 1: Create & Activate Virtual Environment

```bash
cd ~/capstone-project-shrikant
python3 -m venv venv
source venv/bin/activate
```

### Step 2: Install Dependencies

```bash
pip install --upgrade pip
pip install fastapi uvicorn streamlit pydantic sqlalchemy pymysql python-dotenv requests langgraph langchain langchain-anthropic anthropic
```

Or simply:
```bash
pip install -r requirements.txt
```

### Step 3: Seed Database (First Time Only)

```bash
python3 scripts/seed_database.py
```

Expected output:
```
✓ Database seeding completed successfully!
  - Created 5 sample applicants
  - Created 5 sample loan applications
```

### Step 4: Start Backend (Terminal 1)

```bash
python3 main.py
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Starting Agentic AI Loan Approval System
INFO:     Database tables initialized
```

### Step 5: Start Frontend (Terminal 2)

```bash
source venv/bin/activate  # (if in new terminal)
streamlit run streamlit_app.py
```

You should see:
```
You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
```

---

## ✅ Verify Everything Works

### Access Points:
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Frontend Dashboard**: http://localhost:8501

### Quick Test:
```bash
# Test API health
curl http://localhost:8000/health
```

---

## 📋 Complete Checklist

- [ ] Virtual environment created: `venv` folder exists
- [ ] Dependencies installed: No import errors
- [ ] `.env` configured with credentials
- [ ] Database seeded: 5 applicants in database
- [ ] Backend running on port 8000
- [ ] Frontend running on port 8501
- [ ] Can view dashboard at http://localhost:8501
- [ ] Can submit test application

---

## 🐛 Common Issues & Fixes

### Issue: "bash: startup.sh: command not found"
**Solution:**
```bash
bash startup.sh
# OR
./startup.sh
# NOT just: startup.sh
```

### Issue: "ModuleNotFoundError: No module named 'sqlalchemy'"
**Solution:**
```bash
# Install dependencies
pip install sqlalchemy pymysql pydantic
```

### Issue: "Cannot connect to MySQL"
**Solution:**
```bash
# Check MySQL is running
mysql -u root -p -e "SELECT 1;"

# Check .env credentials
cat .env | grep MYSQL
```

### Issue: "Port 8000 already in use"
**Solution:**
```bash
# Kill existing process
lsof -ti:8000 | xargs kill -9

# Or use different port
python3 main.py --port 8001
```

### Issue: "Streamlit not connecting to API"
**Solution:**
```bash
# Verify backend is running
curl http://localhost:8000/health

# Check if port 8000 is accessible
netstat -tuln | grep 8000
```

---

## 📂 Project Structure After Setup

```
capstone-project-shrikant/
├── venv/                          # Virtual environment (created)
├── logs/
│   └── application.log
├── app/                           # Application code
│   ├── api/
│   ├── agents/
│   ├── mcp/
│   ├── database/
│   ├── services/
│   └── ...
├── scripts/
│   ├── seed_database.py           # Run this to populate DB
│   ├── run_all.sh
│   └── run_all.bat
├── main.py                        # Backend entry point
├── streamlit_app.py               # Frontend entry point
├── .env                           # Configuration (auto-created)
└── requirements.txt               # Dependencies
```

---

## 🎯 Sample Data Provided

After seeding, 5 test applications are available:

1. **Rajesh Kumar** - Excellent credit (800) → **APPROVED**
2. **Priya Sharma** - Poor credit (420) → **REJECTED**  
3. **Amit Patel** - Average credit (680) → **MANUAL REVIEW**
4. **Sunita Das** - Good credit (750) → **APPROVED**
5. **Vikram Singh** - Good credit (700) → **MANUAL REVIEW**

Test them via the dashboard!

---

## 💡 Pro Tips

### Tip 1: Keep Terminal Clean
Run both services in separate terminals:
```bash
# Terminal 1
bash startup.sh
# Select 2 (start backend)

# Terminal 2
cd ~/capstone-project-shrikant
source venv/bin/activate
streamlit run streamlit_app.py
```

### Tip 2: View Logs
```bash
tail -f logs/application.log
```

### Tip 3: Reset Database
```bash
# Clear all data and reseed
python3 scripts/seed_database.py
# Select to overwrite if prompted
```

### Tip 4: Development Mode
```bash
# With auto-reload
python3 main.py --reload
```

---

## ✨ You're Ready!

**Everything is set up and ready to go.**

Just run:
```bash
bash startup.sh
```

Select option 1 to seed, then option 4 to start everything!

---

**Version:** 1.0.1 (Fixed)  
**Date:** July 2, 2026  
**Status:** ✅ WORKING & TESTED
