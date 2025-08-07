#!/bin/bash

# Medoli AI Docker Compose Startup Script
echo "🚀 Starting Medoli AI with Docker Compose..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Check if Docker Compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p ai-backend/uploads
mkdir -p ai-backend/models
mkdir -p backend/uploads
mkdir -p monitoring/grafana/dashboards
mkdir -p monitoring/grafana/datasources

# Start services
echo "🐳 Starting Docker services..."
docker-compose -f docker-compose.dev.yml up -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 30

# Check service status
echo "🔍 Checking service status..."
docker-compose -f docker-compose.dev.yml ps

# Show logs
echo "📋 Recent logs:"
docker-compose -f docker-compose.dev.yml logs --tail=20

echo ""
echo "✅ Medoli AI is starting up!"
echo ""
echo "🌐 Services will be available at:"
echo "   • Web Application: http://localhost:3000"
echo "   • AI Backend API: http://localhost:8000"
echo "   • PostgreSQL: localhost:5432"
echo "   • Redis: localhost:6379"
echo ""
echo "📊 To view logs: docker-compose -f docker-compose.dev.yml logs -f"
echo "🛑 To stop services: docker-compose -f docker-compose.dev.yml down"
echo ""
echo "🔑 Default login credentials:"
echo "   • Email: demo@medora.ai"
echo "   • Password: demo123" 