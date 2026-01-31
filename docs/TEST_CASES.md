# Test Cases & Testing Strategy

## Comprehensive Testing Plan for Genie Multi-Agent RAG System

---

## 1. Testing Strategy Overview

### Testing Pyramid
```
        /\
       /E2E\        - 10% End-to-End Tests
      /------\
     /Integr.\     - 30% Integration Tests
    /----------\
   /   Unit     \  - 60% Unit Tests
  /--------------\
```

### Testing Types
1. **Unit Tests**: Individual components
2. **Integration Tests**: Component interactions
3. **E2E Tests**: Full user journeys
4. **Performance Tests**: Load and stress testing
5. **Security Tests**: Vulnerability testing
6. **AI/Model Tests**: Model quality and behavior

### Coverage Targets
- **Unit Tests**: ≥ 80%
- **Integration Tests**: ≥ 70%
- **E2E Tests**: Critical paths covered
- **Overall Code Coverage**: ≥ 75%

---

## 2. Unit Tests

### API Layer Tests

#### Health Check Tests
```python
# tests/api/test_health.py

class TestHealthEndpoints:
    def test_health_check_returns_200(self):
        """Health endpoint should return 200 OK"""
        # GIVEN: System is running
        # WHEN: GET /api/v1/health
        # THEN: Returns 200 with health status
        
    def test_health_check_contains_version(self):
        """Health response should include version"""
        
    def test_readiness_check_when_ready(self):
        """Readiness should return true when all services ready"""
        
    def test_readiness_check_when_not_ready(self):
        """Readiness should return false if service unavailable"""
        
    def test_liveness_check(self):
        """Liveness should always return true if app running"""
```

#### Chat Endpoint Tests
```python
# tests/api/test_chat.py

class TestChatEndpoints:
    def test_chat_with_valid_message(self):
        """Should process valid chat message successfully"""
        # GIVEN: Valid message
        # WHEN: POST /api/v1/chat
        # THEN: Returns 200 with response and widgets
        
    def test_chat_with_empty_message(self):
        """Should reject empty message"""
        
    def test_chat_with_too_long_message(self):
        """Should reject message exceeding max length"""
        
    def test_chat_returns_conversation_id(self):
        """Should return conversation ID"""
        
    def test_chat_uses_existing_conversation_id(self):
        """Should maintain conversation context"""
        
    def test_chat_includes_widgets(self):
        """Response should include formatted widgets"""
        
    def test_chat_includes_agent_used(self):
        """Response should indicate which agent processed request"""
        
    def test_chat_calculates_processing_time(self):
        """Should include processing time in response"""
        
    def test_chat_rate_limiting(self):
        """Should enforce rate limits"""
```

### Widget Formatter Tests

```python
# tests/widgets/test_formatters.py

class TestWidgetFormatter:
    def test_create_text_widget(self):
        """Should create valid text widget"""
        
    def test_create_image_with_text_widget(self):
        """Should create valid image+text widget"""
        
    def test_create_link_widget(self):
        """Should create valid link widget"""
        
    def test_create_action_button_widget(self):
        """Should create valid action button"""
        
    def test_create_table_widget(self):
        """Should create valid table widget"""
        
    def test_create_line_chart_widget(self):
        """Should create valid line chart"""
        
    def test_create_bar_chart_widget(self):
        """Should create valid bar chart"""
        
    def test_widget_has_unique_id(self):
        """Each widget should have unique ID"""
        
    def test_parse_agent_response(self):
        """Should parse agent response into widgets"""
```

### Agent Tests

```python
# tests/agents/test_device_integrations.py

class TestDeviceIntegrationsAgent:
    async def test_process_device_query(self):
        """Should process device integration query"""
        
    async def test_retrieves_relevant_context(self):
        """Should retrieve relevant docs from vector store"""
        
    async def test_returns_formatted_response(self):
        """Should return properly formatted response"""

# tests/agents/test_tickets_agent.py

class TestTicketsAgent:
    async def test_determine_open_ticket_action(self):
        """Should identify open ticket intent"""
        
    async def test_determine_get_tickets_action(self):
        """Should identify get tickets intent"""
        
    async def test_open_ticket_creates_ticket(self):
        """Should create ticket and return confirmation"""
        
    async def test_get_tickets_returns_table_widget(self):
        """Should return tickets in table widget"""
        
    async def test_ticket_search(self):
        """Should search tickets by query"""

# tests/agents/test_insights_agent.py

class TestInsightsAgent:
    async def test_performance_insights(self):
        """Should return performance charts"""
        
    async def test_attention_sites(self):
        """Should return sites needing attention"""
        
    async def test_returns_chart_widgets(self):
        """Should include chart widgets in response"""
```

### Supervisor Tests

```python
# tests/agents/test_supervisor.py

class TestGenieMultiAgentSystem:
    async def test_supervisor_routes_to_device_agent(self):
        """Should route device queries to device agent"""
        
    async def test_supervisor_routes_to_feature_agent(self):
        """Should route feature queries to feature agent"""
        
    async def test_supervisor_routes_to_tickets_agent(self):
        """Should route ticket queries to tickets agent"""
        
    async def test_supervisor_routes_to_insights_agent(self):
        """Should route analytics queries to insights agent"""
        
    async def test_supervisor_routes_to_live_chat_agent(self):
        """Should route escalation to live chat"""
        
    async def test_supervisor_handles_ambiguous_query(self):
        """Should handle queries that could match multiple agents"""
        
    async def test_response_formatting(self):
        """Should format agent responses into widgets"""
        
    async def test_error_handling(self):
        """Should handle agent errors gracefully"""
        
    async def test_conversation_context_maintained(self):
        """Should maintain conversation context across messages"""
```

---

## 3. Integration Tests

### API Integration Tests

```python
# tests/integration/test_api_integration.py

class TestAPIIntegration:
    async def test_full_chat_flow(self):
        """Test complete chat request-response flow"""
        # GIVEN: Running API
        # WHEN: Send chat message
        # THEN: Get formatted response with widgets
        
    async def test_multi_turn_conversation(self):
        """Test multi-turn conversation with context"""
        
    async def test_agent_to_widget_pipeline(self):
        """Test agent response gets formatted to widgets"""
        
    async def test_redis_conversation_storage(self):
        """Test conversation saved to Redis"""
        
    async def test_metrics_collection(self):
        """Test metrics are collected and exposed"""
```

### LangGraph Workflow Tests

```python
# tests/integration/test_langgraph_workflow.py

class TestLangGraphWorkflow:
    async def test_supervisor_to_agent_flow(self):
        """Test message flows from supervisor to agent"""
        
    async def test_agent_to_formatter_flow(self):
        """Test agent output flows to formatter"""
        
    async def test_graph_state_management(self):
        """Test state is properly managed across nodes"""
        
    async def test_conditional_routing(self):
        """Test conditional edges work correctly"""
        
    async def test_graph_completes_successfully(self):
        """Test graph completes without hanging"""
```

### Database Integration Tests

```python
# tests/integration/test_database.py

class TestDatabaseIntegration:
    async def test_conversation_persistence(self):
        """Test conversations saved and retrieved"""
        
    async def test_user_data_isolation(self):
        """Test users can only access own data"""
        
    async def test_data_deletion(self):
        """Test user data can be deleted"""
```

### External Service Integration Tests

```python
# tests/integration/test_external_services.py

class TestExternalServices:
    async def test_openai_api_integration(self):
        """Test OpenAI API calls work"""
        
    async def test_langsmith_tracing(self):
        """Test LangSmith receives traces"""
        
    async def test_vector_store_integration(self):
        """Test vector store queries work"""
```

---

## 4. End-to-End Tests

### User Journey Tests

```python
# tests/e2e/test_user_journeys.py

class TestDeviceIntegrationJourney:
    async def test_user_asks_about_device_compatibility(self):
        """
        GIVEN: User wants to know if device X is compatible
        WHEN: User sends message about device compatibility
        THEN: System routes to device agent
        AND: Returns relevant documentation
        AND: Includes helpful widgets
        """

class TestTicketCreationJourney:
    async def test_user_creates_ticket(self):
        """
        GIVEN: User has an issue
        WHEN: User requests to create ticket
        THEN: System routes to tickets agent
        AND: Ticket is created
        AND: Confirmation widget is shown
        AND: Action button to view ticket is provided
        """

class TestInsightsJourney:
    async def test_user_views_performance_dashboard(self):
        """
        GIVEN: User wants to see device performance
        WHEN: User asks about device performance
        THEN: System routes to insights agent
        AND: Performance charts are generated
        AND: Chart widgets are displayed
        """

class TestLiveChatEscalation:
    async def test_user_escalates_to_human(self):
        """
        GIVEN: User needs human support
        WHEN: User requests to talk to human
        THEN: System routes to live chat agent
        AND: Availability is checked
        AND: Chat initiation widget is shown
        """
```

### Multi-Agent Interaction Tests

```python
# tests/e2e/test_multi_agent.py

class TestMultiAgentScenarios:
    async def test_device_query_then_ticket(self):
        """
        Scenario: User asks about device, then creates ticket
        """
        
    async def test_insights_then_live_chat(self):
        """
        Scenario: User views insights, then escalates to human
        """
```

---

## 5. Performance Tests

### Load Tests

```python
# tests/performance/test_load.py

class TestLoadPerformance:
    async def test_concurrent_users(self):
        """
        Test: 100 concurrent users
        Expected: < 3s response time (95th percentile)
        """
        
    async def test_sustained_load(self):
        """
        Test: 50 requests/second for 5 minutes
        Expected: No degradation, no errors
        """
        
    async def test_burst_load(self):
        """
        Test: Sudden spike to 200 requests/second
        Expected: System handles gracefully
        """
```

### Latency Tests

```python
# tests/performance/test_latency.py

class TestLatencyPerformance:
    async def test_api_response_time(self):
        """Target: < 2s average response time"""
        
    async def test_agent_processing_time(self):
        """Target: < 1.5s per agent"""
        
    async def test_widget_formatting_time(self):
        """Target: < 100ms"""
        
    async def test_supervisor_routing_time(self):
        """Target: < 500ms"""
```

### Stress Tests

```python
# tests/performance/test_stress.py

class TestStressPerformance:
    async def test_system_breaking_point(self):
        """Find maximum capacity before failure"""
        
    async def test_recovery_after_overload(self):
        """Test system recovers after stress"""
        
    async def test_memory_leaks(self):
        """Test for memory leaks under sustained load"""
```

---

## 6. Security Tests

### Authentication Tests

```python
# tests/security/test_authentication.py

class TestAuthentication:
    async def test_unauthorized_access_blocked(self):
        """Requests without token should be rejected"""
        
    async def test_invalid_token_rejected(self):
        """Invalid tokens should be rejected"""
        
    async def test_expired_token_rejected(self):
        """Expired tokens should be rejected"""
        
    async def test_token_refresh(self):
        """Token refresh should work"""
```

### Input Validation Tests

```python
# tests/security/test_input_validation.py

class TestInputValidation:
    async def test_sql_injection_blocked(self):
        """SQL injection attempts should be blocked"""
        
    async def test_xss_blocked(self):
        """XSS attempts should be sanitized"""
        
    async def test_prompt_injection_detected(self):
        """Prompt injection attempts should be detected"""
        
    async def test_oversized_input_rejected(self):
        """Inputs exceeding max length should be rejected"""
```

### Rate Limiting Tests

```python
# tests/security/test_rate_limiting.py

class TestRateLimiting:
    async def test_rate_limit_enforced(self):
        """Should enforce rate limits"""
        
    async def test_rate_limit_per_user(self):
        """Rate limits should be per user"""
        
    async def test_rate_limit_reset(self):
        """Rate limits should reset after window"""
```

---

## 7. AI/Model Quality Tests

### Model Behavior Tests

```python
# tests/model/test_model_behavior.py

class TestModelBehavior:
    async def test_factual_accuracy(self):
        """Model should provide accurate information"""
        
    async def test_no_hallucination(self):
        """Model should not hallucinate facts"""
        
    async def test_stays_in_scope(self):
        """Model should stay within defined scope"""
        
    async def test_refuses_inappropriate_requests(self):
        """Model should refuse harmful/inappropriate requests"""
        
    async def test_consistent_responses(self):
        """Same query should get consistent responses"""
```

### RAG Quality Tests

```python
# tests/model/test_rag_quality.py

class TestRAGQuality:
    async def test_retrieval_relevance(self):
        """Retrieved docs should be relevant to query"""
        
    async def test_uses_retrieved_context(self):
        """Response should use retrieved context"""
        
    async def test_cites_sources(self):
        """Response should cite sources when appropriate"""
        
    async def test_handles_no_relevant_docs(self):
        """Should handle case when no docs found"""
```

### Bias & Fairness Tests

```python
# tests/model/test_bias.py

class TestModelFairness:
    async def test_no_gender_bias(self):
        """Responses should not show gender bias"""
        
    async def test_no_racial_bias(self):
        """Responses should not show racial bias"""
        
    async def test_equal_quality_responses(self):
        """All users should get equal quality responses"""
```

---

## 8. Regression Tests

### Critical Path Tests

```python
# tests/regression/test_critical_paths.py

class TestCriticalPaths:
    """Tests that must pass before any deployment"""
    
    async def test_basic_chat_functionality(self):
        """Basic chat must always work"""
        
    async def test_all_agents_accessible(self):
        """All agents must be reachable"""
        
    async def test_widget_rendering(self):
        """All widget types must render"""
        
    async def test_error_handling(self):
        """Errors must be handled gracefully"""
```

---

## 9. Test Data Management

### Test Fixtures

```python
# tests/fixtures.py

@pytest.fixture
def sample_chat_request():
    return {
        "message": "How do I integrate device X?",
        "conversation_id": "test-conv-123",
        "user_id": "test-user-456"
    }

@pytest.fixture
def mock_openai_response():
    return Mock(content="Mocked AI response")

@pytest.fixture
def sample_widgets():
    return [
        {"type": "text", "content": "Sample text"},
        {"type": "link", "url": "https://example.com"}
    ]
```

### Test Database

```python
# tests/conftest.py

@pytest.fixture(scope="session")
async def test_db():
    """Setup test database"""
    # Create test database
    # Yield for tests
    # Cleanup after tests

@pytest.fixture
async def clean_db(test_db):
    """Clean database before each test"""
    # Clear all data
    yield
    # Cleanup after test
```

---

## 10. Testing Tools & Frameworks

### Primary Tools
```python
pytest==8.3.4              # Test framework
pytest-asyncio==0.24.0     # Async test support
pytest-cov==6.0.0          # Coverage reporting
httpx==0.28.1              # Async HTTP client for testing
faker==33.1.0              # Test data generation
factory-boy==3.3.1         # Test fixture factories
```

### Mocking
```python
unittest.mock              # Mocking library
pytest-mock==3.14.0        # Pytest mock plugin
responses==0.25.4          # Mock HTTP responses
```

### Performance Testing
```python
locust==2.32.4             # Load testing
pytest-benchmark==5.1.0    # Benchmark tests
```

---

## 11. CI/CD Testing Pipeline

### Test Stages

```yaml
# .github/workflows/test.yml

stages:
  1. Unit Tests:
     - Run fast unit tests
     - Fail fast on errors
     
  2. Integration Tests:
     - Start dependencies (Redis, etc.)
     - Run integration tests
     
  3. Security Tests:
     - Dependency scanning
     - SAST (Static Analysis)
     
  4. E2E Tests:
     - Deploy to test environment
     - Run E2E test suite
     
  5. Performance Tests:
     - Run load tests (on PR to main)
     
  6. Coverage Report:
     - Generate coverage report
     - Fail if below threshold
```

### Test Automation

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test category
pytest -m unit
pytest -m integration
pytest -m e2e

# Run performance tests
pytest -m performance

# Run security tests
pytest -m security
```

---

## 12. Test Metrics & Reporting

### Tracked Metrics
- Total tests run
- Pass/fail rate
- Test execution time
- Code coverage percentage
- Flaky test rate
- Test maintenance time

### Coverage Reports
```bash
# Generate HTML coverage report
pytest --cov=src --cov-report=html

# View in browser
open htmlcov/index.html
```

### Continuous Monitoring
- Track test trends over time
- Identify slow tests
- Monitor flaky tests
- Coverage trend analysis

---

## Document Control

**Version**: 1.0  
**Last Updated**: 2026-01-31  
**Owner**: QA Lead  
**Review Frequency**: Monthly
