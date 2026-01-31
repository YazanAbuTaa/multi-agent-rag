# Test API Script
# Quick script to test the chat endpoint

Write-Host "🧪 Testing Genie API..." -ForegroundColor Cyan

# Test 1: Health Check
Write-Host "`n1️⃣ Testing Health Endpoint..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/health" -Method Get
    Write-Host "✅ Health: $($health.status)" -ForegroundColor Green
} catch {
    Write-Host "❌ Health check failed" -ForegroundColor Red
    exit 1
}

# Test 2: Chat Request (Device Integration)
Write-Host "`n2️⃣ Testing Chat Endpoint (Device Integration)..." -ForegroundColor Yellow
$body = @{
    message = "How do I integrate Device X with WiFi?"
    user_id = "test-user"
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/chat" `
        -Method Post `
        -ContentType "application/json" `
        -Body $body
    
    Write-Host "✅ Chat Response Received!" -ForegroundColor Green
    Write-Host "   Conversation ID: $($response.conversation_id)" -ForegroundColor Gray
    Write-Host "   Agent Used: $($response.agent_used)" -ForegroundColor Gray
    Write-Host "   Processing Time: $($response.processing_time_ms)ms" -ForegroundColor Gray
    Write-Host "   Widgets: $($response.widgets.Count)" -ForegroundColor Gray
    Write-Host "`n📝 Response:" -ForegroundColor Cyan
    Write-Host "   $($response.message)" -ForegroundColor White
    
    if ($response.widgets.Count -gt 0) {
        Write-Host "`n🎨 Widgets:" -ForegroundColor Cyan
        foreach ($widget in $response.widgets) {
            Write-Host "   - Type: $($widget.type)" -ForegroundColor Gray
        }
    }
} catch {
    Write-Host "❌ Chat request failed" -ForegroundColor Red
    Write-Host "   Error: $($_.Exception.Message)" -ForegroundColor Gray
    exit 1
}

# Test 3: Chat Request (Insights)
Write-Host "`n3️⃣ Testing Chat Endpoint (Insights)..." -ForegroundColor Yellow
$body2 = @{
    message = "How are my devices performing today?"
    user_id = "test-user"
} | ConvertTo-Json

try {
    $response2 = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/chat" `
        -Method Post `
        -ContentType "application/json" `
        -Body $body2
    
    Write-Host "✅ Chat Response Received!" -ForegroundColor Green
    Write-Host "   Agent Used: $($response2.agent_used)" -ForegroundColor Gray
    Write-Host "   Widgets: $($response2.widgets.Count)" -ForegroundColor Gray
} catch {
    Write-Host "❌ Chat request failed" -ForegroundColor Red
}

Write-Host "`n🎉 API Testing Complete!" -ForegroundColor Cyan
