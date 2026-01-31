"""AI System Success Metrics Tracker.

Tracks architectural success metrics for production AI systems including:
- Accuracy & Hallucination
- Tool Calling Performance
- Governance & Compliance
- Security & Access Control
- Multi-tenant Isolation
"""

import redis
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from src.config import settings
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class MetricsTracker:
    """Track and aggregate AI system success metrics."""
    
    def __init__(self):
        """Initialize metrics tracker with Redis backend."""
        try:
            self.redis_client = redis.from_url(settings.redis_url, decode_responses=True)
            self.redis_client.ping()
        except Exception as e:
            logger.error(f"Failed to connect to Redis for metrics: {e}")
            self.redis_client = None
    
    # ============ Accuracy & Hallucination Metrics ============
    
    def record_response_accuracy(self, conversation_id: str, was_accurate: bool, user_feedback: Optional[str] = None):
        """Record whether a response was accurate (prevents hallucination)."""
        key = "metrics:accuracy:responses"
        self._increment(f"{key}:total")
        if was_accurate:
            self._increment(f"{key}:accurate")
        else:
            self._increment(f"{key}:inaccurate")
        
        if user_feedback:
            self._store_feedback(conversation_id, user_feedback)
    
    def record_rag_retrieval(self, query: str, num_results: int, relevance_scores: list):
        """Track RAG retrieval quality - critical for preventing hallucinations."""
        key = "metrics:rag:retrievals"
        self._increment(f"{key}:total")
        
        # Track average relevance score
        if relevance_scores:
            avg_score = sum(relevance_scores) / len(relevance_scores)
            self._store_metric(f"{key}:avg_relevance", avg_score)
            
            # Flag low relevance (potential hallucination risk)
            if avg_score < 0.5:
                self._increment(f"{key}:low_relevance")
    
    # ============ Tool Calling Accuracy ============
    
    def record_agent_routing(self, intended_agent: str, actual_agent: str, was_correct: bool):
        """Track supervisor routing accuracy - did it route to the right agent?"""
        key = "metrics:routing"
        self._increment(f"{key}:total")
        
        if was_correct:
            self._increment(f"{key}:correct")
        else:
            self._increment(f"{key}:incorrect")
            # Track specific misrouting patterns
            self._increment(f"{key}:misroute:{intended_agent}_to_{actual_agent}")
    
    def record_tool_execution(self, tool_name: str, success: bool, execution_time_ms: float):
        """Track tool/function calling success rate."""
        key = f"metrics:tools:{tool_name}"
        self._increment(f"{key}:total")
        
        if success:
            self._increment(f"{key}:success")
        else:
            self._increment(f"{key}:failure")
        
        # Track execution time
        self._store_metric(f"{key}:exec_time", execution_time_ms)
    
    # ============ Widget Generation Quality ============
    
    def record_widget_generation(self, widget_type: str, was_rendered: bool, user_interaction: bool):
        """Track widget generation success and user engagement."""
        key = f"metrics:widgets:{widget_type}"
        self._increment(f"{key}:generated")
        
        if was_rendered:
            self._increment(f"{key}:rendered")
        
        if user_interaction:
            self._increment(f"{key}:interacted")
    
    # ============ Governance & Compliance (GDPR) ============
    
    def record_pii_detection(self, conversation_id: str, pii_detected: bool, pii_type: Optional[str] = None):
        """Track PII detection and handling for GDPR compliance."""
        key = "metrics:governance:pii"
        self._increment(f"{key}:scans")
        
        if pii_detected:
            self._increment(f"{key}:detected")
            if pii_type:
                self._increment(f"{key}:type:{pii_type}")
    
    def record_data_retention(self, data_type: str, retention_days: int):
        """Track data retention policies for GDPR compliance."""
        key = f"metrics:governance:retention:{data_type}"
        self._store_metric(key, retention_days)
    
    def record_user_consent(self, user_id: str, consent_type: str, granted: bool):
        """Track user consent for GDPR compliance."""
        key = f"metrics:governance:consent:{consent_type}"
        if granted:
            self._increment(f"{key}:granted")
        else:
            self._increment(f"{key}:denied")
    
    def record_data_export(self, user_id: str, export_type: str):
        """Track GDPR data export requests (Right to Data Portability)."""
        key = "metrics:governance:exports"
        self._increment(f"{key}:total")
        self._increment(f"{key}:type:{export_type}")
    
    def record_data_deletion(self, user_id: str, deletion_type: str):
        """Track GDPR deletion requests (Right to be Forgotten)."""
        key = "metrics:governance:deletions"
        self._increment(f"{key}:total")
        self._increment(f"{key}:type:{deletion_type}")
    
    # ============ Security & Access Control ============
    
    def record_authentication(self, user_id: str, method: str, success: bool):
        """Track authentication attempts and methods."""
        key = "metrics:security:auth"
        self._increment(f"{key}:attempts")
        
        if success:
            self._increment(f"{key}:success")
        else:
            self._increment(f"{key}:failed")
            # Flag potential security issue
            self._increment(f"{key}:failed:{user_id}")
    
    def record_rate_limit(self, user_id: str, endpoint: str, was_limited: bool):
        """Track rate limiting for security."""
        key = "metrics:security:rate_limit"
        self._increment(f"{key}:requests")
        
        if was_limited:
            self._increment(f"{key}:limited")
            self._increment(f"{key}:limited:{endpoint}")
    
    def record_input_validation(self, input_type: str, passed: bool, threat_type: Optional[str] = None):
        """Track input validation and prompt injection attempts."""
        key = f"metrics:security:validation:{input_type}"
        self._increment(f"{key}:total")
        
        if passed:
            self._increment(f"{key}:passed")
        else:
            self._increment(f"{key}:failed")
            if threat_type:
                self._increment(f"metrics:security:threats:{threat_type}")
    
    # ============ Multi-tenant Isolation ============
    
    def record_tenant_access(self, tenant_id: str, resource_type: str, success: bool):
        """Track tenant data access for isolation verification."""
        key = f"metrics:tenancy:access:{tenant_id}"
        self._increment(f"{key}:total")
        
        if success:
            self._increment(f"{key}:success")
        else:
            # Critical: tenant isolation breach attempt
            self._increment(f"{key}:isolation_violation")
            logger.warning(f"Potential tenant isolation violation: {tenant_id} -> {resource_type}")
    
    def record_tenant_performance(self, tenant_id: str, latency_ms: float):
        """Track per-tenant performance to ensure fair resource allocation."""
        key = f"metrics:tenancy:performance:{tenant_id}"
        self._store_metric(f"{key}:latency", latency_ms)
    
    # ============ System Performance ============
    
    def record_latency(self, endpoint: str, latency_ms: float):
        """Track API endpoint latencies."""
        key = f"metrics:performance:latency:{endpoint}"
        self._store_metric(key, latency_ms)
    
    def record_token_usage(self, model: str, prompt_tokens: int, completion_tokens: int, cost_usd: float):
        """Track LLM token usage and costs."""
        key = f"metrics:llm:{model}"
        self._increment_by(f"{key}:prompt_tokens", prompt_tokens)
        self._increment_by(f"{key}:completion_tokens", completion_tokens)
        self._increment_by(f"{key}:total_cost", int(cost_usd * 10000))  # Store as cents * 100
    
    # ============ Helper Methods ============
    
    def _increment(self, key: str):
        """Increment a counter metric."""
        if self.redis_client:
            try:
                self.redis_client.incr(key)
                self.redis_client.expire(key, 86400 * 30)  # 30 days retention
            except Exception as e:
                logger.error(f"Failed to increment metric {key}: {e}")
    
    def _increment_by(self, key: str, amount: int):
        """Increment a counter by a specific amount."""
        if self.redis_client:
            try:
                self.redis_client.incrby(key, amount)
                self.redis_client.expire(key, 86400 * 30)
            except Exception as e:
                logger.error(f"Failed to increment metric {key}: {e}")
    
    def _store_metric(self, key: str, value: float):
        """Store a metric value (for averaging later)."""
        if self.redis_client:
            try:
                # Store in a list for statistical analysis
                self.redis_client.lpush(f"{key}:values", str(value))
                self.redis_client.ltrim(f"{key}:values", 0, 999)  # Keep last 1000 values
                self.redis_client.expire(f"{key}:values", 86400 * 30)
            except Exception as e:
                logger.error(f"Failed to store metric {key}: {e}")
    
    def _store_feedback(self, conversation_id: str, feedback: str):
        """Store user feedback."""
        if self.redis_client:
            try:
                key = f"metrics:feedback:{conversation_id}"
                self.redis_client.set(key, feedback, ex=86400 * 90)  # 90 days
            except Exception as e:
                logger.error(f"Failed to store feedback: {e}")
    
    # ============ Aggregation Methods ============
    
    def get_all_metrics(self) -> Dict[str, Any]:
        """Get aggregated metrics dashboard."""
        if not self.redis_client:
            return {"error": "Redis not available"}
        
        try:
            metrics = {
                "accuracy": self._get_accuracy_metrics(),
                "routing": self._get_routing_metrics(),
                "tools": self._get_tool_metrics(),
                "widgets": self._get_widget_metrics(),
                "governance": self._get_governance_metrics(),
                "security": self._get_security_metrics(),
                "tenancy": self._get_tenancy_metrics(),
                "performance": self._get_performance_metrics(),
            }
            return metrics
        except Exception as e:
            logger.error(f"Failed to get metrics: {e}")
            return {"error": str(e)}
    
    def _get_accuracy_metrics(self) -> Dict[str, Any]:
        """Get accuracy and hallucination prevention metrics."""
        total = self._get_value("metrics:accuracy:responses:total", 0)
        accurate = self._get_value("metrics:accuracy:responses:accurate", 0)
        
        return {
            "total_responses": total,
            "accurate_responses": accurate,
            "accuracy_rate": (accurate / total * 100) if total > 0 else 0,
            "rag_retrievals": self._get_value("metrics:rag:retrievals:total", 0),
            "low_relevance_retrievals": self._get_value("metrics:rag:retrievals:low_relevance", 0),
        }
    
    def _get_routing_metrics(self) -> Dict[str, Any]:
        """Get agent routing accuracy metrics."""
        total = self._get_value("metrics:routing:total", 0)
        correct = self._get_value("metrics:routing:correct", 0)
        
        return {
            "total_routings": total,
            "correct_routings": correct,
            "routing_accuracy": (correct / total * 100) if total > 0 else 0,
        }
    
    def _get_tool_metrics(self) -> Dict[str, Any]:
        """Get tool calling metrics."""
        # This would aggregate across all tools
        return {
            "tools_tracked": "Available via detailed endpoint",
        }
    
    def _get_widget_metrics(self) -> Dict[str, Any]:
        """Get widget generation metrics."""
        return {
            "widgets_tracked": "Available via detailed endpoint",
        }
    
    def _get_governance_metrics(self) -> Dict[str, Any]:
        """Get GDPR and compliance metrics."""
        return {
            "pii_scans": self._get_value("metrics:governance:pii:scans", 0),
            "pii_detected": self._get_value("metrics:governance:pii:detected", 0),
            "data_exports": self._get_value("metrics:governance:exports:total", 0),
            "data_deletions": self._get_value("metrics:governance:deletions:total", 0),
        }
    
    def _get_security_metrics(self) -> Dict[str, Any]:
        """Get security metrics."""
        auth_attempts = self._get_value("metrics:security:auth:attempts", 0)
        auth_success = self._get_value("metrics:security:auth:success", 0)
        
        return {
            "auth_attempts": auth_attempts,
            "auth_success_rate": (auth_success / auth_attempts * 100) if auth_attempts > 0 else 0,
            "rate_limited_requests": self._get_value("metrics:security:rate_limit:limited", 0),
            "validation_failures": self._get_value("metrics:security:validation:failed", 0),
        }
    
    def _get_tenancy_metrics(self) -> Dict[str, Any]:
        """Get multi-tenant isolation metrics."""
        return {
            "tenants_tracked": "Available via detailed endpoint",
            "isolation_violations": 0,  # Would aggregate across all tenants
        }
    
    def _get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics."""
        return {
            "performance_tracked": "Available via detailed endpoint",
        }
    
    def _get_value(self, key: str, default: int = 0) -> int:
        """Get a metric value from Redis."""
        if not self.redis_client:
            return default
        try:
            value = self.redis_client.get(key)
            return int(value) if value else default
        except:
            return default


# Global metrics tracker instance
metrics_tracker = MetricsTracker()
