"""Supervisor Agent - Orchestrates the multi-agent system using LangGraph."""

from typing import Dict, Any, List, Literal
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from src.config import settings
from src.utils.logger import setup_logger
from src.widgets.formatters import WidgetFormatter
from .base import AgentState
from .device_integrations import DeviceIntegrationsAgent
from .feature_agent import FeatureAgent
from .tickets_agent import TicketsAgent
from .insights_agent import InsightsAgent
from .live_chat_agent import LiveChatAgent

logger = setup_logger(__name__)


class GenieMultiAgentSystem:
    """
    Supervisor-based multi-agent system using LangGraph.
    
    The supervisor agent:
    1. Routes queries to appropriate specialized agents
    2. Formats responses into widgets
    3. Manages conversation flow
    """

    def __init__(self):
        """Initialize the multi-agent system."""
        logger.info("Initializing Genie Multi-Agent System...")
        
        # Initialize LLM for supervisor
        self.supervisor_llm = ChatGoogleGenerativeAI(
            model=settings.gemini_model,
            temperature=0.3,  # Lower temperature for routing decisions
            google_api_key=settings.google_api_key
        )
        
        # Initialize specialized agents
        self.agents = {
            "device_integrations": DeviceIntegrationsAgent(),
            "feature": FeatureAgent(),
            "tickets": TicketsAgent(),
            "insights": InsightsAgent(),
            "live_chat": LiveChatAgent(),
        }
        
        # Initialize the graph
        self.graph = self._create_graph()
        self.memory = MemorySaver()
        
        logger.info("Multi-agent system initialized successfully")

    def _create_graph(self) -> StateGraph:
        """Create the LangGraph workflow."""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("supervisor", self._supervisor_node)
        workflow.add_node("device_integrations", self._create_agent_node("device_integrations"))
        workflow.add_node("feature", self._create_agent_node("feature"))
        workflow.add_node("tickets", self._create_agent_node("tickets"))
        workflow.add_node("insights", self._create_agent_node("insights"))
        workflow.add_node("live_chat", self._create_agent_node("live_chat"))
        workflow.add_node("format_response", self._format_response_node)
        
        # Add edges
        workflow.set_entry_point("supervisor")
        
        # Conditional edges from supervisor to agents
        workflow.add_conditional_edges(
            "supervisor",
            self._route_to_agent,
            {
                "device_integrations": "device_integrations",
                "feature": "feature",
                "tickets": "tickets",
                "insights": "insights",
                "live_chat": "live_chat",
                "END": END,
            }
        )
        
        # All agents go to format_response
        for agent_name in self.agents.keys():
            workflow.add_edge(agent_name, "format_response")
        
        # format_response goes to END
        workflow.add_edge("format_response", END)
        
        return workflow.compile()

    async def _supervisor_node(self, state: AgentState) -> AgentState:
        """
        Supervisor node that decides which agent should handle the request.
        """
        messages = state.get("messages", [])
        last_message = messages[-1].content if messages else ""
        
        logger.info(f"Supervisor analyzing: {last_message[:50]}...")
        
        # Create routing prompt
        agent_descriptions = "\n".join([
            f"- {name}: {agent.description}"
            for name, agent in self.agents.items()
        ])
        
        system_prompt = f"""You are Genie, a supervisor AI that routes user queries to the appropriate specialized agent.

Available agents:
{agent_descriptions}

Analyze the user's message and determine which agent should handle it.
Respond with ONLY the agent name, nothing else.

If the user wants to talk to a human or escalate, choose: live_chat
If the query doesn't fit any agent, choose: feature (as the general agent)
"""

        response = await self.supervisor_llm.ainvoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"User message: {last_message}")
        ])
        
        chosen_agent = response.content.strip().lower()
        
        # Validate agent choice
        if chosen_agent not in self.agents:
            logger.warning(f"Invalid agent choice: {chosen_agent}, defaulting to feature")
            chosen_agent = "feature"
        
        logger.info(f"Supervisor routed to: {chosen_agent}")
        
        state["next"] = chosen_agent
        state["metadata"]["supervisor_choice"] = chosen_agent
        
        return state

    def _route_to_agent(self, state: AgentState) -> str:
        """Route to the appropriate agent based on supervisor decision."""
        return state.get("next", "feature")

    def _create_agent_node(self, agent_name: str):
        """Create an agent node function."""
        async def agent_node(state: AgentState) -> AgentState:
            agent = self.agents[agent_name]
            return await agent.process(state)
        
        agent_node.__name__ = f"{agent_name}_node"
        return agent_node

    async def _format_response_node(self, state: AgentState) -> AgentState:
        """
        Format the agent response into widgets.
        This is where the supervisor ensures proper widget formatting.
        """
        messages = state.get("messages", [])
        widgets = state.get("widgets", [])
        
        # If agent didn't provide widgets, create default text widget
        if not widgets:
            last_message = messages[-1].content if messages else "No response"
            widgets = [WidgetFormatter.create_text_widget(last_message)]
        
        state["widgets"] = widgets
        state["formatted"] = True
        
        logger.info(f"Response formatted with {len(widgets)} widgets")
        
        return state

    async def process_message(
        self,
        message: str,
        conversation_id: str,
        user_id: str = None,
        metadata: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Process a user message through the multi-agent system.
        
        Args:
            message: User message
            conversation_id: Conversation identifier
            user_id: User identifier
            metadata: Additional metadata
            
        Returns:
            Response dictionary with message, widgets, and metadata
        """
        logger.info(f"Processing message for conversation: {conversation_id}")
        
        # Initialize state
        initial_state = AgentState(
            messages=[HumanMessage(content=message)],
            conversation_id=conversation_id,
            user_id=user_id,
            metadata=metadata or {},
            widgets=[],
            next=None,
            formatted=False
        )
        
        # Run the graph
        try:
            result = await self.graph.ainvoke(initial_state)
            
            # Extract response
            response_message = result["messages"][-1].content if result.get("messages") else message
            widgets = result.get("widgets", [])
            agent_used = result.get("agent_used", "unknown")
            
            return {
                "message": response_message,
                "widgets": widgets,
                "agent_used": agent_used,
                "metadata": result.get("metadata", {})
            }
            
        except Exception as e:
            logger.error(f"Error processing message: {e}", exc_info=True)
            
            # Return error response with widget
            return {
                "message": "I apologize, but I encountered an error processing your request. Please try again.",
                "widgets": [
                    WidgetFormatter.create_text_widget(
                        "❌ An error occurred. Our team has been notified."
                    )
                ],
                "agent_used": "error_handler",
                "metadata": {"error": str(e)}
            }

    def get_agent_info(self) -> Dict[str, Any]:
        """Get information about all agents in the system."""
        return {
            "system": "Genie Multi-Agent RAG System",
            "architecture": "Supervisor-based with LangGraph",
            "agents": [
                {
                    "name": name,
                    "description": agent.description
                }
                for name, agent in self.agents.items()
            ]
        }
