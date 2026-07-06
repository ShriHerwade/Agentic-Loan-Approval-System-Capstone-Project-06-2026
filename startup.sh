#!/bin/bash

###############################################################################
#                                                                             #
#  SIMPLE STARTUP SCRIPT - Works with bash startup.sh                        #
#                                                                             #
###############################################################################

set -e

PROJECT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
VENV_DIR="$PROJECT_DIR/venv"

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  Agentic AI Loan Approval System - Startup                    ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Step 1: Check Python
echo "[1/5] Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 not found"
    exit 1
fi
echo "✓ Python found: $(python3 --version)"
echo ""

# Step 2: Create virtual environment
echo "[2/5] Setting up virtual environment..."
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating venv..."
    python3 -m venv "$VENV_DIR"
fi
echo "✓ Venv ready"
echo ""

# Step 3: Activate venv
echo "[3/5] Activating virtual environment..."
source "$VENV_DIR/bin/activate"
echo "✓ Venv activated"
echo ""

# Step 4: Install dependencies
echo "[4/5] Installing dependencies..."
pip install -q --upgrade pip
pip install -q pydantic-settings 2>/dev/null
pip install -q -r "$PROJECT_DIR/requirements.txt" 2>/dev/null || {
    echo "Installing core dependencies..."
    pip install -q fastapi uvicorn streamlit pydantic pydantic-settings sqlalchemy pymysql python-dotenv requests langgraph langchain langchain-anthropic anthropic
}
echo "✓ Dependencies installed"
echo ""

# Step 5: Check .env
echo "[5/5] Checking configuration..."
if [ ! -f "$PROJECT_DIR/.env" ]; then
    echo "⚠ .env file not found. Creating from template..."
    cp "$PROJECT_DIR/.env.example" "$PROJECT_DIR/.env"
    echo "✓ .env created. Please edit it with your credentials:"
    echo "  - ANTHROPIC_API_KEY"
    echo "  - MYSQL_HOST, MYSQL_USERNAME, MYSQL_PASSWORD"
    echo "  - END_POINT, MODEL_NAME"
else
    echo "✓ .env found"
fi
echo ""

# Show menu
show_menu() {
    echo "╔════════════════════════════════════════════════════════════════╗"
    echo "║  What would you like to do?                                   ║"
    echo "╚════════════════════════════════════════════════════════════════╝"
    echo ""
    echo "  1) Seed database with sample data"
    echo "  2) Start backend (FastAPI) - Port 8000"
    echo "  3) Start frontend (Streamlit) - Port 8501"
    echo "  4) Start both services"
    echo "  5) Run tests"
    echo "  6) Exit"
    echo ""
}

# Menu loop
while true; do
    show_menu
    read -p "Enter choice (1-6): " choice
    echo ""

    case $choice in
        1)
            echo "Seeding database with sample data..."
            python "$PROJECT_DIR/scripts/seed_database.py"
            echo ""
            ;;
        2)
            echo "Starting FastAPI backend..."
            echo "🌐 API available at: http://localhost:8000"
            echo "📚 Docs available at: http://localhost:8000/docs"
            echo ""
            python "$PROJECT_DIR/main.py"
            ;;
        3)
            echo "Starting Streamlit dashboard..."
            echo "🎨 Dashboard available at: http://localhost:8501"
            echo ""
            streamlit run "$PROJECT_DIR/streamlit_app.py"
            ;;
        4)
            echo "Starting both services..."
            echo ""
            python "$PROJECT_DIR/main.py" > "$PROJECT_DIR/logs/backend.log" 2>&1 &
            BACKEND_PID=$!
            echo "✓ Backend started (PID: $BACKEND_PID)"

            sleep 2

            streamlit run "$PROJECT_DIR/streamlit_app.py" > "$PROJECT_DIR/logs/frontend.log" 2>&1 &
            FRONTEND_PID=$!
            echo "✓ Frontend started (PID: $FRONTEND_PID)"

            echo ""
            echo "🌐 Backend: http://localhost:8000"
            echo "🎨 Frontend: http://localhost:8501"
            echo ""
            echo "Press Ctrl+C to stop (services will continue running)"
            echo "To stop services manually:"
            echo "  kill $BACKEND_PID"
            echo "  kill $FRONTEND_PID"
            echo ""

            trap "echo ''; echo 'Services still running in background'; exit 0" INT
            while true; do sleep 1; done
            ;;
        5)
            echo "Running tests..."
            pytest "$PROJECT_DIR/tests/" -v
            echo ""
            ;;
        6)
            echo "Goodbye!"
            exit 0
            ;;
        *)
            echo "Invalid choice"
            echo ""
            ;;
    esac
done
