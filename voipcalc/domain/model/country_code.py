"""CountryCode 值对象 — 从被叫号码提取国家代码，并映射到基础费率。"""

from dataclasses import dataclass

from .money import Money


# 默认基础费率映射表（国家代码 → 元/分钟）
DEFAULT_RATE_TABLE: dict[str, str] = {
    "86": "0.10",
    "1": "0.05",
}
# 未匹配到的国家代码使用此兜底费率
DEFAULT_FALLBACK_RATE: str = "0.50"


@dataclass(frozen=True)
class CountryCode:
    """值对象，表示从电话号码中提取的国家呼叫代码。"""

    code: str

    @staticmethod
    def from_phone_number(phone_number: str) -> "CountryCode":
        """从电话号码字符串中提取国家代码。

        支持带或不带 '+' 前缀的号码。

        示例：
            +861234567890 → '86'
            +11234567890  → '1'
            +441234567    → '44'
        """
        number = phone_number.lstrip("+")

        if not number:
            raise ValueError(f"无法从号码中提取国家代码: {phone_number}")

        # 已知模式 — 优先匹配最长前缀
        if number.startswith("86"):
            return CountryCode("86")
        if number.startswith("1"):
            return CountryCode("1")

        # 兜底策略：取前两位数字作为国家代码
        code = number[:2] if len(number) >= 2 else number
        return CountryCode(code)

    def get_base_rate(self) -> Money:
        """返回该国家代码对应的基础费率。

        若在费率表中已配置则返回配置值，否则返回兜底费率。
        """
        rate_str = DEFAULT_RATE_TABLE.get(self.code, DEFAULT_FALLBACK_RATE)
        return Money.of(rate_str)
