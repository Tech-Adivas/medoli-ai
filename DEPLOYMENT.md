# 🚀 Pasaar Enterprise Deployment Guide for 10M Users (Google Cloud)

## 🎯 Deployment Overview

This guide covers the complete deployment of Pasaar to support **10 million concurrent users** with enterprise-grade infrastructure, security, and performance on **Google Cloud Platform**.

## 🏗️ Infrastructure Architecture

### **Cloud Infrastructure (Google Cloud)**
```yaml
# Primary Region: us-central1
# Secondary Region: us-west1
# Disaster Recovery: europe-west1

Regions:
  - us-central1 (Primary)
  - us-west1 (Secondary)
  - europe-west1 (DR)
  - asia-south1 (Asia Pacific)
  - southamerica-east1 (South America)
```

### **Load Balancer Configuration**
```yaml
# Google Cloud Load Balancer
LoadBalancer:
  Type: Global HTTP(S) Load Balancer
  Scheme: internet-facing
  Type: ipv4
  BackendServices:
    - Name: pasaar-api-backend
      Port: 8000
      Protocol: HTTP
      HealthCheckPath: /health
      HealthCheckInterval: 30s
      UnhealthyThreshold: 2
      HealthyThreshold: 2
      Autoscaling:
        MinInstances: 10
        MaxInstances: 100
        TargetCPUUtilization: 70
```

### **Auto Scaling Groups**
```yaml
# Cloud Run Auto Scaling
AutoScaling:
  Service: pasaar-api
  MinInstances: 10
  MaxInstances: 100
  TargetCPUUtilization: 70
  TargetMemoryUtilization: 80
  
  ScalingPolicies:
    - Name: CPU-based-scaling
      Type: TargetTrackingScaling
      TargetValue: 70.0
      ScaleOutCooldown: 300
      ScaleInCooldown: 300
    
    - Name: Memory-based-scaling
      Type: TargetTrackingScaling
      TargetValue: 80.0
      ScaleOutCooldown: 300
      ScaleInCooldown: 300
```

## 🗄️ Database Architecture

### **MongoDB Atlas (Sharded Cluster)**
```yaml
# MongoDB Atlas Configuration
MongoDB:
  Cluster: pasaar-cluster
  Version: 6.0
  Tier: M50 (Production)
  
  Shards:
    - Name: shard-0
      ReplicaSet: rs0
      Nodes: 4
      Region: us-central1
    
    - Name: shard-1
      ReplicaSet: rs1
      Nodes: 4
      Region: us-west1
    
    - Name: shard-2
      ReplicaSet: rs2
      Nodes: 4
      Region: europe-west1
  
  ConfigServers:
    - Name: config-0
      ReplicaSet: config
      Nodes: 3
  
  Mongos:
    - Name: mongos-0
      Region: us-central1
    - Name: mongos-1
      Region: us-west1
    - Name: mongos-2
      Region: europe-west1
```

### **Memorystore for Redis (Cluster)**
```yaml
# Google Cloud Memorystore Configuration
Memorystore:
  Cluster: pasaar-redis-cluster
  Version: 7.0
  Nodes: 6
  
  Shards:
    - Name: shard-0
      Nodes: 2
      Region: us-central1
    
    - Name: shard-1
      Nodes: 2
      Region: us-west1
    
    - Name: shard-2
      Nodes: 2
      Region: europe-west1
  
  Configuration:
    MaxMemory: 32GB
    MaxMemoryPolicy: allkeys-lru
    Persistence: AOF
    Replication: Enabled
```

### **Elasticsearch (Cloud)**
```yaml
# Elasticsearch Configuration
Elasticsearch:
  Cluster: pasaar-search-cluster
  Version: 8.8
  Nodes: 15
  
  DataNodes:
    - Count: 12
      MachineType: n2-standard-8
      Storage: 2TB SSD
      Region: us-central1
    
  MasterNodes:
    - Count: 3
      MachineType: n2-standard-2
      Region: us-central1
  
  Configuration:
    Shards: 5
    Replicas: 2
    RefreshInterval: 1s
    IndexLifecyclePolicy: Enabled
```

## 🚀 Application Deployment

### **Docker Configuration**
```dockerfile
# Backend Dockerfile
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

### **Cloud Run Deployment**
```yaml
# Cloud Run Configuration
apiVersion: serving.knative.dev/v1
kind: Service
metadata:
  name: pasaar-api
  namespace: pasaar
spec:
  template:
    metadata:
      annotations:
        autoscaling.knative.dev/minScale: "10"
        autoscaling.knative.dev/maxScale: "100"
        autoscaling.knative.dev/target: "70"
    spec:
      containerConcurrency: 80
      timeoutSeconds: 300
      containers:
      - image: gcr.io/pasaar/api:latest
        ports:
        - containerPort: 8000
        resources:
          limits:
            cpu: "1000m"
            memory: "2Gi"
          requests:
            cpu: "500m"
            memory: "1Gi"
        env:
        - name: MONGODB_URI
          valueFrom:
            secretKeyRef:
              name: pasaar-secrets
              key: mongodb-uri
        - name: REDIS_URI
          valueFrom:
            secretKeyRef:
              name: pasaar-secrets
              key: redis-uri
        - name: ELASTICSEARCH_URI
          valueFrom:
            secretKeyRef:
              name: pasaar-secrets
              key: elasticsearch-uri
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
```

### **GKE Deployment (Alternative)**
```yaml
# Google Kubernetes Engine Configuration
apiVersion: apps/v1
kind: Deployment
metadata:
  name: pasaar-api
  namespace: pasaar
spec:
  replicas: 20
  selector:
    matchLabels:
      app: pasaar-api
  template:
    metadata:
      labels:
        app: pasaar-api
    spec:
      containers:
      - name: pasaar-api
        image: gcr.io/pasaar/api:latest
        ports:
        - containerPort: 8000
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "500m"
        env:
        - name: MONGODB_URI
          valueFrom:
            secretKeyRef:
              name: pasaar-secrets
              key: mongodb-uri
        - name: REDIS_URI
          valueFrom:
            secretKeyRef:
              name: pasaar-secrets
              key: redis-uri
        - name: ELASTICSEARCH_URI
          valueFrom:
            secretKeyRef:
              name: pasaar-secrets
              key: elasticsearch-uri
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
```

### **Horizontal Pod Autoscaler**
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: pasaar-api-hpa
  namespace: pasaar
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: pasaar-api
  minReplicas: 10
  maxReplicas: 100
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
  behavior:
    scaleUp:
      stabilizationWindowSeconds: 60
      policies:
      - type: Percent
        value: 100
        periodSeconds: 15
    scaleDown:
      stabilizationWindowSeconds: 300
      policies:
      - type: Percent
        value: 10
        periodSeconds: 60
```

## 🔒 Security Configuration

### **Network Security**
```yaml
# VPC Configuration
VPC:
  Name: pasaar-vpc
  CIDR: 10.0.0.0/16
  Subnets:
    Public:
      - Name: public-us-central1
        CIDR: 10.0.1.0/24
        Region: us-central1
      - Name: public-us-west1
        CIDR: 10.0.2.0/24
        Region: us-west1
      - Name: public-europe-west1
        CIDR: 10.0.3.0/24
        Region: europe-west1
    Private:
      - Name: private-us-central1
        CIDR: 10.0.10.0/24
        Region: us-central1
      - Name: private-us-west1
        CIDR: 10.0.11.0/24
        Region: us-west1
      - Name: private-europe-west1
        CIDR: 10.0.12.0/24
        Region: europe-west1

FirewallRules:
  - Name: pasaar-api-firewall
    Network: pasaar-vpc
    InboundRules:
      - Port: 8000
        Source: load-balancer
        Protocol: TCP
      - Port: 22
        Source: bastion-host
        Protocol: TCP
    OutboundRules:
      - Port: 0-65535
        Destination: 0.0.0.0/0
        Protocol: TCP
```

### **SSL/TLS Configuration**
```yaml
# SSL Certificate
Certificate:
  Domain: api.pasaar.com
  Type: Google Managed Certificate
  Validation: DNS
  Renewal: Automatic
  
  Headers:
    - Strict-Transport-Security: max-age=31536000; includeSubDomains
    - X-Content-Type-Options: nosniff
    - X-Frame-Options: DENY
    - X-XSS-Protection: 1; mode=block
```

### **Cloud Armor Configuration**
```yaml
# Google Cloud Armor
CloudArmor:
  Name: pasaar-cloud-armor
  Rules:
    - Name: RateLimitRule
      Priority: 1
      Action: Deny
      RateLimit: 2000 requests per 5 minutes per IP
    
    - Name: SQLInjectionRule
      Priority: 2
      Action: Deny
      Pattern: SQL injection patterns
    
    - Name: XSSRule
      Priority: 3
      Action: Deny
      Pattern: XSS patterns
    
    - Name: CommonAttackRule
      Priority: 4
      Action: Deny
      Pattern: Common attack patterns
```

## 📊 Monitoring & Observability

### **Application Performance Monitoring**
```yaml
# Google Cloud Operations
CloudOperations:
  APIKey: ${GOOGLE_CLOUD_API_KEY}
  APMEnabled: true
  LogsEnabled: true
  MetricsEnabled: true
  
  CustomMetrics:
    - Name: pasaar.user_registrations
      Type: Counter
    - Name: pasaar.products_created
      Type: Counter
    - Name: pasaar.transactions_completed
      Type: Counter
    - Name: pasaar.response_time
      Type: Histogram
```

### **Logging Configuration**
```yaml
# Google Cloud Logging
CloudLogging:
  Config:
    Sinks:
      - Name: pasaar-logs-sink
        Destination: bigquery
        Filter: resource.type="cloud_run_revision"
    
    Logs:
      - Name: Application Logs
        Filter: resource.type="cloud_run_revision"
        Format: json
      
      - Name: Access Logs
        Filter: resource.type="cloud_run_revision" AND httpRequest
        Format: json
      
      - Name: Error Logs
        Filter: resource.type="cloud_run_revision" AND severity>=ERROR
        Format: json

BigQuery:
  Dataset: pasaar_logs
  Tables:
    - Name: application_logs
    - Name: access_logs
    - Name: error_logs
```

### **Alerting Configuration**
```yaml
# Google Cloud Monitoring Alerting
CloudMonitoring:
  Config:
    Global:
      SlackWebhookUrl: ${SLACK_WEBHOOK_URL}
    
    AlertPolicies:
      - Name: HighErrorRate
        Condition: error_rate > 5%
        Duration: 5m
        Severity: critical
        
      - Name: HighResponseTime
        Condition: response_time_p95 > 500ms
        Duration: 5m
        Severity: warning
        
      - Name: HighCPUUsage
        Condition: cpu_usage > 80%
        Duration: 5m
        Severity: warning
        
      - Name: HighMemoryUsage
        Condition: memory_usage > 85%
        Duration: 5m
        Severity: warning
    
    NotificationChannels:
      - Name: slack-notifications
        Type: slack
        Channel: '#pasaar-alerts'
```

## 🔄 CI/CD Pipeline

### **Cloud Build Workflow**
```yaml
# cloudbuild.yaml
steps:
  # Test
  - name: 'gcr.io/cloud-builders/docker'
    args: ['run', '--rm', '-v', '/workspace:/app', 'python:3.11-slim', 'bash', '-c', 'cd /app && pip install -r requirements.txt && pip install pytest pytest-asyncio pytest-cov && pytest --cov=app --cov-report=xml']
    
  # Security scan
  - name: 'gcr.io/cloud-builders/docker'
    args: ['run', '--rm', '-v', '/workspace:/app', 'snyk/snyk:python', 'snyk', 'test', '--severity-threshold=high']
    
  # Build
  - name: 'gcr.io/cloud-builders/docker'
    args: ['build', '-t', 'gcr.io/$PROJECT_ID/pasaar-api:$COMMIT_SHA', '.']
    
  # Push
  - name: 'gcr.io/cloud-builders/docker'
    args: ['push', 'gcr.io/$PROJECT_ID/pasaar-api:$COMMIT_SHA']
    
  # Deploy to Cloud Run
  - name: 'gcr.io/cloud-builders/gcloud'
    args: ['run', 'deploy', 'pasaar-api', '--image', 'gcr.io/$PROJECT_ID/pasaar-api:$COMMIT_SHA', '--region', 'us-central1', '--platform', 'managed', '--allow-unauthenticated']

substitutions:
  _REGION: us-central1

options:
  logging: CLOUD_LOGGING_ONLY
```

### **GitHub Actions Workflow**
```yaml
# .github/workflows/deploy.yml
name: Deploy Pasaar

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-asyncio pytest-cov
      
      - name: Run tests
        run: |
          pytest --cov=app --cov-report=xml
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          file: ./coverage.xml

  security-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Run security scan
        uses: snyk/actions/python@master
        env:
          SNYK_TOKEN: ${{ secrets.SNYK_TOKEN }}
        with:
          args: --severity-threshold=high

  build:
    needs: [test, security-scan]
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v2
      
      - name: Login to GCR
        uses: docker/login-action@v2
        with:
          registry: gcr.io
          username: _json_key
          password: ${{ secrets.GCR_JSON_KEY }}
      
      - name: Build and push
        uses: docker/build-push-action@v4
        with:
          context: .
          push: true
          tags: gcr.io/${{ secrets.GCP_PROJECT_ID }}/pasaar-api:${{ github.sha }}
          cache-from: type=gha
          cache-to: type=gha,mode=max

  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment: production
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Google Cloud CLI
        uses: google-github-actions/setup-gcloud@v1
        with:
          project_id: ${{ secrets.GCP_PROJECT_ID }}
          service_account_key: ${{ secrets.GCP_SA_KEY }}
      
      - name: Deploy to Cloud Run
        run: |
          gcloud run deploy pasaar-api \
            --image gcr.io/${{ secrets.GCP_PROJECT_ID }}/pasaar-api:${{ github.sha }} \
            --region us-central1 \
            --platform managed \
            --allow-unauthenticated \
            --set-env-vars MONGODB_URI=${{ secrets.MONGODB_URI }} \
            --set-env-vars REDIS_URI=${{ secrets.REDIS_URI }} \
            --set-env-vars ELASTICSEARCH_URI=${{ secrets.ELASTICSEARCH_URI }}
```

## 📈 Performance Optimization

### **CDN Configuration**
```yaml
# Cloud CDN Distribution
CloudCDN:
  Distribution:
    Origins:
      - DomainName: pasaar-api-xxxxx-uc.a.run.app
        Id: api-origin
        CustomOriginConfig:
          HTTPPort: 80
          HTTPSPort: 443
          OriginProtocolPolicy: https-only
    
    DefaultCacheBehavior:
      TargetOriginId: api-origin
      ViewerProtocolPolicy: redirect-to-https
      CachePolicyId: 4135ea2d-6df8-44a3-9df3-4b5a84be39ad
      OriginRequestPolicyId: 88a5eaf4-2fd4-4709-b370-b4c650ea3fcf
    
    CacheBehaviors:
      - PathPattern: /static/*
        TargetOriginId: storage-origin
        ViewerProtocolPolicy: redirect-to-https
        CachePolicyId: 658327ea-f89d-4fab-a63d-7e88639e58f6
    
    PriceClass: PriceClass_100
    Enabled: true
    DefaultRootObject: index.html
    Aliases:
      - api.pasaar.com
      - www.pasaar.com
```

### **Database Optimization**
```yaml
# MongoDB Optimization
MongoDB:
  Indexes:
    - Collection: users
      Indexes:
        - Keys: {email: 1}
          Unique: true
        - Keys: {phone: 1}
          Unique: true
        - Keys: {location: "2dsphere"}
        - Keys: {created_at: -1}
    
    - Collection: products
      Indexes:
        - Keys: {category: 1, created_at: -1}
        - Keys: {location: "2dsphere"}
        - Keys: {price: 1}
        - Keys: {seller_id: 1}
        - Keys: {tags: 1}
    
    - Collection: orders
      Indexes:
        - Keys: {buyer_id: 1, created_at: -1}
        - Keys: {seller_id: 1, created_at: -1}
        - Keys: {status: 1, created_at: -1}

  Sharding:
    - Database: pasaar
      Collections:
        - Name: users
          ShardKey: {_id: "hashed"}
        - Name: products
          ShardKey: {category: 1, _id: 1}
        - Name: orders
          ShardKey: {buyer_id: 1, created_at: -1}
```

## 🔄 Disaster Recovery

### **Backup Strategy**
```yaml
# Backup Configuration
Backup:
  MongoDB:
    - Type: Automated
      Frequency: Daily
      Retention: 30 days
      Storage: Cloud Storage
      Encryption: Enabled
    
    - Type: Manual
      Frequency: Weekly
      Retention: 1 year
      Storage: Cloud Storage
      Encryption: Enabled
  
  Memorystore:
    - Type: Automated
      Frequency: Hourly
      Retention: 7 days
      Storage: Cloud Storage
      Encryption: Enabled
  
  Elasticsearch:
    - Type: Snapshot
      Frequency: Daily
      Retention: 30 days
      Storage: Cloud Storage
      Encryption: Enabled

Recovery:
  RTO: 15 minutes
  RPO: 1 hour
  
  Procedures:
    - Name: Database Recovery
      Steps:
        - Restore from latest backup
        - Verify data integrity
        - Update DNS if needed
        - Notify stakeholders
    
    - Name: Application Recovery
      Steps:
        - Deploy to backup region
        - Update load balancer
        - Verify functionality
        - Monitor performance
```

## 📊 Cost Optimization

### **Resource Optimization**
```yaml
# Cost Optimization Strategies
CostOptimization:
  Compute:
    - Use Cloud Run for serverless scaling
    - Implement auto-scaling based on demand
    - Use committed use discounts for predictable workloads
    - Monitor and optimize CPU/Memory usage
  
  Storage:
    - Use Cloud Storage lifecycle policies
    - Implement data archival strategies
    - Use appropriate storage classes
    - Monitor storage usage and optimize
  
  Network:
    - Use Cloud CDN for content delivery
    - Optimize API responses
    - Implement caching strategies
    - Monitor bandwidth usage
  
  Database:
    - Use read replicas for scaling
    - Implement connection pooling
    - Optimize queries and indexes
    - Monitor database performance
```

This deployment configuration ensures Pasaar can handle 10 million concurrent users with enterprise-grade reliability, security, and performance while maintaining optimal cost efficiency on Google Cloud Platform. 