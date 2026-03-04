"""仪表盘面板 - 总览"""

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Static, Sparkline

from ..data.models import ScanResult
from ..analysis.signal import (
    composite_wifi_quality, signal_quality_score, quality_label,
    signal_strength_label,
)
from ..analysis.channel import interference_coefficient
from ..analysis.history import SignalHistory
from .widgets.metric_card import MetricCard


class DashboardPanel(VerticalScroll):
    """仪表盘总览面板"""

    DEFAULT_CSS = """
    DashboardPanel {
        height: 100%;
        width: 100%;
    }
    """

    def __init__(self, signal_history: SignalHistory, **kwargs):
        super().__init__(**kwargs)
        self.signal_history = signal_history

    def compose(self) -> ComposeResult:
        with Horizontal(classes="dashboard-top"):
            # 左侧：连接信息
            with Vertical(classes="dashboard-info panel"):
                yield Static("[bold #00f0ff]◈ 当前连接[/]", classes="panel-title")
                yield Static("未连接", id="dash-conn-info")

            # 右侧：质量评分
            with Vertical(classes="dashboard-score panel"):
                yield Static("[bold #00f0ff]◈ 质量评分[/]", classes="panel-title")
                yield Static("--", id="dash-quality-score")

        # 指标卡片行
        with Horizontal(classes="dashboard-metrics"):
            yield MetricCard("信号强度", "--", "-- dBm", id="dash-signal")
            yield MetricCard("信噪比", "--", "-- dB", id="dash-snr")
            yield MetricCard("干扰系数", "--", "--", id="dash-interference")
            yield MetricCard("传输速率", "--", "Mbps", id="dash-rate")

        # 信号历史
        with Vertical(classes="dashboard-history"):
            yield Static("[bold #00f0ff]◈ 信号趋势 (最近 2 分钟)[/]", classes="panel-title")
            yield Sparkline([], id="dash-sparkline")

    def update_data(self, result: ScanResult):
        net = result.current_network
        if not net:
            try:
                self.query_one("#dash-conn-info", Static).update(
                    "[dim #8b949e]未连接到 WiFi 网络[/]"
                )
                self.query_one("#dash-quality-score", Static).update(
                    "[dim #484f58]N/A[/]"
                )
            except Exception:
                pass
            return

        # 连接信息
        band_str = net.channel.band.value
        ch_str = f"Ch {net.channel.number} ({net.channel.width}MHz)"
        info_lines = (
            f"  [bold #e6edf3]SSID:[/] [#e6edf3]{net.display_name}[/]\n"
            f"  [bold #e6edf3]频段:[/] [#8b949e]{band_str}[/]  "
            f"[bold #e6edf3]信道:[/] [#8b949e]{ch_str}[/]\n"
            f"  [bold #e6edf3]协议:[/] [#8b949e]{net.phy_mode}[/]  "
            f"[bold #e6edf3]安全:[/] [#8b949e]{net.security.value}[/]\n"
            f"  [bold #e6edf3]速率:[/] [#8b949e]{net.transmit_rate or '--'} Mbps[/]  "
            f"[bold #e6edf3]MCS:[/] [#8b949e]{net.mcs_index if net.mcs_index is not None else '--'}[/]"
        )
        try:
            self.query_one("#dash-conn-info", Static).update(info_lines)
        except Exception:
            pass

        # 质量评分
        quality = composite_wifi_quality(net)
        label, color = quality_label(quality)
        bar_width = 25
        filled = int(quality * bar_width / 100)
        empty = bar_width - filled
        score_display = (
            f"\n  [{color} bold]{'█' * filled}[/][#30363d]{'░' * empty}[/]"
            f"  [{color} bold]{quality:.0f}[/][#8b949e]/100[/]\n"
            f"  [{color} bold]{label}[/]"
        )
        try:
            self.query_one("#dash-quality-score", Static).update(score_display)
        except Exception:
            pass

        # 指标卡片
        sig_label, sig_color = signal_strength_label(net.signal_dbm)
        try:
            self.query_one("#dash-signal", MetricCard).update_value(
                f"{net.signal_dbm} dBm", sig_color, sig_label
            )
        except Exception:
            pass

        snr = net.snr
        snr_color = "#05ffa1" if snr >= 25 else "#00f0ff" if snr >= 15 else "#fcee0a" if snr >= 10 else "#ff2a6d"
        try:
            self.query_one("#dash-snr", MetricCard).update_value(
                f"{snr} dB", snr_color, "良好" if snr >= 25 else "一般" if snr >= 15 else "较差"
            )
        except Exception:
            pass

        # 干扰系数
        all_nets = result.all_networks
        intf = interference_coefficient(net, all_nets)
        try:
            self.query_one("#dash-interference", MetricCard).update_value(
                f"{intf['overall']:.2f}", intf['rating_color'], intf['rating']
            )
        except Exception:
            pass

        # 传输速率
        rate = net.transmit_rate or 0
        rate_color = "#05ffa1" if rate >= 200 else "#00f0ff" if rate >= 100 else "#fcee0a" if rate >= 50 else "#ff8800"
        try:
            self.query_one("#dash-rate", MetricCard).update_value(
                f"{rate}", rate_color, "Mbps"
            )
        except Exception:
            pass

        # 信号历史 Sparkline
        history_data = self.signal_history.quality_list
        if history_data:
            try:
                sparkline = self.query_one("#dash-sparkline", Sparkline)
                sparkline.data = history_data
            except Exception:
                pass
