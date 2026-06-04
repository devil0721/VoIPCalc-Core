"""TimeSlot 值对象 — 判断给定时间是否落在夜间时段。"""

from dataclasses import dataclass
from datetime import time


@dataclass(frozen=True)
class TimeSlot:
    """值对象，将一天中的某个时刻分类为夜间（23:00–05:00）或白天。

    夜间时段：当日 23:00（含）至次日 05:00（不含）。
    """

    NIGHT_START = time(23, 0)   # 夜间起点
    NIGHT_END = time(5, 0)      # 夜间终点

    time_of_day: time

    def is_night(self) -> bool:
        """如果时间落在夜间时段（23:00 ≤ t 或 t < 05:00）则返回 True。"""
        return self.time_of_day >= self.NIGHT_START or self.time_of_day < self.NIGHT_END
