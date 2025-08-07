#!/bin/bash

# Medoli AI Docker Startup Script
# This script starts the entire Medoli AI stack with proper health checks

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if Docker is running
check_docker() {
    if ! docker info > /dev/null 2>&1; then
        print_error "Docker is not running. Please start Docker and try again."
        exit 1
    fi
    print_success "Docker is running"
}

# Function to check if Docker Compose is available
check_docker_compose() {
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose and try again."
        exit 1
    fi
    print_success "Docker Compose is available"
}

# Function to create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    
    mkdir -p ai-backend/uploads
    mkdir -p ai-backend/models
    mkdir -p ai-backend/logs
    mkdir -p backend/uploads
    mkdir -p backend/logs
    mkdir -p nginx/ssl
    mkdir -p monitoring/grafana/dashboards
    mkdir -p monitoring/grafana/datasources
    mkdir -p monitoring/fluentd
    
    print_success "Directories created"
}

# Function to check environment file
check_env_file() {
    if [ ! -f "ai-backend/config.env" ]; then
        print_warning "config.env file not found. Creating from example..."
        if [ -f "ai-backend/config.env.example" ]; then
            cp ai-backend/config.env.example ai-backend/config.env
            print_warning "Please update ai-backend/config.env with your actual API keys and configuration"
        else
            print_error "config.env.example not found. Please create a config.env file manually."
            exit 1
        fi
    fi
}

# Function to build images
build_images() {
    print_status "Building Docker images..."
    
    # Build AI Backend
    print_status "Building AI Backend..."
    docker-compose build ai-backend
    
    # Build Kotlin Backend
    print_status "Building Kotlin Backend..."
    docker-compose build kotlin-backend
    
    # Build Webapp
    print_status "Building Webapp..."
    docker-compose build webapp
    
    print_success "All images built successfully"
}

# Function to start services
start_services() {
    print_status "Starting Medoli AI services..."
    
    # Start infrastructure services first
    print_status "Starting PostgreSQL and Redis..."
    docker-compose up -d postgres redis
    
    # Wait for database to be ready
    print_status "Waiting for PostgreSQL to be ready..."
    timeout=60
    counter=0
    while ! docker-compose exec -T postgres pg_isready -U postgres -d medoli > /dev/null 2>&1; do
        sleep 1
        counter=$((counter + 1))
        if [ $counter -ge $timeout ]; then
            print_error "PostgreSQL failed to start within $timeout seconds"
            exit 1
        fi
    done
    print_success "PostgreSQL is ready"
    
    # Wait for Redis to be ready
    print_status "Waiting for Redis to be ready..."
    timeout=30
    counter=0
    while ! docker-compose exec -T redis redis-cli ping > /dev/null 2>&1; do
        sleep 1
        counter=$((counter + 1))
        if [ $counter -ge $timeout ]; then
            print_error "Redis failed to start within $timeout seconds"
            exit 1
        fi
    done
    print_success "Redis is ready"
    
    # Start backend services
    print_status "Starting backend services..."
    docker-compose up -d ai-backend kotlin-backend
    
    # Wait for backends to be ready
    print_status "Waiting for backend services to be ready..."
    timeout=120
    counter=0
    while ! curl -f http://localhost:8000/health > /dev/null 2>&1 || ! curl -f http://localhost:8080/actuator/health > /dev/null 2>&1; do
        sleep 2
        counter=$((counter + 2))
        if [ $counter -ge $timeout ]; then
            print_error "Backend services failed to start within $timeout seconds"
            print_status "Checking service logs..."
            docker-compose logs ai-backend
            docker-compose logs kotlin-backend
            exit 1
        fi
    done
    print_success "Backend services are ready"
    
    # Start webapp and nginx
    print_status "Starting webapp and nginx..."
    docker-compose up -d webapp nginx
    
    # Start monitoring services
    print_status "Starting monitoring services..."
    docker-compose up -d prometheus grafana fluentd
    
    print_success "All services started successfully"
}

# Function to check service health
check_health() {
    print_status "Checking service health..."
    
    services=(
        "postgres:5432"
        "redis:6379"
        "ai-backend:8000"
        "kotlin-backend:8080"
        "webapp:3000"
        "nginx:80"
        "prometheus:9090"
        "grafana:3000"
    )
    
    for service in "${services[@]}"; do
        host_port=(${service//:/ })
        host=${host_port[0]}
        port=${host_port[1]}
        
        if [ "$host" = "grafana" ]; then
            port=3001  # Grafana is exposed on 3001
        fi
        
        if curl -f http://localhost:$port/health > /dev/null 2>&1 || \
           curl -f http://localhost:$port/ > /dev/null 2>&1 || \
           curl -f http://localhost:$port/actuator/health > /dev/null 2>&1; then
            print_success "$host is healthy"
        else
            print_warning "$host health check failed"
        fi
    done
}

# Function to display service URLs
display_urls() {
    echo ""
    print_success "Medoli AI is now running!"
    echo ""
    echo -e "${GREEN}Service URLs:${NC}"
    echo -e "  Web Application: ${BLUE}http://localhost${NC}"
    echo -e "  AI Backend API:  ${BLUE}http://localhost:8000${NC}"
    echo -e "  Kotlin Backend:  ${BLUE}http://localhost:8080${NC}"
    echo -e "  Grafana:         ${BLUE}http://localhost:3001${NC} (admin/admin)"
    echo -e "  Prometheus:      ${BLUE}http://localhost:9090${NC}"
    echo ""
    echo -e "${GREEN}Database:${NC}"
    echo -e "  PostgreSQL:      ${BLUE}localhost:5432${NC}"
    echo -e "  Redis:           ${BLUE}localhost:6379${NC}"
    echo ""
    echo -e "${YELLOW}Useful Commands:${NC}"
    echo -e "  View logs:       ${BLUE}docker-compose logs -f [service-name]${NC}"
    echo -e "  Stop services:   ${BLUE}docker-compose down${NC}"
    echo -e "  Restart:         ${BLUE}docker-compose restart [service-name]${NC}"
    echo -e "  Shell access:    ${BLUE}docker-compose exec [service-name] sh${NC}"
    echo ""
}

# Function to handle cleanup on script exit
cleanup() {
    print_status "Cleaning up..."
    # Add any cleanup tasks here
}

# Set up trap for cleanup
trap cleanup EXIT

# Main execution
main() {
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}  Medoli AI Docker Startup${NC}"
    echo -e "${BLUE}================================${NC}"
    echo ""
    
    check_docker
    check_docker_compose
    create_directories
    check_env_file
    
    # Check if services are already running
    if docker-compose ps | grep -q "Up"; then
        print_warning "Some services are already running"
        read -p "Do you want to restart all services? (y/N): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            print_status "Stopping existing services..."
            docker-compose down
        else
            print_status "Using existing services"
            check_health
            display_urls
            exit 0
        fi
    fi
    
    build_images
    start_services
    check_health
    display_urls
}

# Run main function
main "$@" 