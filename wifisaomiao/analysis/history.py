"""信号历史数据记录"""

from collections import deque
from typing import List


class SignalHistory:
    """跟踪信号指标随时间变化，用于 Sparkline 可视化"""

    def __init__(self, max_points: int = 120):
        self.max_points = max_points
        self.signal: deque = deque(maxlen=max_points)
        self.noise: deque = deque(maxlen=max_points)
        self.snr: deque = deque(maxlen=max_points)
        self.quality: deque = deque(maxlen=max_points)

    def record(self, signal_dbm: int, noise_dbm: int, quality_score: float):
        self.signal.append(float(signal_dbm))
        self.noise.append(float(noise_dbm))
        self.snr.append(float(signal_dbm - noise_dbm))
        self.quality.append(quality_score)

    @property
    def signal_list(self) -> List[float]:
        return list(self.signal)

    @property
    def noise_list(self) -> List[float]:
        return list(self.noise)

    @property
    def snr_list(self) -> List[float]:
        return list(self.snr)

    @property
    def quality_list(self) -> List[float]:
        return list(self.quality)

    def clear(self):
        self.signal.clear()
        self.noise.clear()
        self.snr.clear()
        self.quality.clear()
