"""RateCalculator 领域服务的单元测试 — 覆盖所有核心场景与边界用例。

测试矩阵（参见 mission.md 第五节）：
    中国普通白天               +86...    NORMAL  10:00  → 0.10
    美国 VIP 白天              +1...     VIP     14:00  → 0.045
    其他国家普通白天           +44...    NORMAL  12:00  → 0.50
    中国 VIP 夜间              +86...    VIP     23:30  → 0.07
    美国普通夜间               +1...     NORMAL  02:00  → 0.03
    低费率 + VIP + 夜间        +1...     VIP     23:00  → 0.025
    其他国家普通夜间（非负数）  +44...    NORMAL  23:30  → 0.48
    负数夹断测试               自定义    VIP     23:30  → 0.00
    边界 05:00                 +86...    NORMAL  05:00  → 0.10
    边界 04:59                 +86...    NORMAL  04:59  → 0.08
"""

from datetime import datetime

import pytest

from voipcalc.application.call_context import CallContext
from voipcalc.domain.model.customer_type import CustomerType
from voipcalc.domain.model.money import Money
from voipcalc.domain.service.rate_calculator import RateCalculator


def make_context(
    callee: str,
    customer_type: CustomerType,
    hour: int,
    minute: int = 0,
    caller: str = "+8613800000000",
) -> CallContext:
    """辅助函数：快速构造一个带有指定参数的 CallContext。"""
    return CallContext(
        caller_number=caller,
        callee_number=callee,
        start_time=datetime(2025, 6, 15, hour, minute),
        customer_type=customer_type,
    )


class TestRateCalculatorCoreScenarios:
    """覆盖 mission.md 中的核心测试矩阵。"""

    def test_china_normal_daytime(self) -> None:
        """中国普通用户白天拨打中国号码 → 0.10。"""
        calc = RateCalculator()
        ctx = make_context("+861234567890", CustomerType.NORMAL, 10, 0)
        assert calc.calculate(ctx) == Money.of("0.10")

    def test_usa_vip_daytime(self) -> None:
        """美国 VIP 用户白天 → 0.05 * 0.9 = 0.045。"""
        calc = RateCalculator()
        ctx = make_context("+11234567890", CustomerType.VIP, 14, 0)
        assert calc.calculate(ctx) == Money.of("0.045")

    def test_other_country_normal_daytime(self) -> None:
        """其他国家普通用户白天 → 0.50。"""
        calc = RateCalculator()
        ctx = make_context("+441234567", CustomerType.NORMAL, 12, 0)
        assert calc.calculate(ctx) == Money.of("0.50")

    def test_china_vip_night(self) -> None:
        """中国 VIP 用户夜间 → 0.10 * 0.9 - 0.02 = 0.07。"""
        calc = RateCalculator()
        ctx = make_context("+861234567890", CustomerType.VIP, 23, 30)
        assert calc.calculate(ctx) == Money.of("0.07")

    def test_usa_normal_night(self) -> None:
        """美国普通用户夜间 → 0.05 - 0.02 = 0.03。"""
        calc = RateCalculator()
        ctx = make_context("+11234567890", CustomerType.NORMAL, 2, 0)
        assert calc.calculate(ctx) == Money.of("0.03")

    def test_low_rate_vip_night(self) -> None:
        """低费率国家 + VIP + 夜间 → 0.05 * 0.9 - 0.02 = 0.025。"""
        calc = RateCalculator()
        ctx = make_context("+11234567890", CustomerType.VIP, 23, 0)
        assert calc.calculate(ctx) == Money.of("0.025")

    def test_other_country_normal_night_not_negative(self) -> None:
        """其他国家普通用户夜间不会出现负数 → 0.50 - 0.02 = 0.48。"""
        calc = RateCalculator()
        ctx = make_context("+441234", CustomerType.NORMAL, 23, 30)
        assert calc.calculate(ctx) == Money.of("0.48")


class TestRateCalculatorBoundaryConditions:
    """时间边界条件测试。"""

    def test_boundary_05_00_not_night(self) -> None:
        """05:00 → 白天，不减免。"""
        calc = RateCalculator()
        ctx = make_context("+8612345", CustomerType.NORMAL, 5, 0)
        assert calc.calculate(ctx) == Money.of("0.10")

    def test_boundary_04_59_is_night(self) -> None:
        """04:59 → 夜间，0.10 - 0.02 = 0.08。"""
        calc = RateCalculator()
        ctx = make_context("+8612345", CustomerType.NORMAL, 4, 59)
        assert calc.calculate(ctx) == Money.of("0.08")

    def test_boundary_23_00_is_night(self) -> None:
        """23:00 → 夜间，0.10 - 0.02 = 0.08。"""
        calc = RateCalculator()
        ctx = make_context("+8612345", CustomerType.NORMAL, 23, 0)
        assert calc.calculate(ctx) == Money.of("0.08")

    def test_boundary_22_59_not_night(self) -> None:
        """22:59 → 白天，不减免。"""
        calc = RateCalculator()
        ctx = make_context("+8612345", CustomerType.NORMAL, 22, 59)
        assert calc.calculate(ctx) == Money.of("0.10")


class TestRateCalculatorNegativeClamp:
    """夜间减免后若费率低于 0，则夹断为 0。"""

    def test_clamp_to_zero_when_negative(self) -> None:
        """注入极小基础费率，使 VIP + 夜间结果为负数 → 夹断为 0.00。"""
        calc = RateCalculator(base_rates={"44": "0.01"})
        ctx = make_context("+441234", CustomerType.VIP, 23, 30)
        # 0.01 * 0.9 = 0.009, -0.02 = -0.011 → 夹断为 0.00
        assert calc.calculate(ctx) == Money.of("0.00")

    def test_no_clamp_when_positive(self) -> None:
        """结果为正时不受夹断影响。"""
        calc = RateCalculator()
        ctx = make_context("+8612345", CustomerType.VIP, 23, 30)
        # 0.10 * 0.9 = 0.09, -0.02 = 0.07
        assert calc.calculate(ctx) == Money.of("0.07")


class TestRateCalculatorOrdering:
    """验证计算顺序：基础费率 → 折扣 → 夜间减免。"""

    def test_order_is_preserved(self) -> None:
        """若顺序错误（如夜间先于 VIP），结果将不同。"""
        calc = RateCalculator()
        ctx = make_context("+11234567890", CustomerType.VIP, 2, 0)
        # 正确顺序：0.05 * 0.9 = 0.045, -0.02 = 0.025
        # 错误顺序：0.05 - 0.02 = 0.03, *0.9 = 0.027
        assert calc.calculate(ctx) == Money.of("0.025")
        # 0.025 ≠ 0.027 证明顺序正确


class TestRateCalculatorStatelessness:
    """计算器必须无状态 — 相同输入多次调用结果一致。"""

    def test_repeated_calls_same_result(self) -> None:
        """相同输入多次计算必须返回相同结果。"""
        calc = RateCalculator()
        ctx = make_context("+8612345", CustomerType.NORMAL, 10, 0)
        result1 = calc.calculate(ctx)
        result2 = calc.calculate(ctx)
        assert result1 == result2
        assert result1 is not result2  # 不同 Money 实例（不可变）


class TestRateCalculatorRounding:
    """验证结果精度。"""

    def test_rounding_on_result(self) -> None:
        """VIP 折扣后结果精度正确。"""
        calc = RateCalculator()
        ctx = make_context("+11234567890", CustomerType.VIP, 14, 0)
        # 0.05 * 0.9 = 0.045
        result = calc.calculate(ctx)
        assert result.amount == Money.of("0.045").amount
