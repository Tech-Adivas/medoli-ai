# Medoli AI - Complete Deployment Guide

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Development Setup](#local-development-setup)
3. [Docker Deployment](#docker-deployment)
4. [Kubernetes Deployment](#kubernetes-deployment)
5. [Cloud Deployment](#cloud-deployment)
6. [Production Configuration](#production-configuration)
7. [Monitoring & Logging](#monitoring--logging)
8. [Security Hardening](#security-hardening)
9. [Scaling Strategies](#scaling-strategies)
10. [Backup & Recovery](#backup--recovery)

## Prerequisites

### System Requirements

**Minimum Requirements:**
- CPU: 4 cores
- RAM: 8GB
- Storage: 50GB SSD
- OS: Ubuntu 20.04+, CentOS 8+, or macOS 10.15+

**Recommended Requirements:**
- CPU: 8+ cores
- RAM: 16GB+
- Storage: 100GB+ NVMe SSD
- GPU: NVIDIA RTX 3080+ (for medical imaging)

### Software Dependencies

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install -y python3.9 python3.9-pip python3.9-venv
sudo apt install -y postgresql-13 redis-server
sudo apt install -y nginx certbot python3-certbot-nginx
sudo apt install -y docker.io docker-compose

# CentOS/RHEL
sudo yum install -y python3.9 python3.9-pip
sudo yum install -y postgresql13-server redis
sudo yum install -y nginx certbot python3-certbot-nginx
sudo yum install -y docker docker-compose

# macOS
brew install python@3.9 postgresql@13 redis nginx
brew install --cask docker
```

### Python Dependencies

```bash
# Create virtual environment
python3.9 -m venv medoli_env
source medoli_env/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install -r requirements-dev.txt
```

## Local Development Setup

### 1. Environment Configuration

```bash
# Copy environment template
cp config.env.example config.env

# Edit configuration
nano config.env
```

**Key Configuration Variables:**
```env
# AI Service API Keys
OPENAI_API_KEY=your_openai_key
ANTHROPIC_API_KEY=your_anthropic_key
GOOGLE_API_KEY=your_google_key
COHERE_API_KEY=your_cohere_key
MISTRAL_API_KEY=your_mistral_key

# Database Configuration
DATABASE_URL=postgresql://postgres:password@localhost:5432/medoli
REDIS_URL=redis://localhost:6379

# Security Configuration
JWT_SECRET_KEY=your-super-secret-jwt-key
ENCRYPTION_KEY=your-32-character-encryption-key

# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=true
ENVIRONMENT=development
```

### 2. Database Setup

```bash
# Start PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Create database and user
sudo -u postgres psql
CREATE DATABASE medoli;
CREATE USER medoli_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE medoli TO medoli_user;
\q

# Run migrations
python scripts/init_db.py
python scripts/run_migrations.py
```

### 3. Redis Setup

```bash
# Start Redis
sudo systemctl start redis
sudo systemctl enable redis

# Test Redis connection
redis-cli ping
```

### 4. Start Development Server

```bash
# Start MCP server
python mcp_server.py &

# Start main application
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Or use the startup script
python main.py
```

### 5. Verify Installation

```bash
# Health check
curl http://localhost:8000/health

# MCP health check
curl http://localhost:8000/mcp/health

# API documentation
open http://localhost:8000/docs
```

## Docker Deployment

### 1. Dockerfile

```dockerfile
# Use Python 3.9 slim image
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 medoli && chown -R medoli:medoli /app
USER medoli

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Start application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 2. Docker Compose

```yaml
version: '3.8'

services:
  medoli-ai:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://medoli_user:password@db:5432/medoli
      - REDIS_URL=redis://redis:6379
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - GOOGLE_API_KEY=${GOOGLE_API_KEY}
      - COHERE_API_KEY=${COHERE_API_KEY}
      - MISTRAL_API_KEY=${MISTRAL_API_KEY}
      - JWT_SECRET_KEY=${JWT_SECRET_KEY}
      - ENCRYPTION_KEY=${ENCRYPTION_KEY}
    depends_on:
      - db
      - redis
    volumes:
      - ./logs:/app/logs
      - ./uploads:/app/uploads
    restart: unless-stopped
    networks:
      - medoli-network

  mcp-server:
    build: .
    command: python mcp_server.py
    environment:
      - DATABASE_URL=postgresql://medoli_user:password@db:5432/medoli
      - REDIS_URL=redis://redis:6379
    depends_on:
      - db
      - redis
    volumes:
      - ./logs:/app/logs
    restart: unless-stopped
    networks:
      - medoli-network

  db:
    image: postgres:13
    environment:
      POSTGRES_DB: medoli
      POSTGRES_USER: medoli_user
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./scripts/init.sql:/docker-entrypoint-initdb.d/init.sql
    ports:
      - "5432:5432"
    restart: unless-stopped
    networks:
      - medoli-network

  redis:
    image: redis:6-alpine
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    ports:
      - "6379:6379"
    restart: unless-stopped
    networks:
      - medoli-network

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./nginx/ssl:/etc/nginx/ssl
      - ./logs/nginx:/var/log/nginx
    depends_on:
      - medoli-ai
    restart: unless-stopped
    networks:
      - medoli-network

volumes:
  postgres_data:
  redis_data:

networks:
  medoli-network:
    driver: bridge
```

### 3. Nginx Configuration

```nginx
# nginx/nginx.conf
events {
    worker_connections 1024;
}

http {
    upstream medoli_backend {
        server medoli-ai:8000;
    }

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    limit_req_zone $binary_remote_addr zone=ai_processing:10m rate=2r/s;

    server {
        listen 80;
        server_name your-domain.com;
        return 301 https://$server_name$request_uri;
    }

    server {
        listen 443 ssl http2;
        server_name your-domain.com;

        ssl_certificate /etc/nginx/ssl/cert.pem;
        ssl_certificate_key /etc/nginx/ssl/key.pem;
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
        ssl_prefer_server_ciphers off;

        # Security headers
        add_header X-Frame-Options DENY;
        add_header X-Content-Type-Options nosniff;
        add_header X-XSS-Protection "1; mode=block";
        add_header Strict-Transport-Security "max-age=31536000; includeSubDomains";

        # API endpoints
        location /api/ {
            limit_req zone=api burst=20 nodelay;
            proxy_pass http://medoli_backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # AI processing endpoints
        location /mcp/ {
            limit_req zone=ai_processing burst=5 nodelay;
            proxy_pass http://medoli_backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Medical imaging endpoints
        location /imaging/ {
            limit_req zone=ai_processing burst=3 nodelay;
            client_max_body_size 100M;
            proxy_pass http://medoli_backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Static files
        location /static/ {
            alias /app/static/;
            expires 1y;
            add_header Cache-Control "public, immutable";
        }

        # Health check
        location /health {
            proxy_pass http://medoli_backend;
        }
    }
}
```

### 4. Deployment Commands

```bash
# Build and start services
docker-compose up -d

# View logs
docker-compose logs -f medoli-ai

# Scale services
docker-compose up -d --scale medoli-ai=3

# Update application
docker-compose pull
docker-compose up -d

# Backup database
docker-compose exec db pg_dump -U medoli_user medoli > backup.sql
```

## Kubernetes Deployment

### 1. Namespace and ConfigMap

```yaml
# k8s/namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: medoli-ai
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: medoli-config
  namespace: medoli-ai
data:
  DATABASE_URL: "postgresql://medoli_user:password@medoli-db:5432/medoli"
  REDIS_URL: "redis://medoli-redis:6379"
  HOST: "0.0.0.0"
  PORT: "8000"
  DEBUG: "false"
  ENVIRONMENT: "production"
```

### 2. Secrets

```yaml
# k8s/secrets.yaml
apiVersion: v1
kind: Secret
metadata:
  name: medoli-secrets
  namespace: medoli-ai
type: Opaque
data:
  OPENAI_API_KEY: <base64-encoded-key>
  ANTHROPIC_API_KEY: <base64-encoded-key>
  GOOGLE_API_KEY: <base64-encoded-key>
  COHERE_API_KEY: <base64-encoded-key>
  MISTRAL_API_KEY: <base64-encoded-key>
  JWT_SECRET_KEY: <base64-encoded-key>
  ENCRYPTION_KEY: <base64-encoded-key>
```

### 3. Deployment

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: medoli-ai
  namespace: medoli-ai
spec:
  replicas: 3
  selector:
    matchLabels:
      app: medoli-ai
  template:
    metadata:
      labels:
        app: medoli-ai
    spec:
      containers:
      - name: medoli-ai
        image: medoli/ai:latest
        ports:
        - containerPort: 8000
        envFrom:
        - configMapRef:
            name: medoli-config
        - secretRef:
            name: medoli-secrets
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
        volumeMounts:
        - name: logs
          mountPath: /app/logs
        - name: uploads
          mountPath: /app/uploads
      volumes:
      - name: logs
        emptyDir: {}
      - name: uploads
        persistentVolumeClaim:
          claimName: medoli-uploads-pvc
```

### 4. Service

```yaml
# k8s/service.yaml
apiVersion: v1
kind: Service
metadata:
  name: medoli-ai-service
  namespace: medoli-ai
spec:
  selector:
    app: medoli-ai
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: ClusterIP
```

### 5. Ingress

```yaml
# k8s/ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: medoli-ingress
  namespace: medoli-ai
  annotations:
    kubernetes.io/ingress.class: nginx
    cert-manager.io/cluster-issuer: letsencrypt-prod
    nginx.ingress.kubernetes.io/rate-limit: "10"
    nginx.ingress.kubernetes.io/rate-limit-window: "1m"
spec:
  tls:
  - hosts:
    - api.medoli.ai
    secretName: medoli-tls
  rules:
  - host: api.medoli.ai
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: medoli-ai-service
            port:
              number: 80
```

### 6. Horizontal Pod Autoscaler

```yaml
# k8s/hpa.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: medoli-hpa
  namespace: medoli-ai
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: medoli-ai
  minReplicas: 3
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

### 7. Deployment Commands

```bash
# Apply configurations
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/secrets.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml
kubectl apply -f k8s/hpa.yaml

# Check deployment status
kubectl get pods -n medoli-ai
kubectl get services -n medoli-ai
kubectl get ingress -n medoli-ai

# View logs
kubectl logs -f deployment/medoli-ai -n medoli-ai

# Scale deployment
kubectl scale deployment medoli-ai --replicas=5 -n medoli-ai
```

## Cloud Deployment

### AWS ECS Deployment

#### 1. ECR Repository

```bash
# Create ECR repository
aws ecr create-repository --repository-name medoli-ai

# Get login token
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 123456789.dkr.ecr.us-east-1.amazonaws.com

# Build and push image
docker build -t medoli-ai .
docker tag medoli-ai:latest 123456789.dkr.ecr.us-east-1.amazonaws.com/medoli-ai:latest
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/medoli-ai:latest
```

#### 2. ECS Task Definition

```json
{
  "family": "medoli-ai",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "executionRoleArn": "arn:aws:iam::123456789:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::123456789:role/medoli-task-role",
  "containerDefinitions": [
    {
      "name": "medoli-ai",
      "image": "123456789.dkr.ecr.us-east-1.amazonaws.com/medoli-ai:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "ENVIRONMENT",
          "value": "production"
        }
      ],
      "secrets": [
        {
          "name": "OPENAI_API_KEY",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:123456789:secret:medoli/openai-api-key"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/medoli-ai",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      },
      "healthCheck": {
        "command": ["CMD-SHELL", "curl -f http://localhost:8000/health || exit 1"],
        "interval": 30,
        "timeout": 5,
        "retries": 3,
        "startPeriod": 60
      }
    }
  ]
}
```

#### 3. ECS Service

```bash
# Create ECS service
aws ecs create-service \
  --cluster medoli-cluster \
  --service-name medoli-service \
  --task-definition medoli-ai:1 \
  --desired-count 3 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-12345,subnet-67890],securityGroups=[sg-12345],assignPublicIp=ENABLED}" \
  --load-balancers "targetGroupArn=arn:aws:elasticloadbalancing:us-east-1:123456789:targetgroup/medoli-tg,containerName=medoli-ai,containerPort=8000"
```

### Google Cloud Run

#### 1. Build and Deploy

```bash
# Build container
gcloud builds submit --tag gcr.io/PROJECT_ID/medoli-ai

# Deploy to Cloud Run
gcloud run deploy medoli-ai \
  --image gcr.io/PROJECT_ID/medoli-ai \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 1Gi \
  --cpu 1 \
  --max-instances 10 \
  --set-env-vars ENVIRONMENT=production \
  --set-secrets OPENAI_API_KEY=openai-api-key:latest
```

#### 2. Cloud Run Service Configuration

```yaml
# cloud-run-service.yaml
apiVersion: serving.knative.dev/v1
kind: Service
metadata:
  name: medoli-ai
spec:
  template:
    metadata:
      annotations:
        autoscaling.knative.dev/minScale: "3"
        autoscaling.knative.dev/maxScale: "10"
    spec:
      containerConcurrency: 80
      timeoutSeconds: 300
      containers:
      - image: gcr.io/PROJECT_ID/medoli-ai
        ports:
        - containerPort: 8000
        env:
        - name: ENVIRONMENT
          value: "production"
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: openai-api-key
              key: latest
        resources:
          limits:
            cpu: "1"
            memory: "1Gi"
```

### Azure Container Instances

#### 1. Deploy to ACI

```bash
# Create resource group
az group create --name medoli-rg --location eastus

# Create container instance
az container create \
  --resource-group medoli-rg \
  --name medoli-ai \
  --image medoli/ai:latest \
  --dns-name-label medoli-ai \
  --ports 8000 \
  --environment-variables ENVIRONMENT=production \
  --secrets OPENAI_API_KEY=your-openai-key \
  --cpu 1 \
  --memory 1
```

## Production Configuration

### 1. Environment Variables

```env
# Production Configuration
ENVIRONMENT=production
DEBUG=false
LOG_LEVEL=INFO

# Security
JWT_SECRET_KEY=your-super-secret-jwt-key-change-this-in-production
ENCRYPTION_KEY=your-32-character-encryption-key-here
MFA_ENABLED=true
RBAC_ENABLED=true

# Performance
WORKERS=4
MAX_CONNECTIONS=1000
TIMEOUT=30

# Monitoring
SENTRY_DSN=your-sentry-dsn
PROMETHEUS_ENABLED=true
```

### 2. Database Optimization

```sql
-- Create indexes for performance
CREATE INDEX CONCURRENTLY idx_patient_records ON medical_records(patient_id, timestamp);
CREATE INDEX CONCURRENTLY idx_provider_records ON medical_records(provider_id, timestamp);
CREATE INDEX CONCURRENTLY idx_record_type ON medical_records(record_type, timestamp);

-- Partition tables for large datasets
CREATE TABLE medical_records_2024 PARTITION OF medical_records
FOR VALUES FROM ('2024-01-01') TO ('2025-01-01');

-- Optimize PostgreSQL settings
ALTER SYSTEM SET shared_buffers = '256MB';
ALTER SYSTEM SET effective_cache_size = '1GB';
ALTER SYSTEM SET maintenance_work_mem = '64MB';
ALTER SYSTEM SET checkpoint_completion_target = 0.9;
ALTER SYSTEM SET wal_buffers = '16MB';
ALTER SYSTEM SET default_statistics_target = 100;
```

### 3. Redis Configuration

```conf
# redis.conf
maxmemory 512mb
maxmemory-policy allkeys-lru
save 900 1
save 300 10
save 60 10000
appendonly yes
appendfsync everysec
```

## Monitoring & Logging

### 1. Prometheus Configuration

```yaml
# prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'medoli-ai'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: '/metrics'
    scrape_interval: 5s
```

### 2. Grafana Dashboard

```json
{
  "dashboard": {
    "title": "Medoli AI Metrics",
    "panels": [
      {
        "title": "Request Rate",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(http_requests_total[5m])",
            "legendFormat": "{{method}} {{endpoint}}"
          }
        ]
      },
      {
        "title": "Response Time",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))",
            "legendFormat": "95th percentile"
          }
        ]
      }
    ]
  }
}
```

### 3. Logging Configuration

```python
# logging_config.py
import logging.config

LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'json': {
            'format': '{"timestamp": "%(asctime)s", "level": "%(levelname)s", "message": "%(message)s"}',
            'datefmt': '%Y-%m-%dT%H:%M:%SZ'
        }
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'json'
        },
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': 'logs/medoli.log',
            'maxBytes': 10485760,  # 10MB
            'backupCount': 5,
            'formatter': 'json'
        }
    },
    'loggers': {
        'medoli': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False
        }
    }
}

logging.config.dictConfig(LOGGING_CONFIG)
```

## Security Hardening

### 1. Network Security

```bash
# Firewall configuration (UFW)
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow ssh
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable

# iptables rules
sudo iptables -A INPUT -p tcp --dport 22 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 80 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 443 -j ACCEPT
sudo iptables -A INPUT -j DROP
```

### 2. SSL/TLS Configuration

```bash
# Generate SSL certificate with Let's Encrypt
sudo certbot --nginx -d api.medoli.ai

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

### 3. Security Headers

```nginx
# Security headers in nginx
add_header X-Frame-Options DENY;
add_header X-Content-Type-Options nosniff;
add_header X-XSS-Protection "1; mode=block";
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains";
add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';";
add_header Referrer-Policy "strict-origin-when-cross-origin";
```

## Scaling Strategies

### 1. Horizontal Scaling

```yaml
# Horizontal Pod Autoscaler
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: medoli-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: medoli-ai
  minReplicas: 3
  maxReplicas: 20
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
  - type: Object
    object:
      metric:
        name: requests-per-second
      describedObject:
        apiVersion: networking.k8s.io/v1
        kind: Ingress
        name: medoli-ingress
      target:
        type: Value
        value: 100
```

### 2. Database Scaling

```yaml
# PostgreSQL cluster with read replicas
apiVersion: postgresql.cnpg.io/v1
kind: Cluster
metadata:
  name: medoli-postgresql
spec:
  instances: 3
  postgresql:
    parameters:
      max_connections: "200"
      shared_buffers: "256MB"
      effective_cache_size: "1GB"
  bootstrap:
    initdb:
      database: medoli
      owner: medoli_user
  storage:
    size: 100Gi
```

### 3. Caching Strategy

```python
# Redis caching configuration
CACHE_CONFIG = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://localhost:6379/1',
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        },
        'TIMEOUT': 3600,  # 1 hour
        'KEY_PREFIX': 'medoli'
    },
    'session': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://localhost:6379/2',
        'TIMEOUT': 86400,  # 24 hours
    }
}
```

## Backup & Recovery

### 1. Database Backup

```bash
#!/bin/bash
# backup.sh

# Create backup directory
BACKUP_DIR="/backups/$(date +%Y%m%d)"
mkdir -p $BACKUP_DIR

# Backup PostgreSQL
pg_dump -h localhost -U medoli_user -d medoli | gzip > $BACKUP_DIR/database.sql.gz

# Backup Redis
redis-cli BGSAVE
cp /var/lib/redis/dump.rdb $BACKUP_DIR/redis.rdb

# Backup application data
tar -czf $BACKUP_DIR/uploads.tar.gz /app/uploads/

# Upload to S3
aws s3 sync $BACKUP_DIR s3://medoli-backups/

# Clean up old backups (keep 30 days)
find /backups -type d -mtime +30 -exec rm -rf {} \;
```

### 2. Disaster Recovery

```bash
#!/bin/bash
# restore.sh

# Download latest backup
aws s3 sync s3://medoli-backups/$(date +%Y%m%d) /restore/

# Restore PostgreSQL
gunzip -c /restore/database.sql.gz | psql -h localhost -U medoli_user -d medoli

# Restore Redis
cp /restore/redis.rdb /var/lib/redis/
systemctl restart redis

# Restore application data
tar -xzf /restore/uploads.tar.gz -C /
```

### 3. Monitoring Backup Health

```python
# backup_monitor.py
import boto3
import datetime

def check_backup_health():
    s3 = boto3.client('s3')
    
    # Check if backup exists for today
    today = datetime.date.today().strftime('%Y%m%d')
    response = s3.list_objects_v2(
        Bucket='medoli-backups',
        Prefix=today
    )
    
    if 'Contents' not in response:
        # Send alert
        send_alert("Backup failed for today")
        return False
    
    return True
```

This deployment guide covers all aspects of deploying Medoli AI in various environments, from local development to production cloud deployments with proper security, monitoring, and scaling configurations. 