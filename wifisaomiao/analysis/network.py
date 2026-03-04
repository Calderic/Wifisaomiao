"""综合网络健康评分"""

from typing import List, Dict

from ..data.models import WifiNetwork, SecurityType, Band
from .signal import composite_wifi_quality, quality_label
from .channel import interference_coefficient


def security_score(security: SecurityType) -> int:
    """安全协议评分"""
    scores = {
        SecurityType.WPA3_PERSONAL: 100,
        SecurityType.WPA3_ENTERPRISE: 100,
        SecurityType.WPA2_ENTERPRISE: 95,
        SecurityType.WPA2_PERSONAL: 80,
        SecurityType.WPA_WPA2_PERSONAL: 70,
        SecurityType.WPA_PERSONAL: 50,
        SecurityType.WEP: 20,
        SecurityType.OPEN: 0,
    }
    return scores.get(security, 50)


def letter_grade(score: float) -> str:
    """数值评分转字母等级"""
    if score >= 90:
        return "A+"
    elif score >= 85:
        return "A"
    elif score >= 80:
        return "A-"
    elif score >= 75:
        return "B+"
    elif score >= 70:
        return "B"
    elif score >= 65:
        return "B-"
    elif score >= 60:
        return "C+"
    elif score >= 55:
        return "C"
    elif score >= 50:
        return "C-"
    elif score >= 40:
        return "D"
    return "F"


def grade_color(grade: str) -> str:
    """等级对应颜色"""
    if grade.startswith("A"):
        return "#05ffa1"
    elif grade.startswith("B"):
        return "#00f0ff"
    elif grade.startswith("C"):
        return "#fcee0a"
    elif grade == "D":
        return "#ff8800"
    return "#ff2a6d"


def generate_recommendations(network: WifiNetwork, quality: float,
                             interference: Dict, sec_score: int) -> List[str]:
    """生成专业改善建议"""
    recs = []

    if network.signal_dbm < -75:
        recs.append("信号较弱，建议靠近路由器或增加 WiFi 中继器")
    if network.snr < 20:
        recs.append("信噪比较低，检查是否有微波炉、蓝牙等干扰源")
    if interference["adjacent_channel"] > 0.4:
        recs.append("邻频干扰较大，2.4GHz 建议使用 1/6/11 信道，或切换到 5GHz")
    if interference["co_channel"] > 0.5:
        recs.append("同频拥堵严重，建议切换到更空闲的信道")
    if network.channel.band == Band.TWO_GHZ:
        recs.append("当前使用 2.4GHz 频段，如路由器支持，建议切换到 5GHz 以获得更高速率")
    if sec_score < 70:
        recs.append("安全协议较旧，建议升级到 WPA2 或 WPA3")
    if network.channel.width == 20 and network.channel.band == Band.FIVE_GHZ:
        recs.append("5GHz 下可尝试启用 80MHz 或 160MHz 信道宽度以提升吞吐")
    if network.transmit_rate and network.transmit_rate < 100:
        recs.append("传输速率较低，可能受信号或干扰影响，检查路由器设置")

    if not recs:
        recs.append("网络配置良好，无需调整")

    return recs


def overall_health_rating(network: WifiNetwork,
                          all_networks: List[WifiNetwork]) -> Dict:
    """专业级网络健康评估"""
    quality = composite_wifi_quality(network)
    interference = interference_coefficient(network, all_networks)
    sec = security_score(network.security)

    # 干扰惩罚 (0-30 分扣减)
    interference_penalty = interference["overall"] * 30

    health = max(0.0, min(100.0,
                          quality * 0.55 + sec * 0.15 + (100 - interference_penalty) * 0.30))

    grade = letter_grade(health)
    recommendations = generate_recommendations(network, quality, interference, sec)

    return {
        "health_score": health,
        "quality_score": quality,
        "interference": interference,
        "security_score": sec,
        "grade": grade,
        "grade_color": grade_color(grade),
        "quality_label": quality_label(quality),
        "recommendations": recommendations,
    }
