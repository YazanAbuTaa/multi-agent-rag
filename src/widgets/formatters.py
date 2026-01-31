"""Widget formatter for converting agent responses to widgets."""

from typing import List, Dict, Any, Optional
import uuid

from .types import (
    WidgetType,
    TextWidget,
    ImageWithTextWidget,
    LinkWidget,
    ActionButtonWidget,
    TableWidget,
    TableColumn,
    LineChartWidget,
    BarChartWidget,
    ChartSeries,
    ChartDataPoint,
)


class WidgetFormatter:
    """Formats agent responses into structured widgets."""

    @staticmethod
    def create_text_widget(content: str, style: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Create a text widget."""
        widget = TextWidget(
            id=str(uuid.uuid4()),
            content=content,
            style=style or {}
        )
        return widget.model_dump()

    @staticmethod
    def create_image_with_text_widget(
        title: str,
        image_url: str,
        text: str,
        alt_text: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create an image with text widget."""
        widget = ImageWithTextWidget(
            id=str(uuid.uuid4()),
            title=title,
            image_url=image_url,
            text=text,
            alt_text=alt_text
        )
        return widget.model_dump()

    @staticmethod
    def create_link_widget(
        text: str,
        url: str,
        description: Optional[str] = None,
        icon: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a link widget."""
        widget = LinkWidget(
            id=str(uuid.uuid4()),
            text=text,
            url=url,
            description=description,
            icon=icon
        )
        return widget.model_dump()

    @staticmethod
    def create_action_button_widget(
        label: str,
        action: str,
        params: Optional[Dict[str, Any]] = None,
        variant: str = "primary",
        icon: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create an action button widget."""
        widget = ActionButtonWidget(
            id=str(uuid.uuid4()),
            label=label,
            action=action,
            params=params or {},
            variant=variant,
            icon=icon
        )
        return widget.model_dump()

    @staticmethod
    def create_table_widget(
        columns: List[Dict[str, Any]],
        rows: List[Dict[str, Any]],
        title: Optional[str] = None,
        sortable: bool = True,
        searchable: bool = False,
        pagination: bool = False
    ) -> Dict[str, Any]:
        """Create a table widget."""
        table_columns = [
            TableColumn(**col) if isinstance(col, dict) else col
            for col in columns
        ]
        
        widget = TableWidget(
            id=str(uuid.uuid4()),
            title=title,
            columns=table_columns,
            rows=rows,
            sortable=sortable,
            searchable=searchable,
            pagination=pagination
        )
        return widget.model_dump()

    @staticmethod
    def create_line_chart_widget(
        title: str,
        series: List[Dict[str, Any]],
        x_axis_label: Optional[str] = None,
        y_axis_label: Optional[str] = None,
        show_legend: bool = True,
        show_grid: bool = True
    ) -> Dict[str, Any]:
        """Create a line chart widget."""
        chart_series = []
        for s in series:
            data_points = [
                ChartDataPoint(**dp) if isinstance(dp, dict) else dp
                for dp in s.get("data", [])
            ]
            chart_series.append(
                ChartSeries(
                    name=s["name"],
                    data=data_points,
                    color=s.get("color")
                )
            )
        
        widget = LineChartWidget(
            id=str(uuid.uuid4()),
            title=title,
            series=chart_series,
            x_axis_label=x_axis_label,
            y_axis_label=y_axis_label,
            show_legend=show_legend,
            show_grid=show_grid
        )
        return widget.model_dump()

    @staticmethod
    def create_bar_chart_widget(
        title: str,
        series: List[Dict[str, Any]],
        x_axis_label: Optional[str] = None,
        y_axis_label: Optional[str] = None,
        horizontal: bool = False,
        show_legend: bool = True,
        show_values: bool = True
    ) -> Dict[str, Any]:
        """Create a bar chart widget."""
        chart_series = []
        for s in series:
            data_points = [
                ChartDataPoint(**dp) if isinstance(dp, dict) else dp
                for dp in s.get("data", [])
            ]
            chart_series.append(
                ChartSeries(
                    name=s["name"],
                    data=data_points,
                    color=s.get("color")
                )
            )
        
        widget = BarChartWidget(
            id=str(uuid.uuid4()),
            title=title,
            series=chart_series,
            x_axis_label=x_axis_label,
            y_axis_label=y_axis_label,
            horizontal=horizontal,
            show_legend=show_legend,
            show_values=show_values
        )
        return widget.model_dump()

    @staticmethod
    def parse_agent_response(response: str) -> List[Dict[str, Any]]:
        """
        Parse agent response and extract widget specifications.
        
        This is a placeholder for more sophisticated parsing logic that would
        extract structured widget data from natural language responses.
        """
        # TODO: Implement intelligent parsing of agent responses
        # For now, return a simple text widget
        return [WidgetFormatter.create_text_widget(response)]
