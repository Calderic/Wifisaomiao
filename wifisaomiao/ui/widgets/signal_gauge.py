"""信号强度仪表盘组件"""

from rich.text import Text

from textual.widget import Widget
from textual.reactive import reactive


class SignalGauge(Widget):
    """可视化信号强度仪表"""

    DEFAULT_CSS = """
    SignalGauge {
        height: auto;
        min-height: 5;
        padding: 1 2;
        background: #161b22;
        border: solid #30363d;
    }
    """

    signal_dbm = reactive(-100)
    noise_dbm = reactive(-100)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def render(self) -> Text:
        # 将 dBm 映射到 0-100 范围用于显示
        # -30 dBm = 100%, -90 dBm = 0%
        pct = max(0, min(100, (self.signal_dbm + 90) * 100 // 60))
        bar_width = 40
        filled = pct * bar_width // 100
        empty = bar_width - filled

        # 根据信号强度选择颜色
        if pct >= 80:
            color = "#05ffa1"
            label = "极强"
        elif pct >= 60:
            color = "#00f0ff"
            label = "强"
        elif pct >= 40:
            color = "#fcee0a"
            label = "中等"
        elif pct >= 20:
            color = "#ff8800"
            label = "弱"
        else:
            color = "#ff2a6d"
            label = "极弱"

        snr = self.signal_dbm - self.noise_dbm

        text = Text()
        text.append("  信号强度\n", style="bold #8b949e")
        text.append("  ╔", style="#30363d")
        text.append("═" * (bar_width + 2), style="#30363d")
        text.append("╗\n", style="#30363d")
        text.append("  ║ ", style="#30363d")
        text.append("█" * filled, style=f"bold {color}")
        text.append("░" * empty, style="#30363d")
        text.append(" ║", style="#30363d")
        text.append(f"  {self.signal_dbm} dBm\n", style=f"bold {color}")
        text.append("  ╚", style="#30363d")
        text.append("═" * (bar_width + 2), style="#30363d")
        text.append("╝", style="#30363d")
        text.append(f"  {label}\n", style=f"bold {color}")
        text.append(f"      噪声: {self.noise_dbm} dBm", style="#8b949e")
        text.append(f"  |  SNR: {snr} dB", style="#8b949e")
        text.append(f"  |  质量: {pct}%", style=f"{color}")

        return text

    def update_signal(self, signal_dbm: int, noise_dbm: int):
        self.signal_dbm = signal_dbm
        self.noise_dbm = noise_dbm
