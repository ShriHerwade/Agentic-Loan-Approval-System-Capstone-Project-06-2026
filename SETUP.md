# 🚀 Setup Guide - Agentic AI Loan Approval System

## Step-by-Step Installation

### Prerequisites

- **Python 3.12+**
- **MySQL 8.0+** (or MariaDB)
- **Anthropic Claude API Key** (get from https://console.anthropic.com)
- **Git** (for cloning)

### 1️⃣ Environment Setup

#### Clone the Repository
```bash
cd /path/to/projects
# Project already in: /home/ubuntu/capstone-project-shrikant
cd capstone-project-shrikant
```

#### Create Virtual Environment
```bash
# Create venv
python3 -m venv venv

# Activate venv
source venv/bin/activate
# On Windows: venv\Scripts\activate
```

#### Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 2️⃣ Configure Environment Variables

#### Copy Template
```bash
cp .env.example .env
```

#### Edit `.env` with your configuration

**Database Setup:**
```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DATABASE=loan_approval_system
MYSQL_USERNAME=root
MYSQL_PASSWORD=your_secure_password
```

**Anthropic API:**
```env
ANTHROPIC_API_KEY=sk-ant-your-api-key-here
MODEL_NAME=claude-sonnet-4
```

**Application Settings:**
```env
ENVIRONMENT=development
DEBUG=True
LOG_LEVEL=INFO
```

### 3️⃣ Database Setup

#### Create MySQL Database
```bash
# Connect to MySQL
mysql -u root -p

# Create database
CREATE DATABASE loan_approval_system;
CREATE USER 'loan_user'@'localhost' IDENTIFIED BY 'secure_password';
GRANT ALL PRIVILEGES ON loan_approval_system.* TO 'loan_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

Or use Docker:
```bash
docker run -d \
  -e MYSQL_ROOT_PASSWORD=root_password \
  -e MYSQL_DATABASE=loan_approval_system \
  -p 3306:3306 \
  mysql:8.0
```

#### Update .env with Database Credentials
```env
DATABASE_URL=mysql+pymysql://root:your_secure_password@localhost:3306/loan_approval_system
```

### 4️⃣ Initialize Application

#### Create Log Directory
```bash
mkdir -p logs
```

#### Database Tables Auto-Created
The application will auto-create tables on first startup. Or manually run:

```bash
python -c "from app.database import create_all_tables; create_all_tables()"
```

### 5️⃣ Start Services

#### Terminal 1: FastAPI Backend
```bash
python main.py
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Starting Agentic AI Loan Approval System
INFO:     Database tables initialized
```

**API Available At:**
- Base: http://localhost:8000
- Swagger Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

#### Terminal 2: Streamlit Dashboard
```bash
streamlit run streamlit_app.py
```

**Expected Output:**
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

---

## 🧪 Verify Installation

### 1. Check Health Endpoint
```bash
curl http://localhost:8000/health
```

**Expected Response:**
```json
{"status": "healthy", "message": "Loan Approval System is running"}
```

### 2. Run Tests
```bash
pytest tests/ -v
```

**Expected Output:**
```
tests/test_business_rules.py::TestCreditScoreRisk::test_excellent_credit PASSED
tests/test_schemas.py::TestApplicantSchema::test_valid_applicant PASSED
...
======================== X passed in 0.XXs ========================
```

### 3. Test via Streamlit UI
1. Open http://localhost:8501
2. Go to "New Application"
3. Fill in form with test data (provided in form with defaults)
4. Click "Submit Application"
5. View result on Dashboard

### 4. Test via API
```bash
curl -X POST http://localhost:8000/api/v1/loan/apply \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": 1,
    "monthly_income": 5000,
    "employment_type": "salaried",
    "credit_score": 750,
    "existing_liabilities": 1000,
    "loan_amount": 50000,
    "loan_tenure_months": 60,
    "purpose": "Home"
  }'
```

---

## 📊 Database First-Time Setup (Required)

### Create Sample Applicant

You need at least one applicant in database before submitting loans:

```bash
python -c "
from app.database import SessionLocal
from app.database.models import Applicant
from datetime import datetime

db = SessionLocal()
applicant = Applicant(
    applicant_id='APP-001',
    name='John Doe',
    age=35,
    pan='ABCDE1234F',
    aadhar='123456789012',
    location='Mumbai'
)
db.add(applicant)
db.commit()
print('Applicant created successfully')
"
```

Or insert via MySQL:
```sql
INSERT INTO applicants (applicant_id, name, age, pan, aadhar, location, status, created_at, updated_at)
VALUES ('APP-001', 'John Doe', 35, 'ABCDE1234F', '123456789012', 'Mumbai', 'active', NOW(), NOW());
```

---

## 🔧 Troubleshooting

### Issue: "Database connection refused"

**Solution:**
- Check MySQL is running: `mysql -u root -p -e "SELECT 1;"`
- Verify credentials in `.env`
- Check database URL format: `mysql+pymysql://user:pass@host:port/dbname`

### Issue: "ANTHROPIC_API_KEY not set"

**Solution:**
- Verify `.env` has `ANTHROPIC_API_KEY=sk-ant-...`
- Ensure no spaces around `=`
- Restart Python application

### Issue: "ModuleNotFoundError"

**Solution:**
```bash
# Reinstall dependencies
pip install --force-reinstall -r requirements.txt
```

### Issue: "Port 8000 already in use"

**Solution:**
```bash
# Use different port
python main.py --port 8001

# Or kill existing process:
# On Mac/Linux:
lsof -ti:8000 | xargs kill -9
# On Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Issue: "Streamlit connection refused"

**Solution:**
- Ensure FastAPI is running on port 8000
- Check firewall settings
- Try: `streamlit run streamlit_app.py --logger.level=debug`

---

## 📋 Configuration Checklist

- [ ] Virtual environment created and activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file created from `.env.example`
- [ ] MySQL database created and running
- [ ] Database credentials in `.env`
- [ ] Anthropic API key in `.env`
- [ ] Test sample applicant in database
- [ ] FastAPI backend starts without errors
- [ ] Streamlit dashboard connects to API
- [ ] Health endpoint returns healthy status
- [ ] Tests pass (`pytest tests/ -v`)

---

## 🎯 Quick Test Scenario

### 1. Start Both Services
```bash
# Terminal 1
python main.py

# Terminal 2
streamlit run streamlit_app.py
```

### 2. Open Dashboard
- Navigate to http://localhost:8501

### 3. Submit Test Application
- Click "New Application"
- Fill form (use provided defaults or customize)
- Click "Submit Application"
- Watch progress through agents
- View final decision on dashboard

### 4. Search Application
- Click "Search Application"
- Enter the Loan ID returned from submission
- View full application details and decision

### 5. View Dashboard Stats
- Click "Dashboard"
- See aggregated statistics
- View recent applications
- Check decision distribution

---

## 📚 Next Steps

1. **Read Documentation**
   - [ ] Review `README.md` for architecture
   - [ ] Check `API_DOCS.md` (if available) for endpoint details
   - [ ] Explore code structure

2. **Customize Business Rules**
   - [ ] Edit `.env` approval criteria
   - [ ] Modify `app/services/business_rules.py`
   - [ ] Update thresholds in configuration

3. **Extend Functionality**
   - [ ] Add more agents (e.g., employment verification)
   - [ ] Integrate with external APIs (credit bureaus, etc.)
   - [ ] Add notification system (email, SMS)
   - [ ] Implement webhooks

4. **Deploy to Production**
   - [ ] Setup Docker containers
   - [ ] Configure Kubernetes deployment
   - [ ] Setup monitoring and logging
   - [ ] Enable HTTPS/SSL
   - [ ] Setup database backups

---

## 🆘 Need Help?

### Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| Database won't connect | Check MySQL running, verify credentials |
| Claude API errors | Verify API key, check rate limits |
| Streamlit can't reach API | Ensure FastAPI running on 8000, check firewall |
| Tests failing | Run `pip install -r requirements.txt` again |
| Port conflicts | Use `--port` flag or kill existing process |

### Debug Mode

Enable debug logging:
```bash
# In .env
LOG_LEVEL=DEBUG
DEBUG=True

# In Python
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## 🎓 Learning Resources

- **LangGraph**: https://python.langchain.com/docs/langgraph/
- **FastAPI**: https://fastapi.tiangolo.com/
- **Claude API**: https://docs.anthropic.com/
- **SQLAlchemy**: https://docs.sqlalchemy.org/
- **Streamlit**: https://docs.streamlit.io/

---

**Setup Complete!** 🎉

You're ready to use the Agentic AI Loan Approval System.

For questions or issues, refer to `README.md` or review the source code documentation.
