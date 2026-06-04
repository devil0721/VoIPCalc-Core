"""CountryCode 值对象的单元测试。"""

import pytest

from voipcalc.domain.model.country_code import CountryCode
from voipcalc.domain.model.money import Money


class TestCountryCodeExtraction:
    """从电话号码提取国家代码测试。"""

    def test_extract_china_with_plus(self) -> None:
        """带 '+' 的中国号码 → '86'。"""
        cc = CountryCode.from_phone_number("+861234567890")
        assert cc.code == "86"

    def test_extract_china_without_plus(self) -> None:
        """不带 '+' 的中国号码 → '86'。"""
        cc = CountryCode.from_phone_number("861234567890")
        assert cc.code == "86"

    def test_extract_us_with_plus(self) -> None:
        """带 '+' 的美国号码 → '1'。"""
        cc = CountryCode.from_phone_number("+11234567890")
        assert cc.code == "1"

    def test_extract_us_without_plus(self) -> None:
        """不带 '+' 的美国号码 → '1'。"""
        cc = CountryCode.from_phone_number("11234567890")
        assert cc.code == "1"

    def test_extract_uk(self) -> None:
        """英国号码 → '44'。"""
        cc = CountryCode.from_phone_number("+441234567")
        assert cc.code == "44"

    def test_extract_other_two_digit_code(self) -> None:
        """其他未知国家取前两位。"""
        cc = CountryCode.from_phone_number("+33123456789")
        assert cc.code == "33"

    def test_extract_single_digit_unknown(self) -> None:
        """未知单数字开头的号码也取前两位。"""
        cc = CountryCode.from_phone_number("+7123456")
        assert cc.code == "71"

    def test_raises_on_empty(self) -> None:
        """空号码应抛异常。"""
        with pytest.raises(ValueError):
            CountryCode.from_phone_number("")

    def test_raises_on_just_plus(self) -> None:
        """仅 '+' 号应抛异常。"""
        with pytest.raises(ValueError):
            CountryCode.from_phone_number("+")


class TestCountryCodeBaseRate:
    """基础费率映射测试。"""

    def test_china_rate(self) -> None:
        """中国 → 0.10 元/分钟。"""
        cc = CountryCode("86")
        assert cc.get_base_rate() == Money.of("0.10")

    def test_us_rate(self) -> None:
        """美国 → 0.05 元/分钟。"""
        cc = CountryCode("1")
        assert cc.get_base_rate() == Money.of("0.05")

    def test_uk_rate_is_fallback(self) -> None:
        """英国 → 兜底费率 0.50 元/分钟。"""
        cc = CountryCode("44")
        assert cc.get_base_rate() == Money.of("0.50")

    def test_unknown_rate_is_fallback(self) -> None:
        """未知代码 → 兜底费率 0.50 元/分钟。"""
        cc = CountryCode("99")
        assert cc.get_base_rate() == Money.of("0.50")


class TestCountryCodeImmutability:
    """CountryCode 必须不可变（frozen dataclass）。"""

    def test_cannot_set_code(self) -> None:
        """修改 frozen dataclass 字段应抛出异常。"""
        cc = CountryCode("86")
        with pytest.raises(Exception):
            cc.code = "1"  # type: ignore[misc]
