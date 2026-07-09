# 🚀 Production Deployment Guide

## Overview

This guide walks through deploying the Agentic AI Loan Approval System to production on AWS (or any cloud provider).

---

## Part 1: Pre-Deployment Checklist

### Infrastructure Requirements

```
├── Compute
│   ├── API Server (FastAPI)          - t3.medium minimum
│   ├── Dashboard (Streamlit)         - t3.small minimum
│   └── Background Tasks              - t3.small optional
│
├── Database
│   ├── MySQL 8.0+                    - db.t3.small minimum
│   ├── Read Replicas (optional)      - for analytics
│   └── Automated Backups             - daily
│
├── Caching
│   ├── Redis                         - cache-t3.micro minimum
│   └── Session Store                 - for dashboard
│
├── Monitoring
│   ├── CloudWatch or Datadog         - logs and metrics
│   ├── Prometheus                    - custom metrics
│   └── Alerting                      - PagerDuty/Slack
│
├── Networking
│   ├── Load Balancer                 - ALB/NLB
│   ├── API Gateway                   - rate limiting
│   ├── VPC                           - network isolation
│   └── SSL/TLS Certificates          - ACM
│
└── Secrets Management
    ├── AWS Secrets Manager           - credentials
    ├── Environment Config            - SSM Parameter Store
    └── Key Rotation                  - automated
```

### Resource Sizing Recommendations

| Component | Development | Staging | Production |
|-----------|-------------|---------|-----------|
| API Instances | 1 × t3.small | 2 × t3.small | 4 × t3.medium |
| Database | 1 × db.t3.micro | 1 × db.t3.small | 1 × db.t3.medium + replicas |
| Redis | redis-t2.micro | redis-t2.micro | redis-t3.small |
| Load Balancer | N/A | ALB | ALB (Multi-AZ) |
| Storage | 20 GB | 50 GB | 500 GB + auto-scaling |

---

## Part 2: AWS Deployment Setup

### Step 1: Create VPC & Networking

```bash
# 1. Create VPC
aws ec2 create-vpc --cidr-block 10.0.0.0/16

# 2. Create Subnets
aws ec2 create-subnet --vpc-id vpc-xxx --cidr-block 10.0.1.0/24 --availability-zone us-east-1a
aws ec2 create-subnet --vpc-id vpc-xxx --cidr-block 10.0.2.0/24 --availability-zone us-east-1b

# 3. Create Internet Gateway
aws ec2 create-internet-gateway
aws ec2 attach-internet-gateway --vpc-id vpc-xxx --internet-gateway-id igw-xxx

# 4. Create Route Tables
aws ec2 create-route-table --vpc-id vpc-xxx
aws ec2 create-route --route-table-id rtb-xxx --destination-cidr-block 0.0.0.0/0 --gateway-id igw-xxx
```

### Step 2: Create Security Groups

```bash
# API Security Group
aws ec2 create-security-group \
  --group-name api-sg \
  --description "Security group for API servers" \
  --vpc-id vpc-xxx

# Allow HTTPS inbound
aws ec2 authorize-security-group-ingress \
  --group-id sg-api \
  --protocol tcp \
  --port 443 \
  --cidr 0.0.0.0/0

# Allow HTTP from load balancer
aws ec2 authorize-security-group-ingress \
  --group-id sg-api \
  --protocol tcp \
  --port 8000 \
  --source-security-group-id sg-alb

# Database Security Group
aws ec2 create-security-group \
  --group-name db-sg \
  --description "Security group for database" \
  --vpc-id vpc-xxx

# Allow MySQL from API security group
aws ec2 authorize-security-group-ingress \
  --group-id sg-db \
  --protocol tcp \
  --port 3306 \
  --source-security-group-id sg-api
```

### Step 3: Create RDS Database

```bash
aws rds create-db-instance \
  --db-instance-identifier loan-approval-db \
  --db-instance-class db.t3.medium \
  --engine mysql \
  --master-username admin \
  --master-user-password $(openssl rand -base64 32) \
  --allocated-storage 100 \
  --vpc-security-group-ids sg-db \
  --db-subnet-group-name default-mysql \
  --backup-retention-period 30 \
  --multi-az \
  --enable-cloudwatch-logs-exports error general slowquery
```

### Step 4: Create ElastiCache (Redis)

```bash
aws elasticache create-cache-cluster \
  --cache-cluster-id loan-approval-cache \
  --cache-node-type cache.t3.small \
  --engine redis \
  --engine-version 7.0 \
  --num-cache-nodes 1 \
  --security-group-ids sg-cache
```

### Step 5: Store Secrets

```bash
# Store database credentials
aws secretsmanager create-secret \
  --name loan-approval/db \
  --secret-string '{
    "username": "admin",
    "password": "your-secure-password",
    "host": "loan-approval-db.xxxxx.us-east-1.rds.amazonaws.com",
    "port": 3306,
    "database": "loan_approval_system"
  }'

# Store API key
aws secretsmanager create-secret \
  --name loan-approval/anthropic \
  --secret-string '{
    "api_key": "sk-ant-xxxxx"
  }'

# Store JWT secret
aws secretsmanager create-secret \
  --name loan-approval/jwt \
  --secret-string '{
    "secret_key": "$(openssl rand -base64 32)"
  }'
```

---

## Part 3: Docker Build & Registry

### Step 1: Create Dockerfile

**File: `Dockerfile.prod`**

```dockerfile
# Build stage
FROM python:3.12-slim as builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Runtime stage
FROM python:3.12-slim

WORKDIR /app

# Install runtime dependencies only
RUN apt-get update && apt-get install -y \
    libmariadb3 \
    && rm -rf /var/lib/apt/lists/*

# Copy Python packages from builder
COPY --from=builder /root/.local /root/.local

# Copy application code
COPY . .

# Set environment
ENV PATH=/root/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')"

# Expose port
EXPOSE 8000

# Run application
CMD ["gunicorn", "--workers", "4", "--worker-class", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000", "main:app"]
```

### Step 2: Build & Push to ECR

```bash
# Create ECR repository
aws ecr create-repository --repository-name loan-approval-api

# Get login token
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin xxxxx.dkr.ecr.us-east-1.amazonaws.com

# Build image
docker build -f Dockerfile.prod -t loan-approval-api:latest .

# Tag for ECR
docker tag loan-approval-api:latest xxxxx.dkr.ecr.us-east-1.amazonaws.com/loan-approval-api:latest

# Push to ECR
docker push xxxxx.dkr.ecr.us-east-1.amazonaws.com/loan-approval-api:latest

# Also tag with version
docker tag loan-approval-api:latest xxxxx.dkr.ecr.us-east-1.amazonaws.com/loan-approval-api:v1.0.0
docker push xxxxx.dkr.ecr.us-east-1.amazonaws.com/loan-approval-api:v1.0.0
```

---

## Part 4: ECS Deployment

### Step 1: Create ECS Cluster

```bash
aws ecs create-cluster --cluster-name loan-approval-prod
```

### Step 2: Create Task Definition

**File: `ecs-task-definition.json`**

```json
{
  "family": "loan-approval-api",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "containerDefinitions": [
    {
      "name": "api",
      "image": "xxxxx.dkr.ecr.us-east-1.amazonaws.com/loan-approval-api:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "hostPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "ENVIRONMENT",
          "value": "production"
        },
        {
          "name": "LOG_LEVEL",
          "value": "INFO"
        }
      ],
      "secrets": [
        {
          "name": "DATABASE_URL",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:xxxxx:secret:loan-approval/db:DATABASE_URL::"
        },
        {
          "name": "ANTHROPIC_API_KEY",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:xxxxx:secret:loan-approval/anthropic:ANTHROPIC_API_KEY::"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/loan-approval-api",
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
  ],
  "executionRoleArn": "arn:aws:iam::xxxxx:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::xxxxx:role/ecsTaskRole"
}
```

Register task definition:

```bash
aws ecs register-task-definition --cli-input-json file://ecs-task-definition.json
```

### Step 3: Create ECS Service

```bash
aws ecs create-service \
  --cluster loan-approval-prod \
  --service-name loan-approval-api \
  --task-definition loan-approval-api:1 \
  --desired-count 3 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx,subnet-yyy],securityGroups=[sg-api],assignPublicIp=DISABLED}" \
  --load-balancers "targetGroupArn=arn:aws:elasticloadbalancing:us-east-1:xxxxx:targetgroup/loan-approval/xxxxx,containerName=api,containerPort=8000"
```

### Step 4: Create Auto-Scaling

```bash
# Create Auto Scaling Target
aws application-autoscaling register-scalable-target \
  --service-namespace ecs \
  --resource-id service/loan-approval-prod/loan-approval-api \
  --scalable-dimension ecs:service:DesiredCount \
  --min-capacity 3 \
  --max-capacity 10

# Create Scaling Policy (CPU)
aws application-autoscaling put-scaling-policy \
  --policy-name loan-approval-cpu-scaling \
  --service-namespace ecs \
  --resource-id service/loan-approval-prod/loan-approval-api \
  --scalable-dimension ecs:service:DesiredCount \
  --policy-type TargetTrackingScaling \
  --target-tracking-scaling-policy-configuration '{
    "TargetValue": 70.0,
    "PredefinedMetricSpecification": {
      "PredefinedMetricType": "ECSServiceAverageCPUUtilization"
    },
    "ScaleOutCooldown": 60,
    "ScaleInCooldown": 300
  }'
```

---

## Part 5: Load Balancing & DNS

### Step 1: Create Application Load Balancer

```bash
aws elbv2 create-load-balancer \
  --name loan-approval-alb \
  --subnets subnet-xxx subnet-yyy \
  --security-groups sg-alb \
  --scheme internet-facing \
  --type application \
  --ip-address-type ipv4
```

### Step 2: Create Target Group

```bash
aws elbv2 create-target-group \
  --name loan-approval-targets \
  --protocol HTTP \
  --port 8000 \
  --vpc-id vpc-xxx \
  --target-type ip \
  --health-check-protocol HTTP \
  --health-check-path /health \
  --health-check-interval-seconds 30 \
  --health-check-timeout-seconds 5 \
  --healthy-threshold-count 2 \
  --unhealthy-threshold-count 3
```

### Step 3: Create HTTPS Listener

```bash
# Request SSL certificate
aws acm request-certificate \
  --domain-name api.loanapproval.com \
  --validation-method DNS

# Create listener (HTTPS)
aws elbv2 create-listener \
  --load-balancer-arn arn:aws:elasticloadbalancing:xxx \
  --protocol HTTPS \
  --port 443 \
  --certificates CertificateArn=arn:aws:acm:xxx \
  --default-actions Type=forward,TargetGroupArn=arn:aws:elasticloadbalancing:xxx

# Create redirect (HTTP → HTTPS)
aws elbv2 create-listener \
  --load-balancer-arn arn:aws:elasticloadbalancing:xxx \
  --protocol HTTP \
  --port 80 \
  --default-actions Type=redirect,RedirectConfig='{Protocol=HTTPS,Port=443,StatusCode=HTTP_301}'
```

### Step 4: Configure Route53 DNS

```bash
# Create Route53 hosted zone (if not exists)
aws route53 create-hosted-zone --name loanapproval.com --caller-reference 001

# Create alias record to ALB
aws route53 change-resource-record-sets \
  --hosted-zone-id Z1234567890ABC \
  --change-batch '{
    "Changes": [{
      "Action": "CREATE",
      "ResourceRecordSet": {
        "Name": "api.loanapproval.com",
        "Type": "A",
        "AliasTarget": {
          "HostedZoneId": "Z35SXDOTRQ7X7K",
          "DNSName": "loan-approval-alb-123456.us-east-1.elb.amazonaws.com",
          "EvaluateTargetHealth": false
        }
      }
    }]
  }'
```

---

## Part 6: Monitoring & Logging

### Step 1: CloudWatch Logs

```bash
# Create log group
aws logs create-log-group --log-group-name /ecs/loan-approval-api

# Create log streams
aws logs create-log-stream \
  --log-group-name /ecs/loan-approval-api \
  --log-stream-name api-prod
```

### Step 2: CloudWatch Alarms

```bash
# CPU Utilization
aws cloudwatch put-metric-alarm \
  --alarm-name loan-approval-high-cpu \
  --alarm-description "Alert when CPU > 80%" \
  --metric-name CPUUtilization \
  --namespace AWS/ECS \
  --statistic Average \
  --period 300 \
  --threshold 80 \
  --comparison-operator GreaterThanThreshold \
  --alarm-actions arn:aws:sns:us-east-1:xxxxx:loan-approval-alerts

# Error Rate
aws cloudwatch put-metric-alarm \
  --alarm-name loan-approval-high-errors \
  --alarm-description "Alert when error rate > 5%" \
  --metric-name HTTPErrorRate \
  --namespace AWS/ApplicationELB \
  --statistic Average \
  --period 60 \
  --threshold 5 \
  --comparison-operator GreaterThanThreshold \
  --alarm-actions arn:aws:sns:us-east-1:xxxxx:loan-approval-alerts
```

### Step 3: Prometheus Metrics

Add to `main.py`:

```python
from prometheus_client import make_asgi_app

metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)
```

---

## Part 7: Database Migration & Setup

### Step 1: Initialize Database

```bash
# Create database schema
python -m alembic upgrade head

# Or manually run migrations
python scripts/init_db.py
```

### Step 2: Run Seed Data (Optional)

```bash
python scripts/seed_database.py
```

### Step 3: Backup Configuration

```bash
# Enable automated backups (via AWS CLI)
aws rds modify-db-instance \
  --db-instance-identifier loan-approval-db \
  --backup-retention-period 30 \
  --preferred-backup-window "03:00-04:00" \
  --preferred-maintenance-window "sun:04:00-sun:05:00"
```

---

## Part 8: Deployment Verification

### Health Checks

```bash
# Check API health
curl https://api.loanapproval.com/health

# Check database connectivity
curl https://api.loanapproval.com/api/v1/dashboard

# Check metrics endpoint
curl https://api.loanapproval.com/metrics

# Check logs
aws logs tail /ecs/loan-approval-api --follow
```

### Load Testing

```bash
# Install locust
pip install locust

# Create load test
cat > locustfile.py << 'EOF'
from locust import HttpUser, task

class LoanApprovalUser(HttpUser):
    @task
    def submit_application(self):
        self.client.post("/api/v1/loan/apply", json={
            "applicant_id": 1,
            "monthly_income": 5000,
            "employment_type": "salaried",
            "credit_score": 750,
            "loan_amount": 50000
        })
EOF

# Run load test
locust -f locustfile.py --host https://api.loanapproval.com -u 100 -r 10
```

---

## Part 9: Rollback Procedure

### If Deployment Fails

```bash
# Revert to previous task definition
aws ecs update-service \
  --cluster loan-approval-prod \
  --service loan-approval-api \
  --task-definition loan-approval-api:1  # Use previous version

# Monitor rollback
aws ecs describe-services \
  --cluster loan-approval-prod \
  --services loan-approval-api \
  --query 'services[0].{runningCount:runningCount,desiredCount:desiredCount}'
```

### Database Rollback

```bash
# Restore from snapshot
aws rds restore-db-instance-from-db-snapshot \
  --db-instance-identifier loan-approval-db-restored \
  --db-snapshot-identifier loan-approval-snapshot-xxxxx
```

---

## Part 10: Post-Deployment

### Monitoring Dashboard

Create CloudWatch dashboard:

```bash
aws cloudwatch put-dashboard \
  --dashboard-name LoanApprovalDashboard \
  --dashboard-body file://dashboard.json
```

### Logging Configuration

Configure structured logging in application:

```python
import logging
import json

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "trace_id": getattr(record, "trace_id", None)
        }
        return json.dumps(log_data)

handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logging.getLogger().addHandler(handler)
```

### Alerting Setup

```bash
# Create SNS topic
aws sns create-topic --name loan-approval-alerts

# Subscribe to alerts
aws sns subscribe \
  --topic-arn arn:aws:sns:us-east-1:xxxxx:loan-approval-alerts \
  --protocol email \
  --notification-endpoint your-email@company.com
```

---

## Post-Deployment Checklist

- [ ] All health checks passing
- [ ] API responding to requests
- [ ] Database connections working
- [ ] Monitoring alerts firing correctly
- [ ] Logs being collected and stored
- [ ] Backup and recovery tested
- [ ] Performance benchmarks met
- [ ] Security scan passed
- [ ] Documentation updated
- [ ] Team trained on procedures

---

## Maintenance & Operations

### Weekly Tasks

- [ ] Review logs for errors
- [ ] Monitor database performance
- [ ] Check backup completion
- [ ] Review cost estimates

### Monthly Tasks

- [ ] Security patch updates
- [ ] Database optimization
- [ ] Performance analysis
- [ ] Capacity planning

### Quarterly Tasks

- [ ] Disaster recovery drill
- [ ] Security audit
- [ ] Cost optimization review
- [ ] Feature planning

---

## Support & Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| API not responding | Check ECS task status, CloudWatch logs |
| Database connection fails | Verify security groups, subnet routing |
| High latency | Check RDS performance, add Redis cache |
| Memory errors | Increase ECS task memory, optimize queries |
| Certificate expired | Renew SSL certificate in ACM |

---

**For questions or issues, refer to the README and contact your deployment team.**

Good luck with production deployment! 🚀
