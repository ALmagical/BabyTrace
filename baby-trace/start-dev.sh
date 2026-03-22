#!/bin/bash
# BabyTrace Development Startup Script

set -e

echo "👶 BabyTrace - Development Environment Setup"
echo "=============================================="
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if PostgreSQL is running
echo -e "${BLUE}[1/4] Checking PostgreSQL...${NC}"
if command -v docker &> /dev/null; then
    if ! docker ps | grep -q babytrace-db; then
        echo -e "${YELLOW}Starting PostgreSQL container...${NC}"
        docker run -d \
            --name babytrace-db \
            -e POSTGRES_USER=postgres \
            -e POSTGRES_PASSWORD=postgres \
            -e POSTGRES_DB=babytrace \
            -p 5432:5432 \
            postgres:15
        sleep 3
    fi
    echo -e "${GREEN}✓ PostgreSQL is running${NC}"
else
    echo -e "${YELLOW}⚠ Docker not found. Please ensure PostgreSQL is running on port 5432${NC}"
fi

echo ""

# Setup backend
echo -e "${BLUE}[2/4] Setting up Backend...${NC}"
cd backend

if [ ! -f .env ]; then
    echo -e "${YELLOW}Creating .env file...${NC}"
    cp .env.example .env
    # Generate a random SECRET_KEY
    if command -v python3 &> /dev/null; then
        SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
        sed -i "s/your-secret-key-change-in-production/$SECRET_KEY/" .env
    fi
fi

# Install Python dependencies
if command -v pip3 &> /dev/null; then
    echo -e "${YELLOW}Installing Python dependencies...${NC}"
    pip3 install -r requirements.txt -q
fi

# Run database migrations
if command -v alembic &> /dev/null; then
    echo -e "${YELLOW}Running database migrations...${NC}"
    alembic upgrade head
fi

echo -e "${GREEN}✓ Backend setup complete${NC}"
echo ""

# Setup frontend
echo -e "${BLUE}[3/4] Setting up Frontend...${NC}"
cd ../frontend

if command -v flutter &> /dev/null; then
    echo -e "${YELLOW}Installing Flutter dependencies...${NC}"
    flutter pub get
    echo -e "${GREEN}✓ Frontend setup complete${NC}"
else
    echo -e "${YELLOW}⚠ Flutter not found. Please install Flutter and run 'flutter pub get'${NC}"
fi

echo ""

# Start backend server
echo -e "${BLUE}[4/4] Starting Backend Server...${NC}"
cd ../backend

if command -v uvicorn &> /dev/null; then
    echo -e "${GREEN}Starting FastAPI server on http://localhost:8000${NC}"
    echo -e "${GREEN}API Docs: http://localhost:8000/docs${NC}"
    echo ""
    echo -e "${YELLOW}Press Ctrl+C to stop the server${NC}"
    echo ""
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
else
    echo -e "${YELLOW}⚠ Uvicorn not found. Please install it: pip install uvicorn${NC}"
fi
