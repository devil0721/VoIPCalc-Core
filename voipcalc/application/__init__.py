"""应用层 — 数据传输对象（DTO）。

包含：
    CallContext: 通话上下文（承载费率计算所需的输入数据）
"""

from .call_context import CallContext

__all__ = ["CallContext"]
