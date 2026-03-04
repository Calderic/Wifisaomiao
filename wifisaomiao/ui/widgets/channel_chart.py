"""信道占用图表组件"""

from typing import List

from textual.widgets import Static
from rich.text import Text

from ...data.models import Band, WifiNetwork


class ChannelChart(Static):
    """基于文本的信道占用柱状图"""

    def __init__(self, band: Band, **kwargs):
        super().__init__(**kwargs)
        self.band = band
        self._networks: List[WifiNetwork] = []

    def update_data(self, networks: List[WifiNetwork]):
        self._networks = networks
        self._render_chart()

    def _render_chart(self):
        if self.band == Band.TWO_GHZ:
            channels = list(range(1, 14))
            title = "2.4 GHz 信道占用"
        else:
            channels = [36, 40, 44, 48, 52, 56, 60, 64, 149, 153, 157, 161, 165]
            title = "5 GHz 信道占用"

        # 统计每个信道的网络数
        counts = {}
        for ch in channels:
            counts[ch] = sum(
                1 for net in self._networks
                if net.channel.number == ch and net.channel.band == self.band
            )

        max_count = max(counts.values()) if counts.values() else 1
        max_count = max(max_count, 1)
        chart_height = 8

        text = Text()
        text.append(f"  {title}\n", style="bold #00f0ff")
        text.append("\n")

        # 画柱状图（从上到下）
        for row in range(chart_height, 0, -1):
            threshold = row * max_count / chart_height
            line = "  "
            for ch in channels:
                count = counts[ch]
                if count >= threshold and count > 0:
                    # 根据拥堵程度着色
                    if count <= 1:
                        line_char = f"[#05ffa1] ██ [/]"
                    elif count <= 3:
                        line_char = f"[#fcee0a] ██ [/]"
                    else:
                        line_char = f"[#ff2a6d] ██ [/]"
                    text.append(" ██ ", style=self._count_color(count))
                else:
                    text.append("    ", style="#30363d")
            text.append(f"  {row * max_count // chart_height}" if row == chart_height else "")
            text.append("\n")

        # X 轴
        text.append("  ")
        for ch in channels:
            label = str(ch).center(4)
            text.append(label, style="#8b949e")
        text.append("\n")

        # 网络数标注
        text.append("  ")
        for ch in channels:
            c = counts[ch]
            label = str(c).center(4) if c > 0 else " ·  "
            text.append(label, style=self._count_color(c) if c > 0 else "#30363d")
        text.append("\n")

        self.update(text)

    def _count_color(self, count: int) -> str:
        if count == 0:
            return "#30363d"
        elif count == 1:
            return "#05ffa1"
        elif count <= 3:
            return "#fcee0a"
        return "#ff2a6d"
