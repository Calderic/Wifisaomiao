"""信号分析面板"""

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Static, Sparkline

from ..data.models import ScanResult
from ..analysis.signal import (
    signal_quality_score, snr_quality_score, phy_mode_score,
    channel_width_score, composite_wifi_quality,
)
from ..analysis.history import SignalHistory
from .widgets.signal_gauge import SignalGauge


class SignalPanel(VerticalScroll):
    """信号分析面板"""

    DEFAULT_CSS = """
    SignalPanel {
        height: 100%;
        width: 100%;
    }
    """

    def __init__(self, signal_history: SignalHistory, **kwargs):
        super().__init__(**kwargs)
        self.signal_history = signal_history

    def compose(self) -> ComposeResult:
        yield SignalGauge(id="signal-gauge")

        with Horizontal(classes="signal-detail-row"):
            with Vertical(classes="signal-detail-col panel"):
                yield Static("[bold #00f0ff]◈ 信号分项评分[/]")
                yield Static("", id="sig-scores")

            with Vertical(classes="signal-detail-col panel"):
                yield Static("[bold #00f0ff]◈ 质量阈值参考[/]")
                yield Static(self._threshold_table(), id="sig-thresholds")

        with Vertical(classes="panel"):
            yield Static("[bold #00f0ff]◈ 信号稳定性趋势[/]")
            with Horizontal():
                with Vertical(id="sig-spark-signal-box"):
                    yield Static("[#8b949e]信号 (dBm)[/]")
                    yield Sparkline([], id="sig-sparkline-signal")
                with Vertical(id="sig-spark-snr-box"):
                    yield Static("[#8b949e]SNR (dB)[/]")
                    yield Sparkline([], id="sig-sparkline-snr")

    def _threshold_table(self) -> str:
        return (
            "  [#05ffa1]██[/] ≥ -50 dBm  极强  (SNR ≥ 40dB)\n"
            "  [#00f0ff]██[/] ≥ -60 dBm  强    (SNR ≥ 25dB)\n"
            "  [#fcee0a]██[/] ≥ -70 dBm  中等  (SNR ≥ 15dB)\n"
            "  [#ff8800]██[/] ≥ -80 dBm  弱    (SNR ≥ 10dB)\n"
            "  [#ff2a6d]██[/] < -80 dBm  极弱  (SNR < 10dB)"
        )

    def update_data(self, result: ScanResult):
        net = result.current_network
        if not net:
            return

        # 更新仪表盘
        try:
            gauge = self.query_one("#signal-gauge", SignalGauge)
            gauge.update_signal(net.signal_dbm, net.noise_dbm)
        except Exception:
            pass

        # 分项评分
        sig_score = signal_quality_score(net.signal_dbm)
        snr_score = snr_quality_score(net.snr)
        phy_score = phy_mode_score(net.phy_mode)
        width_score = channel_width_score(net.channel.width)
        total = composite_wifi_quality(net)

        def score_bar(score: float, width: int = 20) -> str:
            filled = int(score * width / 100)
            empty = width - filled
            if score >= 75:
                color = "#05ffa1"
            elif score >= 50:
                color = "#00f0ff"
            elif score >= 25:
                color = "#fcee0a"
            else:
                color = "#ff2a6d"
            return f"[{color}]{'█' * filled}[/][#30363d]{'░' * empty}[/] [{color}]{score:.0f}%[/]"

        scores_text = (
            f"  信号强度 (40%):  {score_bar(sig_score)}  {net.signal_dbm} dBm\n"
            f"  信噪比   (35%):  {score_bar(snr_score)}  {net.snr} dB\n"
            f"  PHY 模式 (15%):  {score_bar(phy_score)}  {net.phy_mode}\n"
            f"  信道宽度 (10%):  {score_bar(width_score)}  {net.channel.width} MHz\n"
            f"  ─────────────────────────────────────────\n"
            f"  [bold]综合评分:          {score_bar(total)}[/]"
        )
        try:
            self.query_one("#sig-scores", Static).update(scores_text)
        except Exception:
            pass

        # 更新 Sparkline
        signal_data = self.signal_history.signal_list
        snr_data = self.signal_history.snr_list
        try:
            if signal_data:
                # 将负值转为正值用于 sparkline 显示
                normalized = [max(0, s + 100) for s in signal_data]
                self.query_one("#sig-sparkline-signal", Sparkline).data = normalized
            if snr_data:
                self.query_one("#sig-sparkline-snr", Sparkline).data = snr_data
        except Exception:
            pass
