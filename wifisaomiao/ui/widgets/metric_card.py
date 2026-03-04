"""通用指标卡片组件"""

from textual.app import ComposeResult
from textual.widget import Widget
from textual.widgets import Static


class MetricCard(Widget):
    """显示单个指标的紧凑卡片"""

    DEFAULT_CSS = """
    MetricCard {
        background: #161b22;
        border: solid #30363d;
        padding: 1 2;
        height: auto;
        min-width: 18;
    }
    MetricCard:hover {
        border: solid #00f0ff;
    }
    MetricCard .mc-value {
        color: #00f0ff;
        text-style: bold;
        text-align: center;
        width: 100%;
    }
    MetricCard .mc-label {
        color: #8b949e;
        text-align: center;
        width: 100%;
    }
    MetricCard .mc-sub {
        color: #484f58;
        text-align: center;
        width: 100%;
    }
    """

    def __init__(
        self,
        label: str,
        value: str = "--",
        sub: str = "",
        value_color: str = "#00f0ff",
        **kwargs,
    ):
        super().__init__(**kwargs)
        self._label = label
        self._value = value
        self._sub = sub
        self._value_color = value_color

    def compose(self) -> ComposeResult:
        yield Static(self._value, classes="mc-value", id=f"mcv-{self.id or id(self)}")
        yield Static(self._label, classes="mc-label")
        if self._sub:
            yield Static(self._sub, classes="mc-sub", id=f"mcs-{self.id or id(self)}")

    def update_value(self, value: str, color: str = "", sub: str = ""):
        try:
            value_widget = self.query_one(".mc-value", Static)
            value_widget.update(value)
            if color:
                value_widget.styles.color = color
            if sub is not None:
                sub_widgets = self.query(".mc-sub")
                if sub_widgets:
                    sub_widgets.first(Static).update(sub)
        except Exception:
            pass
