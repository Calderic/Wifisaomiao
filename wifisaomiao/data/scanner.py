"""WiFi 扫描协调器"""

import asyncio
from typing import Optional, List

from .collector import collect_airport_data, collect_preferred_networks
from .parser import parse_airport_data
from .models import ScanResult


class WifiScanner:
    """协调数据收集、解析和缓存"""

    def __init__(self, max_history: int = 120):
        self._cache: Optional[ScanResult] = None
        self._history: List[ScanResult] = []
        self._max_history = max_history
        self._scan_lock = asyncio.Lock()
        self._preferred_networks: List[str] = []

    async def scan(self) -> ScanResult:
        """执行完整扫描并返回解析后的结果"""
        if self._scan_lock.locked():
            # 如果正在扫描，返回缓存
            return self._cache or ScanResult()

        async with self._scan_lock:
            raw = await collect_airport_data()
            if not raw:
                return self._cache or ScanResult()

            result = parse_airport_data(raw)

            # 首次扫描时也获取首选网络列表
            if not self._preferred_networks:
                self._preferred_networks = await collect_preferred_networks()

            self._cache = result
            self._history.append(result)
            if len(self._history) > self._max_history:
                self._history.pop(0)

            return result

    @property
    def last_result(self) -> Optional[ScanResult]:
        return self._cache

    @property
    def history(self) -> List[ScanResult]:
        return list(self._history)

    @property
    def preferred_networks(self) -> List[str]:
        return self._preferred_networks

    def get_signal_history(self) -> List[int]:
        """获取当前网络的信号强度历史"""
        return [
            r.current_network.signal_dbm
            for r in self._history
            if r.current_network
        ]

    def get_noise_history(self) -> List[int]:
        """获取噪声历史"""
        return [
            r.current_network.noise_dbm
            for r in self._history
            if r.current_network
        ]

    def get_snr_history(self) -> List[int]:
        """获取 SNR 历史"""
        return [
            r.current_network.snr
            for r in self._history
            if r.current_network
        ]
