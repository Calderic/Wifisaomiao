"""信道分析面板"""

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Static

from ..data.models import ScanResult, Band
from ..analysis.channel import (
    channel_congestion, recommend_best_channel, interference_coefficient,
)
from .widgets.channel_chart import ChannelChart


class ChannelPanel(VerticalScroll):
    """信道分析面板"""

    DEFAULT_CSS = """
    ChannelPanel {
        height: 100%;
        width: 100%;
    }
    """

    def compose(self) -> ComposeResult:
        with Horizontal(classes="channel-charts"):
            with Vertical(classes="channel-chart-box"):
                yield ChannelChart(Band.TWO_GHZ, id="ch-chart-2g")
            with Vertical(classes="channel-chart-box"):
                yield ChannelChart(Band.FIVE_GHZ, id="ch-chart-5g")

        with Vertical(classes="channel-recommend"):
            yield Static("[bold #00f0ff]◈ 信道推荐 & 干扰分析[/]")
            yield Static("", id="ch-recommend-text")

    def update_data(self, result: ScanResult):
        all_nets = result.all_networks

        # 更新图表
        try:
            self.query_one("#ch-chart-2g", ChannelChart).update_data(all_nets)
            self.query_one("#ch-chart-5g", ChannelChart).update_data(all_nets)
        except Exception:
            pass

        # 推荐分析
        rec_2g = recommend_best_channel(all_nets, Band.TWO_GHZ)
        rec_5g = recommend_best_channel(all_nets, Band.FIVE_GHZ)

        text_parts = []

        # 当前网络干扰
        if result.current_network:
            net = result.current_network
            intf = interference_coefficient(net, all_nets)
            text_parts.append(
                f"  [bold #e6edf3]当前信道:[/] Ch {net.channel.number} "
                f"({net.channel.band.value}, {net.channel.width}MHz)\n"
                f"  同频干扰: [{intf['rating_color']}]{intf['co_channel']:.2f}[/]  "
                f"邻频干扰: [{intf['rating_color']}]{intf['adjacent_channel']:.2f}[/]  "
                f"拥堵度: [{intf['rating_color']}]{intf['congestion']:.2f}[/]  "
                f"综合: [{intf['rating_color']}]{intf['overall']:.2f} ({intf['rating']})[/]\n"
            )

        # 2.4GHz 推荐
        best_2g = rec_2g["recommended"]
        cong_2g = rec_2g["congestion_score"]
        text_parts.append(
            f"\n  [bold #bc8cff]2.4GHz 推荐信道:[/] "
            f"[bold #05ffa1]Ch {best_2g}[/] (拥堵度: {cong_2g:.2f})"
        )

        # 显示 2.4GHz 三个非重叠信道对比
        text_parts.append("\n  非重叠信道对比: ")
        for ch in [1, 6, 11]:
            info = rec_2g["all_channels"].get(ch, {})
            cnt = info.get("network_count", 0)
            score = info.get("congestion_score", 0)
            color = "#05ffa1" if score < 0.2 else "#fcee0a" if score < 0.5 else "#ff2a6d"
            marker = " ◀ 推荐" if ch == best_2g else ""
            text_parts.append(
                f"\n    Ch {ch:>2}: [{color}]{cnt} 个网络, 拥堵 {score:.2f}[/]{marker}"
            )

        # 5GHz 推荐
        best_5g = rec_5g["recommended"]
        cong_5g = rec_5g["congestion_score"]
        text_parts.append(
            f"\n\n  [bold #bc8cff]5GHz 推荐信道:[/] "
            f"[bold #05ffa1]Ch {best_5g}[/] (拥堵度: {cong_5g:.2f})"
        )

        try:
            self.query_one("#ch-recommend-text", Static).update("".join(text_parts))
        except Exception:
            pass
