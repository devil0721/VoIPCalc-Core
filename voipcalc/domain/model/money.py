"""Money 值对象 — 封装金额，处理精度与比较。"""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal


@dataclass(frozen=True)
class Money:
    """不可变值对象，表示一个金额。

    内部使用 Decimal 存储精确值，不做自动四舍五入。
    舍入是显式操作，由调用方按需执行。
    """

    amount: Decimal

    @staticmethod
    def of(value: str | int | float) -> "Money":
        """工厂方法：从字符串、整数或浮点数创建 Money。"""
        return Money(Decimal(str(value)))

    def add(self, other: "Money") -> "Money":
        """返回一个新的 Money，表示 this + other。"""
        return Money((self.amount + other.amount).normalize())

    def subtract(self, other: "Money") -> "Money":
        """返回一个新的 Money，表示 this - other。"""
        return Money((self.amount - other.amount).normalize())

    def multiply(self, factor: Decimal | str | int | float) -> "Money":
        """返回一个新的 Money，表示 this × factor。"""
        return Money((self.amount * Decimal(str(factor))).normalize())

    def min(self, other: "Money") -> "Money":
        """返回 this 与 other 中较小的那个。"""
        return self if self.amount <= other.amount else other

    def max(self, other: "Money") -> "Money":
        """返回 this 与 other 中较大的那个。"""
        return self if self.amount >= other.amount else other

    def is_negative(self) -> bool:
        """金额小于零时返回 True。"""
        return self.amount < Decimal("0")

    def round_to_2dp(self) -> "Money":
        """返回一个新的 Money，按 HALF_UP 模式四舍五入到小数点后 2 位。"""
        return Money(self.amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return False
        return self.amount == other.amount

    def __hash__(self) -> int:
        return hash(self.amount)

    def __repr__(self) -> str:
        return f"Money({self.amount})"


# 常用常量（在类定义之后设置，因为 frozen dataclass 不允许在类体内赋值）
Money.ZERO = Money(Decimal("0"))
