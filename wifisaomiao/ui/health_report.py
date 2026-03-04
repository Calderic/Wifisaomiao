"""健康报告面板"""

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Static

from ..data.models import ScanResult
from ..analysis.signal import composite_wifi_quality, quality_label
from ..analysis.network import overall_health_rating, security_score, letter_grade, grade_color
from ..analysis.channel import recommend_best_channel
from ..data.models import Band


class HealthReportPanel(VerticalScroll):
    """专业健康报告面板"""

    DEFAULT_CSS = """
    HealthReportPanel {
        height: 100%;
        width: 100%;
    }
    """

    def compose(self) -> ComposeResult:
        with Horizontal(classes="report-header"):
            with Vertical(classes="report-grade"):
                yield Static("[bold #00f0ff]综合等级[/]")
                yield Static("[dim]--[/]", id="report-grade-display")

            with Vertical(classes="report-scores"):
                yield Static("[bold #00f0ff]◈ 评分详情[/]")
                yield Static("", id="report-scores-text")

        with Vertical(classes="report-recommendations"):
            yield Static("[bold #00f0ff]◈ 专业建议[/]")
            yield Static("", id="report-recommendations-text")

        with Vertical(classes="panel"):
            yield Static("[bold #00f0ff]◈ 网络对比分析[/]")
            yield Static("", id="report-comparison-text")

    def update_data(self, result: ScanResult):
        net = result.current_network
        if not net:
            try:
                self.query_one("#report-grade-display", Static).update(
                    "\n  [dim #484f58]未连接[/]\n"
                )
            except Exception:
                pass
            return

        all_nets = result.all_networks
        health = overall_health_rating(net, all_nets)

        # 等级大字显示
        grade = health["grade"]
        g_color = health["grade_color"]
        try:
            self.query_one("#report-grade-display", Static).update(
                f"\n  [{g_color} bold]{grade}[/]\n"
                f"  [{g_color}]{health['health_score']:.0f}/100[/]"
            )
        except Exception:
            pass

        # 评分详情
        q_score = health["quality_score"]
        q_label, q_color = health["quality_label"]
        intf = health["interference"]
        sec = health["security_score"]

        def score_bar(score: float, max_val: float = 100, width: int = 20) -> str:
            pct = score / max_val * 100 if max_val > 0 else 0
            filled = int(pct * width / 100)
            empty = width - filled
            if pct >= 75:
                color = "#05ffa1"
            elif pct >= 50:
                color = "#00f0ff"
            elif pct >= 25:
                color = "#fcee0a"
            else:
                color = "#ff2a6d"
            return f"[{color}]{'█' * filled}[/][#30363d]{'░' * empty}[/] [{color}]{score:.0f}[/]"

        intf_display = (1 - intf["overall"]) * 100  # 反转：低干扰 = 高分
        scores_text = (
            f"  信号质量:   {score_bar(q_score)}\n"
            f"  抗干扰能力: {score_bar(intf_display)}\n"
            f"  安全评分:   {score_bar(sec)}\n"
            f"  ─────────────────────────────────────\n"
            f"  综合健康:   {score_bar(health['health_score'])}"
        )
        try:
            self.query_one("#report-scores-text", Static).update(scores_text)
        except Exception:
            pass

        # 建议
        recs = health["recommendations"]
        rec_text = "\n".join(
            f"  [#fcee0a]▸[/] {rec}" for rec in recs
        )
        try:
            self.query_one("#report-recommendations-text", Static).update(rec_text)
        except Exception:
            pass

        # 对比分析
        comparison = self._build_comparison(net, all_nets)
        try:
            self.query_one("#report-comparison-text", Static).update(comparison)
        except Exception:
            pass

    def _build_comparison(self, current, all_nets: list) -> str:
        # 找到信号最强的非当前网络
        others = [n for n in all_nets if not n.is_current]
        if not others:
            return "  [#8b949e]未发现其他网络[/]"

        best_other = max(others, key=lambda n: n.signal_dbm)
        cur = current

        cur_quality = composite_wifi_quality(cur)
        other_quality = composite_wifi_quality(best_other)
        cur_label, cur_color = quality_label(cur_quality)
        other_label, other_color = quality_label(other_quality)

        text = (
            f"  {'指标':<12} {'当前网络':<20} {'最强周围网络':<20}\n"
            f"  {'─' * 52}\n"
            f"  {'SSID':<12} {cur.display_name:<20} {best_other.display_name:<20}\n"
            f"  {'信号':<12} [{cur_color}]{cur.signal_dbm} dBm[/]{'':>13} "
            f"[{other_color}]{best_other.signal_dbm} dBm[/]\n"
            f"  {'SNR':<12} [{cur_color}]{cur.snr} dB[/]{'':>15} "
            f"[{other_color}]{best_other.snr} dB[/]\n"
            f"  {'质量':<12} [{cur_color}]{cur_quality:.0f} ({cur_label})[/]{'':>10} "
            f"[{other_color}]{other_quality:.0f} ({other_label})[/]\n"
            f"  {'信道':<12} Ch {cur.channel.number:<17} Ch {best_other.channel.number}\n"
            f"  {'频段':<12} {cur.channel.band.value:<20} {best_other.channel.band.value}\n"
            f"  {'协议':<12} {cur.phy_mode:<20} {best_other.phy_mode}"
        )

        # 推荐
        rec_2g = recommend_best_channel(all_nets, Band.TWO_GHZ)
        rec_5g = recommend_best_channel(all_nets, Band.FIVE_GHZ)
        text += (
            f"\n\n  [bold #bc8cff]推荐信道:[/] "
            f"2.4GHz → [#05ffa1]Ch {rec_2g['recommended']}[/]  "
            f"5GHz → [#05ffa1]Ch {rec_5g['recommended']}[/]"
        )

        return text
