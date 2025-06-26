# 🐳 Medora AI - Docker Compose Setup

This guide will help you set up the complete Medora AI application using Docker Compose for a production-like environment.

## 📋 Prerequisites

- **Docker Desktop** installed and running
- **Docker Compose** (usually included with Docker Desktop)
- At least **4GB RAM** available for Docker
- **Git** for cloning the repository

## 🚀 Quick Start

### Option 1: Using the Startup Script (Recommended)

```bash
# Make the script executable
chmod +x start-docker.sh

# Run the startup script
./start-docker.sh
```

### Option 2: Manual Setup

```bash
# 1. Create necessary directories
mkdir -p ai-backend/uploads ai-backend/models backend/uploads

# 2. Start the development environment
docker-compose -f docker-compose.dev.yml up -d

# 3. Check service status
docker-compose -f docker-compose.dev.yml ps
```

## 🌐 Accessing Services

Once all services are running, you can access:

| Service | URL | Description |
|---------|-----|-------------|
| **Web Application** | http://localhost:3000 | React frontend |
| **AI Backend API** | http://localhost:8000 | Python/Flask API |
| **PostgreSQL** | localhost:5432 | Database |
| **Redis** | localhost:6379 | Cache |

## 🔑 Default Credentials

- **Email**: `demo@medora.ai`
- **Password**: `demo123`

## 📊 Monitoring (Full Setup)

For the complete production setup with monitoring:

```bash
# Start all services including monitoring
docker-compose up -d

# Access monitoring tools
# Grafana: http://localhost:3001 (admin/admin)
# Prometheus: http://localhost:9090
```

## 🛠️ Development Commands

### View Logs
```bash
# All services
docker-compose -f docker-compose.dev.yml logs -f

# Specific service
docker-compose -f docker-compose.dev.yml logs -f ai-backend
```

### Stop Services
```bash
# Stop all services
docker-compose -f docker-compose.dev.yml down

# Stop and remove volumes (WARNING: This will delete all data)
docker-compose -f docker-compose.dev.yml down -v
```

### Rebuild Services
```bash
# Rebuild all services
docker-compose -f docker-compose.dev.yml build

# Rebuild specific service
docker-compose -f docker-compose.dev.yml build ai-backend
```

### Access Container Shell
```bash
# Access AI backend container
docker exec -it medora-ai-backend /bin/bash

# Access database
docker exec -it medora-postgres psql -U postgres -d medora
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# AI Service API Keys (Optional)
OPENAI_API_KEY=your-openai-api-key-here
ANTHROPIC_API_KEY=your-anthropic-api-key-here

# Security Keys
JWT_SECRET_KEY=your-super-secret-jwt-key-change-this-in-production
ENCRYPTION_KEY=your-32-character-encryption-key

# Database
POSTGRES_PASSWORD=medora_password
```

### Service Configuration

- **AI Backend**: Configured via environment variables in `docker-compose.dev.yml`
- **Database**: PostgreSQL with persistent storage
- **Cache**: Redis for session and data caching
- **Webapp**: React app served via Nginx

## 🐛 Troubleshooting

### Common Issues

#### 1. Port Already in Use
```bash
# Check what's using the port
netstat -tulpn | grep :3000

# Kill the process or change ports in docker-compose.dev.yml
```

#### 2. Docker Out of Memory
```bash
# Increase Docker memory limit in Docker Desktop settings
# Recommended: 4GB minimum, 8GB preferred
```

#### 3. Services Not Starting
```bash
# Check logs
docker-compose -f docker-compose.dev.yml logs

# Restart services
docker-compose -f docker-compose.dev.yml restart
```

#### 4. Database Connection Issues
```bash
# Check if PostgreSQL is running
docker-compose -f docker-compose.dev.yml ps postgres

# Reset database (WARNING: This will delete all data)
docker-compose -f docker-compose.dev.yml down -v
docker-compose -f docker-compose.dev.yml up -d
```

### Health Checks

All services include health checks. Check status:

```bash
docker-compose -f docker-compose.dev.yml ps
```

### Performance Optimization

For better performance:

1. **Increase Docker resources** in Docker Desktop settings
2. **Use SSD storage** for Docker volumes
3. **Allocate more memory** to containers if needed

## 📁 Project Structure

```
medora-ai/
├── docker-compose.yml          # Full production setup
├── docker-compose.dev.yml      # Development setup
├── start-docker.sh            # Startup script
├── docker.env                 # Environment variables
├── ai-backend/
│   ├── Dockerfile             # AI backend container
│   └── server.py              # Flask server
├── webapp/
│   ├── Dockerfile             # Webapp container
│   └── nginx.conf             # Nginx configuration
├── backend/
│   └── Dockerfile             # Kotlin backend container
└── monitoring/
    └── prometheus.yml         # Prometheus configuration
```

## 🔒 Security Notes

- Change default passwords in production
- Use strong JWT secrets
- Enable HTTPS in production
- Regularly update Docker images
- Monitor container logs for security issues

## 📈 Scaling

To scale services:

```bash
# Scale AI backend to 3 instances
docker-compose -f docker-compose.dev.yml up -d --scale ai-backend=3
```

## 🆘 Support

If you encounter issues:

1. Check the logs: `docker-compose -f docker-compose.dev.yml logs`
2. Verify Docker is running: `docker info`
3. Check system resources
4. Review this troubleshooting guide

## 🎯 Next Steps

After successful setup:

1. **Explore the API**: Visit http://localhost:8000/docs
2. **Test the Webapp**: Login at http://localhost:3000
3. **Monitor Performance**: Check Grafana dashboards
4. **Customize Configuration**: Modify environment variables
5. **Deploy to Production**: Use the full `docker-compose.yml` 