"""CustomerType 枚举的单元测试。"""

from decimal import Decimal

from voipcalc.domain.model.customer_type import CustomerType


class TestCustomerType:
    """CustomerType 折扣系数测试。"""

    def test_vip_discount(self) -> None:
        """VIP 折扣系数为 0.9。"""
        assert CustomerType.VIP.get_discount_multiplier() == Decimal("0.9")

    def test_normal_no_discount(self) -> None:
        """NORMAL 无折扣，系数为 1.0。"""
        assert CustomerType.NORMAL.get_discount_multiplier() == Decimal("1.0")

    def test_vip_is_not_normal(self) -> None:
        """VIP 与 NORMAL 不相等。"""
        assert CustomerType.VIP != CustomerType.NORMAL

    def test_enum_values(self) -> None:
        """枚举应包含两个成员。"""
        types = list(CustomerType)
        assert len(types) == 2
        assert CustomerType.VIP in types
        assert CustomerType.NORMAL in types
