#!/bin/bash

# NVIDIA Partner Database Server Deployment Script

set -e

echo "🚀 Deploying NVIDIA Partner Database Server..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check if Docker Compose is available
if ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose is not available. Please install Docker Compose and try again."
    exit 1
fi

# Create network if it doesn't exist
echo "📡 Creating Docker network..."
docker network create nvidia-partner-network 2>/dev/null || echo "Network already exists"

# Build and start the services
echo "🔨 Building and starting services..."
docker compose up --build -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check if services are running
echo "🔍 Checking service status..."
if docker compose ps | grep -q "Up"; then
    echo "✅ Services are running!"
    echo ""
    echo "🌐 Application URLs:"
    echo "   - API Documentation: http://localhost:8000/docs"
    echo "   - ReDoc Documentation: http://localhost:8000/redoc"
    echo "   - Health Check: http://localhost:8000/health"
    echo ""
    echo "📊 Database:"
    echo "   - PostgreSQL: localhost:5432"
    echo "   - Database: nvidia_partner_db"
    echo "   - Username: postgres"
    echo "   - Password: password"
    echo ""
    echo "🛠️  Useful commands:"
    echo "   - View logs: docker compose logs -f"
    echo "   - Stop services: docker compose down"
    echo "   - Restart services: docker compose restart"
    echo "   - Run tests: python test_basic.py"
else
    echo "❌ Services failed to start. Check logs with: docker compose logs"
    exit 1
fi
