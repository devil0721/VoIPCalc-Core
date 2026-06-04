"""TimeSlot 值对象的单元测试 — 夜间时段检测。"""

from datetime import time

import pytest

from voipcalc.domain.model.time_slot import TimeSlot


class TestTimeSlotNightDetection:
    """is_night() 方法在各时间段测试。"""

    # ── 确定是白天 ────────────────────────────────────────────────
    def test_morning_is_not_night(self) -> None:
        """早上 8 点不是夜间。"""
        assert TimeSlot(time(8, 0)).is_night() is False

    def test_noon_is_not_night(self) -> None:
        """中午 12 点不是夜间。"""
        assert TimeSlot(time(12, 0)).is_night() is False

    def test_afternoon_is_not_night(self) -> None:
        """下午 6 点不是夜间。"""
        assert TimeSlot(time(18, 0)).is_night() is False

    def test_early_evening_is_not_night(self) -> None:
        """晚上 22:59 不是夜间。"""
        assert TimeSlot(time(22, 59)).is_night() is False

    # ── 确定是夜间 ────────────────────────────────────────────────
    def test_23_00_is_night(self) -> None:
        """23:00 是夜间起点（含）。"""
        assert TimeSlot(time(23, 0)).is_night() is True

    def test_23_30_is_night(self) -> None:
        """23:30 是夜间。"""
        assert TimeSlot(time(23, 30)).is_night() is True

    def test_midnight_is_night(self) -> None:
        """午夜 0 点是夜间。"""
        assert TimeSlot(time(0, 0)).is_night() is True

    def test_2_am_is_night(self) -> None:
        """凌晨 2 点是夜间。"""
        assert TimeSlot(time(2, 0)).is_night() is True

    def test_4_59_is_night(self) -> None:
        """04:59 仍在夜间（05:00 不含）。"""
        assert TimeSlot(time(4, 59)).is_night() is True

    # ── 边界：05:00 ───────────────────────────────────────────────
    def test_5_00_is_not_night(self) -> None:
        """05:00 是夜间终点（不含），属于白天。"""
        assert TimeSlot(time(5, 0)).is_night() is False

    def test_5_01_is_not_night(self) -> None:
        """05:01 是白天。"""
        assert TimeSlot(time(5, 1)).is_night() is False

    # ── 边界：22:59 vs 23:00 ──────────────────────────────────────
    @pytest.mark.parametrize(
        "hour,minute,expected",
        [
            (22, 58, False),
            (22, 59, False),
            (23, 0, True),
            (23, 1, True),
        ],
    )
    def test_around_23_00(self, hour: int, minute: int, expected: bool) -> None:
        """23:00 边界前后测试。"""
        assert TimeSlot(time(hour, minute)).is_night() == expected
