"""Insights Agent for analytics and reporting."""

from typing import Dict, Any
from langchain_core.messages import HumanMessage

from .base import BaseAgent
from src.utils.logger import setup_logger
from src.widgets.formatters import WidgetFormatter

logger = setup_logger(__name__)


class InsightsAgent(BaseAgent):
    """
    Agent responsible for insights and analytics.
    
    Capabilities:
    - Device performance metrics
    - Site health reports
    - Trend analysis
    - Predictive insights
    """

    def __init__(self):
        super().__init__(
            name="insights",
            description="Provides analytics, metrics, and insights about device and site performance"
        )

    async def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Process insights requests."""
        messages = state.get("messages", [])
        last_message = messages[-1].content if messages else ""
        
        logger.info(f"InsightsAgent processing: {last_message[:50]}...")
        
        # Determine insight type
        if "performance" in last_message.lower() or "performing" in last_message.lower():
            result = await self._get_performance_insights(last_message)
        elif "attention" in last_message.lower() or "alert" in last_message.lower():
            result = await self._get_attention_sites(last_message)
        else:
            result = await self._handle_general_insights(last_message)
        
        state["messages"].append(HumanMessage(content=result["message"]))
        state["widgets"] = result.get("widgets", [])
        state["agent_used"] = self.name
        
        return state

    async def _get_performance_insights(self, message: str) -> Dict[str, Any]:
        """Generate device performance insights."""
        # TODO: Fetch real metrics from monitoring system
        
        widgets = [
            WidgetFormatter.create_line_chart_widget(
                title="Device Performance - Last 24 Hours",
                series=[
                    {
                        "name": "Uptime %",
                        "data": [
                            {"label": "00:00", "value": 98.5},
                            {"label": "04:00", "value": 99.2},
                            {"label": "08:00", "value": 97.8},
                            {"label": "12:00", "value": 99.5},
                            {"label": "16:00", "value": 98.9},
                            {"label": "20:00", "value": 99.1},
                        ],
                        "color": "#4CAF50"
                    }
                ],
                x_axis_label="Time",
                y_axis_label="Uptime %",
                show_legend=True,
                show_grid=True
            ),
            WidgetFormatter.create_bar_chart_widget(
                title="Device Status Overview",
                series=[
                    {
                        "name": "Devices",
                        "data": [
                            {"label": "Online", "value": 145},
                            {"label": "Offline", "value": 5},
                            {"label": "Warning", "value": 12},
                        ],
                        "color": "#2196F3"
                    }
                ],
                x_axis_label="Status",
                y_axis_label="Count",
                show_legend=False,
                show_values=True
            )
        ]
        
        return {
            "message": "Your devices are performing well today. 98.9% average uptime with 145 devices online.",
            "widgets": widgets
        }

    async def _get_attention_sites(self, message: str) -> Dict[str, Any]:
        """Get sites that need attention."""
        # TODO: Fetch real site health data
        
        attention_sites = [
            {"site": "Site A", "issue": "3 devices offline", "severity": "High", "duration": "2 hours"},
            {"site": "Site B", "issue": "High latency", "severity": "Medium", "duration": "30 minutes"},
            {"site": "Site C", "issue": "Low disk space", "severity": "Medium", "duration": "1 day"},
        ]
        
        widgets = [
            WidgetFormatter.create_table_widget(
                title="Sites Requiring Attention",
                columns=[
                    {"key": "site", "label": "Site", "type": "text"},
                    {"key": "issue", "label": "Issue", "type": "text"},
                    {"key": "severity", "label": "Severity", "type": "text"},
                    {"key": "duration", "label": "Duration", "type": "text"},
                ],
                rows=attention_sites,
                sortable=True
            ),
            WidgetFormatter.create_action_button_widget(
                label="View All Alerts",
                action="view_alerts",
                params={},
                variant="primary"
            )
        ]
        
        return {
            "message": f"I found {len(attention_sites)} sites that need attention:",
            "widgets": widgets
        }

    async def _handle_general_insights(self, message: str) -> Dict[str, Any]:
        """Handle general insights queries."""
        prompt = f"""You are an analytics expert. Answer the user's question about insights and analytics.

User Question: {message}

Provide helpful insights and suggest specific metrics they might want to see."""

        response = await self.invoke(prompt)
        
        return {
            "message": response,
            "widgets": []
        }
