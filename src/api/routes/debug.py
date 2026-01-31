"""Debug endpoints for development and troubleshooting."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime
import psutil
import sys

from src.config import settings
from src.utils.logger import setup_logger
from src.utils.metrics_tracker import metrics_tracker

router = APIRouter()
logger = setup_logger(__name__)


class SystemInfo(BaseModel):
    """System information model."""
    python_version: str
    environment: str
    debug_mode: bool
    cpu_percent: float
    memory_percent: float
    disk_usage_percent: float


class ServiceHealth(BaseModel):
    """Service health model."""
    name: str
    status: str
    details: Optional[Dict[str, Any]] = None


class ExecutionStep(BaseModel):
    """Execution step in the agent workflow."""
    step: str
    agent: Optional[str]
    timestamp: datetime
    duration_ms: float
    input: Optional[str]
    output: Optional[str]
    metadata: Dict[str, Any]


class DebugTrace(BaseModel):
    """Debug trace for a request."""
    trace_id: str
    conversation_id: str
    user_message: str
    steps: List[ExecutionStep]
    total_duration_ms: float
    agent_used: str
    widgets_generated: int
    errors: List[str]


@router.get("/debug/system", response_model=SystemInfo)
async def get_system_info():
    """Get system information."""
    return SystemInfo(
        python_version=sys.version.split()[0],
        environment=settings.environment,
        debug_mode=settings.debug,
        cpu_percent=psutil.cpu_percent(interval=1),
        memory_percent=psutil.virtual_memory().percent,
        disk_usage_percent=psutil.disk_usage('/').percent
    )


@router.get("/debug/services", response_model=List[ServiceHealth])
async def check_services():
    """Check health of all dependent services."""
    services = []
    
    # Check PostgreSQL
    try:
        from src.utils.vector_store import device_vector_store
        count = device_vector_store.count_documents()
        services.append(ServiceHealth(
            name="PostgreSQL/PGVector",
            status="healthy",
            details={"documents": count}
        ))
    except Exception as e:
        services.append(ServiceHealth(
            name="PostgreSQL/PGVector",
            status="unhealthy",
            details={"error": str(e)}
        ))
    
    # Check Redis
    try:
        import redis
        r = redis.from_url(settings.redis_url)
        r.ping()
        info = r.info()
        services.append(ServiceHealth(
            name="Redis",
            status="healthy",
            details={
                "used_memory": info.get("used_memory_human"),
                "connected_clients": info.get("connected_clients")
            }
        ))
    except Exception as e:
        services.append(ServiceHealth(
            name="Redis",
            status="unhealthy",
            details={"error": str(e)}
        ))
    
    # Check Gemini API
    services.append(ServiceHealth(
        name="Google Gemini",
        status="configured" if settings.google_api_key != "your_google_api_key_here" else "not_configured",
        details={"model": settings.gemini_model}
    ))
    
    return services


@router.post("/debug/test-agent/{agent_name}")
async def test_agent(agent_name: str, message: str):
    """Test a specific agent in isolation."""
    from src.agents.supervisor import GenieMultiAgentSystem
    
    valid_agents = ["device_integrations", "feature", "tickets", "insights", "live_chat"]
    
    if agent_name not in valid_agents:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid agent. Valid agents: {', '.join(valid_agents)}"
        )
    
    try:
        system = GenieMultiAgentSystem()
        agent = system.agents[agent_name]
        
        # Create minimal state
        from langchain_core.messages import HumanMessage
        state = {
            "messages": [HumanMessage(content=message)],
            "metadata": {},
            "widgets": []
        }
        
        # Process
        start = datetime.utcnow()
        result = await agent.process(state)
        duration = (datetime.utcnow() - start).total_seconds() * 1000
        
        return {
            "agent": agent_name,
            "message": message,
            "response": result.get("messages", [])[-1].content if result.get("messages") else None,
            "widgets": result.get("widgets", []),
            "duration_ms": duration,
            "state": {k: v for k, v in result.items() if k not in ["messages"]}
        }
        
    except Exception as e:
        logger.error(f"Error testing agent {agent_name}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/debug/vector-search")
async def test_vector_search(query: str, table: str = "device_embeddings", k: int = 3):
    """Test vector store similarity search."""
    try:
        from src.utils.vector_store import PGVectorStore
        
        vector_store = PGVectorStore(table)
        results = vector_store.similarity_search(query, k=k)
        
        return {
            "query": query,
            "table": table,
            "results_count": len(results),
            "results": results
        }
    except Exception as e:
        logger.error(f"Error in vector search: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/debug/config")
async def get_config():
    """Get current configuration (sanitized)."""
    return {
        "gemini_model": settings.gemini_model,
        "embeddings_model": settings.embeddings_model,
        "environment": settings.environment,
        "debug": settings.debug,
        "redis_host": settings.redis_host,
        "postgres_host": settings.postgres_host,
        "langchain_tracing": settings.langchain_tracing_v2,
        "log_level": settings.log_level,
        # Never expose API keys!
        "api_keys_configured": {
            "gemini": settings.google_api_key != "your_google_api_key_here",
            "langsmith": bool(settings.langchain_api_key)
        }
    }


@router.get("/debug/agents")
async def get_agents_info():
    """Get information about all agents."""
    from src.agents.supervisor import GenieMultiAgentSystem
    
    try:
        system = GenieMultiAgentSystem()
        
        agents_info = []
        for name, agent in system.agents.items():
            agents_info.append({
                "name": name,
                "description": agent.description,
                "has_vector_store": hasattr(agent, 'vector_store') and agent.vector_store is not None
            })
        
        return {
            "supervisor_model": settings.gemini_model,
            "agents": agents_info,
            "total_agents": len(agents_info)
        }
    except Exception as e:
        logger.error(f"Error getting agents info: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/debug/simulate-routing")
async def simulate_routing(message: str):
    """Simulate supervisor routing without executing agents."""
    from src.agents.supervisor import GenieMultiAgentSystem
    from langchain_core.messages import HumanMessage, SystemMessage
    
    try:
        system = GenieMultiAgentSystem()
        
        # Create routing prompt
        agent_descriptions = "\n".join([
            f"- {name}: {agent.description}"
            for name, agent in system.agents.items()
        ])
        
        system_prompt = f"""You are Genie, a supervisor AI that routes user queries to the appropriate specialized agent.

Available agents:
{agent_descriptions}

Analyze the user's message and determine which agent should handle it.
Respond with ONLY the agent name, nothing else.

If the user wants to talk to a human or escalate, choose: live_chat
If the query doesn't fit any agent, choose: feature (as the general agent)
"""
        
        start = datetime.utcnow()
        response = await system.supervisor_llm.ainvoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"User message: {message}")
        ])
        duration = (datetime.utcnow() - start).total_seconds() * 1000
        
        chosen_agent = response.content.strip().lower()
        
        return {
            "message": message,
            "routed_to": chosen_agent,
            "valid": chosen_agent in system.agents,
            "duration_ms": duration,
            "all_agents": list(system.agents.keys())
        }
    except Exception as e:
        logger.error(f"Error simulating routing: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/debug/success-metrics")
async def get_success_metrics():
    """Get AI system success metrics dashboard."""
    try:
        metrics = metrics_tracker.get_all_metrics()
        return metrics
    except Exception as e:
        logger.error(f"Error getting success metrics: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
