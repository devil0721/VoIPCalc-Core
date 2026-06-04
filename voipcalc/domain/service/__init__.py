"""领域服务 — 无状态领域服务。

包含：
    RateCalculator: 费率计算器（编排基础费率、折扣、夜间减免三条规则）
"""

from .rate_calculator import RateCalculator

__all__ = ["RateCalculator"]
