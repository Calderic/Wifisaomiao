"""解析 system_profiler SPAirPortDataType 输出"""

import re
import time
from typing import Optional, List

from .models import (
    Band, SecurityType, ChannelInfo, WifiNetwork, HardwareInfo, ScanResult,
)

# 正则表达式
CHANNEL_RE = re.compile(r"(\d+)\s*\((\d+(?:\.\d+)?GHz)(?:,\s*(\d+)MHz)?\)")
SIGNAL_NOISE_RE = re.compile(r"(-?\d+)\s*dBm\s*/\s*(-?\d+)\s*dBm")


def _parse_band(band_str: str) -> Band:
    if "5" in band_str:
        return Band.FIVE_GHZ
    elif "2" in band_str:
        return Band.TWO_GHZ
    return Band.UNKNOWN


def _parse_security(sec_str: str) -> SecurityType:
    sec = sec_str.strip()
    mapping = {
        "None": SecurityType.OPEN,
        "WEP": SecurityType.WEP,
        "WPA Personal": SecurityType.WPA_PERSONAL,
        "WPA2 Personal": SecurityType.WPA2_PERSONAL,
        "WPA/WPA2 Personal": SecurityType.WPA_WPA2_PERSONAL,
        "WPA3 Personal": SecurityType.WPA3_PERSONAL,
        "WPA2 Enterprise": SecurityType.WPA2_ENTERPRISE,
        "WPA3 Enterprise": SecurityType.WPA3_ENTERPRISE,
    }
    return mapping.get(sec, SecurityType.UNKNOWN)


def _parse_channel(channel_str: str) -> ChannelInfo:
    m = CHANNEL_RE.search(channel_str)
    if m:
        number = int(m.group(1))
        band = _parse_band(m.group(2))
        width = int(m.group(3)) if m.group(3) else 20
        return ChannelInfo(number=number, band=band, width=width)
    return ChannelInfo(number=0, band=Band.UNKNOWN, width=20)


def _indent_level(line: str) -> int:
    return len(line) - len(line.lstrip())


def _parse_network_block(lines: List[str], is_current: bool = False) -> Optional[WifiNetwork]:
    """解析单个网络信息块"""
    if not lines:
        return None

    # 第一行是 SSID（带冒号后缀）
    ssid_line = lines[0].strip()
    ssid = ssid_line.rstrip(":")

    net = WifiNetwork(ssid=ssid, is_current=is_current)

    for line in lines[1:]:
        stripped = line.strip()
        if ":" not in stripped:
            continue

        key, _, value = stripped.partition(":")
        key = key.strip()
        value = value.strip()

        if key == "PHY Mode":
            net.phy_mode = value
        elif key == "Channel":
            net.channel = _parse_channel(value)
        elif key == "Security":
            net.security = _parse_security(value)
        elif key == "Signal / Noise":
            m = SIGNAL_NOISE_RE.search(value)
            if m:
                net.signal_dbm = int(m.group(1))
                net.noise_dbm = int(m.group(2))
        elif key == "Network Type":
            net.network_type = value
        elif key == "Transmit Rate":
            try:
                net.transmit_rate = int(value)
            except ValueError:
                pass
        elif key == "MCS Index":
            try:
                net.mcs_index = int(value)
            except ValueError:
                pass
        elif key == "Country Code":
            net.country_code = value

    return net


def parse_airport_data(raw: str) -> ScanResult:
    """解析 system_profiler SPAirPortDataType 的完整输出"""
    result = ScanResult(timestamp=time.time())
    lines = raw.split("\n")

    # 状态机
    state = "init"
    current_interface = ""
    network_block: List[str] = []
    network_is_current = False
    hardware = HardwareInfo()

    i = 0
    while i < len(lines):
        line = lines[i]
        indent = _indent_level(line)
        stripped = line.strip()

        # 跳过空行
        if not stripped:
            i += 1
            continue

        # 匹配接口名 (indent 8, like "en0:")
        if indent == 8 and stripped.endswith(":") and not stripped.startswith(("Current", "Other", "Software")):
            current_interface = stripped.rstrip(":")
            if current_interface != "en0":
                # 跳过非 en0 接口（如 awdl0）
                state = "skip_interface"
            else:
                state = "interface"
            i += 1
            continue

        if state == "skip_interface":
            # 在非 en0 接口内，跳过直到遇到新的 indent 8 接口
            if indent <= 8 and stripped.endswith(":"):
                continue  # 不递增 i，让外层循环重新处理
            i += 1
            continue

        if state == "interface" or state == "init":
            # 解析硬件信息
            if indent == 10 and ":" in stripped:
                key, _, value = stripped.partition(":")
                key = key.strip()
                value = value.strip()

                if key == "Card Type":
                    hardware.card_type = value
                elif key == "Firmware Version":
                    hardware.firmware_version = value
                elif key == "MAC Address":
                    hardware.mac_address = value
                elif key == "Country Code":
                    hardware.country_code = value
                elif key == "Supported PHY Modes":
                    hardware.supported_phy_modes = value
                elif key == "Supported Channels":
                    hardware.supported_channels = [c.strip() for c in value.split(",")]
                elif key == "Status":
                    hardware.status = value

            # 检测 "Current Network Information:" 段
            if "Current Network Information:" in stripped:
                state = "current_network"
                network_block = []
                i += 1
                continue

            # 检测 "Other Local Wi-Fi Networks:" 段
            if "Other Local Wi-Fi Networks:" in stripped:
                state = "other_networks"
                network_block = []
                i += 1
                continue

        if state == "current_network":
            if indent == 12:
                # 新的 SSID 行
                if network_block:
                    net = _parse_network_block(network_block, is_current=True)
                    if net:
                        result.current_network = net
                network_block = [line]
            elif indent == 14:
                network_block.append(line)
            elif indent <= 10:
                # 段结束
                if network_block:
                    net = _parse_network_block(network_block, is_current=True)
                    if net:
                        result.current_network = net
                network_block = []
                state = "interface"
                continue  # 重新处理当前行

        if state == "other_networks":
            if indent == 12:
                # 新的 SSID 行
                if network_block:
                    net = _parse_network_block(network_block, is_current=False)
                    if net:
                        result.nearby_networks.append(net)
                network_block = [line]
            elif indent == 14:
                network_block.append(line)
            elif indent <= 10:
                # 段结束
                if network_block:
                    net = _parse_network_block(network_block, is_current=False)
                    if net:
                        result.nearby_networks.append(net)
                network_block = []
                state = "interface"
                continue

        i += 1

    # 处理最后一个未完成的块
    if network_block:
        is_cur = state == "current_network"
        net = _parse_network_block(network_block, is_current=is_cur)
        if net:
            if is_cur:
                result.current_network = net
            else:
                result.nearby_networks.append(net)

    result.hardware = hardware
    return result
