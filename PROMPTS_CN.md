# PROMPTS.md — AI 交互留痕

本文档按时间顺序记录开发过程中所有与 AI 的交互提示词，遵循"Vibe Coding"策略：小步提交、人工审查、强制留痕。

---

## Prompt 1 — 项目初始化（Python）

**提示词：**
> "使用 Python 创建 DDD 风格的 VoIP 费率计算器项目结构。纯 Python，不使用任何框架（不用 Django、Spring）。测试框架使用 pytest。包名：voipcalc。结构：domain/model（Money、CountryCode、CustomerType、TimeSlot），domain/service（RateCalculator），application（CallContext），tests/。"



---

## Prompt 2 — Money 值对象

**提示词：**
> "使用 frozen dataclass 实现 Money 值对象。封装 Decimal，保持精确值不做自动四舍五入。提供工厂方法 Money.of()、算术运算（add、subtract、multiply）、min、max、is_negative()。添加 Money.ZERO 常量，以及显式的 round_to_2dp() 方法（ROUND_HALF_UP）。"

**决策：** 采纳并调整。Python 的 `Decimal` 配合 `quantize` 提供与 Java `BigDecimal` 等价的精度。`@dataclass(frozen=True)` 确保不可变性。去掉了 `__post_init__` 中的自动四舍五入——因为过早舍入会导致 `0.05 × 0.9 = 0.045` 被错误舍入为 `0.05`。改为保持精确值，由调用方显式调用 `round_to_2dp()`。

---

## Prompt 3 — CountryCode 值对象

**提示词：**
> "实现 CountryCode 值对象：从被叫号码字符串提取国家代码（如 +86123... → '86'、+1123... → '1'、+44123... → '44'）。映射到基础费率：86→0.10、1→0.05、其他→0.50 元/分钟。处理带或不带 '+' 前缀的号码。"

**决策：** 采纳。使用基于字典的费率表加兜底值。提取逻辑采用已知模式前缀优先匹配，未知代码取前两位数字。

---

## Prompt 4 — TimeSlot 与夜间检测

**提示词：**
> "实现 TimeSlot 值对象，包含 is_night() 方法。夜间时段为 23:00（含）至次日 05:00（不含）。正确处理跨日逻辑。编写参数化测试覆盖边界：22:59、23:00、04:59、05:00。"

**决策：** 采纳。使用 `time >= 23:00 OR time < 05:00` 正确且简洁地处理了跨午夜场景，无需进行日期算术运算。边界值使用 `@pytest.mark.parametrize` 参数化测试。

---

## Prompt 5 — RateCalculator 规则集成

**提示词：**
> "实现 RateCalculator 领域服务，按基础费率 → 客户折扣 → 夜间减免的固定顺序集成三条规则。基础费率表支持注入以便测试。全部计算使用 Money 类型。添加负数夹断测试（基础费率=0.01、VIP、夜间 → 应返回 0.00）。"

**决策：** 采纳。可注入的费率表使得无需修改生产配置即可测试负数夹断场景。三步计算清晰分离，注释标注了不可变的执行顺序。

---

## Prompt 6 — 全面测试套件

**提示词：**
> "编写全面测试覆盖测试矩阵中的所有场景：中国/美国/其他 × VIP/NORMAL × 白天/夜间，外加边界时间（05:00、04:59、23:00、22:59）、负数夹断、计算顺序验证、精度舍入、不可变性。"

**决策：** 采纳。按关注点组织为测试类。使用 `make_context()` 辅助函数减少样板代码。每个测试方法名直接描述测试场景。

---

## Prompt 7 — 精度 Bug 修复

**提示词：**
> "Money.__post_init__ 中的自动舍入导致 0.05×0.9=0.045 被错误舍入为 0.05。去掉自动舍入，Money 应保持精确 Decimal 值，仅通过 round_to_2dp() 提供显式舍入。"

**决策：** 采纳。这是关键的精度修正——领域模型应保持完整精度，舍入是展示层的关注点。同时为算术方法（add/subtract/multiply）添加 `.normalize()` 调用以清除多余的尾随零。

---

## 噪音过滤检查清单（已执行）

| 检查项                                 | 结果   |
|----------------------------------------|--------|
| 有无用不到的 import 或死代码？           | 无     |
| 有无过于复杂的设计模式（Factory、Builder）？ | 无 — 仅简单工厂方法 |
| 有无过度的防御式编程（到处判空）？        | 无 — 仅做有意义的校验（如空号码） |
| 有无冗余注释？                          | 无 — 文档字符串简洁有目的 |
| AI 生成的 equals/hashCode 有无问题？     | Python dataclass 自动生成正确的 `__eq__`/`__hash__` |
| 有无过早舍入导致的精度丢失？              | 已修复 — 去掉自动舍入，保持精确 Decimal |
