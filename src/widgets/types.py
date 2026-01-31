"""Widget type definitions."""

from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class WidgetType(str, Enum):
    """Supported widget types."""
    TEXT = "text"
    IMAGE_WITH_TEXT = "image_with_text"
    LINK = "link"
    ACTION_BUTTON = "action_button"
    TABLE = "table"
    LINE_CHART = "line_chart"
    BAR_CHART = "bar_chart"


class BaseWidget(BaseModel):
    """Base widget model."""
    type: WidgetType
    id: Optional[str] = None


class TextWidget(BaseWidget):
    """Text widget for displaying formatted text."""
    type: WidgetType = WidgetType.TEXT
    content: str = Field(..., description="Text content")
    style: Optional[Dict[str, Any]] = Field(default_factory=dict, description="CSS-like styling")


class ImageWithTextWidget(BaseWidget):
    """Image with text and title widget."""
    type: WidgetType = WidgetType.IMAGE_WITH_TEXT
    title: str = Field(..., description="Widget title")
    image_url: str = Field(..., description="Image URL or base64 data")
    text: str = Field(..., description="Descriptive text")
    alt_text: Optional[str] = Field(None, description="Alternative text for accessibility")


class LinkWidget(BaseWidget):
    """Link widget for displaying clickable links."""
    type: WidgetType = WidgetType.LINK
    text: str = Field(..., description="Link text")
    url: str = Field(..., description="Target URL")
    description: Optional[str] = Field(None, description="Link description")
    icon: Optional[str] = Field(None, description="Icon URL or class")


class ActionButtonWidget(BaseWidget):
    """Action button widget for triggering actions."""
    type: WidgetType = WidgetType.ACTION_BUTTON
    label: str = Field(..., description="Button label")
    action: str = Field(..., description="Action identifier")
    params: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Action parameters")
    variant: str = Field(default="primary", description="Button style variant")
    icon: Optional[str] = Field(None, description="Button icon")


class TableColumn(BaseModel):
    """Table column definition."""
    key: str = Field(..., description="Column key")
    label: str = Field(..., description="Column display label")
    type: str = Field(default="text", description="Column data type")
    sortable: bool = Field(default=True, description="Whether column is sortable")


class TableWidget(BaseWidget):
    """Table widget for displaying tabular data."""
    type: WidgetType = WidgetType.TABLE
    title: Optional[str] = Field(None, description="Table title")
    columns: List[TableColumn] = Field(..., description="Table columns")
    rows: List[Dict[str, Any]] = Field(..., description="Table rows")
    sortable: bool = Field(default=True, description="Enable sorting")
    searchable: bool = Field(default=False, description="Enable search")
    pagination: bool = Field(default=False, description="Enable pagination")


class ChartDataPoint(BaseModel):
    """Chart data point."""
    label: str = Field(..., description="Data point label")
    value: float = Field(..., description="Data point value")


class ChartSeries(BaseModel):
    """Chart data series."""
    name: str = Field(..., description="Series name")
    data: List[ChartDataPoint] = Field(..., description="Series data points")
    color: Optional[str] = Field(None, description="Series color")


class LineChartWidget(BaseWidget):
    """Line chart widget for displaying trends."""
    type: WidgetType = WidgetType.LINE_CHART
    title: str = Field(..., description="Chart title")
    series: List[ChartSeries] = Field(..., description="Chart data series")
    x_axis_label: Optional[str] = Field(None, description="X-axis label")
    y_axis_label: Optional[str] = Field(None, description="Y-axis label")
    show_legend: bool = Field(default=True, description="Show legend")
    show_grid: bool = Field(default=True, description="Show grid lines")


class BarChartWidget(BaseWidget):
    """Bar chart widget for comparing values."""
    type: WidgetType = WidgetType.BAR_CHART
    title: str = Field(..., description="Chart title")
    series: List[ChartSeries] = Field(..., description="Chart data series")
    x_axis_label: Optional[str] = Field(None, description="X-axis label")
    y_axis_label: Optional[str] = Field(None, description="Y-axis label")
    horizontal: bool = Field(default=False, description="Horizontal orientation")
    show_legend: bool = Field(default=True, description="Show legend")
    show_values: bool = Field(default=True, description="Show values on bars")
