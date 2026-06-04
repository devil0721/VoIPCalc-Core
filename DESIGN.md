# DESIGN.md — VoIP Rate Calculator Domain Design

## 1. Overview

A stateless, pure domain-model calculation engine. Given a single call context, it returns the final **per-minute rate (CNY/minute)**.

### Input / Output

| Direction | Type       | Description                                              |
|-----------|------------|----------------------------------------------------------|
| Input     | `CallContext` | Caller number, callee number, call start time, customer type |
| Output    | `Money`       | Final rate in CNY/minute, rounded to 2 decimal places   |

---

## 2. Domain Model

### 2.1 Value Objects

| Concept        | Type        | Responsibility                                                |
|----------------|-------------|---------------------------------------------------------------|
| `Money`        | Value Object | Encapsulates monetary amounts; handles precision (2 dp, HALF_UP rounding) and arithmetic |
| `CountryCode`  | Value Object | Extracts country calling code from a phone number; maps to base rate |
| `TimeSlot`     | Value Object | Determines whether a given time falls in the night period (23:00–05:00) |
| `CustomerType` | Enum        | VIP (0.9x discount) or NORMAL (1.0x)                           |

### 2.2 Domain Service

| Service          | Type           | Responsibility                                              |
|------------------|----------------|-------------------------------------------------------------|
| `RateCalculator` | Domain Service | Stateless orchestrator: base rate → customer discount → night reduction |

### 2.3 DTO

| Concept       | Type | Responsibility                                  |
|---------------|------|-------------------------------------------------|
| `CallContext` | DTO  | Carries caller number, callee number, start time, and customer type |

---

## 3. Package Structure (Python)

```
voipcalc/
├── domain/
│   ├── model/
│   │   ├── money.py            # Money value object
│   │   ├── country_code.py     # CountryCode value object
│   │   ├── customer_type.py    # CustomerType enum
│   │   └── time_slot.py        # TimeSlot value object
│   └── service/
│       └── rate_calculator.py  # RateCalculator domain service
├── application/
│   └── call_context.py         # CallContext DTO
└── tests/
    ├── test_money.py
    ├── test_country_code.py
    ├── test_customer_type.py
    ├── test_time_slot.py
    └── test_rate_calculator.py
```

---

## 4. Core Algorithm

```
FINAL_RATE = max(0, BASE_RATE * CUSTOMER_DISCOUNT - NIGHT_DISCOUNT)
```

Where:
- `BASE_RATE` = f(country_code): +86 → 0.10, +1 → 0.05, other → 0.50
- `CUSTOMER_DISCOUNT` = 0.9 (VIP) or 1.0 (NORMAL)
- `NIGHT_DISCOUNT` = 0.02 if 23:00 ≤ time < 05:00, else 0

### Calculation Order (immutable)

1. **Base rate** — determined by callee country code
2. **Customer discount** — multiply by VIP/NORMAL factor
3. **Night discount** — subtract 0.02 if night; clamp to ≥ 0

---

## 5. Business Invariants

- All monetary amounts use `Decimal` with 2 decimal places and `ROUND_HALF_UP`
- Night period: `time >= 23:00 OR time < 05:00` (handles cross-midnight correctly)
- Rate can never be negative (clamped to 0)
- The calculation order MUST NOT be changed
- All domain objects are immutable (frozen dataclasses)
- The domain layer has zero infrastructure dependencies

---

## 6. Key Design Decisions

| Decision                              | Rationale                                            |
|---------------------------------------|------------------------------------------------------|
| `Decimal` instead of `float`          | Avoids floating-point precision issues              |
| Frozen dataclasses                    | Enforces immutability for value objects             |
| Injectable rate table in Calculator   | Enables testing edge cases (negative clamp) without changing production rates |
| `CustomerType` on `CallContext`       | Keeps domain service free from identity-resolution logic |
| Pure Python, no framework             | Matches "纯 POJO" requirement; pytest for testing   |

---

## 7. Test Coverage Matrix

| Scenario                   | Callee      | Customer | Time  | Expected |
|----------------------------|-------------|----------|-------|----------|
| China normal daytime       | +86123...   | NORMAL   | 10:00 | 0.10     |
| USA VIP daytime            | +1123...    | VIP      | 14:00 | 0.045    |
| Other country normal day   | +44123...   | NORMAL   | 12:00 | 0.50     |
| China VIP night            | +86123...   | VIP      | 23:30 | 0.07     |
| USA normal night           | +1123...    | NORMAL   | 02:00 | 0.03     |
| USA VIP night (low rate)   | +1123...    | VIP      | 23:00 | 0.025    |
| Negative clamp             | +44 (0.01)  | VIP      | 23:30 | 0.00     |
| Boundary 05:00 (not night) | +86...      | NORMAL   | 05:00 | 0.10     |
| Boundary 04:59 (is night)  | +86...      | NORMAL   | 04:59 | 0.08     |
| Boundary 23:00 (is night)  | +86...      | NORMAL   | 23:00 | 0.08     |
| Boundary 22:59 (not night) | +86...      | NORMAL   | 22:59 | 0.10     |
