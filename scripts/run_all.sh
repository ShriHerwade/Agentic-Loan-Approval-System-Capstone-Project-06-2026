#!/bin/bash

###############################################################################
#                                                                             #
#  🏦 AGENTIC AI LOAN APPROVAL SYSTEM - STARTUP SCRIPT                       #
#                                                                             #
#  This script initializes and starts all services:                         #
#  1. Verifies Python environment                                           #
#  2. Checks database connectivity                                          #
#  3. Seeds database with sample data                                       #
#  4. Starts FastAPI backend                                                #
#  5. Starts Streamlit dashboard                                            #
#                                                                             #
###############################################################################

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && cd .. && pwd )"
VENV_DIR="$PROJECT_DIR/venv"
SCRIPTS_DIR="$PROJECT_DIR/scripts"
LOGS_DIR="$PROJECT_DIR/logs"

echo -e "${BLUE}╔════════════════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║                                                                            ║${NC}"
echo -e "${BLUE}║  🏦 AGENTIC AI LOAN APPROVAL SYSTEM - STARTUP                              ║${NC}"
echo -e "${BLUE}║                                                                            ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Step 1: Check if virtual environment exists
echo -e "${YELLOW}[1/5]${NC} Checking Python virtual environment..."
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${RED}✗ Virtual environment not found at $VENV_DIR${NC}"
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    python3 -m venv "$VENV_DIR"
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment found${NC}"
fi

# Step 2: Activate virtual environment
echo -e "${YELLOW}[2/5]${NC} Activating virtual environment..."
source "$VENV_DIR/bin/activate" || {
    echo -e "${RED}✗ Failed to activate virtual environment${NC}"
    exit 1
}
echo -e "${GREEN}✓ Virtual environment activated${NC}"

# Step 3: Check .env file
echo -e "${YELLOW}[3/5]${NC} Checking configuration (.env)..."
if [ ! -f "$PROJECT_DIR/.env" ]; then
    echo -e "${RED}✗ .env file not found${NC}"
    echo -e "${YELLOW}Creating .env from template...${NC}"
    cp "$PROJECT_DIR/.env.example" "$PROJECT_DIR/.env"
    echo -e "${YELLOW}⚠ .env created. Please update with your credentials:${NC}"
    echo -e "  - ANTHROPIC_API_KEY"
    echo -e "  - MYSQL credentials"
    echo -e "  - END_POINT (Bedrock API)"
    echo ""
    read -p "Continue with default values? (y/n) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo -e "${GREEN}✓ .env file found${NC}"
fi

# Step 4: Install/update dependencies
echo -e "${YELLOW}[4/5]${NC} Installing Python dependencies..."
pip install -q -r "$PROJECT_DIR/requirements.txt" 2>/dev/null || {
    echo -e "${RED}✗ Failed to install dependencies${NC}"
    exit 1
}
echo -e "${GREEN}✓ Dependencies installed${NC}"

# Step 5: Create logs directory
echo -e "${YELLOW}[5/5]${NC} Setting up directories..."
mkdir -p "$LOGS_DIR"
mkdir -p "$PROJECT_DIR/scripts/logs"
echo -e "${GREEN}✓ Directories ready${NC}"

echo ""
echo -e "${GREEN}╔════════════════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║  ✓ SETUP COMPLETE                                                         ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Offer options
echo -e "${BLUE}What would you like to do?${NC}"
echo ""
echo "  1) Seed database with sample data"
echo "  2) Start backend (FastAPI)"
echo "  3) Start frontend (Streamlit)"
echo "  4) Start both (Backend + Frontend)"
echo "  5) Show system status"
echo "  6) Exit"
echo ""
read -p "Enter choice (1-6): " choice

case $choice in
    1)
        echo ""
        echo -e "${YELLOW}Seeding database with sample data...${NC}"
        python "$SCRIPTS_DIR/seed_database.py"
        echo -e "${GREEN}✓ Database seeded${NC}"
        ;;
    2)
        echo ""
        echo -e "${YELLOW}Starting FastAPI backend on port 8000...${NC}"
        echo -e "${BLUE}API available at: http://localhost:8000${NC}"
        echo -e "${BLUE}Docs available at: http://localhost:8000/docs${NC}"
        echo ""
        python "$PROJECT_DIR/main.py"
        ;;
    3)
        echo ""
        echo -e "${YELLOW}Starting Streamlit dashboard on port 8501...${NC}"
        echo -e "${BLUE}Dashboard available at: http://localhost:8501${NC}"
        echo ""
        streamlit run "$PROJECT_DIR/streamlit_app.py"
        ;;
    4)
        echo ""
        echo -e "${YELLOW}Starting both services...${NC}"
        echo -e "${BLUE}Backend: http://localhost:8000${NC}"
        echo -e "${BLUE}Frontend: http://localhost:8501${NC}"
        echo ""
        echo -e "${YELLOW}Starting FastAPI backend...${NC}"
        python "$PROJECT_DIR/main.py" > "$PROJECT_DIR/scripts/logs/backend.log" 2>&1 &
        BACKEND_PID=$!
        echo -e "${GREEN}✓ Backend started (PID: $BACKEND_PID)${NC}"

        sleep 2

        echo -e "${YELLOW}Starting Streamlit frontend...${NC}"
        streamlit run "$PROJECT_DIR/streamlit_app.py" > "$PROJECT_DIR/scripts/logs/frontend.log" 2>&1 &
        FRONTEND_PID=$!
        echo -e "${GREEN}✓ Frontend started (PID: $FRONTEND_PID)${NC}"

        echo ""
        echo -e "${GREEN}╔════════════════════════════════════════════════════════════════════════════╗${NC}"
        echo -e "${GREEN}║  ✓ BOTH SERVICES RUNNING                                                  ║${NC}"
        echo -e "${GREEN}╚════════════════════════════════════════════════════════════════════════════╝${NC}"
        echo ""
        echo -e "${BLUE}Backend running as PID: $BACKEND_PID${NC}"
        echo -e "${BLUE}Frontend running as PID: $FRONTEND_PID${NC}"
        echo ""
        echo -e "${YELLOW}To stop services:${NC}"
        echo "  kill $BACKEND_PID"
        echo "  kill $FRONTEND_PID"
        echo ""
        echo -e "${YELLOW}Logs available at:${NC}"
        echo "  Backend:  $PROJECT_DIR/scripts/logs/backend.log"
        echo "  Frontend: $PROJECT_DIR/scripts/logs/frontend.log"
        echo ""
        echo -e "${YELLOW}Press Ctrl+C to exit this script (services will continue running)${NC}"

        # Wait for Ctrl+C
        trap "echo ''; echo 'Processes still running. To stop them:'; echo 'kill $BACKEND_PID'; echo 'kill $FRONTEND_PID'; exit 0" INT
        while true; do sleep 1; done
        ;;
    5)
        echo ""
        echo -e "${BLUE}System Status:${NC}"
        echo ""
        echo -e "${YELLOW}Environment:${NC}"
        echo "  Python: $(python --version)"
        echo "  Location: $(which python)"
        echo ""
        echo -e "${YELLOW}Project:${NC}"
        echo "  Directory: $PROJECT_DIR"
        echo "  Virtual Env: $VENV_DIR"
        echo ""
        echo -e "${YELLOW}Services:${NC}"
        echo "  Backend Port: 8000"
        echo "  Frontend Port: 8501"
        echo "  API Docs: http://localhost:8000/docs"
        echo ""
        echo -e "${YELLOW}Database:${NC}"
        source "$PROJECT_DIR/.env" 2>/dev/null || true
        echo "  Host: ${MYSQL_HOST:-localhost}"
        echo "  Database: ${MYSQL_DATABASE:-loan_approval_system}"
        echo ""
        ;;
    6)
        echo -e "${GREEN}Goodbye!${NC}"
        exit 0
        ;;
    *)
        echo -e "${RED}Invalid choice${NC}"
        exit 1
        ;;
esac
