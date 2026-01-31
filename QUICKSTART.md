# 🚀 Quick Start Guide

```
   ____            _        __  __       _ _   _                                    _   
  / ___| ___ _ __ (_) ___  |  \/  |_   _| | |_(_)      / \   __ _  ___ _ __  _ __ | |_ 
 | |  _ / _ \ '_ \| |/ _ \ | |\/| | | | | | __| |____ / _ \ / _` |/ _ \ '_ \| '_ \| __|
 | |_| |  __/ | | | |  __/ | |  | | |_| | | |_| |___|/ ___ \ (_| |  __/ | | | | | | |_ 
  \____|\___|_| |_|_|\___| |_|  |_|\__,_|_|\__|_|   /_/   \_\__, |\___|_| |_|_| |_|\__|
                                                             |___/                      
```

## Get Started in 5 Minutes! ⏱️

### Step 1: Clone & Configure (1 minute)

```bash
# Navigate to project directory
cd genie-multi-agent-rag-tools

# Copy environment template
cp .env.example .env

# Edit .env and add your Google Gemini API key
# Get your key from: https://makersuite.google.com/app/apikey
# GOOGLE_API_KEY=your_key_here
```

### Step 2: Choose Your Path

#### 🐳 **Option A: Docker (Recommended)**

Perfect for: Quick demo, production deployment

```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f genie-api
```

**Services Started:**
- ✅ Genie API → http://localhost:8000
- ✅ Redis → localhost:6379
- ✅ Prometheus → http://localhost:9091
- ✅ Grafana → http://localhost:3001

#### 💻 **Option B: Local Development**

Perfect for: Development, debugging, testing

```bash
# Run setup script
./scripts/setup.sh

# Activate environment
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows

# Start Redis (via Docker)
docker run -d -p 6379:6379 redis:7-alpine

# Run application
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

### Step 3: Test It! (1 minute)

#### Test API Health
```bash
curl http://localhost:8000/api/v1/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-01-31T10:00:00Z",
  "version": "0.1.0",
  "python_version": "3.11.0",
  "environment": "development"
}
```

#### Send a Chat Message
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "How are my devices performing today?",
    "user_id": "demo-user"
  }'
```

**Expected Response:**
```json
{
  "conversation_id": "conv-abc123",
  "message": "Your devices are performing well...",
  "widgets": [
    {
      "type": "line_chart",
      "title": "Device Performance - Last 24 Hours",
      ...
    }
  ],
  "agent_used": "insights",
  "processing_time_ms": 234.5
}
```

### Step 4: Explore! (2 minutes)

#### 📚 Interactive API Docs
Open in browser: **http://localhost:8000/docs**

Try the interactive Swagger UI:
1. Expand `/api/v1/chat` endpoint
2. Click "Try it out"
3. Enter a message
4. Execute and see the response

#### 📊 Grafana Dashboards
Open in browser: **http://localhost:3001**
- Username: `admin`
- Password: `admin`

View metrics and dashboards for the system.

#### 📈 Prometheus Metrics
Open in browser: **http://localhost:9091**

Query metrics like:
- `http_requests_total`
- `agent_requests_total`
- `http_request_duration_seconds`

---

## 🎯 Try These Sample Queries

### Device Integration Query
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How do I integrate device X?", "user_id": "test"}'
```
**Routes to:** Device Integrations Agent

### Feature Query
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What features are available?", "user_id": "test"}'
```
**Routes to:** Feature Agent

### Ticket Management
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Show me my open tickets", "user_id": "test"}'
```
**Routes to:** Tickets Agent (returns table widget)

### Analytics Query
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Show sites that need attention", "user_id": "test"}'
```
**Routes to:** Insights Agent (returns chart widgets)

### Escalation
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "I need to talk to someone", "user_id": "test"}'
```
**Routes to:** Live Chat Agent

---

## 📱 Integration Examples

### JavaScript/TypeScript
```javascript
async function sendMessage(message) {
  const response = await fetch('http://localhost:8000/api/v1/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      message: message,
      user_id: 'user-123'
    })
  });
  
  const data = await response.json();
  
  // Render widgets
  data.widgets.forEach(widget => {
    renderWidget(widget);
  });
}
```

### Python
```python
import httpx

async def send_message(message: str):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/v1/chat",
            json={"message": message, "user_id": "user-123"}
        )
        return response.json()

# Usage
result = await send_message("Hello, Genie!")
```

### cURL with variables
```bash
MESSAGE="How do I integrate my device?"
USER_ID="demo-user"

curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"$MESSAGE\", \"user_id\": \"$USER_ID\"}"
```

---

## 🧪 Run Tests

```bash
# All tests
pytest

# With coverage
pytest --cov=src --cov-report=html

# Open coverage report
open htmlcov/index.html  # Mac
start htmlcov/index.html # Windows
```

---

## 🛑 Stop Services

### Docker
```bash
docker-compose down

# With volume cleanup
docker-compose down -v
```

### Local Development
```bash
# Stop uvicorn (Ctrl+C)
# Stop Redis container
docker stop genie-redis
```

---

## 🐛 Troubleshooting

### Issue: "Port already in use"
```bash
# Find and kill process on port 8000
lsof -ti:8000 | xargs kill -9  # Mac/Linux
netstat -ano | findstr :8000   # Windows
```

### Issue: "Gemini API Error"
- ✅ Check `.env` has valid `GOOGLE_API_KEY`
- ✅ Get your key from [Google AI Studio](https://makersuite.google.com/app/apikey)
- ✅ Verify API key is enabled
- ✅ Check internet connection

### Issue: "Redis connection failed"
```bash
# Check Redis is running
docker ps | grep redis

# Restart Redis
docker restart genie-redis
```

### Issue: "Import errors"
```bash
# Reinstall dependencies
pip install -r requirements.txt

# Or with Docker
docker-compose build --no-cache
```

### View Logs
```bash
# Docker logs
docker-compose logs genie-api

# Follow logs
docker-compose logs -f genie-api

# Local logs
tail -f logs/genie_$(date +%Y-%m-%d).log
```

---

## 📚 Next Steps

### Learn More
- 📖 Read [README.md](README.md) for comprehensive documentation
- 🏗️ Review [architecture.drawio](architecture.drawio) for system design
- 📊 Check [docs/SUCCESS_METRICS.md](docs/SUCCESS_METRICS.md) for KPIs
- 🔒 Read [docs/SECURITY.md](docs/SECURITY.md) for security best practices

### Customize
- 🤖 Add new agents in `src/agents/`
- 🎨 Create new widgets in `src/widgets/`
- 📝 Modify agent behavior in supervisor
- 🔧 Configure settings in `.env`

### Deploy
- ☁️ Deploy to AWS/Azure/GCP
- 🎛️ Set up CI/CD pipeline
- 📊 Configure monitoring alerts
- 🔐 Implement authentication

### Enhance
- 📚 Populate RAG vector store
- 🎯 Fine-tune agent routing
- 🖼️ Build frontend UI
- 📱 Create mobile SDK

---

## 💡 Pro Tips

1. **Use .env for configuration** - Never hardcode API keys
2. **Check logs first** - Most issues show up in logs
3. **Test agents individually** - Use debug endpoints
4. **Monitor metrics** - Watch Grafana dashboards
5. **Read the docs** - All answers are in the documentation

---

## 🆘 Need Help?

1. Check [README.md](README.md)
2. Review [docs/](docs/) folder
3. Examine code comments
4. Run tests to verify setup
5. Check Docker logs

---

## 🎉 You're Ready!

Your Genie Multi-Agent RAG System is now running!

**Quick Links:**
- 🔗 API: http://localhost:8000
- 📚 Docs: http://localhost:8000/docs
- 📊 Grafana: http://localhost:3001
- 📈 Prometheus: http://localhost:9091

**Happy coding!** 🚀

---

```
Made with ❤️ for AI Solution Architects
```
