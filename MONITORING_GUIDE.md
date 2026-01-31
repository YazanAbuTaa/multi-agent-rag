# 📊 Complete Monitoring Guide

Everything you need to observe your Genie Multi-Agent System.

---

## 🎯 Quick Access Dashboard

### Service URLs
| Service | URL | Credentials |
|---------|-----|-------------|
| **API Docs (Swagger)** | http://localhost:8000/docs | None |
| **API Health** | http://localhost:8000/api/v1/health | None |
| **Grafana** | http://localhost:3001 | admin / admin |
| **Prometheus** | http://localhost:9091 | None |
| **Metrics** | http://localhost:8000/metrics | None |

### Direct Service Access
- **PostgreSQL**: `localhost:5432` (genie_user / genie_password)
- **Redis**: `localhost:6379` (no password)

---

## 🐳 Docker Container Monitoring

### Check All Containers

```powershell
# View all running containers
docker-compose ps

# Or use docker ps with formatting
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
```

Expected output:
```
CONTAINER ID   NAME                      STATUS                    PORTS
abc123...      genie-multi-agent-api     Up 2 minutes (healthy)    0.0.0.0:8000->8000/tcp
def456...      genie-postgres            Up 2 minutes (healthy)    0.0.0.0:5432->5432/tcp
ghi789...      genie-redis               Up 2 minutes (healthy)    0.0.0.0:6379->6379/tcp
jkl012...      genie-prometheus          Up 2 minutes              0.0.0.0:9091->9090/tcp
mno345...      genie-grafana             Up 2 minutes              0.0.0.0:3001->3000/tcp
```

### Real-time Container Stats

```powershell
# CPU, Memory, Network usage
docker stats

# Or for specific services
docker stats genie-multi-agent-api genie-postgres genie-redis
```

---

## 📋 View Logs

### All Services

```powershell
# Follow all logs
docker-compose logs -f

# Last 100 lines from all services
docker-compose logs --tail=100

# Since 5 minutes ago
docker-compose logs --since 5m
```

### Specific Services

```powershell
# API logs
docker-compose logs -f genie-api

# PostgreSQL logs
docker-compose logs -f postgres

# Redis logs
docker-compose logs -f redis

# Grafana logs
docker-compose logs -f grafana

# Prometheus logs
docker-compose logs -f prometheus
```

### Search Logs

```powershell
# Search for errors
docker-compose logs | findstr ERROR

# Search for specific text
docker-compose logs | findstr "agent_used"

# API logs with errors only
docker-compose logs genie-api | findstr "ERROR"
```

---

## 🌐 Web Interfaces

### 1. API Documentation (Swagger UI)

**URL**: http://localhost:8000/docs

**Features**:
- Interactive API testing
- Request/response schemas
- Try all endpoints
- See example requests

**Quick Test**:
1. Open http://localhost:8000/docs
2. Click on `POST /api/v1/chat`
3. Click "Try it out"
4. Enter test message:
```json
{
  "message": "How do I integrate Device X?",
  "user_id": "test"
}
```
5. Click "Execute"
6. See the response with widgets!

### 2. Grafana (Visualization)

**URL**: http://localhost:3001

**First Login**:
- Username: `admin`
- Password: `admin`
- (Change password when prompted, or skip)

**What to Do**:

1. **Add Prometheus Data Source**:
   - Go to: Settings (⚙️) → Data Sources
   - Click "Add data source"
   - Select "Prometheus"
   - URL: `http://prometheus:9090`
   - Click "Save & Test"

2. **Create Your First Dashboard**:
   - Click "+" → "Dashboard"
   - Click "Add visualization"
   - Select "Prometheus" as data source
   - Try these queries:

```promql
# API request rate
rate(http_requests_total[5m])

# Error rate
rate(http_requests_total{status_code=~"5.."}[5m])

# Response time (95th percentile)
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))

# Active conversations
conversations_active
```

3. **Import Pre-built Dashboard** (optional):
   - Dashboard → Import
   - Upload: `monitoring/grafana-dashboards/dashboard-config.json`

### 3. Prometheus (Metrics)

**URL**: http://localhost:9091

**What to Do**:

1. **View Metrics**:
   - Go to Status → Targets
   - Verify `genie-api` target is UP

2. **Query Metrics**:
   - Go to Graph tab
   - Try these queries:

```promql
# Total API requests
http_requests_total

# Requests per endpoint
sum by (endpoint) (http_requests_total)

# Agent usage
agent_requests_total

# System metrics
up{job="genie-api"}
```

3. **Check Alerts**:
   - Go to Alerts tab
   - See any active alerts

---

## 🔍 Service Health Checks

### Quick Health Check Script

Create `scripts/check_health.ps1`:

```powershell
# Check API
Write-Host "🔍 Checking API..." -ForegroundColor Cyan
$api = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/health" -Method Get
Write-Host "✅ API Status: $($api.status)" -ForegroundColor Green
Write-Host "   Version: $($api.version)" -ForegroundColor Gray

# Check PostgreSQL
Write-Host "`n🔍 Checking PostgreSQL..." -ForegroundColor Cyan
$pgResult = docker exec genie-postgres pg_isready -U genie_user -d genie_db
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ PostgreSQL: Ready" -ForegroundColor Green
} else {
    Write-Host "❌ PostgreSQL: Not Ready" -ForegroundColor Red
}

# Check Redis
Write-Host "`n🔍 Checking Redis..." -ForegroundColor Cyan
$redisResult = docker exec genie-redis redis-cli ping
if ($redisResult -eq "PONG") {
    Write-Host "✅ Redis: $redisResult" -ForegroundColor Green
} else {
    Write-Host "❌ Redis: Not responding" -ForegroundColor Red
}

# Check Prometheus
Write-Host "`n🔍 Checking Prometheus..." -ForegroundColor Cyan
try {
    $prom = Invoke-RestMethod -Uri "http://localhost:9091/-/healthy" -Method Get
    Write-Host "✅ Prometheus: Healthy" -ForegroundColor Green
} catch {
    Write-Host "❌ Prometheus: Not responding" -ForegroundColor Red
}

# Check Grafana
Write-Host "`n🔍 Checking Grafana..." -ForegroundColor Cyan
try {
    $grafana = Invoke-RestMethod -Uri "http://localhost:3001/api/health" -Method Get
    Write-Host "✅ Grafana: Healthy" -ForegroundColor Green
} catch {
    Write-Host "❌ Grafana: Not responding" -ForegroundColor Red
}

Write-Host "`n🎉 Health check complete!" -ForegroundColor Cyan
```

Run it:
```powershell
.\scripts\check_health.ps1
```

### Or Use cURL Commands

```powershell
# API Health
curl http://localhost:8000/api/v1/health

# API Readiness
curl http://localhost:8000/api/v1/readiness

# Prometheus Health
curl http://localhost:9091/-/healthy

# Check metrics are exposed
curl http://localhost:8000/metrics
```

---

## 📊 Database Monitoring

### PostgreSQL

```powershell
# Connect to PostgreSQL
docker exec -it genie-postgres psql -U genie_user -d genie_db

# Then run SQL queries:
```

```sql
-- Check connection count
SELECT count(*) FROM pg_stat_activity;

-- Database size
SELECT pg_size_pretty(pg_database_size('genie_db'));

-- Table sizes
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size,
    pg_total_relation_size(schemaname||'.'||tablename) AS bytes
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY bytes DESC;

-- Row counts
SELECT 
    'device_embeddings' as table_name, 
    COUNT(*) as rows 
FROM device_embeddings
UNION ALL
SELECT 'feature_embeddings', COUNT(*) FROM feature_embeddings
UNION ALL
SELECT 'conversations', COUNT(*) FROM conversations;

-- Recent activity
SELECT 
    pid,
    usename,
    application_name,
    state,
    query,
    query_start
FROM pg_stat_activity
WHERE state != 'idle'
ORDER BY query_start DESC;

-- Exit
\q
```

### Redis

```powershell
# Connect to Redis
docker exec -it genie-redis redis-cli

# Then run commands:
```

```redis
# Server info
INFO

# Memory usage
INFO memory

# Connected clients
CLIENT LIST

# Total keys
DBSIZE

# Key patterns
KEYS *

# Monitor all commands (real-time)
MONITOR

# Exit
EXIT
```

---

## 📈 Application Metrics

### View All Metrics

```powershell
# Get all metrics
curl http://localhost:8000/metrics

# Or open in browser
start http://localhost:8000/metrics
```

### Key Metrics to Watch

```promql
# HTTP Metrics
http_requests_total              # Total requests
http_request_duration_seconds    # Latency histogram
http_requests_in_progress        # Active requests

# Agent Metrics
agent_requests_total             # Requests per agent
agent_processing_duration_seconds # Agent latency
agent_errors_total               # Agent errors

# Widget Metrics
widgets_generated_total          # Widgets created
widget_generation_duration_seconds # Widget creation time

# Business Metrics
conversations_active             # Active chats
conversations_total              # Total conversations
conversation_messages_total      # Total messages

# LLM Metrics (when implemented)
openai_api_calls_total          # API calls
openai_tokens_used_total        # Token usage
openai_cost_usd_total           # Cost tracking
```

---

## 🎨 Custom Monitoring Dashboard

### Create a Simple HTML Dashboard

```html
<!-- monitoring/dashboard.html -->
<!DOCTYPE html>
<html>
<head>
    <title>Genie Monitoring</title>
    <style>
        body { font-family: Arial; margin: 20px; }
        .service { 
            border: 1px solid #ddd; 
            padding: 15px; 
            margin: 10px 0; 
            border-radius: 5px; 
        }
        .healthy { border-left: 5px solid green; }
        .unhealthy { border-left: 5px solid red; }
        a { color: #0066cc; text-decoration: none; }
    </style>
</head>
<body>
    <h1>🎯 Genie Multi-Agent System</h1>
    
    <div class="service healthy">
        <h3>🌐 API (Port 8000)</h3>
        <a href="http://localhost:8000/docs" target="_blank">📚 API Documentation</a> |
        <a href="http://localhost:8000/api/v1/health" target="_blank">💚 Health Check</a> |
        <a href="http://localhost:8000/metrics" target="_blank">📊 Metrics</a>
    </div>
    
    <div class="service healthy">
        <h3>📊 Grafana (Port 3001)</h3>
        <a href="http://localhost:3001" target="_blank">🎨 Open Dashboards</a>
        <p>Username: admin | Password: admin</p>
    </div>
    
    <div class="service healthy">
        <h3>📈 Prometheus (Port 9091)</h3>
        <a href="http://localhost:9091" target="_blank">🔍 Query Metrics</a> |
        <a href="http://localhost:9091/targets" target="_blank">🎯 Targets</a>
    </div>
    
    <div class="service healthy">
        <h3>🗄️ PostgreSQL (Port 5432)</h3>
        <p>Host: localhost | Database: genie_db | User: genie_user</p>
        <code>docker exec -it genie-postgres psql -U genie_user -d genie_db</code>
    </div>
    
    <div class="service healthy">
        <h3>🔴 Redis (Port 6379)</h3>
        <p>Host: localhost</p>
        <code>docker exec -it genie-redis redis-cli</code>
    </div>
</body>
</html>
```

Open in browser:
```powershell
start monitoring/dashboard.html
```

---

## 🚨 Alert on Issues

### Watch for Errors in Logs

```powershell
# Watch API logs for errors (real-time)
docker-compose logs -f genie-api | findstr "ERROR"

# Watch all services for errors
docker-compose logs -f | findstr "ERROR"
```

### Monitor Resource Usage

```powershell
# Watch container stats
docker stats --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}"
```

---

## 🔧 Troubleshooting Tools

### If Something's Wrong

```powershell
# 1. Check container health
docker ps

# 2. Check specific service logs
docker-compose logs [service-name]

# 3. Restart a service
docker-compose restart [service-name]

# 4. Check network
docker network inspect genie-multi-agent-rag-tools_genie-network

# 5. Check volumes
docker volume ls
docker volume inspect genie-multi-agent-rag-tools_postgres-data
```

### Test Each Service Individually

```powershell
# Test API
curl http://localhost:8000/api/v1/health

# Test PostgreSQL
docker exec -it genie-postgres pg_isready

# Test Redis
docker exec -it genie-redis redis-cli ping

# Test Prometheus
curl http://localhost:9091/-/healthy
```

---

## 📱 Mobile/Remote Monitoring

### Port Forwarding (for remote access)

If you want to access from another device on your network:

```powershell
# Find your local IP
ipconfig | findstr IPv4

# Services will be available at:
# http://[your-ip]:8000/docs (API)
# http://[your-ip]:3001 (Grafana)
# http://[your-ip]:9091 (Prometheus)
```

---

## 🎯 Quick Reference Commands

```powershell
# See all services
docker-compose ps

# View all logs
docker-compose logs -f

# Check health
curl http://localhost:8000/api/v1/health

# View metrics
curl http://localhost:8000/metrics

# Open Grafana
start http://localhost:3001

# Open API docs
start http://localhost:8000/docs

# Stop all services
docker-compose stop

# Start all services
docker-compose start

# Restart all services
docker-compose restart

# View container stats
docker stats
```

---

## 📚 Next Steps

1. **Set up Grafana Dashboards**: Create visualizations
2. **Configure Alerts**: Get notified of issues
3. **Monitor Costs**: Track Gemini API usage
4. **Performance Tuning**: Optimize based on metrics

---

**🎉 You now have complete observability of your system!**
