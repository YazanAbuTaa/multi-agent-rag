"""Chat API endpoints."""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid

from src.agents.supervisor import GenieMultiAgentSystem
from src.utils.logger import setup_logger

router = APIRouter()
logger = setup_logger(__name__)


class ChatMessage(BaseModel):
    """Chat message model."""
    role: str = Field(..., description="Message role: 'user' or 'assistant'")
    content: str = Field(..., description="Message content")


class ChatRequest(BaseModel):
    """Chat request model."""
    message: str = Field(..., description="User message", min_length=1)
    conversation_id: Optional[str] = Field(None, description="Conversation ID for context")
    user_id: Optional[str] = Field(None, description="User ID for tracking")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional metadata")


class WidgetResponse(BaseModel):
    """Widget response model."""
    type: str = Field(..., description="Widget type")
    
    class Config:
        extra = "allow"  # Allow additional fields from different widget types


class ChatResponse(BaseModel):
    """Chat response model."""
    conversation_id: str = Field(..., description="Conversation ID")
    message: str = Field(..., description="Response message")
    widgets: List[Dict[str, Any]] = Field(default_factory=list, description="Response widgets")
    agent_used: str = Field(..., description="Which agent handled the request")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    processing_time_ms: float = Field(..., description="Processing time in milliseconds")
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ConversationHistory(BaseModel):
    """Conversation history model."""
    conversation_id: str
    messages: List[ChatMessage]
    created_at: datetime
    updated_at: datetime


# Initialize the multi-agent system
# Note: This should be initialized in the lifespan and passed via dependency injection in production
agent_system = None


def get_agent_system() -> GenieMultiAgentSystem:
    """Get or initialize the agent system."""
    global agent_system
    if agent_system is None:
        try:
            logger.info("Initializing multi-agent system...")
            agent_system = GenieMultiAgentSystem()
            logger.info("Multi-agent system initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize multi-agent system: {e}", exc_info=True)
            raise
    return agent_system


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, background_tasks: BackgroundTasks):
    """
    Main chat endpoint.
    
    Processes user messages through the multi-agent system and returns
    formatted responses with appropriate widgets.
    """
    start_time = datetime.utcnow()
    
    try:
        # Generate or use existing conversation ID
        conversation_id = request.conversation_id or str(uuid.uuid4())
        
        logger.info(f"Processing chat request: {request.message[:50]}...")
        logger.info(f"Conversation ID: {conversation_id}")
        
        # Get agent system
        system = get_agent_system()
        
        # Process the message through the multi-agent system
        result = await system.process_message(
            message=request.message,
            conversation_id=conversation_id,
            user_id=request.user_id,
            metadata=request.metadata
        )
        
        # Calculate processing time
        processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        # Log to background (for analytics)
        background_tasks.add_task(
            log_conversation,
            conversation_id=conversation_id,
            user_message=request.message,
            response=result
        )
        
        return ChatResponse(
            conversation_id=conversation_id,
            message=result["message"],
            widgets=result["widgets"],
            agent_used=result["agent_used"],
            timestamp=datetime.utcnow(),
            processing_time_ms=processing_time,
            metadata=result.get("metadata", {})
        )
        
    except Exception as e:
        logger.error(f"Error processing chat request: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error processing request: {str(e)}"
        )


@router.get("/conversations/{conversation_id}", response_model=ConversationHistory)
async def get_conversation(conversation_id: str):
    """
    Get conversation history by ID.
    """
    # TODO: Implement conversation retrieval from Redis
    raise HTTPException(
        status_code=501,
        detail="Conversation history retrieval not yet implemented"
    )


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """
    Delete a conversation and its history.
    """
    # TODO: Implement conversation deletion from Redis
    return {"message": "Conversation deleted", "conversation_id": conversation_id}


async def log_conversation(conversation_id: str, user_message: str, response: dict):
    """Background task to log conversation for analytics."""
    # TODO: Implement logging to database/analytics system
    logger.info(f"Logged conversation: {conversation_id}")
