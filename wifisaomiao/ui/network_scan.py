"""网络扫描面板"""

from textual.app import ComposeResult
from textual.containers import Vertical, VerticalScroll
from textual.widgets import Static, DataTable

from ..data.models import ScanResult, WifiNetwork
from ..analysis.signal import signal_quality_score, composite_wifi_quality, quality_label


class NetworkScanPanel(VerticalScroll):
    """周围网络扫描表格"""

    DEFAULT_CSS = """
    NetworkScanPanel {
        height: 100%;
        width: 100%;
    }
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._sort_key = "signal"
        self._networks = []
        self._table_initialized = False

    def compose(self) -> ComposeResult:
        with Vertical(classes="scan-header"):
            yield Static(
                "[bold #00f0ff]◈ 周围 WiFi 网络[/]  "
                "[#8b949e]按 [bold]S[/] 切换排序[/]",
                id="scan-title"
            )

        yield DataTable(id="scan-table", classes="scan-table")

        with Vertical(classes="scan-detail"):
            yield Static("", id="scan-detail-text")

    def on_mount(self):
        table = self.query_one("#scan-table", DataTable)
        table.cursor_type = "row"
        table.add_columns(
            "SSID", "信号", "质量", "SNR", "信道", "宽度",
            "频段", "PHY", "安全", "类型"
        )
        self._table_initialized = True

    def update_data(self, result: ScanResult):
        self._networks = result.all_networks
        self._refresh_table()

        # 更新标题
        count = len(self._networks)
        sort_labels = {"signal": "信号", "ssid": "名称", "channel": "信道", "quality": "质量"}
        try:
            self.query_one("#scan-title", Static).update(
                f"[bold #00f0ff]◈ 周围 WiFi 网络 ({count} 个)[/]  "
                f"[#8b949e]排序: {sort_labels.get(self._sort_key, self._sort_key)}  "
                f"按 [bold]S[/] 切换排序[/]"
            )
        except Exception:
            pass

    def _refresh_table(self):
        if not self._table_initialized:
            return

        table = self.query_one("#scan-table", DataTable)
        table.clear()

        # 排序
        networks = sorted(self._networks, key=self._sort_fn, reverse=self._sort_reverse)

        for net in networks:
            quality = composite_wifi_quality(net)
            q_label, q_color = quality_label(quality)

            # 信号强度着色
            sig = net.signal_dbm
            if sig >= -50:
                sig_style = "[#05ffa1]"
            elif sig >= -60:
                sig_style = "[#00f0ff]"
            elif sig >= -70:
                sig_style = "[#fcee0a]"
            elif sig >= -80:
                sig_style = "[#ff8800]"
            else:
                sig_style = "[#ff2a6d]"

            # 当前网络标记
            ssid_display = net.display_name
            if net.is_current:
                ssid_display = f"● {ssid_display}"

            table.add_row(
                ssid_display,
                f"{sig_style}{sig} dBm[/]",
                f"[{q_color}]{quality:.0f} ({q_label})[/]",
                f"{net.snr} dB",
                str(net.channel.number),
                f"{net.channel.width}MHz",
                net.channel.band.value,
                net.phy_mode,
                net.security.value,
                net.network_type,
            )

    @property
    def _sort_fn(self):
        fns = {
            "signal": lambda n: n.signal_dbm,
            "ssid": lambda n: n.display_name.lower(),
            "channel": lambda n: n.channel.number,
            "quality": lambda n: composite_wifi_quality(n),
        }
        return fns.get(self._sort_key, lambda n: n.signal_dbm)

    @property
    def _sort_reverse(self) -> bool:
        return self._sort_key in ("signal", "quality")

    def cycle_sort(self):
        keys = ["signal", "quality", "ssid", "channel"]
        idx = keys.index(self._sort_key) if self._sort_key in keys else 0
        self._sort_key = keys[(idx + 1) % len(keys)]
        self._refresh_table()
        self.update_data(ScanResult(nearby_networks=self._networks))

    def on_data_table_row_selected(self, event: DataTable.RowSelected):
        """当选中某行时显示详细信息"""
        idx = event.cursor_row
        networks = sorted(self._networks, key=self._sort_fn, reverse=self._sort_reverse)
        if 0 <= idx < len(networks):
            net = networks[idx]
            self._show_detail(net)

    def _show_detail(self, net: WifiNetwork):
        quality = composite_wifi_quality(net)
        q_label, q_color = quality_label(quality)

        detail = (
            f"  [bold #e6edf3]{net.display_name}[/]"
            f"{'  [bold #05ffa1]◀ 当前连接[/]' if net.is_current else ''}\n"
            f"  信号: [{q_color}]{net.signal_dbm} dBm[/]  "
            f"噪声: [#8b949e]{net.noise_dbm} dBm[/]  "
            f"SNR: [{q_color}]{net.snr} dB[/]  "
            f"质量: [{q_color}]{quality:.0f}/100 ({q_label})[/]  "
            f"信道: [#8b949e]Ch {net.channel.number} ({net.channel.band.value}, {net.channel.width}MHz)[/]"
        )
        try:
            self.query_one("#scan-detail-text", Static).update(detail)
        except Exception:
            pass
