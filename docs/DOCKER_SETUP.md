# Medoli AI Docker Setup

This document provides comprehensive instructions for setting up and running the Medoli AI platform using Docker.

## 🚀 Quick Start

### Prerequisites

- **Docker Desktop** (Windows/Mac) or **Docker Engine** (Linux)
- **Docker Compose** (included with Docker Desktop)
- **Git** for cloning the repository
- **curl** for health checks (usually pre-installed)

### System Requirements

- **RAM**: Minimum 4GB, Recommended 8GB+
- **CPU**: 2+ cores
- **Storage**: 10GB+ free space
- **OS**: Windows 10+, macOS 10.14+, or Linux

## 📦 Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd medoli-ai
```

### 2. Configure Environment

Copy the example configuration file:

```bash
cp ai-backend/config.env.example ai-backend/config.env
```

Edit `ai-backend/config.env` and add your API keys:

```env
# Required API Keys
OPENAI_API_KEY=your-openai-api-key
ANTHROPIC_API_KEY=your-anthropic-api-key
GOOGLE_API_KEY=your-google-ai-api-key

# Optional API Keys
AZURE_OPENAI_API_KEY=your_azure_openai_api_key_here
AZURE_OPENAI_ENDPOINT=your_azure_openai_endpoint_here
COHERE_API_KEY=your_cohere_api_key_here
MISTRAL_API_KEY=your_mistral_api_key_here

# Security (Change these in production!)
JWT_SECRET_KEY=your-super-secret-jwt-key-change-this-in-production
ENCRYPTION_KEY=your-32-character-encryption-key-here
```

### 3. Start the Platform

#### Windows
```cmd
start-docker.bat
```

#### Linux/macOS
```bash
chmod +x start-docker.sh
./start-docker.sh
```

#### Manual Start
```bash
docker-compose up -d
```

## 🌐 Service URLs

Once started, the following services will be available:

| Service | URL | Description |
|---------|-----|-------------|
| Web Application | http://localhost | Main user interface |
| AI Backend API | http://localhost:8000 | Python/FastAPI backend |
| Kotlin Backend | http://localhost:8080 | Spring Boot backend |
| Grafana | http://localhost:3001 | Monitoring dashboard (admin/admin) |
| Prometheus | http://localhost:9090 | Metrics collection |
| PostgreSQL | localhost:5432 | Database |
| Redis | localhost:6379 | Cache |

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Nginx (80)    │    │   Grafana       │    │   Prometheus    │
│   (Reverse      │    │   (3001)        │    │   (9090)        │
│    Proxy)       │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Webapp        │    │   PostgreSQL    │    │   Redis         │
│   (3000)        │    │   (5432)        │    │   (6379)        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   AI Backend    │    │   Kotlin        │    │   Fluentd       │
│   (8000)        │    │   Backend       │    │   (Logs)        │
│                 │    │   (8080)        │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🔧 Configuration

### Environment Variables

Key environment variables can be set in `ai-backend/config.env`:

#### AI Provider Configuration
- `OPENAI_API_KEY`: OpenAI API key
- `ANTHROPIC_API_KEY`: Anthropic Claude API key
- `GOOGLE_API_KEY`: Google AI API key
- `AZURE_OPENAI_API_KEY`: Azure OpenAI API key
- `AZURE_OPENAI_ENDPOINT`: Azure OpenAI endpoint
- `COHERE_API_KEY`: Cohere API key
- `MISTRAL_API_KEY`: Mistral AI API key

#### Security Configuration
- `JWT_SECRET_KEY`: JWT signing key
- `ENCRYPTION_KEY`: 32-character encryption key
- `MFA_ENABLED`: Enable multi-factor authentication
- `RBAC_ENABLED`: Enable role-based access control

#### Database Configuration
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string

### Docker Compose Configuration

The `docker-compose.yml` file includes:

- **Resource Limits**: CPU and memory limits for each service
- **Health Checks**: Automatic health monitoring
- **Security**: Non-root users and security options
- **Volumes**: Persistent data storage
- **Networks**: Isolated network communication

## 📊 Monitoring

### Grafana Dashboards

Access Grafana at http://localhost:3001 (admin/admin) to view:

- **System Metrics**: CPU, memory, disk usage
- **Application Metrics**: Request rates, response times
- **Database Metrics**: Connection pools, query performance
- **Custom Dashboards**: AI model performance, user activity

### Prometheus Metrics

Prometheus collects metrics from:

- **AI Backend**: `/metrics` endpoint
- **Kotlin Backend**: `/actuator/prometheus` endpoint
- **Nginx**: Status metrics
- **PostgreSQL**: Database metrics
- **Redis**: Cache metrics

### Log Aggregation

Fluentd collects logs from all services and forwards them to:

- **Elasticsearch** (if configured)
- **Local files** for debugging
- **Error tracking** for alerts

## 🛠️ Management Commands

### Start Services
```bash
docker-compose up -d
```

### Stop Services
```bash
docker-compose down
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f ai-backend
docker-compose logs -f kotlin-backend
docker-compose logs -f webapp
```

### Restart Services
```bash
# All services
docker-compose restart

# Specific service
docker-compose restart ai-backend
```

### Access Service Shell
```bash
# AI Backend
docker-compose exec ai-backend sh

# Kotlin Backend
docker-compose exec kotlin-backend sh

# Database
docker-compose exec postgres psql -U postgres -d medora
```

### Update and Rebuild
```bash
# Pull latest changes
git pull

# Rebuild and restart
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

## 🔍 Troubleshooting

### Common Issues

#### 1. Port Already in Use
```bash
# Check what's using the port
netstat -tulpn | grep :8000

# Kill the process or change the port in docker-compose.yml
```

#### 2. Database Connection Issues
```bash
# Check database status
docker-compose exec postgres pg_isready -U postgres -d medora

# View database logs
docker-compose logs postgres
```

#### 3. Memory Issues
```bash
# Check resource usage
docker stats

# Increase memory limits in docker-compose.yml
```

#### 4. API Key Issues
```bash
# Check environment variables
docker-compose exec ai-backend env | grep API_KEY

# Verify config.env file
cat ai-backend/config.env
```

### Health Checks

All services include health checks. Check status with:

```bash
docker-compose ps
```

### Debug Mode

Enable debug logging by setting in `ai-backend/config.env`:

```env
DEBUG=true
LOG_LEVEL=DEBUG
```

### Performance Tuning

#### For Production

1. **Increase Resources**:
   ```yaml
   deploy:
     resources:
       limits:
         memory: 4G
         cpus: '4.0'
   ```

2. **Enable SSL**:
   - Add SSL certificates to `nginx/ssl/`
   - Update nginx configuration

3. **Database Optimization**:
   ```yaml
   environment:
     POSTGRES_SHARED_BUFFERS: 256MB
     POSTGRES_EFFECTIVE_CACHE_SIZE: 1GB
   ```

4. **Redis Optimization**:
   ```yaml
   command: redis-server --maxmemory 1gb --maxmemory-policy allkeys-lru
   ```

## 🔒 Security

### Production Security Checklist

- [ ] Change default passwords
- [ ] Use strong JWT secret
- [ ] Enable SSL/TLS
- [ ] Configure firewall rules
- [ ] Enable MFA
- [ ] Set up RBAC
- [ ] Configure audit logging
- [ ] Regular security updates

### Security Headers

Nginx is configured with security headers:

- `X-Frame-Options: SAMEORIGIN`
- `X-Content-Type-Options: nosniff`
- `X-XSS-Protection: 1; mode=block`
- `Strict-Transport-Security: max-age=31536000`

## 📈 Scaling

### Horizontal Scaling

Scale services independently:

```bash
# Scale AI backend
docker-compose up -d --scale ai-backend=3

# Scale Kotlin backend
docker-compose up -d --scale kotlin-backend=2
```

### Load Balancing

Nginx automatically load balances between multiple instances.

## 🧪 Testing

### Health Check Endpoints

- AI Backend: `http://localhost:8000/health`
- Kotlin Backend: `http://localhost:8080/actuator/health`
- Webapp: `http://localhost:3000`
- Nginx: `http://localhost/health`

### API Testing

```bash
# Test AI Backend
curl http://localhost:8000/health

# Test Kotlin Backend
curl http://localhost:8080/actuator/health

# Test with authentication
curl -H "Authorization: Bearer <token>" http://localhost:8000/api/v1/chat
```

## 📚 Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Spring Boot Documentation](https://spring.io/projects/spring-boot)
- [Grafana Documentation](https://grafana.com/docs/)
- [Prometheus Documentation](https://prometheus.io/docs/)

## 🤝 Support

For issues and questions:

1. Check the troubleshooting section above
2. Review service logs: `docker-compose logs <service-name>`
3. Check health status: `docker-compose ps`
4. Verify configuration files
5. Create an issue in the repository

---

**Note**: This setup is designed for development and testing. For production deployment, additional security, monitoring, and scaling considerations should be implemented. 