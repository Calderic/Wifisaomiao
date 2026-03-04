"""Wifisaomiao 主应用"""

from typing import Optional

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.timer import Timer
from textual.widgets import Header, Footer, TabbedContent, TabPane, Static

from .ui.styles import STYLES
from .ui.dashboard import DashboardPanel
from .ui.signal_panel import SignalPanel
from .ui.channel_panel import ChannelPanel
from .ui.network_scan import NetworkScanPanel
from .ui.health_report import HealthReportPanel
from .ui.widgets.ascii_banner import AsciiBanner
from .data.scanner import WifiScanner
from .data.models import ScanResult
from .analysis.signal import composite_wifi_quality
from .analysis.history import SignalHistory


class WifisaomiaoApp(App):
    """WiFi 质量分析器 - 科技风 TUI"""

    CSS = STYLES
    TITLE = "Wifisaomiao"
    SUB_TITLE = "WiFi 质量分析器"

    BINDINGS = [
        Binding("r", "refresh", "刷新", show=True),
        Binding("q", "quit", "退出", show=True),
        Binding("t", "toggle_auto", "自动刷新", show=True),
        Binding("s", "sort_networks", "排序", show=True),
        Binding("e", "export_report", "导出", show=True),
        Binding("1", "tab_1", "仪表盘", show=False),
        Binding("2", "tab_2", "信号", show=False),
        Binding("3", "tab_3", "信道", show=False),
        Binding("4", "tab_4", "扫描", show=False),
        Binding("5", "tab_5", "报告", show=False),
    ]

    def __init__(self):
        super().__init__()
        self.scanner = WifiScanner()
        self.signal_history = SignalHistory()
        self._auto_interval = 3.0
        self._timer: Optional[Timer] = None

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with TabbedContent(id="tabs"):
            with TabPane("仪表盘", id="tab-dashboard"):
                yield DashboardPanel(self.signal_history, id="panel-dashboard")
            with TabPane("信号分析", id="tab-signal"):
                yield SignalPanel(self.signal_history, id="panel-signal")
            with TabPane("信道分析", id="tab-channels"):
                yield ChannelPanel(id="panel-channels")
            with TabPane("网络扫描", id="tab-scan"):
                yield NetworkScanPanel(id="panel-scan")
            with TabPane("健康报告", id="tab-report"):
                yield HealthReportPanel(id="panel-report")
        yield Footer()

    async def on_mount(self):
        """启动时执行首次扫描并开始自动刷新"""
        self.notify("正在扫描 WiFi...", timeout=2)
        await self._do_scan()
        self._start_auto_refresh()

    def _start_auto_refresh(self):
        if self._timer:
            self._timer.stop()
        if self._auto_interval > 0:
            self._timer = self.set_interval(
                self._auto_interval, self._do_scan, pause=False
            )

    async def _do_scan(self):
        """执行扫描并更新所有面板"""
        result = await self.scanner.scan()

        # 记录历史
        if result.current_network:
            net = result.current_network
            quality = composite_wifi_quality(net)
            self.signal_history.record(net.signal_dbm, net.noise_dbm, quality)

        # 更新所有面板
        self._update_panels(result)

    def _update_panels(self, result: ScanResult):
        try:
            self.query_one("#panel-dashboard", DashboardPanel).update_data(result)
        except Exception:
            pass
        try:
            self.query_one("#panel-signal", SignalPanel).update_data(result)
        except Exception:
            pass
        try:
            self.query_one("#panel-channels", ChannelPanel).update_data(result)
        except Exception:
            pass
        try:
            self.query_one("#panel-scan", NetworkScanPanel).update_data(result)
        except Exception:
            pass
        try:
            self.query_one("#panel-report", HealthReportPanel).update_data(result)
        except Exception:
            pass

    # === 操作 ===

    async def action_refresh(self):
        self.notify("扫描中...", timeout=1)
        await self._do_scan()
        self.notify("扫描完成", timeout=2)

    def action_toggle_auto(self):
        intervals = [3.0, 5.0, 10.0, 0.0]
        try:
            idx = intervals.index(self._auto_interval)
        except ValueError:
            idx = 0
        self._auto_interval = intervals[(idx + 1) % len(intervals)]
        self._start_auto_refresh()
        label = f"{self._auto_interval:.0f}s" if self._auto_interval else "关闭"
        self.notify(f"自动刷新: {label}", timeout=2)

    def action_sort_networks(self):
        try:
            self.query_one("#panel-scan", NetworkScanPanel).cycle_sort()
        except Exception:
            pass

    async def action_export_report(self):
        """导出健康报告到文件"""
        result = self.scanner.last_result
        if not result or not result.current_network:
            self.notify("无数据可导出", timeout=2)
            return

        import time
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"wifi_report_{timestamp}.txt"

        try:
            net = result.current_network
            from .analysis.network import overall_health_rating
            from .analysis.channel import recommend_best_channel
            from .data.models import Band

            health = overall_health_rating(net, result.all_networks)
            rec_2g = recommend_best_channel(result.all_networks, Band.TWO_GHZ)
            rec_5g = recommend_best_channel(result.all_networks, Band.FIVE_GHZ)

            lines = [
                "=" * 60,
                "  WIFISAOMIAO - WiFi 质量分析报告",
                f"  生成时间: {time.strftime('%Y-%m-%d %H:%M:%S')}",
                "=" * 60,
                "",
                f"  SSID: {net.display_name}",
                f"  频段: {net.channel.band.value}  信道: Ch {net.channel.number} ({net.channel.width}MHz)",
                f"  协议: {net.phy_mode}  安全: {net.security.value}",
                f"  信号: {net.signal_dbm} dBm  噪声: {net.noise_dbm} dBm  SNR: {net.snr} dB",
                f"  传输速率: {net.transmit_rate or '--'} Mbps",
                "",
                f"  综合等级: {health['grade']} ({health['health_score']:.0f}/100)",
                f"  信号质量: {health['quality_score']:.0f}/100",
                f"  干扰系数: {health['interference']['overall']:.2f} ({health['interference']['rating']})",
                f"  安全评分: {health['security_score']}/100",
                "",
                "  建议:",
            ]
            for rec in health["recommendations"]:
                lines.append(f"    - {rec}")

            lines.extend([
                "",
                f"  推荐信道: 2.4GHz → Ch {rec_2g['recommended']}  "
                f"5GHz → Ch {rec_5g['recommended']}",
                "",
                f"  扫描到 {len(result.all_networks)} 个网络",
                "=" * 60,
            ])

            with open(filename, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))

            self.notify(f"报告已导出: {filename}", timeout=3)
        except Exception as e:
            self.notify(f"导出失败: {e}", timeout=3)

    def action_tab_1(self):
        self.query_one("#tabs", TabbedContent).active = "tab-dashboard"

    def action_tab_2(self):
        self.query_one("#tabs", TabbedContent).active = "tab-signal"

    def action_tab_3(self):
        self.query_one("#tabs", TabbedContent).active = "tab-channels"

    def action_tab_4(self):
        self.query_one("#tabs", TabbedContent).active = "tab-scan"

    def action_tab_5(self):
        self.query_one("#tabs", TabbedContent).active = "tab-report"
