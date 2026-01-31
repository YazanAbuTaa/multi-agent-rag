"""Unit tests for widget formatters."""

import pytest
from src.widgets.formatters import WidgetFormatter
from src.widgets.types import WidgetType


class TestWidgetFormatter:
    """Test widget formatter functionality."""

    def test_create_text_widget(self):
        """Should create valid text widget."""
        widget = WidgetFormatter.create_text_widget("Test content")
        
        assert widget["type"] == WidgetType.TEXT
        assert widget["content"] == "Test content"
        assert "id" in widget

    def test_create_text_widget_with_style(self):
        """Should create text widget with custom style."""
        style = {"color": "blue", "fontSize": "14px"}
        widget = WidgetFormatter.create_text_widget("Test", style=style)
        
        assert widget["style"] == style

    def test_create_link_widget(self):
        """Should create valid link widget."""
        widget = WidgetFormatter.create_link_widget(
            text="Click here",
            url="https://example.com",
            description="Test link"
        )
        
        assert widget["type"] == WidgetType.LINK
        assert widget["text"] == "Click here"
        assert widget["url"] == "https://example.com"
        assert widget["description"] == "Test link"

    def test_create_action_button_widget(self):
        """Should create valid action button widget."""
        widget = WidgetFormatter.create_action_button_widget(
            label="Open Ticket",
            action="create_ticket",
            params={"priority": "high"}
        )
        
        assert widget["type"] == WidgetType.ACTION_BUTTON
        assert widget["label"] == "Open Ticket"
        assert widget["action"] == "create_ticket"
        assert widget["params"]["priority"] == "high"

    def test_create_table_widget(self):
        """Should create valid table widget."""
        columns = [
            {"key": "id", "label": "ID"},
            {"key": "name", "label": "Name"}
        ]
        rows = [
            {"id": "1", "name": "Item 1"},
            {"id": "2", "name": "Item 2"}
        ]
        
        widget = WidgetFormatter.create_table_widget(
            columns=columns,
            rows=rows,
            title="Test Table"
        )
        
        assert widget["type"] == WidgetType.TABLE
        assert widget["title"] == "Test Table"
        assert len(widget["columns"]) == 2
        assert len(widget["rows"]) == 2

    def test_create_line_chart_widget(self):
        """Should create valid line chart widget."""
        series = [{
            "name": "Series 1",
            "data": [
                {"label": "A", "value": 10},
                {"label": "B", "value": 20}
            ]
        }]
        
        widget = WidgetFormatter.create_line_chart_widget(
            title="Test Chart",
            series=series
        )
        
        assert widget["type"] == WidgetType.LINE_CHART
        assert widget["title"] == "Test Chart"
        assert len(widget["series"]) == 1

    def test_create_bar_chart_widget(self):
        """Should create valid bar chart widget."""
        series = [{
            "name": "Series 1",
            "data": [
                {"label": "A", "value": 10},
                {"label": "B", "value": 20}
            ]
        }]
        
        widget = WidgetFormatter.create_bar_chart_widget(
            title="Test Chart",
            series=series,
            horizontal=True
        )
        
        assert widget["type"] == WidgetType.BAR_CHART
        assert widget["title"] == "Test Chart"
        assert widget["horizontal"] is True

    def test_widgets_have_unique_ids(self):
        """Each widget should have a unique ID."""
        widget1 = WidgetFormatter.create_text_widget("Widget 1")
        widget2 = WidgetFormatter.create_text_widget("Widget 2")
        
        assert widget1["id"] != widget2["id"]
