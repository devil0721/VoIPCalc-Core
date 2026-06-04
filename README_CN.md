# VoIP 费率计算器 — Python DDD 实现

纯领域模型的 VoIP 每分钟费率计算引擎。零框架依赖。

## 快速开始

```bash
# 安装测试依赖
pip install -r requirements.txt

# 运行全部测试
pytest voipcalc/tests/ -v

# 运行单个测试文件
pytest voipcalc/tests/test_rate_calculator.py -v
```

## 项目结构

```
voipcalc/
├── domain/
│   ├── model/          # 值对象：Money、CountryCode、CustomerType、TimeSlot
│   └── service/        # 领域服务：RateCalculator
├── application/        # DTO：CallContext
└── tests/              # 全面测试套件（75 个用例）
```

## 使用示例

```python
from datetime import datetime
from voipcalc.application.call_context import CallContext
from voipcalc.domain.model.customer_type import CustomerType
from voipcalc.domain.service.rate_calculator import RateCalculator

# 创建计算器（无状态，可在整个应用中复用）
calc = RateCalculator()

# 构造通话上下文
ctx = CallContext(
    caller_number='+8613800000000',         # 主叫号码
    callee_number='+11234567890',           # 被叫号码 → 决定国家费率
    start_time=datetime(2025, 6, 15, 2, 0), # 通话时间 → 决定是否夜间
    customer_type=CustomerType.VIP,          # 客户身份
)

# 计算费率
rate = calc.calculate(ctx)
print(f'{rate.amount} 元/分钟')  # 0.025
```

## 核心规则

1. **基础费率**（根据被叫国家代码）：+86 → 0.10，+1 → 0.05，其他 → 0.50 元/分钟
2. **客户折扣**：VIP → ×0.9，NORMAL → ×1.0
3. **夜间减免**（23:00–05:00）：−0.02 元/分钟，下限为 0

计算顺序**不可变更**：基础费率 → 客户折扣 → 夜间减免。

## 主导 AI 的策略 — 如何保证高质量交付

本项目采用"Vibe Coding"方式构建——AI 是工具，人是主导：

1. **细粒度拆分任务**：每次提交只针对一个概念（一个值对象、一条规则）。AI 只生成最小可测代码。
2. **强制留痕**：每次 AI 交互都记录在 PROMPTS.md 中，附带采纳/修改/拒绝决策及理由。
3. **手工审查边界用例**：AI 经常在边界上出错（如 23:00 含不含、05:00 含不含）。边界测试手工编写，再让 AI 修正逻辑。
4. **拒绝过度设计**：指令明确禁止不必要的框架、工厂模式、Builder 模式。纯 POJO（纯 Python 类）。
5. **测试矩阵即合约**：DESIGN.md 中的测试矩阵是验收标准——所有场景通过才算完成。
6. **主动发现并修复精度 Bug**：发现 Money 自动舍入导致 `0.05×0.9=0.045` 被错误舍入为 `0.05` 后，去掉自动舍入改为保持精确值，仅提供显式舍入方法。

## 代码质量亮点

- **不可变性**：所有值对象使用 `@dataclass(frozen=True)` — 无 setter，无副作用
- **精度安全**：`Decimal` 保持精确值，不做隐式舍入；`round_to_2dp()` 提供显式的 `ROUND_HALF_UP` 舍入
- **单一职责**：`Money` 处理算术、`TimeSlot` 处理夜间判断、`RateCalculator` 编排 — 每个类只有一个变更理由
- **可测试的边界**：注入式费率表使得零值夹断等极端场景可在不污染生产配置的情况下测试
- **无状态领域服务**：`RateCalculator` 不持有可变状态；相同输入始终返回相同结果

## 设计文档

- [DESIGN.md](DESIGN.md) — 领域模型、架构、不变性、测试矩阵（英文）
- [DESIGN_CN.md](DESIGN_CN.md) — 领域模型、架构、不变性、测试矩阵（中文）
- [PROMPTS.md](PROMPTS.md) — AI 交互日志、决策记录与噪音过滤清单（英文）
- [PROMPTS_CN.md](PROMPTS_CN.md) — AI 交互日志、决策记录与噪音过滤清单（中文）
