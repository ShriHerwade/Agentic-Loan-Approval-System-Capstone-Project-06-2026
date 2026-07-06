# 🏦 Agentic AI Intelligent Loan Approval System

**Enterprise-grade Multi-Agent AI Loan Approval System** using LangGraph, FastAPI, Streamlit, and Claude AI.

![Python 3.12+](https://img.shields.io/badge/Python-3.12+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![LangGraph](https://img.shields.io/badge/LangGraph-State%20Management-purple.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red.svg)
![Claude AI](https://img.shields.io/badge/Claude-Sonnet%204-orange.svg)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Quick Start](#quick-start)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
- [API Documentation](#api-documentation)
- [Agents](#agents)
- [Database](#database)
- [Testing](#testing)
- [Deployment](#deployment)
- [Interview Topics](#interview-topics)

---

## 🎯 Overview

An enterprise-quality **multi-agent loan approval system** that orchestrates independent AI agents to make sophisticated loan decisions. Each agent specializes in a different aspect of loan analysis, and Claude AI provides natural language explanations for every decision.

### Key Capabilities

- **Applicant Profile Analysis** - Income stability, employment risk assessment
- **Financial Risk Assessment** - Credit scoring, DTI ratio, fraud detection
- **Loan Decision Making** - Risk aggregation, business rule application
- **Compliance & Audit** - Case management, action generation, audit trails
- **Claude Explainability** - Natural language decision explanations

**Final Decision Options:**
- ✅ **APPROVED** - Low risk, meets all criteria
- ❌ **REJECTED** - High risk, doesn't meet criteria
- ⚠️ **MANUAL REVIEW** - Borderline case requires human review

---

## 🏗️ Architecture

### System Design

```
User Application
        ↓
┌─────────────────────────────────┐
│   Streamlit Dashboard (UI)      │
└────────────────┬────────────────┘
                 ↓
┌─────────────────────────────────┐
│   FastAPI REST API              │
│   POST /api/v1/loan/apply       │
│   GET  /api/v1/loan/{id}        │
│   GET  /api/v1/dashboard        │
└────────────────┬────────────────┘
                 ↓
┌─────────────────────────────────┐
│   LangGraph Orchestration       │
│   State Management & Workflow   │
└────────────────┬────────────────┘
                 ↓
     ┌───────────────────────────┐
     │                           │
┌────▼────┐  ┌─────────────┐  ┌─▼────┐  ┌──────────────┐
│Applicant │  │ Financial   │  │Loan  │  │ Compliance   │
│ Profile  │  │  Risk       │  │Decis-│  │  & Action    │
│  Agent   │  │   Agent     │  │ ion  │  │    Agent     │
│          │  │             │  │Agent │  │              │
└────┬────┘  └──────┬──────┘  └──┬───┘  └──────┬───────┘
     │               │            │              │
     └───────────────┼────────────┼──────────────┘
                     ↓
         ┌───────────────────────────┐
         │  Claude Sonnet 4          │
         │  (Explainability Layer)   │
         └───────────────┬───────────┘
                         ↓
         ┌───────────────────────────┐
         │  Final Decision           │
         │  + Risk Score             │
         │  + Confidence             │
         │  + Explanation            │
         └───────────────────────────┘
```

### Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **UI** | Streamlit 1.28 | Modern dashboard with charts |
| **API** | FastAPI 0.104 | RESTful endpoints, validation |
| **Orchestration** | LangGraph 0.0.40 | Workflow management, state |
| **Agents** | Python 3.12 | Independent agent implementations |
| **Communication** | FastMCP | Agent-to-agent messaging |
| **LLM** | Claude Sonnet 4 | Decision explanations |
| **Database** | MySQL + SQLAlchemy | Persistent storage |
| **Logging** | Python logging | Audit trails, structured logs |

---

## ✨ Features

### Multi-Agent Architecture
- **Applicant Profile Agent** - Analyzes applicant information
- **Financial Risk Agent** - Computes financial metrics and fraud detection
- **Loan Decision Agent** - Applies business rules and makes decisions
- **Compliance Agent** - Generates audit trails and actions

### Business Rules Engine
- Credit score risk calculation
- Debt-to-income ratio assessment
- Income stability scoring
- Fraud indicator detection
- Configurable approval thresholds

### Enterprise Features
- ✅ Structured logging with audit trails
- ✅ Error handling and graceful degradation
- ✅ Database persistence with SQLAlchemy ORM
- ✅ Request validation with Pydantic
- ✅ Type hints throughout codebase
- ✅ Comprehensive API documentation
- ✅ Unit and integration tests

### Explainability
Every decision includes:
- Risk score (0-100)
- Confidence level
- Decision factors breakdown
- Claude AI explanation
- Reasoning for each agent's analysis

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- MySQL 8.0+ (or MariaDB)
- Anthropic Claude API key

### 1. Clone and Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file from example
cp .env.example .env
```

### 2. Configure Environment

Edit `.env`:
```env
ENVIRONMENT=development
DEBUG=True

# MySQL Configuration
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DATABASE=loan_approval_system
MYSQL_USERNAME=root
MYSQL_PASSWORD=your_password
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/loan_approval_system

# Anthropic Claude
ANTHROPIC_API_KEY=sk-ant-...

# Approval Criteria
MIN_CREDIT_SCORE=300
HIGH_RISK_THRESHOLD=70
LOW_RISK_THRESHOLD=30
```

### 3. Setup Database

```bash
# Create database
mysql -u root -p -e "CREATE DATABASE loan_approval_system;"

# Tables are auto-created on app startup
```

### 4. Start FastAPI Backend

```bash
python main.py
# Server runs on http://localhost:8000
# API docs: http://localhost:8000/docs
```

### 5. Start Streamlit Dashboard (new terminal)

```bash
streamlit run streamlit_app.py
# Dashboard opens at http://localhost:8501
```

### 6. Test the System

```bash
# Run tests
pytest tests/

# Test API endpoint
curl -X GET http://localhost:8000/health
```

---

## 📁 Project Structure

```
loan-approval-system/
│
├── app/
│   ├── __init__.py
│   ├── api/                          # FastAPI routes
│   │   ├── __init__.py
│   │   ├── routes.py                 # Main endpoints
│   │   └── health.py                 # Health check
│   │
│   ├── agents/                       # Multi-agent implementations
│   │   ├── __init__.py
│   │   ├── applicant_profile_agent.py
│   │   ├── financial_risk_agent.py
│   │   ├── loan_decision_agent.py
│   │   └── compliance_agent.py
│   │
│   ├── langgraph/                    # LangGraph orchestration
│   │   ├── __init__.py
│   │   ├── state.py                  # TypedDict state definition
│   │   ├── graph.py                  # Graph builder
│   │   └── nodes.py                  # Node implementations
│   │
│   ├── mcp/                          # Model Context Protocol servers
│   │   ├── __init__.py
│   │   ├── applicant_server.py       # Applicant data access
│   │   ├── risk_server.py            # Risk calculations
│   │   ├── decision_server.py        # Decision synthesis
│   │   └── notification_server.py    # Audit & notifications
│   │
│   ├── database/                     # Database layer
│   │   ├── __init__.py
│   │   ├── base.py                   # SQLAlchemy setup
│   │   ├── models.py                 # ORM models
│   │   └── repositories.py           # Repository pattern
│   │
│   ├── schemas/                      # Pydantic models
│   │   ├── __init__.py
│   │   ├── applicant.py
│   │   ├── loan.py
│   │   └── decision.py
│   │
│   ├── services/                     # Business logic
│   │   ├── __init__.py
│   │   ├── business_rules.py         # Decision engine
│   │   ├── claude_client.py          # Claude AI integration
│   │   ├── loan_service.py           # Loan processing
│   │   └── dashboard_service.py      # Dashboard stats
│   │
│   ├── config/                       # Configuration
│   │   ├── __init__.py
│   │   └── settings.py               # Pydantic settings
│   │
│   └── utils/                        # Utilities
│       ├── __init__.py
│       └── logging_config.py         # Structured logging
│
├── main.py                           # FastAPI entry point
├── streamlit_app.py                  # Streamlit dashboard
│
├── tests/                            # Test suite
│   ├── __init__.py
│   ├── test_business_rules.py
│   ├── test_schemas.py
│   └── test_integration.py
│
├── logs/                             # Application logs
│   └── application.log
│
├── requirements.txt                  # Python dependencies
├── .env.example                      # Environment template
├── .gitignore                        # Git ignore rules
└── README.md                         # This file
```

---

## ⚙️ Configuration

### Database Models

```python
# Applicant - Personal information
- id, applicant_id, name, age, pan, aadhar, location
- status, created_at, updated_at
- Relationship: has many loan_applications

# LoanApplication - Main application record
- id, loan_id, applicant_id, monthly_income, employment_type
- credit_score, existing_liabilities, loan_amount, loan_tenure
- status, risk_score, confidence, decision_timestamp
- Relationships: applicant, decision_history, agent_executions, audit_logs

# DecisionHistory - Audit trail
- id, loan_id, decision, risk_score, confidence
- applicant_profile_score, financial_risk_score, decision_factors
- claude_explanation, decision_timestamp

# AgentExecution - Agent tracking
- id, loan_id, agent_name, status, result, error
- started_at, completed_at, duration_seconds

# AuditLog - System audit trail
- id, loan_id, action, details, actor, created_at
```

### Business Rules Configuration

Edit `.env` to customize:
```env
MIN_AGE=18
MAX_AGE=75
MIN_CREDIT_SCORE=300
MIN_INCOME=0
MAX_DEBT_TO_INCOME_RATIO=50
HIGH_RISK_THRESHOLD=70
LOW_RISK_THRESHOLD=30
```

---

## 📡 API Documentation

### Endpoints

#### POST /api/v1/loan/apply
Submit a new loan application.

**Request:**
```json
{
  "applicant_id": 1,
  "monthly_income": 5000.0,
  "employment_type": "salaried",
  "credit_score": 750,
  "existing_liabilities": 1000.0,
  "loan_amount": 50000.0,
  "loan_tenure_months": 60,
  "purpose": "Home"
}
```

**Response:**
```json
{
  "id": 1,
  "loan_id": "LOAN-ABC123XYZ",
  "applicant_id": 1,
  "status": "pending",
  "loan_amount": 50000.0,
  "credit_score": 750
}
```

#### GET /api/v1/loan/{loan_id}
Get application status.

**Response:**
```json
{
  "loan_id": "LOAN-ABC123XYZ",
  "status": "approved",
  "risk_score": 25.5,
  "confidence": 92.3,
  "credit_score": 750
}
```

#### GET /api/v1/dashboard
Get dashboard statistics.

**Response:**
```json
{
  "total_applications": 100,
  "approved": 65,
  "rejected": 20,
  "manual_review": 15,
  "average_risk_score": 42.5,
  "approval_rate": 65.0,
  "rejection_rate": 20.0
}
```

#### GET /api/v1/health
Health check.

**Response:**
```json
{
  "status": "healthy",
  "message": "Loan Approval System is running"
}
```

---

## 🤖 Agents

### 1. Applicant Profile Agent

**Responsibilities:**
- Analyzes applicant personal information
- Calculates income stability score
- Assesses employment risk
- Validates application completeness
- Retrieves credit history

**Inputs:**
- Applicant ID, Age, Name
- Employment type, Income
- Credit score

**Outputs:**
```python
{
    "income_stability": float,           # 0-100
    "employment_risk": float,            # 0-100
    "employment_type": str,
    "credit_score": int,
    "credit_category": str,
    "application_completeness": float,   # 0-100
    "reasoning": str
}
```

### 2. Financial Risk Agent

**Responsibilities:**
- Computes credit score risk
- Calculates debt-to-income ratio
- Assesses loan amount risk
- Detects fraud indicators
- Anomaly detection

**Inputs:**
- Credit score, Monthly income
- Existing liabilities, Loan amount
- Loan tenure, Employment type

**Outputs:**
```python
{
    "credit_risk": float,
    "dti_ratio": float,                  # percentage
    "dti_risk": float,
    "loan_amount_risk": float,
    "fraud_detected": bool,
    "fraud_risk": float,
    "aggregate_risk": float,             # 0-100
    "reasoning": str
}
```

### 3. Loan Decision Agent

**Responsibilities:**
- Combines outputs from all agents
- Applies business rules
- Generates risk score (0-100)
- Calculates confidence
- Makes decision recommendation

**Inputs:**
- Applicant profile results
- Financial risk results
- Business rule configuration

**Outputs:**
```python
{
    "decision": str,                     # approved/rejected/manual_review
    "risk_score": float,
    "confidence": float,
    "decision_factors": dict,
    "recommendation": str,
    "reasoning": str
}
```

### 4. Compliance & Action Agent

**Responsibilities:**
- Generates case ID
- Creates action items based on decision
- Logs audit entry
- Prepares notifications
- Generates summary

**Inputs:**
- Loan data
- Decision data
- Risk factors

**Outputs:**
```python
{
    "case_id": str,
    "decision": str,
    "timestamp": str,
    "actions": list,                     # action items
    "audit_entry": dict,
    "notification": dict,
    "summary": str
}
```

---

## 💾 Database

### MySQL Schema Setup

```sql
-- Run automatically on app startup, or manually:

CREATE DATABASE loan_approval_system;

-- Tables created via SQLAlchemy ORM:
-- - applicants
-- - loan_applications
-- - decision_history
-- - agent_executions
-- - audit_logs
```

### Connection

Uses SQLAlchemy with connection pooling:
- Pool size: 10
- Max overflow: 20
- Pool recycle: Pre-ping enabled

---

## 🧪 Testing

### Run All Tests

```bash
pytest tests/ -v
```

### Test Coverage

```bash
pytest tests/ --cov=app --cov-report=html
```

### Unit Tests

```bash
# Business rules
pytest tests/test_business_rules.py -v

# Schema validation
pytest tests/test_schemas.py -v
```

### Integration Tests

```bash
pytest tests/test_integration.py -v
```

### Manual Testing

```bash
# Create applicant first (database setup required)
# Then submit application via API or Streamlit UI
```

---

## 📊 Loan Decision Logic

### Risk Scoring Formula

```
Aggregate Risk = (
    Credit Score Risk      × 35% +
    Employment Risk        × 20% +
    DTI Risk              × 25% +
    Loan Amount Risk      × 15% +
    Fraud Risk            × 5%
)
```

### Decision Rules

| Risk Score | Decision | Confidence |
|-----------|----------|-----------|
| 0-30 | **APPROVED** | 90-99% |
| 31-69 | **MANUAL REVIEW** | 50-80% |
| 70-100 | **REJECTED** | 90-99% |

### Business Rules

**Credit Score Categories:**
- \>750: Excellent (10 risk)
- 700-749: Good (25 risk)
- 650-699: Average (45 risk)
- <650: High Risk (75 risk)

**Debt-to-Income Ratio:**
- <30%: Safe (10 risk)
- 30-50%: Moderate (30-50 risk)
- \>50%: High Risk (75 risk)

**Employment Risk:**
- Government: 15 (Very Low)
- Salaried: 25 (Low)
- Business: 45 (Medium)
- Self-Employed: 50 (Medium-High)

---

## 🚢 Deployment

### Local Development

```bash
# Terminal 1: Start FastAPI
python main.py

# Terminal 2: Start Streamlit
streamlit run streamlit_app.py
```

### Docker Deployment (Optional)

```dockerfile
# Example Dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py"]
```

### Production Considerations

1. **Use environment variables** for all secrets
2. **Enable HTTPS** with SSL certificates
3. **Setup database backups** (daily)
4. **Configure monitoring** and alerting
5. **Use production ASGI server** (Gunicorn + Uvicorn)
6. **Setup log aggregation** (ELK, Splunk, etc.)
7. **Rate limiting** on API endpoints
8. **CORS configuration** for security

---

## 🎓 Interview Topics

This project demonstrates:

### 1. **Agentic AI Architecture**
- Multi-agent design patterns
- Agent orchestration with LangGraph
- State management across agents
- Inter-agent communication (MCP)

### 2. **LangGraph Mastery**
- StateGraph construction
- Node-to-node workflows
- State persistence
- Parallel execution patterns

### 3. **FastAPI Best Practices**
- RESTful API design
- Pydantic validation
- Dependency injection
- Error handling & CORS

### 4. **Claude AI Integration**
- Prompt engineering
- Token efficiency
- Error handling & retries
- Structured outputs

### 5. **Database Design**
- SQLAlchemy ORM mastery
- Repository pattern implementation
- Connection pooling
- Transaction management

### 6. **System Design**
- Separation of concerns
- SOLID principles
- Design patterns (Factory, Singleton, etc.)
- Scalability considerations

### 7. **Enterprise Features**
- Structured logging
- Audit trails
- Error recovery
- Type safety with hints

### 8. **Full-Stack Development**
- Backend (FastAPI)
- Frontend (Streamlit)
- Database (MySQL)
- Deployment & DevOps

---

## 📝 Sample Loan Applications

### Example 1: Approved Applicant

```python
{
    "applicant_id": 1,
    "monthly_income": 8000,
    "employment_type": "salaried",
    "credit_score": 800,
    "existing_liabilities": 500,
    "loan_amount": 50000,
    "loan_tenure_months": 60,
    "purpose": "Home"
}
# Expected Decision: APPROVED (Risk: ~15, Confidence: 95%)
```

### Example 2: Rejected Applicant

```python
{
    "applicant_id": 2,
    "monthly_income": 2000,
    "employment_type": "self_employed",
    "credit_score": 450,
    "existing_liabilities": 3000,
    "loan_amount": 100000,
    "loan_tenure_months": 120,
    "purpose": "Business"
}
# Expected Decision: REJECTED (Risk: ~85, Confidence: 92%)
```

### Example 3: Manual Review

```python
{
    "applicant_id": 3,
    "monthly_income": 5000,
    "employment_type": "business",
    "credit_score": 680,
    "existing_liabilities": 1500,
    "loan_amount": 60000,
    "loan_tenure_months": 84,
    "purpose": "Business Expansion"
}
# Expected Decision: MANUAL_REVIEW (Risk: ~50, Confidence: 65%)
```

---

## 📚 References

- [LangGraph Documentation](https://python.langchain.com/docs/langgraph)
- [FastAPI Documentation](https://fastapi.tiangolo.com)
- [Anthropic Claude API](https://docs.anthropic.com)
- [Streamlit Documentation](https://docs.streamlit.io)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org)
- [Model Context Protocol](https://modelcontextprotocol.io)

---

## 📄 License

This project is provided as-is for educational and demonstration purposes.

---

## 🤝 Contributing

This is a demonstration project. For improvements or issues, please create an issue or pull request.

---

## ✍️ Author

Built as an enterprise-grade demonstration of Agentic AI using production-quality architecture and best practices.

**Version:** 1.0.0  
**Last Updated:** 2026-07-02

---

## 🎯 Next Steps

1. **Setup database** and run application
2. **Explore API** at http://localhost:8000/docs
3. **Test dashboard** at http://localhost:8501
4. **Review code** for architecture patterns
5. **Run tests** to verify functionality
6. **Customize business rules** in `.env`
7. **Deploy** to production with Docker

---

Happy coding! 🚀
