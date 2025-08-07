# Medoli AI Application Guide

## Overview
This guide provides comprehensive instructions for setting up, testing, and running the Medoli AI application - an AI-powered clinical documentation and medical analysis platform.

## Prerequisites

### System Requirements
- Python 3.11 or higher
- Windows 10/11 (tested on Windows 10.0.19045)
- PowerShell or Command Prompt
- At least 4GB RAM
- Internet connection for package installation

### Required Software
- Python 3.11+ (https://www.python.org/downloads/)
- Git (for version control)
- A modern web browser (Chrome, Firefox, Edge)

## Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd medoli-ai/ai-backend
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

**Note**: If you encounter dependency conflicts, the requirements.txt file has been updated to resolve common issues:
- Removed deprecated `azure-ai-openai` package
- Updated `numpy` to `>=1.26.0`
- Updated `redis` to `>=4.2.0,<5.0.0`
- Updated `huggingface-hub` to `>=0.21.0`
- Updated `pydantic` to `>=2.5.2`

### 3. Environment Setup
Create a `.env` file in the `ai-backend` directory with the following variables:
```env
# Application Settings
DEBUG=True
HOST=0.0.0.0
PORT=8000
RELOAD=True
LOG_LEVEL=INFO

# Security
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Database
DATABASE_URL=sqlite:///./medoli.db

# Redis
REDIS_URL=redis://localhost:6379/0

# CORS
ALLOWED_ORIGINS=["http://localhost:3000", "http://localhost:8080"]
ALLOWED_HOSTS=["localhost", "127.0.0.1"]

# AI Provider API Keys (Optional for testing)
OPENAI_API_KEY=your-openai-key
ANTHROPIC_API_KEY=your-anthropic-key
GOOGLE_API_KEY=your-google-key
```

## Running the Application

### Method 1: Using the Launcher Script (Recommended)
```bash
python run.py
```

### Method 2: Using Uvicorn Directly
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Method 3: Using the Main Module
```bash
python -m app.main
```

## Testing the Application

### 1. Health Check
Test if the application is running:
```bash
# PowerShell
Invoke-RestMethod -Uri "http://localhost:8000/health" -Method GET

# Command Prompt
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "environment": "development",
  "timestamp": "2025-07-21T21:56:09.196123"
}
```

### 2. API Documentation
Access the interactive API documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 3. Root Endpoint
Test the root endpoint:
```bash
Invoke-RestMethod -Uri "http://localhost:8000/" -Method GET
```

### 4. API Endpoints
Test various API endpoints:

#### Authentication
```bash
# Register a new user
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/auth/register" -Method POST -ContentType "application/json" -Body '{"email":"test@example.com","password":"testpass123","full_name":"Test User"}'

# Login
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/auth/login" -Method POST -ContentType "application/json" -Body '{"email":"test@example.com","password":"testpass123"}'
```

#### Conversations
```bash
# Create a conversation
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/conversations/" -Method POST -ContentType "application/json" -Body '{"title":"Test Conversation","description":"Test conversation for medical analysis"}'

# Get conversations
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/conversations/" -Method GET
```

## Running Tests

### 1. Unit Tests
```bash
# Run all unit tests
pytest -m unit

# Run specific test file
pytest tests/unit/test_auth_service.py

# Run with verbose output
pytest -m unit -v

# Run with coverage
pytest -m unit --cov=app --cov-report=html
```

### 2. Integration Tests
```bash
# Run integration tests
pytest -m integration

# Run with specific markers
pytest -m "integration and not slow"
```

### 3. Performance Tests
```bash
# Run performance tests
pytest -m performance

# Run load tests
python -m locust -f tests/performance/locustfile.py
```

### 4. Security Tests
```bash
# Run security tests
pytest -m security

# Run vulnerability scans
python tests/security/vulnerability_scan.py
```

## Troubleshooting

### Common Issues

#### 1. Import Errors
**Problem**: `ModuleNotFoundError: No module named 'app'`
**Solution**: 
- Ensure you're in the `ai-backend` directory
- Use the launcher script: `python run.py`
- Or set PYTHONPATH: `set PYTHONPATH=%PYTHONPATH%;.`

#### 2. Dependency Conflicts
**Problem**: Package version conflicts during installation
**Solution**:
- Update requirements.txt with compatible versions
- Use virtual environment: `python -m venv venv && venv\Scripts\activate`
- Install packages one by one to identify conflicts

#### 3. Port Already in Use
**Problem**: `Address already in use`
**Solution**:
- Change port in run.py or .env file
- Kill existing process: `netstat -ano | findstr :8000` then `taskkill /PID <PID>`

#### 4. Redis Connection Issues
**Problem**: Redis connection failures
**Solution**:
- Install Redis server or use mock Redis (handled automatically in tests)
- Update REDIS_URL in .env file
- Check if Redis service is running

### Debug Mode
Enable debug mode for detailed error messages:
```bash
# Set environment variable
set DEBUG=True

# Or modify .env file
DEBUG=True
```

### Logging
Check application logs for detailed information:
- Logs are output to console by default
- Structured logging with JSON format
- Log level can be adjusted in .env file

## Development Workflow

### 1. Code Quality
```bash
# Format code
black app/ tests/

# Lint code
flake8 app/ tests/

# Type checking
mypy app/

# Run pre-commit hooks
pre-commit run --all-files
```

### 2. Database Migrations
```bash
# Create migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

### 3. API Testing
```bash
# Test specific endpoint
pytest tests/unit/test_endpoints.py::test_health_endpoint

# Test with authentication
pytest tests/integration/test_auth_flow.py
```

## Performance Monitoring

### 1. Response Times
Monitor API response times:
```bash
# Use built-in metrics
curl http://localhost:8000/metrics

# Custom performance test
python tests/performance/response_time_test.py
```

### 2. Memory Usage
Monitor application memory usage:
```bash
# Check process memory
tasklist /FI "IMAGENAME eq python.exe"

# Use performance profiler
python -m cProfile -o profile.stats run.py
```

### 3. Load Testing
```bash
# Install locust
pip install locust

# Run load test
locust -f tests/performance/locustfile.py --host=http://localhost:8000
```

## Security Considerations

### 1. API Keys
- Never commit API keys to version control
- Use environment variables for sensitive data
- Rotate keys regularly

### 2. Authentication
- Use strong passwords
- Implement rate limiting
- Enable HTTPS in production

### 3. Data Protection
- Encrypt sensitive data
- Implement proper access controls
- Follow HIPAA compliance guidelines

## Production Deployment

### 1. Environment Setup
```bash
# Set production environment
set ENVIRONMENT=production
set DEBUG=False

# Use production database
set DATABASE_URL=postgresql://user:pass@host:port/db

# Configure Redis
set REDIS_URL=redis://host:port/0
```

### 2. Process Management
```bash
# Use gunicorn for production
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker

# Or use systemd service
sudo systemctl enable medoli-ai
sudo systemctl start medoli-ai
```

### 3. Monitoring
- Set up application monitoring (Sentry, DataDog)
- Configure log aggregation
- Set up health checks
- Monitor system resources

## Support and Resources

### Documentation
- API Documentation: http://localhost:8000/docs
- Code Documentation: Check docstrings in source code
- Architecture Overview: See project README

### Community
- GitHub Issues: Report bugs and feature requests
- Discussions: Ask questions and share ideas
- Contributing: See CONTRIBUTING.md

### Emergency Contacts
- Technical Issues: Create GitHub issue
- Security Issues: Report privately to maintainers
- Performance Issues: Check monitoring dashboards

---

**Last Updated**: July 21, 2025
**Version**: 1.0.0
**Maintainer**: Medoli AI Team 