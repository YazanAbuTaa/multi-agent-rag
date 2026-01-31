# 🔄 Quick Restart Guide

## Common Restart Scenarios

### 1️⃣ Code Change (No New Dependencies)
```powershell
# Just restart the container
docker-compose restart genie-api

# Wait a few seconds, then check
docker-compose logs -f genie-api
```
**When to use**: Changed Python code, templates, or configuration

---

### 2️⃣ New Python Package Added
```powershell
# Rebuild and restart
docker-compose up -d --build genie-api

# Watch it start
docker-compose logs -f genie-api
```
**When to use**: Added package to `requirements.txt`

---

### 3️⃣ Environment Variable Change
```powershell
# Just restart
docker-compose restart genie-api

# Or restart all if multiple services affected
docker-compose restart
```
**When to use**: Changed `.env` file

---

### 4️⃣ Database/Redis Issues
```powershell
# Restart specific service
docker-compose restart postgres
# or
docker-compose restart redis

# Check health
docker-compose ps
```

---

### 5️⃣ Nuclear Option - Full Restart
```powershell
# Stop everything
docker-compose down

# Start fresh
docker-compose up -d

# Watch logs
docker-compose logs -f
```
**When to use**: When all else fails

---

## 🚀 Quick Access URLs

After restart, your services are available at:

| Service | URL | Credentials |
|---------|-----|-------------|
| **Debug UI** | http://localhost:8000/debug | - |
| **API Docs** | http://localhost:8000/docs | - |
| **Grafana** | http://localhost:3001 | admin/admin |
| **Prometheus** | http://localhost:9091 | - |
| **Metrics** | http://localhost:8000/metrics | - |
| **Health** | http://localhost:8000/api/v1/health | - |
| **LangSmith** | https://smith.langchain.com | Your account |

---

## 🔍 Health Check Commands

```powershell
# Check all services
docker-compose ps

# Check specific service logs
docker-compose logs -f genie-api

# Run health check script
.\scripts\check_health.ps1

# Test API manually
curl http://localhost:8000/api/v1/health
```

---

## 📊 Service Status

```powershell
# See resource usage
docker stats

# See running containers
docker ps

# See all containers (including stopped)
docker ps -a
```

---

## 🛠️ Troubleshooting

### Container Won't Start
```powershell
# Check logs for errors
docker-compose logs genie-api

# Check if port is in use
netstat -ano | findstr :8000

# Force rebuild
docker-compose build --no-cache genie-api
docker-compose up -d genie-api
```

### Database Connection Issues
```powershell
# Restart postgres
docker-compose restart postgres

# Check postgres logs
docker-compose logs postgres

# Verify connection
docker exec -it genie-postgres psql -U genie_user -d genie_db -c "SELECT 1;"
```

### Redis Connection Issues
```powershell
# Restart redis
docker-compose restart redis

# Check redis
docker exec -it genie-redis redis-cli ping
```

---

## 💡 Pro Tips

1. **Always check logs first**
   ```powershell
   docker-compose logs -f genie-api
   ```

2. **Use the Debug UI**
   - Opens in browser: http://localhost:8000/debug
   - Shows service health instantly
   - Test components individually

3. **Keep Docker running**
   - Don't stop Docker Desktop
   - Services restart automatically on reboot

4. **Save logs for debugging**
   ```powershell
   docker-compose logs > debug_logs.txt
   ```

---

## 🎯 Most Common Commands

```powershell
# Daily development workflow
docker-compose restart genie-api          # After code changes
docker-compose logs -f genie-api          # Watch logs
docker-compose ps                         # Check status
.\scripts\check_health.ps1                # Health check

# When things break
docker-compose restart                    # Restart all
docker-compose down && docker-compose up -d  # Full restart
docker-compose build --no-cache genie-api    # Clean rebuild
```

---

**Bookmark this guide for quick reference!** 🔖
