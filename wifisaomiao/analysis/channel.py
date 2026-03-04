"""信道干扰分析"""

from typing import List, Dict

from ..data.models import Band, WifiNetwork


def co_channel_interference(target: WifiNetwork,
                            all_networks: List[WifiNetwork]) -> float:
    """
    同频干扰评分 (0.0=无, 1.0=严重)
    基于共享相同主信道的网络数量及其信号强度
    """
    interference = 0.0
    for net in all_networks:
        if net is target:
            continue
        if net.channel.number == target.channel.number and net.channel.band == target.channel.band:
            strength_factor = max(0.0, (net.signal_dbm + 90) / 60.0)
            interference += strength_factor

    return min(1.0, interference / 6.0)


def adjacent_channel_interference(target: WifiNetwork,
                                  all_networks: List[WifiNetwork]) -> float:
    """
    邻频干扰评分 (0.0=无, 1.0=严重)
    2.4GHz: 信道间隔5MHz，带宽22MHz，所以±4信道内有重叠
    5GHz: 按实际频率范围重叠计算
    """
    if target.channel.band == Band.TWO_GHZ:
        return _aci_2ghz(target, all_networks)
    elif target.channel.band == Band.FIVE_GHZ:
        return _aci_5ghz(target, all_networks)
    return 0.0


def _aci_2ghz(target: WifiNetwork, all_networks: List[WifiNetwork]) -> float:
    interference = 0.0
    for net in all_networks:
        if net is target or net.channel.band != Band.TWO_GHZ:
            continue

        channel_distance = abs(net.channel.number - target.channel.number)
        if channel_distance == 0 or channel_distance >= 5:
            continue

        overlap_factor = (5 - channel_distance) / 5.0
        strength_factor = max(0.0, (net.signal_dbm + 90) / 60.0)
        interference += overlap_factor * strength_factor

    return min(1.0, interference / 4.0)


def _aci_5ghz(target: WifiNetwork, all_networks: List[WifiNetwork]) -> float:
    interference = 0.0
    target_low, target_high = target.channel.frequency_range

    for net in all_networks:
        if net is target or net.channel.band != Band.FIVE_GHZ:
            continue
        if net.channel.number == target.channel.number:
            continue

        net_low, net_high = net.channel.frequency_range
        overlap = max(0, min(target_high, net_high) - max(target_low, net_low))
        if overlap <= 0:
            continue

        total_width = max(target.channel.width, net.channel.width)
        overlap_ratio = overlap / total_width
        strength_factor = max(0.0, (net.signal_dbm + 90) / 60.0)
        interference += overlap_ratio * strength_factor

    return min(1.0, interference / 4.0)


def channel_congestion(channel_num: int, band: Band,
                       all_networks: List[WifiNetwork]) -> Dict:
    """
    计算指定信道的拥堵指标
    返回: network_count, overlapping_count, avg_signal, congestion_score
    """
    on_channel = [n for n in all_networks
                  if n.channel.number == channel_num and n.channel.band == band]
    count = len(on_channel)
    avg_signal = (sum(n.signal_dbm for n in on_channel) / count) if count else -100

    overlapping = 0
    if band == Band.TWO_GHZ:
        for n in all_networks:
            if n.channel.band != Band.TWO_GHZ:
                continue
            dist = abs(n.channel.number - channel_num)
            if 0 < dist < 5:
                overlapping += 1

    signal_factor = max(0.0, (avg_signal + 90) / 60.0) if count > 0 else 0.0
    score = min(1.0, count * 0.15 * signal_factor + overlapping * 0.08)

    return {
        "network_count": count,
        "overlapping_count": overlapping,
        "avg_signal": avg_signal,
        "congestion_score": score,
    }


def interference_coefficient(target: WifiNetwork,
                             all_networks: List[WifiNetwork]) -> Dict:
    """
    综合干扰系数，组合所有因素
    """
    cci = co_channel_interference(target, all_networks)
    aci = adjacent_channel_interference(target, all_networks)
    cong = channel_congestion(
        target.channel.number, target.channel.band, all_networks
    )

    overall = min(1.0,
                  cci * 0.30 + aci * 0.45 + cong["congestion_score"] * 0.25)

    return {
        "co_channel": cci,
        "adjacent_channel": aci,
        "congestion": cong["congestion_score"],
        "overall": overall,
        "rating": _interference_rating(overall),
        "rating_color": _interference_color(overall),
    }


def _interference_rating(score: float) -> str:
    if score < 0.15:
        return "极低"
    elif score < 0.35:
        return "低"
    elif score < 0.55:
        return "中等"
    elif score < 0.75:
        return "高"
    return "严重"


def _interference_color(score: float) -> str:
    if score < 0.15:
        return "#05ffa1"
    elif score < 0.35:
        return "#00f0ff"
    elif score < 0.55:
        return "#fcee0a"
    elif score < 0.75:
        return "#ff8800"
    return "#ff2a6d"


def recommend_best_channel(all_networks: List[WifiNetwork], band: Band) -> Dict:
    """推荐最佳信道"""
    if band == Band.TWO_GHZ:
        candidates = [1, 6, 11]  # 非重叠信道
    else:
        candidates = [36, 40, 44, 48, 149, 153, 157, 161, 165]

    best_ch = candidates[0]
    best_score = float("inf")
    results = {}

    for ch in candidates:
        cong = channel_congestion(ch, band, all_networks)
        results[ch] = cong
        if cong["congestion_score"] < best_score:
            best_score = cong["congestion_score"]
            best_ch = ch

    return {
        "recommended": best_ch,
        "congestion_score": best_score,
        "all_channels": results,
    }
