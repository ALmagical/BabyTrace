#!/bin/bash

# BabyTrace Database Migration Script
# This script runs the Phase 2 database migration

set -e

echo "👶 BabyTrace Database Migration - Phase 2"
echo "=========================================="
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  Warning: .env file not found"
    echo "Creating .env file with default values..."
    cat > .env << EOF
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/babytrace
DEBUG=true
SECRET_KEY=your-secret-key-here
EOF
    echo "✅ .env file created. Please update with your actual values."
fi

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo "📦 Activating virtual environment..."
    source venv/bin/activate
fi

# Install dependencies
echo "📦 Installing dependencies..."
pip install -q -r requirements.txt

# Run migration
echo ""
echo "🔄 Running database migration..."
alembic upgrade head

echo ""
echo "✅ Migration completed successfully!"
echo ""
echo "📊 Database tables:"
echo "   - users"
echo "   - pregnancies"
echo "   - pregnancy_milestones (NEW)"
echo "   - weight_logs"
echo "   - symptom_logs"
echo "   - checkup_records"
echo ""
echo "🎉 Phase 2 migration complete!"
