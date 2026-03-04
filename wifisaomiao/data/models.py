"""WiFi 数据模型定义"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, List


class Band(Enum):
    TWO_GHZ = "2.4GHz"
    FIVE_GHZ = "5GHz"
    UNKNOWN = "未知"


class SecurityType(Enum):
    OPEN = "开放"
    WEP = "WEP"
    WPA_PERSONAL = "WPA 个人"
    WPA2_PERSONAL = "WPA2 个人"
    WPA_WPA2_PERSONAL = "WPA/WPA2 个人"
    WPA3_PERSONAL = "WPA3 个人"
    WPA2_ENTERPRISE = "WPA2 企业"
    WPA3_ENTERPRISE = "WPA3 企业"
    UNKNOWN = "未知"


def channel_to_frequency(channel_num: int) -> float:
    """将 WiFi 信道号转换为中心频率 (MHz)"""
    if 1 <= channel_num <= 13:
        return 2412.0 + (channel_num - 1) * 5
    elif channel_num == 14:
        return 2484.0
    elif 32 <= channel_num <= 177:
        return 5000.0 + channel_num * 5
    return 0.0


@dataclass
class ChannelInfo:
    """信道信息"""
    number: int
    band: Band
    width: int = 20  # MHz

    @property
    def center_frequency(self) -> float:
        return channel_to_frequency(self.number)

    @property
    def frequency_range(self) -> tuple:
        """返回 (低频, 高频) MHz"""
        half = self.width / 2
        center = self.center_frequency
        return (center - half, center + half)

    def __str__(self) -> str:
        return f"Ch {self.number} ({self.band.value}, {self.width}MHz)"


@dataclass
class WifiNetwork:
    """WiFi 网络信息"""
    ssid: str
    phy_mode: str = ""
    channel: ChannelInfo = field(default_factory=lambda: ChannelInfo(0, Band.UNKNOWN))
    security: SecurityType = SecurityType.UNKNOWN
    signal_dbm: int = -100
    noise_dbm: int = -100
    network_type: str = "Infrastructure"
    transmit_rate: Optional[int] = None
    mcs_index: Optional[int] = None
    country_code: str = ""
    is_current: bool = False

    @property
    def snr(self) -> int:
        """信噪比 (dB)"""
        return self.signal_dbm - self.noise_dbm

    @property
    def display_name(self) -> str:
        if self.ssid == "<redacted>":
            return "<隐藏>"
        return self.ssid or "<未知>"


@dataclass
class HardwareInfo:
    """WiFi 硬件信息"""
    card_type: str = ""
    firmware_version: str = ""
    mac_address: str = ""
    country_code: str = ""
    supported_phy_modes: str = ""
    supported_channels: List[str] = field(default_factory=list)
    status: str = "未知"


@dataclass
class ScanResult:
    """单次扫描结果"""
    timestamp: float = 0.0
    hardware: HardwareInfo = field(default_factory=HardwareInfo)
    current_network: Optional[WifiNetwork] = None
    nearby_networks: List[WifiNetwork] = field(default_factory=list)

    @property
    def all_networks(self) -> List[WifiNetwork]:
        """所有网络（包含当前连接的）"""
        networks = list(self.nearby_networks)
        if self.current_network:
            networks.insert(0, self.current_network)
        return networks

    @property
    def is_connected(self) -> bool:
        return self.current_network is not None
