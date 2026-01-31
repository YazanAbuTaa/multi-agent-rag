"""Base agent class and utilities."""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from src.config import settings
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class BaseAgent(ABC):
    """Base class for all agents in the system."""

    def __init__(self, name: str, description: str, model: Optional[ChatGoogleGenerativeAI] = None):
        """
        Initialize base agent.
        
        Args:
            name: Agent name
            description: Agent description and capabilities
            model: Language model to use (defaults to configured model)
        """
        self.name = name
        self.description = description
        self.model = model or ChatGoogleGenerativeAI(
            model=settings.gemini_model,
            temperature=0.7,
            google_api_key=settings.google_api_key
        )
        logger.info(f"Initialized agent: {name}")

    @abstractmethod
    async def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process the current state and return updated state.
        
        Args:
            state: Current state dictionary
            
        Returns:
            Updated state dictionary
        """
        pass

    def format_messages(self, messages: List[BaseMessage]) -> str:
        """Format message history for context."""
        formatted = []
        for msg in messages[-5:]:  # Last 5 messages for context
            role = "User" if isinstance(msg, HumanMessage) else "Assistant"
            formatted.append(f"{role}: {msg.content}")
        return "\n".join(formatted)

    async def invoke(self, prompt: str, context: Optional[str] = None) -> str:
        """
        Invoke the language model with a prompt.
        
        Args:
            prompt: The prompt to send
            context: Optional context to include
            
        Returns:
            Model response as string
        """
        full_prompt = f"{context}\n\n{prompt}" if context else prompt
        response = await self.model.ainvoke([HumanMessage(content=full_prompt)])
        return response.content


class AgentState(Dict[str, Any]):
    """Type definition for agent state."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Ensure required keys exist
        if "messages" not in self:
            self["messages"] = []
        if "next" not in self:
            self["next"] = None
        if "metadata" not in self:
            self["metadata"] = {}
