"""Device Integrations Agent with RAG capabilities."""

from typing import Dict, Any
from langchain_core.messages import HumanMessage

from .base import BaseAgent
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class DeviceIntegrationsAgent(BaseAgent):
    """
    Agent responsible for device integration queries.
    
    This agent uses RAG to answer questions about:
    - Device compatibility
    - Integration methods
    - API endpoints
    - Device-specific features
    """

    def __init__(self):
        super().__init__(
            name="device_integrations",
            description="Handles device integration queries, compatibility, and API documentation"
        )
        # Initialize vector store for device documentation
        from src.utils.vector_store import device_vector_store
        self.vector_store = device_vector_store

    async def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Process device integration queries."""
        messages = state.get("messages", [])
        last_message = messages[-1].content if messages else ""
        
        logger.info(f"DeviceIntegrationsAgent processing: {last_message[:50]}...")
        
        # TODO: Implement RAG retrieval
        # 1. Retrieve relevant device documentation
        # 2. Generate response using retrieved context
        
        context = self._get_device_context(last_message)
        
        prompt = f"""You are a device integration specialist. Answer the user's question about device integrations.

User Question: {last_message}

Relevant Context:
{context}

Provide a clear, technical response about device integrations."""

        response = await self.invoke(prompt)
        
        state["messages"].append(HumanMessage(content=response))
        state["agent_used"] = self.name
        
        return state

    def _get_device_context(self, query: str) -> str:
        """Retrieve relevant device documentation."""
        if self.vector_store:
            try:
                results = self.vector_store.similarity_search(query, k=3)
                if results:
                    context_parts = []
                    for i, result in enumerate(results, 1):
                        context_parts.append(
                            f"[Document {i} - Similarity: {result['similarity']:.2f}]\n"
                            f"{result['content']}\n"
                        )
                    return "\n".join(context_parts)
            except Exception as e:
                logger.error(f"Error retrieving device context: {e}")
        
        return "No specific documentation found. Providing general guidance."
