from datetime import datetime
from voipcalc.application.call_context import CallContext
from voipcalc.domain.model.customer_type import CustomerType
from voipcalc.domain.service.rate_calculator import RateCalculator

# 第1步：创建计算器（无状态，创建一次到处复用）
calc = RateCalculator()

# 第2步：构造通话上下文
ctx = CallContext(
  caller_number='+8613800000000',         # 主叫号码
  callee_number='+11234567890',           # 被叫号码（决定国家费率）
  start_time=datetime(2025, 6, 15, 2, 0), # 通话时间（决定是否夜间）
  customer_type=CustomerType.VIP,          # 客户身份
)

# 第3步：计算费率
rate = calc.calculate(ctx)
print(rate.amount)  # 元/分钟