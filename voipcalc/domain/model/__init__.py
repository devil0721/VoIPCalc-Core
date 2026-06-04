"""领域模型 — 值对象和枚举。

包含：
    Money:         金额值对象
    CountryCode:   国家代码值对象
    CustomerType:  客户身份枚举
    TimeSlot:      时间段值对象
"""

from .money import Money
from .country_code import CountryCode
from .customer_type import CustomerType
from .time_slot import TimeSlot

__all__ = ["Money", "CountryCode", "CustomerType", "TimeSlot"]
