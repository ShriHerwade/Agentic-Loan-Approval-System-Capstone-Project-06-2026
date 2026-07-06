# 🏗️ System Architecture - Detailed Design

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     USER LAYER                              │
│  Streamlit Dashboard | REST API Clients | Mobile Apps       │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   ↓
┌─────────────────────────────────────────────────────────────┐
│              PRESENTATION LAYER                             │
│ ┌──────────────────────────────────────────────────────┐   │
│ │  Streamlit (streamlit_app.py)                        │   │
│ │  - Dashboard with real-time stats                    │   │
│ │  - Loan application form                             │   │
│ │  - Application search and tracking                   │   │
│ │  - System architecture visualization                 │   │
│ │  - Settings and configuration UI                     │   │
│ └──────────────────────────────────────────────────────┘   │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   ↓
┌─────────────────────────────────────────────────────────────┐
│              API LAYER (FastAPI)                            │
│ ┌──────────────────────────────────────────────────────┐   │
│ │  /api/v1/                                            │   │
│ │  ├── POST   /loan/apply              (Submit app)    │   │
│ │  ├── GET    /loan/{id}               (Get status)    │   │
│ │  ├── GET    /dashboard               (Stats)         │   │
│ │  ├── GET    /applications            (Recent)        │   │
│ │  └── GET    /health                  (Health)        │   │
│ │                                                      │   │
│ │  Features:                                           │   │
│ │  - Pydantic request/response validation             │   │
│ │  - CORS middleware enabled                          │   │
│ │  - Automatic request ID generation                  │   │
│ │  - Exception handling with proper status codes      │   │
│ └──────────────────────────────────────────────────────┘   │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   ↓
┌─────────────────────────────────────────────────────────────┐
│         ORCHESTRATION LAYER (LangGraph)                     │
│ ┌──────────────────────────────────────────────────────┐   │
│ │  StateGraph Workflow:                                │   │
│ │                                                      │   │
│ │  Entry: receive_application                         │   │
│ │    ├─→ applicant_profile_node                        │   │
│ │    ├─→ financial_risk_node    [parallel possible]   │   │
│ │    ├─→ loan_decision_node                            │   │
│ │    ├─→ claude_explanation_node                       │   │
│ │    ├─→ compliance_node                               │   │
│ │  Exit: return_result_node                            │   │
│ │                                                      │   │
│ │  State Management:                                   │   │
│ │  - TypedDict-based state definition                 │   │
│ │  - Immutable state transitions                      │   │
│ │  - Full audit trail in state.logs                   │   │
│ └──────────────────────────────────────────────────────┘   │
└──────────────────┬──────────────────────────────────────────┘
                   │
        ┌──────────┼──────────┐
        ↓          ↓          ↓
┌──────────────┐ ┌──────────────┐ ┌──────────────────┐
│ AGENT LAYER  │ │ MCP SERVERS  │ │  BUSINESS LOGIC  │
│              │ │              │ │                  │
│ Independent  │ │ Structured   │ │ Business Rules   │
│ AI Agents    │ │ communication│ │ Engine           │
│              │ │ between      │ │                  │
│ •Applicant   │ │ agents       │ │ Decision making: │
│  Profile     │ │              │ │ • Risk scoring   │
│ •Financial   │ │ •Applicant   │ │ • Fraud detection│
│  Risk        │ │  Server      │ │ • Rule engine    │
│ •Loan        │ │ •Risk Server │ │                  │
│  Decision    │ │ •Decision    │ │ Claude AI:       │
│ •Compliance  │ │  Server      │ │ • Explanations   │
│              │ │ •Notification│ │ • Analysis       │
│              │ │  Server      │ │                  │
└──────┬───────┘ └──────┬───────┘ └────────┬─────────┘
       │                │                  │
       └────────────────┼──────────────────┘
                        │
                        ↓
┌─────────────────────────────────────────────────────────────┐
│         EXTERNAL SERVICES LAYER                             │
│ ┌──────────────────┐  ┌──────────────────┐                 │
│ │  Claude Sonnet   │  │  Database Layer  │                 │
│ │  AI Model        │  │                  │                 │
│ │                  │  │  • SQLAlchemy    │                 │
│ │  - API Key auth  │  │  • ORM Models    │                 │
│ │  - Token mgmt    │  │  • Repositories  │                 │
│ │  - Rate limiting │  │  • Connection    │                 │
│ │  - Error recovery│  │    pooling       │                 │
│ └──────────────────┘  └─────────┬────────┘                 │
│                                 │                          │
│                        ┌────────▼────────┐                │
│                        │  MySQL Database │                │
│                        │                 │                │
│                        │ • Applicants    │                │
│                        │ • Loans         │                │
│                        │ • Decisions     │                │
│                        │ • Audit Logs    │                │
│                        └─────────────────┘                │
└─────────────────────────────────────────────────────────────┘
```

---

## Component Descriptions

### 1. API Layer (FastAPI)

**File:** `app/api/routes.py`, `main.py`

**Responsibilities:**
- HTTP request handling
- Request validation using Pydantic
- Response formatting
- Error handling with proper HTTP status codes
- CORS configuration

**Key Features:**
- Automatic OpenAPI documentation
- Type hints on all endpoints
- Dependency injection for database sessions
- Exception handling middleware

### 2. Orchestration Layer (LangGraph)

**File:** `app/langgraph/graph.py`, `app/langgraph/nodes.py`

**Responsibilities:**
- Workflow orchestration
- State management across agents
- Node sequencing and parallelization
- Execution tracking and logging

**State Definition:**
```python
LoanApplicationState = TypedDict:
    - loan_id, applicant_id, personal data
    - applicant_profile (agent output)
    - financial_risk (agent output)
    - loan_decision (agent output)
    - compliance (agent output)
    - claude_explanation (LLM output)
    - final_decision, risk_score, confidence
    - logs, agent_executions, errors
```

**Workflow Sequence:**
```
receive_application
    ↓
[applicant_profile, financial_risk] (parallel)
    ↓
loan_decision (depends on both above)
    ↓
claude_explanation (depends on loan_decision)
    ↓
compliance (depends on claude_explanation)
    ↓
return_result
```

### 3. Agent Layer

**Files:** `app/agents/`

#### Applicant Profile Agent
- **Input:** Applicant ID, employment type, credit score, income
- **Process:** Retrieves applicant data, calculates income stability, employment risk
- **Output:** Stability score, employment risk, credit category, completeness
- **MCP:** Uses ApplicantMCPServer

#### Financial Risk Agent
- **Input:** Financial metrics (DTI, credit, liabilities, loan amount)
- **Process:** Computes risks, detects fraud, aggregates scores
- **Output:** Credit risk, DTI risk, loan risk, fraud indicators, aggregate risk
- **MCP:** Uses RiskRulesMCPServer

#### Loan Decision Agent
- **Input:** Results from profile and financial agents
- **Process:** Applies business rules, generates risk score, confidence
- **Output:** Decision (approved/rejected/manual_review), risk metrics, factors
- **MCP:** Uses DecisionSynthesisMCPServer

#### Compliance Agent
- **Input:** Loan data, decision data, risk factors
- **Process:** Generates case ID, action items, audit entries
- **Output:** Actions, notifications, audit trail
- **MCP:** Uses NotificationMCPServer

### 4. MCP (Model Context Protocol) Servers

**File:** `app/mcp/`

Structured communication interface for agents:

- **ApplicantMCPServer**: Applicant data queries, identity verification
- **RiskRulesMCPServer**: Risk calculations, business rule execution
- **DecisionSynthesisMCPServer**: Decision logic, recommendations
- **NotificationMCPServer**: Audit logging, status updates

### 5. Business Logic Layer

**File:** `app/services/business_rules.py`

**Core Functions:**
```python
class BusinessRulesEngine:
    - calculate_credit_score_risk(score) → (risk, category)
    - calculate_debt_to_income_ratio(income, liabilities, emi) → (ratio, category)
    - calculate_employment_risk(type) → risk_score
    - calculate_income_stability(type) → stability_score
    - check_fraud_indicators(data) → (suspected, reason, score)
    - calculate_aggregate_risk(...) → aggregate_score
    - make_decision(risk_score, data) → (decision, confidence)
    - get_decision_factors(data) → decision_details
```

### 6. Database Layer

**File:** `app/database/`

**Models:**
```
Applicant
├── id, applicant_id, name, age, pan, aadhar, location
└── Relationships: → LoanApplication (1:N)

LoanApplication
├── id, loan_id, applicant_id, income, credit_score
├── loan_amount, tenure, status, risk_score, confidence
└── Relationships:
    → Applicant (N:1)
    → DecisionHistory (1:N)
    → AgentExecution (1:N)
    → AuditLog (1:N)

DecisionHistory
├── id, loan_id, decision, risk_score, confidence
├── decision_factors, claude_explanation, timestamp
└── Relationships: → LoanApplication (N:1)

AgentExecution
├── id, loan_id, agent_name, status, result, error
├── started_at, completed_at, duration_seconds
└── Relationships: → LoanApplication (N:1)

AuditLog
├── id, loan_id, action, details, actor, created_at
└── Relationships: → LoanApplication (N:1)
```

**Repository Pattern:**
```python
BaseRepository[T]
├── ApplicantRepository
├── LoanApplicationRepository
├── DecisionHistoryRepository
├── AgentExecutionRepository
└── AuditLogRepository
```

### 7. Claude AI Integration

**File:** `app/services/claude_client.py`

**Features:**
- Singleton pattern for API efficiency
- Prompt engineering for decision explanations
- Token counting support
- Error handling with retries
- Rate limit management

---

## Data Flow Example

### Scenario: Loan Application Submission

```
1. USER ACTION
   └─ Clicks "Submit Application" on Streamlit UI

2. API LAYER (FastAPI)
   └─ POST /api/v1/loan/apply
      └─ Validate input with Pydantic
      └─ Create LoanApplication record
      └─ Invoke LoanService.process_application()

3. ORCHESTRATION (LangGraph)
   ├─ [START: receive_application]
   │  └─ Initialize state, logs
   │
   ├─ [PARALLEL: applicant_profile_node]
   │  └─ Call ApplicantProfileAgent.analyze()
   │     ├─ Calls ApplicantMCPServer.get_applicant()
   │     ├─ Calls RiskRulesMCPServer.get_risk_factors()
   │     └─ Returns: income_stability, employment_risk, credit_category
   │
   ├─ [PARALLEL: financial_risk_node]
   │  └─ Call FinancialRiskAgent.analyze()
   │     ├─ Calls RiskRulesMCPServer.calculate_dti_ratio()
   │     ├─ Calls RiskRulesMCPServer.check_fraud_indicators()
   │     └─ Returns: credit_risk, dti_risk, loan_risk, fraud_risk
   │
   ├─ [loan_decision_node]
   │  └─ Call LoanDecisionAgent.decide()
   │     ├─ Calls DecisionSynthesisMCPServer.apply_business_rules()
   │     └─ Returns: decision, risk_score, confidence, factors
   │
   ├─ [claude_explanation_node]
   │  └─ Call ClaudeClient.generate_loan_explanation()
   │     └─ Returns: Natural language explanation
   │
   ├─ [compliance_node]
   │  └─ Call ComplianceAgent.process()
   │     ├─ Calls NotificationMCPServer.log_decision()
   │     └─ Returns: case_id, actions, summary
   │
   └─ [END: return_result_node]
      └─ Finalize state, timestamps

4. DATABASE LAYER
   ├─ Update LoanApplication (status, risk_score, confidence)
   ├─ Insert DecisionHistory record
   ├─ Insert AgentExecution records
   └─ Insert AuditLog entries

5. RESPONSE
   └─ Return to API:
      {
        "loan_id": "LOAN-ABC123",
        "decision": "approved",
        "risk_score": 25.5,
        "confidence": 92.3,
        "explanation": "Claude-generated explanation...",
        "agent_executions": [...]
      }

6. UI UPDATE
   └─ Streamlit displays:
      ├─ Decision result card
      ├─ Agent progress cards (completed)
      ├─ Risk score visualization
      └─ Claude explanation text
```

---

## Design Patterns Used

### 1. Repository Pattern
```python
# Database abstraction
ApplicantRepository(db) → CRUD operations
LoanApplicationRepository(db) → Complex queries
```

### 2. Singleton Pattern
```python
# Claude client
get_claude_client() → single instance
_claude_client: Optional[ClaudeClient] = None
```

### 3. Factory Pattern
```python
# Session factory
SessionLocal = sessionmaker(...)
def get_db() → Session
```

### 4. Dependency Injection
```python
# FastAPI dependencies
def submit_loan_application(
    application: LoanApplicationCreate,
    db: Session = Depends(get_db)
)
```

### 5. State Machine Pattern
```python
# LangGraph state transitions
receive_application → applicant_profile → financial_risk → loan_decision
```

### 6. MVC Pattern
```python
# Model: SQLAlchemy ORM models
# View: Streamlit UI + FastAPI responses
# Controller: Services + Agents
```

---

## Error Handling Strategy

### Layer-by-Layer Error Handling

```
API Layer
├─ HTTPException with proper status codes
├─ Pydantic ValidationError → 422 Unprocessable Entity
├─ Resource not found → 404 Not Found
└─ Server errors → 500 Internal Server Error

Orchestration Layer
├─ Agent execution errors → logged, state.errors
├─ State transition errors → fallback to manual_review
└─ Database errors → transaction rollback

Agent Layer
├─ MCP server errors → caught and logged
├─ Claude API errors → timeout, rate limit handling
└─ External API failures → graceful degradation

Database Layer
├─ Connection errors → reconnect with backoff
├─ Constraint violations → proper error messages
└─ Transaction failures → automatic rollback
```

---

## Performance Considerations

### 1. Database
- Connection pooling (pool_size=10, max_overflow=20)
- Indexed queries on loan_id, applicant_id, status
- Denormalized decision fields for dashboard queries
- Prepared statements via SQLAlchemy

### 2. API
- FastAPI async endpoints where possible
- Request validation before processing
- Response caching with ETags
- CORS preflight optimization

### 3. Agents
- Parallel execution of independent agents
- Minimal state copying
- Efficient business rule calculations
- Token counting for Claude API

### 4. Frontend
- Streamlit caching with @st.cache_data
- Incremental UI updates
- Lazy loading of recent applications
- Client-side form validation

---

## Security Considerations

### 1. API Security
- CORS middleware configured
- Input validation via Pydantic
- SQL injection prevention (SQLAlchemy ORM)
- No sensitive data in logs

### 2. Database Security
- Connection string via environment variables
- No hardcoded credentials
- Database user with limited permissions
- Password hashing for stored passwords

### 3. Claude AI Integration
- API key via environment variables
- Rate limiting to prevent abuse
- Prompt injection prevention
- Token limits enforced

### 4. Audit Trail
- Immutable AuditLog records
- Actor tracking on all changes
- Timestamp on all records
- Decision history preservation

---

## Scalability Roadmap

### Phase 1: Current
- Single-instance deployment
- MySQL single database
- FastAPI with Uvicorn

### Phase 2: Horizontal Scaling
- Load balancer (nginx, HAProxy)
- Multiple FastAPI instances
- Read replicas for database
- Redis for caching

### Phase 3: Distributed Processing
- Message queue (RabbitMQ, Kafka)
- Background job workers (Celery)
- Async agent execution
- Event streaming for audit logs

### Phase 4: Microservices
- Separate services per agent
- API Gateway pattern
- Service discovery
- Inter-service communication

---

**End of Architecture Documentation**
