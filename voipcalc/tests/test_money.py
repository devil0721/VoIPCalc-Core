"""Money 值对象的单元测试。"""

from decimal import Decimal

import pytest

from voipcalc.domain.model.money import Money


class TestMoneyCreation:
    """Money 构造与工厂方法测试。"""

    def test_create_with_decimal(self) -> None:
        """直接用 Decimal 创建 Money。"""
        m = Money(Decimal("10.50"))
        assert m.amount == Decimal("10.50")

    def test_factory_of_with_string(self) -> None:
        """用字符串通过工厂方法创建。"""
        m = Money.of("10.50")
        assert m.amount == Decimal("10.50")

    def test_factory_of_with_float(self) -> None:
        """用浮点数通过工厂方法创建。"""
        m = Money.of(10.5)
        assert m.amount == Decimal("10.5")

    def test_factory_of_with_int(self) -> None:
        """用整数通过工厂方法创建。"""
        m = Money.of(10)
        assert m.amount == Decimal("10")

    def test_stores_exact_decimal_no_auto_rounding(self) -> None:
        """Money 应存储精确值，不做自动舍入。"""
        m = Money(Decimal("0.045"))
        assert m.amount == Decimal("0.045")

    def test_zero_constant(self) -> None:
        """Money.ZERO 常量测试。"""
        assert Money.ZERO.amount == Decimal("0")


class TestMoneyRounding:
    """显式舍入到 2 位小数测试。"""

    def test_round_up(self) -> None:
        """HALF_UP 模式下 .555 应进位。"""
        m = Money(Decimal("10.555"))
        assert m.round_to_2dp().amount == Decimal("10.56")

    def test_round_down(self) -> None:
        """HALF_UP 模式下 .554 应舍去。"""
        m = Money(Decimal("10.554"))
        assert m.round_to_2dp().amount == Decimal("10.55")

    def test_round_exact_two_dp(self) -> None:
        """已是 2 位小数的值舍入后不变。"""
        m = Money(Decimal("0.10"))
        assert m.round_to_2dp().amount == Decimal("0.10")

    def test_round_zero(self) -> None:
        """零舍入后仍为零。"""
        assert Money.ZERO.round_to_2dp().amount == Decimal("0.00")


class TestMoneyArithmetic:
    """Money 算术运算测试。"""

    def test_add(self) -> None:
        """加法测试。"""
        a = Money.of("0.10")
        b = Money.of("0.05")
        result = a.add(b)
        assert result == Money.of("0.15")

    def test_subtract(self) -> None:
        """减法测试。"""
        a = Money.of("0.10")
        b = Money.of("0.02")
        result = a.subtract(b)
        assert result == Money.of("0.08")

    def test_multiply(self) -> None:
        """乘法测试。"""
        a = Money.of("0.10")
        result = a.multiply(Decimal("0.9"))
        assert result == Money.of("0.09")

    def test_multiply_with_string(self) -> None:
        """用字符串作为乘数测试。"""
        a = Money.of("0.05")
        result = a.multiply("0.9")
        # 0.05 * 0.9 = 0.045（精确值，保留不丢失）
        assert result == Money.of("0.045")

    def test_multiply_chain(self) -> None:
        """链式运算测试。"""
        rate = Money.of("0.10").multiply("0.9").subtract(Money.of("0.02"))
        assert rate == Money.of("0.07")

    def test_money_is_exact_after_arithmetic(self) -> None:
        """0.05 * 0.9 = 0.045，不得被过早舍入。"""
        rate = Money.of("0.05").multiply("0.9")
        assert rate.amount == Decimal("0.045")


class TestMoneyComparison:
    """Money 比较与工具方法测试。"""

    def test_min_returns_smaller(self) -> None:
        """min 返回较小值。"""
        a = Money.of("0.05")
        b = Money.of("0.10")
        assert a.min(b) == a
        assert b.min(a) == a

    def test_max_returns_larger(self) -> None:
        """max 返回较大值。"""
        a = Money.of("0.05")
        b = Money.of("0.10")
        assert a.max(b) == b
        assert b.max(a) == b

    def test_min_with_equal(self) -> None:
        """相等时 min 返回自身。"""
        a = Money.of("0.10")
        b = Money.of("0.10")
        assert a.min(b) == a

    def test_max_with_equal(self) -> None:
        """相等时 max 返回自身。"""
        a = Money.of("0.10")
        b = Money.of("0.10")
        assert a.max(b) == a

    def test_is_negative_true(self) -> None:
        """负值测试。"""
        m = Money.of("-0.01")
        assert m.is_negative() is True

    def test_is_negative_false_for_zero(self) -> None:
        """零不是负数。"""
        assert Money.ZERO.is_negative() is False

    def test_is_negative_false_for_positive(self) -> None:
        """正值不是负数。"""
        m = Money.of("0.01")
        assert m.is_negative() is False

    def test_equality(self) -> None:
        """相等性比较测试。"""
        assert Money.of("0.10") == Money.of("0.10")
        assert Money.of("0.10") != Money.of("0.05")

    def test_hash_equal_for_equal_values(self) -> None:
        """等值对象应有相同哈希。"""
        a = Money.of("0.10")
        b = Money.of("0.10")
        assert hash(a) == hash(b)


class TestMoneyImmutability:
    """Money 必须不可变（frozen dataclass）。"""

    def test_cannot_set_amount(self) -> None:
        """修改 frozen dataclass 字段应抛出异常。"""
        m = Money.of("0.10")
        with pytest.raises(Exception):
            m.amount = Decimal("0.20")  # type: ignore[misc]
