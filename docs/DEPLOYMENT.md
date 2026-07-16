# 🚀 Deployment Guide

**Production deployment instructions for the Trading Security System**

## 🎯 Deployment Overview

This guide covers deploying the Trading Security System in production environments, including security considerations, performance optimization, and monitoring setup.

## 🏗️ Production Architecture

### Recommended Production Setup

```
Production Environment
├── Load Balancer (nginx/HAProxy)
├── Application Servers (multiple Flask instances)
├── Database (PostgreSQL/Redis for session storage)
├── File Storage (S3/EFS for model files)
├── Monitoring (Prometheus + Grafana)
├── Logging (ELK Stack)
└── Security (WAF, SSL, Firewall)
```

### System Requirements

| Component | Minimum | Recommended | Production |
|-----------|---------|-------------|------------|
| **CPU** | 2 cores | 4 cores | 8+ cores |
| **RAM** | 4GB | 8GB | 16GB+ |
| **Storage** | 20GB | 50GB | 100GB+ |
| **Network** | 100Mbps | 1Gbps | 10Gbps+ |

## 🔧 Production Configuration

### 1. **Environment Variables**

Create a production `.env` file:

```bash
# Production Environment
FLASK_ENV=production
FLASK_DEBUG=False
LOG_LEVEL=WARNING
MAX_EVENT_AGE_HOURS=24

# Security
SECRET_KEY=your-super-secret-production-key-here
SESSION_COOKIE_SECURE=True
SESSION_COOKIE_HTTPONLY=True

# Database
DATABASE_URL=postgresql://user:pass@host:port/dbname
REDIS_URL=redis://localhost:6379/0

# Model Storage
MODEL_STORAGE_PATH=/opt/trading-security/models
FEATURE_INFO_PATH=/opt/trading-security/features

# Monitoring
PROMETHEUS_ENABLED=True
HEALTH_CHECK_ENDPOINT=/health
```

### 2. **Flask Production Configuration**

Update `app.py` for production:

```python
# Production configuration
if os.getenv('FLASK_ENV') == 'production':
    # Security headers
    from flask_talisman import Talisman
    Talisman(app, 
             content_security_policy={
                 'default-src': "'self'",
                 'script-src': ["'self'", "'unsafe-inline'"],
                 'style-src': ["'self'", "'unsafe-inline'"]
             })
    
    # Rate limiting
    from flask_limiter import Limiter
    from flask_limiter.util import get_remote_address
    
    limiter = Limiter(
        app,
        key_func=get_remote_address,
        default_limits=["200 per day", "50 per hour"]
    )
    
    # Production logging
    logging.basicConfig(
        level=logging.WARNING,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler("/var/log/trading-security/app.log"),
            logging.StreamHandler()
        ]
    )
```

### 3. **Gunicorn Configuration**

Create `gunicorn.conf.py`:

```python
# Gunicorn configuration
bind = "0.0.0.0:8000"
workers = 4
worker_class = "sync"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 50
timeout = 30
keepalive = 2
preload_app = True

# Logging
accesslog = "/var/log/trading-security/gunicorn-access.log"
errorlog = "/var/log/trading-security/gunicorn-error.log"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'

# Security
limit_request_line = 4094
limit_request_fields = 100
limit_request_field_size = 8190
```

## 🐳 Docker Deployment

### 1. **Dockerfile**

```dockerfile
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run application
CMD ["gunicorn", "--config", "gunicorn.conf.py", "app:app"]
```

### 2. **Docker Compose**

```yaml
version: '3.8'

services:
  trading-security:
    build: .
    ports:
      - "8000:8000"
    environment:
      - FLASK_ENV=production
      - DATABASE_URL=postgresql://user:pass@db:5432/trading
    volumes:
      - ./models:/app/models
      - ./logs:/app/logs
    depends_on:
      - db
      - redis
    restart: unless-stopped

  db:
    image: postgres:13
    environment:
      POSTGRES_DB: trading
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped

  redis:
    image: redis:6-alpine
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - trading-security
    restart: unless-stopped

volumes:
  postgres_data:
```

### 3. **Nginx Configuration**

```nginx
# nginx.conf
events {
    worker_connections 1024;
}

http {
    upstream trading_security {
        server trading-security:8000;
    }

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    limit_req_zone $binary_remote_addr zone=login:10m rate=1r/s;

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

        # Security headers
        add_header X-Frame-Options DENY;
        add_header X-Content-Type-Options nosniff;
        add_header X-XSS-Protection "1; mode=block";
        add_header Strict-Transport-Security "max-age=31536000; includeSubDomains";

        # API rate limiting
        location /analyze {
            limit_req zone=api burst=20 nodelay;
            proxy_pass http://trading_security;
        }

        location /analyze-file {
            limit_req zone=api burst=20 nodelay;
            proxy_pass http://trading_security;
        }

        # Static files
        location /static {
            alias /app/static;
            expires 1y;
            add_header Cache-Control "public, immutable";
        }

        # Main application
        location / {
            proxy_pass http://trading_security;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
}
```

## ☁️ Cloud Deployment

### 1. **AWS Deployment**

#### ECS Task Definition

```json
{
  "family": "trading-security",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "executionRoleArn": "arn:aws:iam::account:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::account:role/trading-security-task-role",
  "containerDefinitions": [
    {
      "name": "trading-security",
      "image": "your-account.dkr.ecr.region.amazonaws.com/trading-security:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "FLASK_ENV",
          "value": "production"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/trading-security",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

#### CloudFormation Template

```yaml
AWSTemplateFormatVersion: '2010-09-09'
Description: Trading Security System ECS Stack

Parameters:
  VpcId:
    Type: AWS::EC2::VPC::Id
    Description: VPC ID

Resources:
  TradingSecurityCluster:
    Type: AWS::ECS::Cluster
    Properties:
      ClusterName: trading-security-cluster
      CapacityProviders:
        - FARGATE
      DefaultCapacityProviderStrategy:
        CapacityProvider: FARGATE
        Weight: 1

  TradingSecurityService:
    Type: AWS::ECS::Service
    Properties:
      ServiceName: trading-security-service
      Cluster: !Ref TradingSecurityCluster
      TaskDefinition: !Ref TradingSecurityTaskDefinition
      DesiredCount: 2
      LaunchType: FARGATE
      NetworkConfiguration:
        AwsvpcConfiguration:
          AssignPublicIp: DISABLED
          SecurityGroups:
            - !Ref TradingSecuritySecurityGroup
          Subnets:
            - !Ref PrivateSubnet1
            - !Ref PrivateSubnet2

  TradingSecuritySecurityGroup:
    Type: AWS::EC2::SecurityGroup
    Properties:
      GroupDescription: Security group for Trading Security System
      VpcId: !Ref VpcId
      SecurityGroupIngress:
        - IpProtocol: tcp
          FromPort: 8000
          ToPort: 8000
          SourceSecurityGroupId: !Ref ALBSecurityGroup
```

### 2. **Kubernetes Deployment**

#### Deployment YAML

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: trading-security
  labels:
    app: trading-security
spec:
  replicas: 3
  selector:
    matchLabels:
      app: trading-security
  template:
    metadata:
      labels:
        app: trading-security
    spec:
      containers:
      - name: trading-security
        image: trading-security:latest
        ports:
        - containerPort: 8000
        env:
        - name: FLASK_ENV
          value: "production"
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: trading-security-secret
              key: database-url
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
---
apiVersion: v1
kind: Service
metadata:
  name: trading-security-service
spec:
  selector:
    app: trading-security
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

## 📊 Monitoring & Observability

### 1. **Health Check Endpoint**

Add to `app.py`:

```python
@app.route('/health')
def health_check():
    """Health check endpoint for load balancers and monitoring."""
    try:
        # Check model availability
        if security_system.model is None:
            return jsonify({"status": "unhealthy", "model": "not_loaded"}), 503
        
        # Check database connectivity (if applicable)
        # Check file system access
        
        return jsonify({
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "model": "loaded",
            "version": "1.0.0"
        }), 200
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }), 503
```

### 2. **Prometheus Metrics**

```python
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

# Metrics
REQUEST_COUNT = Counter('trading_security_requests_total', 'Total requests', ['endpoint', 'status'])
REQUEST_DURATION = Histogram('trading_security_request_duration_seconds', 'Request duration')
ANALYSIS_COUNT = Counter('trading_security_analyses_total', 'Total analyses', ['classification'])

@app.route('/metrics')
def metrics():
    """Prometheus metrics endpoint."""
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

# Add metrics to existing endpoints
@app.route('/analyze', methods=['POST'])
def analyze():
    start_time = time.time()
    try:
        # ... existing code ...
        
        # Record metrics
        REQUEST_COUNT.labels(endpoint='/analyze', status='success').inc()
        ANALYSIS_COUNT.labels(classification=analysis['classification']).inc()
        
        return jsonify(response)
    except Exception as e:
        REQUEST_COUNT.labels(endpoint='/analyze', status='error').inc()
        raise
    finally:
        REQUEST_DURATION.observe(time.time() - start_time)
```

### 3. **Logging Configuration**

```python
import structlog

# Structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Usage in application
logger.info("Analysis completed", 
           classification=result['classification'],
           confidence=result['confidence'],
           account_count=len(result['account_ids']))
```

## 🔒 Security Hardening

### 1. **Security Headers**

```python
from flask_talisman import Talisman

# Security headers
Talisman(app,
         content_security_policy={
             'default-src': "'self'",
             'script-src': ["'self'", "'unsafe-inline'"],
             'style-src': ["'self'", "'unsafe-inline'"],
             'img-src': ["'self'", "data:", "https:"],
             'font-src': ["'self'", "https:"],
             'connect-src': ["'self'"],
             'frame-ancestors': "'none'"
         },
         force_https=True,
         strict_transport_security=True,
         session_cookie_secure=True)
```

### 2. **Input Validation**

```python
from marshmallow import Schema, fields, validate

class TradingEventSchema(Schema):
    timestamp = fields.DateTime(required=True)
    action = fields.Str(required=True, validate=validate.OneOf(['buy', 'sell']))
    price = fields.Float(required=True, validate=validate.Range(min=0))
    quantity = fields.Float(required=True, validate=validate.Range(min=0))
    account_id = fields.Str(required=True, validate=validate.Length(min=1, max=100))

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        # Validate input
        schema = TradingEventSchema(many=True)
        events = schema.load(request.json['events'])
        
        # Process validated events
        # ... rest of the code ...
        
    except ValidationError as e:
        return jsonify({"status": "error", "validation_errors": e.messages}), 400
```

### 3. **Rate Limiting**

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="redis://localhost:6379"
)

@app.route('/analyze', methods=['POST'])
@limiter.limit("10 per minute")
def analyze():
    # ... existing code ...
```

## 📈 Performance Optimization

### 1. **Caching Strategy**

```python
from flask_caching import Cache

cache = Cache(app, config={
    'CACHE_TYPE': 'redis',
    'CACHE_REDIS_URL': 'redis://localhost:6379/0',
    'CACHE_DEFAULT_TIMEOUT': 300
})

@app.route('/analyze-file', methods=['GET'])
@cache.cached(timeout=60, key_prefix='file_analysis')
def analyze_file():
    # ... existing code ...
```

### 2. **Async Processing**

```python
from celery import Celery

celery = Celery('trading_security', broker='redis://localhost:6379/0')

@celery.task
def analyze_events_async(events_data):
    """Asynchronous event analysis."""
    # ... analysis logic ...
    return results

@app.route('/analyze', methods=['POST'])
def analyze():
    # Queue async analysis
    task = analyze_events_async.delay(request.json['events'])
    return jsonify({
        "status": "queued",
        "task_id": task.id,
        "message": "Analysis queued for processing"
    })
```

## 🚨 Disaster Recovery

### 1. **Backup Strategy**

```bash
#!/bin/bash
# backup.sh

# Backup model files
tar -czf "models_backup_$(date +%Y%m%d_%H%M%S).tar.gz" \
    "Ai Model/bot_detection_model/" \
    "Ai Model/feature/"

# Backup application code
tar -czf "app_backup_$(date +%Y%m%d_%H%M%S).tar.gz" \
    app.py \
    detect_bot.py \
    templates/ \
    requirements.txt

# Backup logs
tar -czf "logs_backup_$(date +%Y%m%d_%H%M%S).tar.gz" \
    trading_security_audit.log

# Upload to S3 (if using AWS)
aws s3 cp "models_backup_*.tar.gz" s3://your-backup-bucket/
aws s3 cp "app_backup_*.tar.gz" s3://your-backup-bucket/
aws s3 cp "logs_backup_*.tar.gz" s3://your-backup-bucket/
```

### 2. **Recovery Procedures**

```bash
#!/bin/bash
# restore.sh

# Download from S3
aws s3 cp s3://your-backup-bucket/latest_models_backup.tar.gz .
aws s3 cp s3://your-backup-bucket/latest_app_backup.tar.gz .

# Restore files
tar -xzf latest_models_backup.tar.gz
tar -xzf latest_app_backup.tar.gz

# Restart services
sudo systemctl restart trading-security
sudo systemctl restart nginx
```

## 📋 Deployment Checklist

### Pre-Deployment
- [ ] Environment variables configured
- [ ] SSL certificates obtained
- [ ] Database migrations completed
- [ ] Security audit performed
- [ ] Load testing completed
- [ ] Monitoring configured

### Deployment
- [ ] Code deployed to staging
- [ ] Integration tests passed
- [ ] Performance benchmarks met
- [ ] Security scan completed
- [ ] Production deployment executed
- [ ] Health checks passing

### Post-Deployment
- [ ] Monitoring alerts configured
- [ ] Log aggregation working
- [ ] Backup procedures tested
- [ ] Team training completed
- [ ] Documentation updated
- [ ] Incident response plan ready

---

**🚀 Your Trading Security System is now ready for production deployment with enterprise-grade security, monitoring, and scalability.** 