"""Feature Agent with RAG capabilities."""

from typing import Dict, Any
from langchain_core.messages import HumanMessage

from .base import BaseAgent
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class FeatureAgent(BaseAgent):
    """
    Agent responsible for feature-related queries.
    
    This agent uses RAG to answer questions about:
    - Product features
    - Feature capabilities
    - Usage instructions
    - Feature limitations
    """

    def __init__(self):
        super().__init__(
            name="feature",
            description="Handles feature-related queries, capabilities, and usage instructions"
        )
        # Initialize vector store for feature documentation
        from src.utils.vector_store import feature_vector_store
        self.vector_store = feature_vector_store

    async def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Process feature queries."""
        messages = state.get("messages", [])
        last_message = messages[-1].content if messages else ""
        
        logger.info(f"FeatureAgent processing: {last_message[:50]}...")
        
        context = self._get_feature_context(last_message)
        
        prompt = f"""You are a product feature expert. Answer the user's question about product features.

User Question: {last_message}

Relevant Context:
{context}

Provide a clear, helpful response about the feature."""

        response = await self.invoke(prompt)
        
        state["messages"].append(HumanMessage(content=response))
        state["agent_used"] = self.name
        
        return state

    def _get_feature_context(self, query: str) -> str:
        """Retrieve relevant feature documentation."""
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
                logger.error(f"Error retrieving feature context: {e}")
        
        return "No specific documentation found. Providing general guidance."
