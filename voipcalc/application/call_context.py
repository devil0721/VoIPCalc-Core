"""CallContext DTO — 承载费率计算所需的输入数据。"""

from dataclasses import dataclass
from datetime import datetime

from ..domain.model.customer_type import CustomerType


@dataclass(frozen=True)
class CallContext:
    """数据传输对象，持有一次费率计算的全部输入。

    Attributes:
        caller_number: 主叫号码（用于确定客户身份）。
        callee_number: 被叫号码（用于提取国家代码）。
        start_time: 通话开始时间（本地时间，上游保证时区已转换）。
        customer_type: 客户身份等级，由上游根据主叫号码解析。
    """

    caller_number: str
    callee_number: str
    start_time: datetime
    customer_type: CustomerType
