"""信号质量分析"""

from ..data.models import WifiNetwork


def signal_quality_score(signal_dbm: int) -> float:
    """
    将信号强度 (dBm) 转换为质量百分比 (0-100)
    基于行业标准阈值的分段线性映射:
      -30 dBm+ = 100% (极佳，非常靠近 AP)
      -50 dBm  = 90%  (优秀)
      -60 dBm  = 75%  (良好)
      -67 dBm  = 60%  (可接受，VoIP/流媒体)
      -70 dBm  = 50%  (一般，网页/邮件)
      -80 dBm  = 25%  (较差)
      -90 dBm  = 0%   (不可用)
    """
    if signal_dbm >= -30:
        return 100.0
    elif signal_dbm >= -50:
        return 90.0 + (signal_dbm + 50) * (10.0 / 20.0)
    elif signal_dbm >= -60:
        return 75.0 + (signal_dbm + 60) * (15.0 / 10.0)
    elif signal_dbm >= -67:
        return 60.0 + (signal_dbm + 67) * (15.0 / 7.0)
    elif signal_dbm >= -70:
        return 50.0 + (signal_dbm + 70) * (10.0 / 3.0)
    elif signal_dbm >= -80:
        return 25.0 + (signal_dbm + 80) * (25.0 / 10.0)
    elif signal_dbm >= -90:
        return max(0.0, (signal_dbm + 90) * (25.0 / 10.0))
    return 0.0


def snr_quality_score(snr_db: int) -> float:
    """
    SNR 质量评分 (0-100)
    基于 IEEE 802.11 性能特征:
      >= 40 dB = 100% (极佳，支持最高 MCS)
      >= 25 dB = 75%  (良好，大多数应用可靠)
      >= 15 dB = 50%  (可接受，较低速率)
      >= 10 dB = 25%  (较差，频繁重传)
      <  10 dB = 0%   (不可用)
    """
    if snr_db >= 40:
        return 100.0
    elif snr_db >= 25:
        return 75.0 + (snr_db - 25) * (25.0 / 15.0)
    elif snr_db >= 15:
        return 50.0 + (snr_db - 15) * (25.0 / 10.0)
    elif snr_db >= 10:
        return 25.0 + (snr_db - 10) * (25.0 / 5.0)
    return max(0.0, snr_db * (25.0 / 10.0))


def phy_mode_score(phy_mode: str) -> float:
    """PHY 模式评分 (0-100)"""
    phy = phy_mode.lower()
    if "ax" in phy:
        return 100.0
    elif "ac" in phy:
        return 80.0
    elif "n" in phy:
        return 60.0
    elif "g" in phy:
        return 40.0
    elif "a" in phy:
        return 30.0
    elif "b" in phy:
        return 20.0
    return 10.0


def channel_width_score(width: int) -> float:
    """信道宽度评分"""
    return {20: 40, 40: 60, 80: 80, 160: 100}.get(width, 40)


def composite_wifi_quality(network: WifiNetwork) -> float:
    """
    综合 WiFi 质量评分 (0-100)
    权重: 信号=40%, SNR=35%, PHY=15%, 信道宽度=10%
    """
    sig = signal_quality_score(network.signal_dbm)
    snr = snr_quality_score(network.snr)
    phy = phy_mode_score(network.phy_mode)
    width = channel_width_score(network.channel.width)

    return sig * 0.40 + snr * 0.35 + phy * 0.15 + width * 0.10


def quality_label(score: float) -> tuple:
    """返回 (标签, 颜色) 用于质量分数"""
    if score >= 80:
        return ("极佳", "#05ffa1")
    elif score >= 60:
        return ("良好", "#00f0ff")
    elif score >= 40:
        return ("一般", "#fcee0a")
    elif score >= 20:
        return ("较差", "#ff8800")
    return ("极差", "#ff2a6d")


def signal_strength_label(signal_dbm: int) -> tuple:
    """信号强度等级标签"""
    if signal_dbm >= -50:
        return ("极强", "#05ffa1")
    elif signal_dbm >= -60:
        return ("强", "#00f0ff")
    elif signal_dbm >= -70:
        return ("中", "#fcee0a")
    elif signal_dbm >= -80:
        return ("弱", "#ff8800")
    return ("极弱", "#ff2a6d")
