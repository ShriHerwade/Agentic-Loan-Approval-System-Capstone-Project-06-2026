# 🚀 STARTUP GUIDE - Agentic AI Loan Approval System

**Quick startup instructions for all platforms**

---

## 🪟 **Windows Users**

### One-Click Start

Simply double-click the startup script:

```
scripts/run_all.bat
```

A menu will appear with options to:
1. Seed database with sample data
2. Start backend (FastAPI)
3. Start frontend (Streamlit)
4. Start both services
5. View system status

### Manual Start (Windows PowerShell)

```powershell
# 1. Navigate to project
cd path/to/capstone-project-shrikant

# 2. Create virtual environment (if needed)
python -m venv venv

# 3. Activate virtual environment
.\venv\Scripts\Activate.ps1

# 4. Install dependencies
pip install -r requirements.txt

# 5. Configure .env
# Edit .env with your credentials

# 6. Seed database (Terminal 1)
python scripts/seed_database.py

# 7. Start Backend (Terminal 1)
python main.py

# 8. Start Frontend (Terminal 2)
streamlit run streamlit_app.py
```

---

## 🐧 **Linux / macOS Users**

### One-Click Start

```bash
cd /path/to/capstone-project-shrikant
chmod +x scripts/run_all.sh
./scripts/run_all.sh
```

An interactive menu will guide you through:
1. Database seeding
2. Backend startup
3. Frontend startup
4. Both services simultaneously
5. System status

### Manual Start (Bash)

```bash
# 1. Navigate to project
cd /path/to/capstone-project-shrikant

# 2. Create virtual environment (if needed)
python3 -m venv venv

# 3. Activate virtual environment
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Configure .env
# Edit .env with your credentials

# 6. Seed database (Terminal 1)
python scripts/seed_database.py

# 7. Start Backend (Terminal 1)
python main.py

# 8. Start Frontend (Terminal 2)
streamlit run streamlit_app.py
```

---

## ⚙️ **Configuration (.env)**

Before starting, ensure `.env` is properly configured:

```env
# Database
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DATABASE=loan_approval_system
MYSQL_USERNAME=root
MYSQL_PASSWORD=your_password

# Bedrock API (Claude via 3rd Party)
ANTHROPIC_API_KEY=your_api_key
END_POINT=https://llmgw-wp.tekstac.com
MODEL_NAME=global.anthropic.claude-haiku-4-5-20251001-v1:0

# Logging
LOG_LEVEL=INFO
```

---

## 📊 **Step-by-Step Quick Start**

### Step 1: Prepare Database

```bash
# Ensure MySQL is running
# Create database (if not exists)
mysql -u root -p -e "CREATE DATABASE loan_approval_system;"

# Seed with sample data
python scripts/seed_database.py
```

**Expected Output:**
```
✓ Database seeding completed successfully!
  - Created 5 sample applicants
  - Created 5 sample loan applications
```

### Step 2: Start Backend (Terminal 1)

```bash
python main.py
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Starting Agentic AI Loan Approval System
INFO:     Database tables initialized
```

**Verify Backend:**
- Open browser: http://localhost:8000/docs
- Should see interactive API documentation

### Step 3: Start Frontend (Terminal 2)

```bash
streamlit run streamlit_app.py
```

**Expected Output:**
```
You can now view your Streamlit app in your browser.
Local URL: http://localhost:8501
Network URL: http://192.168.x.x:8501
```

**Verify Frontend:**
- Open browser: http://localhost:8501
- Should see Loan Approval Dashboard

---

## ✅ **Verification Checklist**

After startup, verify everything is working:

- [ ] Backend running at http://localhost:8000
- [ ] API docs at http://localhost:8000/docs
- [ ] Frontend running at http://localhost:8501
- [ ] Dashboard loads without errors
- [ ] Sample applicants visible in database
- [ ] Can submit new loan application

---

## 🧪 **Test the System**

### Via Dashboard (Recommended)

1. Open http://localhost:8501
2. Click "New Application" in sidebar
3. Fill form with test data (or use pre-filled defaults)
4. Click "Submit Application"
5. View decision result

### Via API

```bash
curl -X GET http://localhost:8000/health
# Should return: {"status": "healthy", "message": "..."}

curl -X GET http://localhost:8000/api/v1/dashboard
# Should return: Dashboard statistics
```

### Via Tests

```bash
pytest tests/ -v
# Should see all tests pass
```

---

## 🚨 **Troubleshooting**

### Issue: "Database connection refused"

**Solution:**
```bash
# Verify MySQL is running
mysql -u root -p -e "SELECT 1;"

# Check credentials in .env
cat .env | grep MYSQL

# Verify connectivity
python -c "from app.database import engine; print('Connected!' if engine.connect() else 'Failed')"
```

### Issue: "ANTHROPIC_API_KEY not set"

**Solution:**
```bash
# Verify .env exists
ls -la .env

# Verify key is set
cat .env | grep ANTHROPIC_API_KEY

# Ensure no spaces around =
ANTHROPIC_API_KEY=sk-ant-...  # Correct
ANTHROPIC_API_KEY = sk-ant-...  # Wrong (spaces)
```

### Issue: "Port 8000 already in use"

**Solution:**
```bash
# Linux/macOS
lsof -i :8000
kill -9 <PID>

# Windows PowerShell
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Alternative: Use different port
python main.py --port 8001
```

### Issue: "Streamlit not connecting to API"

**Solution:**
```bash
# Ensure backend is running
curl http://localhost:8000/health

# Check firewall settings
# Verify API_BASE_URL in streamlit_app.py
# Should be: http://localhost:8000/api/v1
```

---

## 📋 **Startup Modes**

### Mode 1: Sequential Start (Manual)

**Best for:** Development, debugging

**Terminal 1:**
```bash
python scripts/seed_database.py  # Optional
python main.py
```

**Terminal 2:**
```bash
streamlit run streamlit_app.py
```

### Mode 2: Automated Start (Script)

**Best for:** Quick launch

**Linux/macOS:**
```bash
./scripts/run_all.sh
# Select option 4: Start both services
```

**Windows:**
```batch
scripts/run_all.bat
# Select option 4: Start both services
```

### Mode 3: Docker (Future)

**Note:** Docker setup coming soon

```bash
docker-compose up
```

---

## 🎯 **What Happens on Startup**

### 1. Backend (main.py)

```
✓ Load environment variables
✓ Initialize logging
✓ Connect to MySQL database
✓ Create tables (auto-migration)
✓ Start FastAPI server
✓ Expose REST API on :8000
✓ Enable OpenAPI docs
```

### 2. Seed Data (scripts/seed_database.py)

```
✓ Create database tables (if needed)
✓ Insert 5 sample applicants
✓ Insert 5 sample loan applications
✓ Provide test data for development
✓ Demonstrate different scenarios
```

### 3. Frontend (streamlit_app.py)

```
✓ Connect to FastAPI backend
✓ Load dashboard components
✓ Initialize session state
✓ Load navigation sidebar
✓ Start Streamlit server
✓ Display UI on :8501
```

---

## 📊 **Sample Data Provided**

The `seed_database.py` script creates 5 test applications:

| ID | Name | Credit | Employment | Income | Decision | Reason |
|---|---|---|---|---|---|---|
| 1 | Rajesh Kumar | 800 | Salaried | $8,000 | ✅ APPROVED | Excellent profile |
| 2 | Priya Sharma | 420 | Self-Emp | $2,000 | ❌ REJECTED | High risk |
| 3 | Amit Patel | 680 | Salaried | $5,000 | ⚠️ MANUAL | Borderline |
| 4 | Sunita Das | 750 | Govt | $6,500 | ✅ APPROVED | Stable govt job |
| 5 | Vikram Singh | 700 | Business | $7,000 | ⚠️ MANUAL | Business owner |

---

## 🔄 **Complete Startup Workflow**

```mermaid
[1. Setup Environment]
        ↓
[2. Configure .env]
        ↓
[3. Create Database]
        ↓
[4. Seed Data]
        ↓
[5. Start Backend (Port 8000)]
        ↓
[6. Verify API]
        ↓
[7. Start Frontend (Port 8501)]
        ↓
[8. Verify Dashboard]
        ↓
✓ System Ready!
```

---

## 🎓 **Next Steps After Startup**

1. **Explore Dashboard**
   - Navigate through all sections
   - Submit a test application
   - View decision results

2. **Test API**
   - Visit http://localhost:8000/docs
   - Try different endpoints
   - Review request/response formats

3. **Review Code**
   - Explore agent implementations
   - Study LangGraph orchestration
   - Review business rules

4. **Customize**
   - Adjust approval criteria in .env
   - Modify business rules
   - Add new agents or rules

---

## 📞 **Support**

If you encounter issues:

1. Check STARTUP_GUIDE.md (this file)
2. Review SETUP.md for detailed installation
3. Check logs in `logs/application.log`
4. Verify .env configuration
5. Ensure MySQL is running
6. Check network connectivity

---

## ✨ **You're All Set!**

Once you see both services running:

- **Backend:** http://localhost:8000 ✓
- **Frontend:** http://localhost:8501 ✓
- **Database:** Connected ✓
- **Sample Data:** Loaded ✓

**The Agentic AI Loan Approval System is ready to use!**

---

**Version:** 1.0.0  
**Last Updated:** July 2, 2026  
**Status:** ✅ Ready to Run
