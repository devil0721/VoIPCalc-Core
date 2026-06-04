"""CustomerType 枚举 — 表示主叫客户身份及对应的折扣系数。"""

from decimal import Decimal
from enum import Enum


class CustomerType(Enum):
    """客户身份类型，每种类型携带对应的折扣系数。

    VIP:    0.9 倍折扣（如留学生、华人卡用户）
    NORMAL: 1.0 倍（无折扣）
    """

    VIP = Decimal("0.9")
    NORMAL = Decimal("1.0")

    def get_discount_multiplier(self) -> Decimal:
        """返回该客户类型的折扣系数。"""
        return self.value
