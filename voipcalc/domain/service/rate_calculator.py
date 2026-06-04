"""RateCalculator 领域服务 — 编排费率计算规则。"""

from decimal import Decimal

from ..model.money import Money
from ..model.country_code import CountryCode
from ..model.time_slot import TimeSlot
from ...application.call_context import CallContext


class RateCalculator:
    """无状态领域服务，计算最终每分钟费率。

    计算顺序（按业务规则，不可变更）：
        1. 基础费率（根据被叫国家代码）
        2. 客户身份折扣（VIP → 0.9 倍）
        3. 夜间减免（23:00–05:00 → 减 0.02 元，下限 0）
    """

    # 夜间减免金额
    NIGHT_DISCOUNT_AMOUNT: Money = Money.of("0.02")

    def __init__(self, base_rates: dict[str, str] | None = None) -> None:
        """初始化计算器，可注入自定义费率表（用于测试）。

        Args:
            base_rates: 可选的国家代码到费率字符串的映射字典，
                        如 {'86': '0.10', '1': '0.05'}。
                        传入后会覆盖 CountryCode 的默认费率。
        """
        self._base_rate_overrides: dict[str, Money] = {}
        if base_rates:
            self._base_rate_overrides = {
                code: Money.of(rate) for code, rate in base_rates.items()
            }

    def calculate(self, context: CallContext) -> Money:
        """对给定的通话上下文计算最终每分钟费率。

        Args:
            context: 包含被叫号码、客户类型和开始时间的通话上下文。

        Returns:
            最终费率（元/分钟），精确到小数点后 2 位。
        """
        # 第 1 步：根据被叫国家代码获取基础费率
        country_code = CountryCode.from_phone_number(context.callee_number)
        rate = self._get_base_rate(country_code)

        # 第 2 步：应用客户身份折扣
        discount_multiplier = context.customer_type.get_discount_multiplier()
        rate = rate.multiply(discount_multiplier)

        # 第 3 步：若为夜间通话则应用夜间减免
        time_slot = TimeSlot(context.start_time.time())
        if time_slot.is_night():
            rate = rate.subtract(self.NIGHT_DISCOUNT_AMOUNT)
            # 下限夹断 — 费率不得为负数
            if rate.is_negative():
                rate = Money.ZERO

        return rate

    def _get_base_rate(self, country_code: CountryCode) -> Money:
        """解析基础费率，优先使用注入覆盖值，其次使用默认值。"""
        if country_code.code in self._base_rate_overrides:
            return self._base_rate_overrides[country_code.code]
        return country_code.get_base_rate()
