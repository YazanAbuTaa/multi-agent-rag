# Health Check Script for Genie Multi-Agent System
# Run this to verify all services are working

Write-Host "`n🚀 Genie Multi-Agent System - Health Check`n" -ForegroundColor Cyan

# Check API
Write-Host "🔍 Checking API..." -ForegroundColor Yellow
try {
    $api = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/health" -Method Get -TimeoutSec 5
    Write-Host "✅ API Status: $($api.status)" -ForegroundColor Green
    Write-Host "   Version: $($api.version)" -ForegroundColor Gray
    Write-Host "   Environment: $($api.environment)" -ForegroundColor Gray
} catch {
    Write-Host "❌ API: Not responding" -ForegroundColor Red
    Write-Host "   Error: $($_.Exception.Message)" -ForegroundColor Gray
}

# Check PostgreSQL
Write-Host "`n🔍 Checking PostgreSQL..." -ForegroundColor Yellow
try {
    $pgResult = docker exec genie-postgres pg_isready -U genie_user -d genie_db 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ PostgreSQL: Ready" -ForegroundColor Green
        
        # Get database size
        $dbSize = docker exec genie-postgres psql -U genie_user -d genie_db -t -c "SELECT pg_size_pretty(pg_database_size('genie_db'));" 2>&1
        Write-Host "   Database Size: $($dbSize.Trim())" -ForegroundColor Gray
        
        # Get row counts
        $counts = docker exec genie-postgres psql -U genie_user -d genie_db -t -c "SELECT COUNT(*) FROM device_embeddings;" 2>&1
        Write-Host "   Device Documents: $($counts.Trim())" -ForegroundColor Gray
    } else {
        Write-Host "❌ PostgreSQL: Not Ready" -ForegroundColor Red
    }
} catch {
    Write-Host "❌ PostgreSQL: Error checking" -ForegroundColor Red
}

# Check Redis
Write-Host "`n🔍 Checking Redis..." -ForegroundColor Yellow
try {
    $redisResult = docker exec genie-redis redis-cli ping 2>&1
    if ($redisResult -eq "PONG") {
        Write-Host "✅ Redis: $redisResult" -ForegroundColor Green
        
        # Get memory info
        $memInfo = docker exec genie-redis redis-cli info memory 2>&1 | Select-String "used_memory_human"
        if ($memInfo) {
            Write-Host "   $memInfo" -ForegroundColor Gray
        }
        
        # Get key count
        $keyCount = docker exec genie-redis redis-cli dbsize 2>&1
        Write-Host "   Keys: $keyCount" -ForegroundColor Gray
    } else {
        Write-Host "❌ Redis: Not responding" -ForegroundColor Red
    }
} catch {
    Write-Host "❌ Redis: Error checking" -ForegroundColor Red
}

# Check Prometheus
Write-Host "`n🔍 Checking Prometheus..." -ForegroundColor Yellow
try {
    $prom = Invoke-RestMethod -Uri "http://localhost:9091/-/healthy" -Method Get -TimeoutSec 5
    Write-Host "✅ Prometheus: Healthy" -ForegroundColor Green
} catch {
    Write-Host "❌ Prometheus: Not responding" -ForegroundColor Red
}

# Check Grafana
Write-Host "`n🔍 Checking Grafana..." -ForegroundColor Yellow
try {
    $grafana = Invoke-RestMethod -Uri "http://localhost:3001/api/health" -Method Get -TimeoutSec 5
    Write-Host "✅ Grafana: $($grafana.database)" -ForegroundColor Green
    Write-Host "   Version: $($grafana.version)" -ForegroundColor Gray
} catch {
    Write-Host "❌ Grafana: Not responding" -ForegroundColor Red
}

# Summary
Write-Host "`n" -NoNewline
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host "🎉 Health check complete!" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan

Write-Host "`n📊 Quick Access Links:" -ForegroundColor White
Write-Host "   API Docs:    http://localhost:8000/docs" -ForegroundColor Gray
Write-Host "   Grafana:     http://localhost:3001 (admin/admin)" -ForegroundColor Gray
Write-Host "   Prometheus:  http://localhost:9091" -ForegroundColor Gray
Write-Host "   Metrics:     http://localhost:8000/metrics" -ForegroundColor Gray

Write-Host "`n💡 Tip: Run 'docker-compose logs -f' to watch all logs`n" -ForegroundColor Yellow
