# Observability & Monitoring

## Comprehensive Observability Strategy for Genie Multi-Agent System

---

## 1. Observability Overview

### The Three Pillars
```
┌─────────────────────────────────────────┐
│  1. METRICS  - What's happening?       │
│  2. LOGS     - Why is it happening?    │
│  3. TRACES   - Where is it happening?  │
└─────────────────────────────────────────┘
```

### Observability Goals
- **Proactive**: Detect issues before users report them
- **Actionable**: Provide clear insights for debugging
- **Comprehensive**: Cover all system components
- **Performance**: Minimal overhead (<5% latency)
- **Accessible**: Easy to query and visualize

---

## 2. Metrics (Prometheus + Grafana)

### System Metrics

#### Infrastructure Metrics
```yaml
# CPU & Memory
- cpu_usage_percent
- memory_usage_bytes
- memory_usage_percent
- disk_usage_percent

# Network
- network_bytes_sent
- network_bytes_received
- network_connections_active

# Container
- container_restarts_total
- container_up_time_seconds
```

#### Application Metrics
```python
# Request Metrics
- http_requests_total (counter)
  labels: method, endpoint, status_code
  
- http_request_duration_seconds (histogram)
  labels: method, endpoint
  buckets: 0.1, 0.5, 1, 2, 5
  
- http_requests_in_progress (gauge)
  labels: method, endpoint

# Agent Metrics
- agent_requests_total (counter)
  labels: agent_name, status
  
- agent_processing_duration_seconds (histogram)
  labels: agent_name
  
- agent_errors_total (counter)
  labels: agent_name, error_type

# Widget Metrics
- widgets_generated_total (counter)
  labels: widget_type
  
- widget_generation_duration_seconds (histogram)
  labels: widget_type

# Conversation Metrics
- conversations_active (gauge)
- conversations_total (counter)
- conversation_messages_total (counter)
```

#### LLM Metrics
```python
# OpenAI API Metrics
- openai_api_calls_total (counter)
  labels: model, status
  
- openai_api_latency_seconds (histogram)
  labels: model
  
- openai_tokens_used_total (counter)
  labels: model, type  # type: prompt/completion
  
- openai_api_errors_total (counter)
  labels: model, error_type

# Cost Metrics
- openai_cost_usd_total (counter)
  labels: model
```

#### Business Metrics
```python
# User Engagement
- users_active_total (gauge)
- user_satisfaction_score (gauge)
  labels: agent_name

# Support Efficiency
- tickets_created_total (counter)
- tickets_resolved_total (counter)
- first_contact_resolution_rate (gauge)
- average_response_time_seconds (gauge)
```

### Prometheus Configuration

```yaml
# monitoring/prometheus.yml

global:
  scrape_interval: 15s
  evaluation_interval: 15s
  
alerting:
  alertmanagers:
    - static_configs:
        - targets: ['localhost:9093']

scrape_configs:
  - job_name: 'genie-api'
    static_configs:
      - targets: ['genie-api:9090']
    metrics_path: '/metrics'
    
  - job_name: 'redis'
    static_configs:
      - targets: ['redis:6379']
      
  - job_name: 'node-exporter'
    static_configs:
      - targets: ['node-exporter:9100']
```

### Grafana Dashboards

#### Dashboard 1: System Overview
```
┌─────────────────────────────────────────┐
│  System Health                          │
│  ├─ CPU Usage                           │
│  ├─ Memory Usage                        │
│  ├─ API Request Rate                    │
│  └─ Error Rate                          │
│                                         │
│  Response Time (P50, P95, P99)          │
│  [Line Chart]                           │
│                                         │
│  Active Conversations                   │
│  [Gauge]                                │
└─────────────────────────────────────────┘
```

#### Dashboard 2: Agent Performance
```
┌─────────────────────────────────────────┐
│  Agent Usage Distribution               │
│  [Pie Chart]                            │
│                                         │
│  Agent Response Times                   │
│  [Bar Chart by Agent]                   │
│                                         │
│  Agent Error Rates                      │
│  [Table]                                │
│                                         │
│  Routing Accuracy                       │
│  [Gauge]                                │
└─────────────────────────────────────────┘
```

#### Dashboard 3: Business Metrics
```
┌─────────────────────────────────────────┐
│  Key Metrics                            │
│  ├─ Active Users: [Number]              │
│  ├─ Total Conversations: [Number]       │
│  ├─ Satisfaction Score: [Gauge]         │
│  └─ Avg Response Time: [Number]         │
│                                         │
│  Widget Usage                           │
│  [Stacked Bar Chart]                    │
│                                         │
│  Cost Tracking                          │
│  [Line Chart: Cost over time]           │
└─────────────────────────────────────────┘
```

---

## 3. Logging (Structured Logging with Loguru)

### Log Levels

```python
CRITICAL  # System is unusable
ERROR     # Error conditions
WARNING   # Warning conditions
INFO      # Informational messages
DEBUG     # Debug-level messages
```

### Log Structure (JSON)

```json
{
  "timestamp": "2026-01-31T10:30:45.123Z",
  "level": "INFO",
  "logger": "src.agents.supervisor",
  "message": "Supervisor routed to device_integrations",
  "context": {
    "conversation_id": "conv-123",
    "user_id": "user-456",
    "agent": "device_integrations",
    "processing_time_ms": 234
  },
  "trace_id": "trace-abc123",
  "span_id": "span-xyz789"
}
```

### Logging Strategy

#### What to Log

**INFO Level:**
- Request received
- Agent routing decision
- Response sent
- Key business events

**WARNING Level:**
- Slow responses (>3s)
- Rate limit approaching
- Degraded service
- Deprecated API usage

**ERROR Level:**
- Failed requests
- Agent errors
- External service failures
- Data validation errors

**DEBUG Level:**
- Detailed request/response
- Agent state transitions
- Cache hits/misses
- LLM prompts (sanitized)

#### What NOT to Log
- ❌ Passwords
- ❌ API keys
- ❌ Full user PII (mask it)
- ❌ Credit card numbers
- ❌ Session tokens

### Log Configuration

```python
# src/utils/logger.py - Enhanced version

from loguru import logger
import sys
import json

class StructuredLogger:
    """Structured logging with context"""
    
    def __init__(self):
        self.configure()
    
    def configure(self):
        # Remove default
        logger.remove()
        
        # Console output
        logger.add(
            sys.stdout,
            format=self._format_log,
            level="INFO",
            serialize=True
        )
        
        # File output
        logger.add(
            "logs/genie_{time:YYYY-MM-DD}.log",
            rotation="500 MB",
            retention="30 days",
            level="DEBUG",
            serialize=True
        )
        
        # Error file
        logger.add(
            "logs/errors_{time:YYYY-MM-DD}.log",
            rotation="100 MB",
            retention="90 days",
            level="ERROR",
            serialize=True
        )
    
    def _format_log(self, record):
        return json.dumps({
            "timestamp": record["time"].isoformat(),
            "level": record["level"].name,
            "logger": record["name"],
            "message": record["message"],
            "file": f"{record['file'].name}:{record['line']}",
            "function": record["function"],
            **record.get("extra", {})
        })
```

### Contextual Logging

```python
# Add context to logs
logger.bind(
    conversation_id=conv_id,
    user_id=user_id
).info("Processing chat request")

# Logs with correlation ID
with logger.contextualize(trace_id=trace_id):
    logger.info("Agent processing started")
```

---

## 4. Distributed Tracing (LangSmith + OpenTelemetry)

### LangSmith Integration

**Purpose**: Track LLM calls and agent executions

```python
# Environment variables
LANGCHAIN_TRACING_V2=true
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
LANGCHAIN_API_KEY=<your-key>
LANGCHAIN_PROJECT=genie-multi-agent-rag
```

**What LangSmith Tracks:**
- Every LLM call
- Input prompts
- Output responses
- Token usage
- Latency per call
- Agent execution flow
- RAG retrieval results

**LangSmith Dashboard Views:**
```
┌────────────────────────────────────────┐
│  Traces View                           │
│  ├─ Supervisor Decision                │
│  │  └─ LLM Call (routing)              │
│  ├─ Device Agent Execution             │
│  │  ├─ Vector Store Query              │
│  │  └─ LLM Call (response)             │
│  └─ Widget Formatting                  │
└────────────────────────────────────────┘
```

### OpenTelemetry (Optional Enhancement)

```python
# src/utils/tracing.py

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter

# Initialize tracer
tracer_provider = TracerProvider()
tracer_provider.add_span_processor(
    BatchSpanProcessor(OTLPSpanExporter())
)
trace.set_tracer_provider(tracer_provider)
tracer = trace.get_tracer(__name__)

# Usage in code
@tracer.start_as_current_span("process_chat_request")
async def process_chat(request):
    span = trace.get_current_span()
    span.set_attribute("conversation_id", request.conversation_id)
    span.set_attribute("user_id", request.user_id)
    
    # Your code
    ...
```

---

## 5. Alerting

### Alert Rules

#### Critical Alerts (P0)

```yaml
# monitoring/alerts/critical.yml

groups:
  - name: critical
    interval: 30s
    rules:
      - alert: APIDown
        expr: up{job="genie-api"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "API is down"
          
      - alert: HighErrorRate
        expr: rate(http_requests_total{status_code=~"5.."}[5m]) > 0.05
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "Error rate above 5%"
          
      - alert: DataBreachSuspected
        expr: unauthorized_access_attempts > 100
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Possible data breach"
```

#### High Priority Alerts (P1)

```yaml
  - name: high_priority
    interval: 1m
    rules:
      - alert: HighLatency
        expr: histogram_quantile(0.95, http_request_duration_seconds) > 3
        for: 5m
        labels:
          severity: high
        annotations:
          summary: "P95 latency above 3s"
          
      - alert: HighMemoryUsage
        expr: memory_usage_percent > 85
        for: 5m
        labels:
          severity: high
        annotations:
          summary: "Memory usage above 85%"
          
      - alert: AgentFailureRate
        expr: rate(agent_errors_total[5m]) > 0.1
        for: 3m
        labels:
          severity: high
        annotations:
          summary: "Agent error rate above 10%"
```

#### Warning Alerts (P2)

```yaml
  - name: warnings
    interval: 5m
    rules:
      - alert: SlowResponses
        expr: histogram_quantile(0.95, http_request_duration_seconds) > 2
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "Responses getting slow"
          
      - alert: LowSatisfactionScore
        expr: user_satisfaction_score < 4.0
        for: 30m
        labels:
          severity: warning
        annotations:
          summary: "User satisfaction declining"
```

### Alert Channels

```yaml
# Alertmanager configuration
receivers:
  - name: 'slack-critical'
    slack_configs:
      - channel: '#genie-alerts-critical'
        
  - name: 'pagerduty'
    pagerduty_configs:
      - service_key: '<key>'
        
  - name: 'email-team'
    email_configs:
      - to: 'team@company.com'

route:
  receiver: 'email-team'
  routes:
    - match:
        severity: critical
      receiver: 'pagerduty'
      
    - match:
        severity: high
      receiver: 'slack-critical'
```

---

## 6. Debugging Tools

### Built-in Debugging Endpoints

```python
# src/api/routes/debug.py

@router.get("/debug/health-detail")
async def detailed_health():
    """Detailed health check with all dependencies"""
    return {
        "api": "healthy",
        "redis": check_redis(),
        "vector_store": check_vector_store(),
        "agents": check_agents(),
        "openai": check_openai()
    }

@router.get("/debug/conversation/{conversation_id}")
async def get_conversation_debug(conversation_id: str):
    """Full conversation trace for debugging"""
    return {
        "messages": get_messages(conversation_id),
        "state": get_state(conversation_id),
        "traces": get_langsmith_traces(conversation_id)
    }

@router.post("/debug/test-agent/{agent_name}")
async def test_agent(agent_name: str, message: str):
    """Test specific agent in isolation"""
    agent = get_agent(agent_name)
    return await agent.process({"messages": [message]})

@router.get("/debug/metrics-snapshot")
async def metrics_snapshot():
    """Current metrics snapshot"""
    return {
        "requests_total": get_metric("http_requests_total"),
        "error_rate": calculate_error_rate(),
        "agent_usage": get_agent_usage_stats(),
        "active_conversations": get_active_conversations()
    }
```

### Debug Mode Features

```python
# When DEBUG=true in .env

Features enabled:
- Detailed error messages
- Request/response logging
- OpenAPI docs at /docs
- Debug endpoints enabled
- Verbose logging
- No caching (for testing)
```

### Debugging Tools Script

```python
# scripts/debug_tools.py

import click
import httpx

@click.group()
def cli():
    """Genie Debugging Tools"""
    pass

@cli.command()
@click.option('--conversation-id', required=True)
def trace_conversation(conversation_id):
    """Trace a specific conversation"""
    # Fetch and display trace
    pass

@cli.command()
@click.option('--agent', required=True)
@click.option('--message', required=True)
def test_agent(agent, message):
    """Test agent in isolation"""
    # Call debug endpoint
    pass

@cli.command()
def health_check():
    """Comprehensive health check"""
    # Check all services
    pass

@cli.command()
@click.option('--hours', default=1)
def error_summary(hours):
    """Summarize errors in last N hours"""
    # Query logs
    pass

if __name__ == '__main__':
    cli()
```

### Log Analysis Tools

```bash
# scripts/analyze_logs.sh

# Find all errors in last hour
cat logs/genie_$(date +%Y-%m-%d).log | \
  jq 'select(.level == "ERROR" and (.timestamp | fromdateiso8601) > (now - 3600))'

# Analyze slow requests
cat logs/genie_$(date +%Y-%m-%d).log | \
  jq 'select(.context.processing_time_ms > 3000)' | \
  jq -s 'group_by(.context.agent) | map({agent: .[0].context.agent, count: length})'

# Find most common errors
cat logs/genie_$(date +%Y-%m-%d).log | \
  jq -r 'select(.level == "ERROR") | .message' | \
  sort | uniq -c | sort -rn | head -10
```

---

## 7. Performance Profiling

### Application Profiling

```python
# src/utils/profiler.py

import cProfile
import pstats
from functools import wraps

def profile(func):
    """Profile function execution"""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        profiler = cProfile.Profile()
        profiler.enable()
        
        result = await func(*args, **kwargs)
        
        profiler.disable()
        stats = pstats.Stats(profiler)
        stats.sort_stats('cumulative')
        stats.print_stats(20)
        
        return result
    return wrapper

# Usage
@profile
async def slow_function():
    ...
```

### Memory Profiling

```python
# Using memory_profiler
from memory_profiler import profile

@profile
def memory_intensive_function():
    ...
```

---

## 8. Incident Response Dashboards

### Live Incident Dashboard

```
┌────────────────────────────────────────┐
│  🚨 ACTIVE INCIDENTS                   │
│                                        │
│  [P0] API Down - 2 minutes             │
│  [P1] High Latency - 15 minutes        │
│                                        │
│  Recent Deployments:                   │
│  ├─ v1.2.3 - 30 minutes ago           │
│  └─ v1.2.2 - 2 hours ago              │
│                                        │
│  Quick Actions:                        │
│  [Rollback] [Scale Up] [View Logs]    │
└────────────────────────────────────────┘
```

### Post-Incident Analysis

```python
# scripts/incident_report.py

def generate_incident_report(incident_id):
    """Generate comprehensive incident report"""
    return {
        "timeline": get_incident_timeline(incident_id),
        "affected_users": count_affected_users(incident_id),
        "error_logs": get_relevant_logs(incident_id),
        "metrics_during_incident": get_metrics_snapshot(incident_id),
        "root_cause": analyze_root_cause(incident_id),
        "resolution_steps": get_resolution_steps(incident_id)
    }
```

---

## 9. Synthetic Monitoring

### Health Check Monitors

```python
# monitoring/synthetic_checks.py

async def synthetic_health_check():
    """Periodic health check simulation"""
    checks = [
        check_api_responsive(),
        check_agent_routing(),
        check_widget_generation(),
        check_conversation_persistence()
    ]
    results = await asyncio.gather(*checks)
    report_to_monitoring(results)

# Run every 5 minutes
schedule.every(5).minutes.do(synthetic_health_check)
```

### User Journey Monitors

```python
async def monitor_user_journey():
    """Simulate complete user journey"""
    # 1. Send message
    # 2. Verify routing
    # 3. Check response quality
    # 4. Verify widget rendering
    # 5. Test follow-up message
    ...
```

---

## 10. Observability Checklist

### Pre-Production Checklist

- [ ] Prometheus metrics exported
- [ ] Grafana dashboards created
- [ ] LangSmith tracing enabled
- [ ] Structured logging implemented
- [ ] Alert rules configured
- [ ] Alertmanager connected
- [ ] Debug endpoints tested
- [ ] Synthetic monitoring deployed
- [ ] Documentation complete
- [ ] Team trained on tools

### Ongoing Maintenance

- [ ] Weekly: Review alert noise
- [ ] Weekly: Check dashboard relevance
- [ ] Monthly: Analyze trace data
- [ ] Monthly: Update alert thresholds
- [ ] Quarterly: Audit observability coverage
- [ ] Quarterly: Team retrospective

---

## Document Control

**Version**: 1.0  
**Last Updated**: 2026-01-31  
**Owner**: DevOps Lead  
**Next Review**: 2026-03-01
