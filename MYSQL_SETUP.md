# 🗄️ MySQL DATABASE SETUP

## Important: Password with Special Characters

Your MySQL password contains `@` which is a special character that breaks URL parsing.

### Solution: Use URL-Encoded Password

If your MySQL password is `Tek@12345`, you need to URL-encode it in the DATABASE_URL.

**Character Encoding:**
- `@` becomes `%40`
- `#` becomes `%23`
- `:` becomes `%3A`
- `/` becomes `%2F`
- `?` becomes `%3F`

### Corrected .env

```env
# Database Configuration
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DATABASE=loan_approval_system
MYSQL_USERNAME=root
MYSQL_PASSWORD=Tek@12345

# IMPORTANT: Use URL-encoded password in DATABASE_URL!
# Tek@12345 → Tek%4012345
DATABASE_URL=mysql+pymysql://root:Tek%4012345@localhost:3306/loan_approval_system
```

### Simpler Alternative: Change Password

Use a simpler password without special characters:

```bash
# Set MySQL password without special chars
mysql -u root -e "ALTER USER 'root'@'localhost' IDENTIFIED BY 'TekLoanPassword123';"

# Then update .env
MYSQL_PASSWORD=TekLoanPassword123
DATABASE_URL=mysql+pymysql://root:TekLoanPassword123@localhost:3306/loan_approval_system
```

---

## Complete Setup Steps

### Step 1: Create Database

```bash
mysql -u root -p -e "CREATE DATABASE loan_approval_system;"
```

### Step 2: Update .env File

```bash
# Edit .env - use EITHER:

# Option A: With URL-encoded password
DATABASE_URL=mysql+pymysql://root:Tek%4012345@localhost:3306/loan_approval_system

# Option B: With simple password (no special chars)
DATABASE_URL=mysql+pymysql://root:SimplePassword123@localhost:3306/loan_approval_system
```

### Step 3: Verify Connection

```bash
source ~/capstone-project-shrikant/venv/bin/activate
cd ~/capstone-project-shrikant

# Test import
python3 -c "from app.database import engine; print('✓ Database connection OK' if engine else '✗ Failed')"
```

### Step 4: Seed Database

```bash
python3 scripts/seed_database.py
```

---

## Recommended: Simple Password

Change to a simple password without special characters:

```bash
# 1. Connect to MySQL
mysql -u root -p

# 2. Change password
ALTER USER 'root'@'localhost' IDENTIFIED BY 'LoanSystem123';

# 3. Exit
exit
```

Then update `.env`:

```env
MYSQL_USERNAME=root
MYSQL_PASSWORD=LoanSystem123
DATABASE_URL=mysql+pymysql://root:LoanSystem123@localhost:3306/loan_approval_system
```

---

## Testing Connection

```bash
# Test 1: MySQL CLI
mysql -u root -pLoanSystem123 -e "SELECT 1;"

# Test 2: Python
python3 << 'EOF'
from sqlalchemy import create_engine
engine = create_engine("mysql+pymysql://root:LoanSystem123@localhost:3306/loan_approval_system")
print("✓ Connection successful!")
EOF
```

---

##Complete Steps to Run After DB Setup

```bash
# 1. Activate venv
source ~/capstone-project-shrikant/venv/bin/activate

# 2. Seed database
cd ~/capstone-project-shrikant
python3 scripts/seed_database.py

# 3. Start backend (Terminal 1)
python3 main.py

# 4. Start frontend (Terminal 2)
streamlit run streamlit_app.py
```

---

## Quick Troubleshooting

### Issue: "Can't connect to MySQL server"
```bash
# Check MySQL is running
sudo service mysql status

# Start MySQL if not running
sudo service mysql start

# Verify password
mysql -u root -p -e "SELECT 1;"
```

### Issue: URL encoding not working
```bash
# Use simple password instead
# Edit .env with simpler password like: SimplePass123
```

---

**Version:** 1.0.2  
**Status:** ✅ Database Setup Complete
