"""Tickets Agent for managing support tickets."""

from typing import Dict, Any
from langchain_core.messages import HumanMessage

from .base import BaseAgent
from src.utils.logger import setup_logger
from src.widgets.formatters import WidgetFormatter

logger = setup_logger(__name__)


class TicketsAgent(BaseAgent):
    """
    Agent responsible for ticket management.
    
    Capabilities:
    - Open new tickets
    - Retrieve open tickets
    - Update ticket status
    - Search tickets
    """

    def __init__(self):
        super().__init__(
            name="tickets",
            description="Manages support tickets: create, retrieve, update, and search"
        )

    async def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Process ticket-related requests."""
        messages = state.get("messages", [])
        last_message = messages[-1].content if messages else ""
        
        logger.info(f"TicketsAgent processing: {last_message[:50]}...")
        
        # Determine action
        action = self._determine_action(last_message)
        
        if action == "open_ticket":
            result = await self._open_ticket(last_message)
        elif action == "get_tickets":
            result = await self._get_tickets(last_message)
        elif action == "search_tickets":
            result = await self._search_tickets(last_message)
        else:
            result = await self._handle_general_query(last_message)
        
        state["messages"].append(HumanMessage(content=result["message"]))
        state["widgets"] = result.get("widgets", [])
        state["agent_used"] = self.name
        
        return state

    def _determine_action(self, message: str) -> str:
        """Determine what action to take based on the message."""
        message_lower = message.lower()
        
        if any(word in message_lower for word in ["open", "create", "new ticket"]):
            return "open_ticket"
        elif any(word in message_lower for word in ["get", "show", "list", "view tickets"]):
            return "get_tickets"
        elif "search" in message_lower:
            return "search_tickets"
        else:
            return "general"

    async def _open_ticket(self, message: str) -> Dict[str, Any]:
        """Open a new support ticket."""
        # TODO: Implement actual ticket creation in ticketing system
        ticket_id = "TKT-12345"
        
        widgets = [
            WidgetFormatter.create_text_widget(
                f"✅ Ticket {ticket_id} has been created successfully."
            ),
            WidgetFormatter.create_action_button_widget(
                label="View Ticket",
                action="view_ticket",
                params={"ticket_id": ticket_id},
                variant="primary"
            )
        ]
        
        return {
            "message": f"I've created ticket {ticket_id} for you.",
            "widgets": widgets
        }

    async def _get_tickets(self, message: str) -> Dict[str, Any]:
        """Retrieve open tickets."""
        # TODO: Fetch real tickets from database
        mock_tickets = [
            {"id": "TKT-12345", "subject": "Device offline", "status": "Open", "priority": "High"},
            {"id": "TKT-12344", "subject": "Integration issue", "status": "In Progress", "priority": "Medium"},
            {"id": "TKT-12343", "subject": "Feature request", "status": "Open", "priority": "Low"},
        ]
        
        widgets = [
            WidgetFormatter.create_table_widget(
                title="Open Tickets",
                columns=[
                    {"key": "id", "label": "Ticket ID", "type": "text"},
                    {"key": "subject", "label": "Subject", "type": "text"},
                    {"key": "status", "label": "Status", "type": "text"},
                    {"key": "priority", "label": "Priority", "type": "text"},
                ],
                rows=mock_tickets,
                sortable=True,
                searchable=True
            )
        ]
        
        return {
            "message": f"Here are your {len(mock_tickets)} open tickets:",
            "widgets": widgets
        }

    async def _search_tickets(self, message: str) -> Dict[str, Any]:
        """Search for tickets."""
        # TODO: Implement ticket search
        return {
            "message": "Ticket search functionality will be implemented.",
            "widgets": []
        }

    async def _handle_general_query(self, message: str) -> Dict[str, Any]:
        """Handle general ticket-related queries."""
        prompt = f"""You are a support ticket assistant. Answer the user's question about tickets.

User Question: {message}

Provide helpful information about ticket management."""

        response = await self.invoke(prompt)
        
        return {
            "message": response,
            "widgets": []
        }
