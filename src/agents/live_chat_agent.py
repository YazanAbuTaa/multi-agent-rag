"""Live Chat Agent for real-time human support."""

from typing import Dict, Any
from langchain_core.messages import HumanMessage

from .base import BaseAgent
from src.utils.logger import setup_logger
from src.widgets.formatters import WidgetFormatter

logger = setup_logger(__name__)


class LiveChatAgent(BaseAgent):
    """
    Agent responsible for initiating live chat with human support.
    
    Capabilities:
    - Check support availability
    - Initiate chat sessions
    - Queue management
    - Handoff to human agents
    """

    def __init__(self):
        super().__init__(
            name="live_chat",
            description="Handles live chat requests and connects users with human support agents"
        )

    async def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Process live chat requests."""
        messages = state.get("messages", [])
        last_message = messages[-1].content if messages else ""
        
        logger.info(f"LiveChatAgent processing: {last_message[:50]}...")
        
        # Check support availability
        availability = await self._check_availability()
        
        if availability["available"]:
            result = await self._initiate_chat(last_message, availability)
        else:
            result = await self._handle_unavailable(availability)
        
        state["messages"].append(HumanMessage(content=result["message"]))
        state["widgets"] = result.get("widgets", [])
        state["agent_used"] = self.name
        
        return state

    async def _check_availability(self) -> Dict[str, Any]:
        """Check if human support agents are available."""
        # TODO: Integrate with actual support system
        # Mock response
        return {
            "available": True,
            "wait_time": "2 minutes",
            "agents_online": 5,
            "queue_position": 1
        }

    async def _initiate_chat(self, message: str, availability: Dict[str, Any]) -> Dict[str, Any]:
        """Initiate a live chat session."""
        session_id = "CHAT-" + "ABC123"  # TODO: Generate real session ID
        
        widgets = [
            WidgetFormatter.create_text_widget(
                "🟢 Live support is available!"
            ),
            WidgetFormatter.create_action_button_widget(
                label=f"Start Chat (Wait time: {availability['wait_time']})",
                action="start_live_chat",
                params={
                    "session_id": session_id,
                    "initial_message": message
                },
                variant="primary",
                icon="chat"
            ),
            WidgetFormatter.create_link_widget(
                text="View FAQ while you wait",
                url="/faq",
                description="Common questions and answers"
            )
        ]
        
        return {
            "message": f"I can connect you with a live support agent. Currently {availability['agents_online']} agents online.",
            "widgets": widgets
        }

    async def _handle_unavailable(self, availability: Dict[str, Any]) -> Dict[str, Any]:
        """Handle case when live support is unavailable."""
        widgets = [
            WidgetFormatter.create_text_widget(
                "🔴 Live support is currently offline."
            ),
            WidgetFormatter.create_action_button_widget(
                label="Leave a Message",
                action="leave_message",
                params={},
                variant="secondary"
            ),
            WidgetFormatter.create_action_button_widget(
                label="Open a Ticket",
                action="create_ticket",
                params={},
                variant="primary"
            )
        ]
        
        return {
            "message": "Our live support team is currently offline. Support hours: Mon-Fri 9AM-5PM EST. You can leave a message or open a ticket.",
            "widgets": widgets
        }
