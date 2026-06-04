# VoIP Rate Calculator — Python DDD Implementation

Pure domain-model calculation engine for VoIP per-minute rates. Zero framework dependencies.

## Quick Start

```bash
# Install test dependencies
pip install -r requirements.txt

# Run all tests
pytest voipcalc/tests/ -v

# Run a specific test file
pytest voipcalc/tests/test_rate_calculator.py -v
```

## Project Structure

```
voipcalc/
├── domain/
│   ├── model/          # Value objects: Money, CountryCode, CustomerType, TimeSlot
│   └── service/        # Domain service: RateCalculator
├── application/        # DTO: CallContext
└── tests/              # Comprehensive test suite
```

## Core Rules

1. **Base Rate** (by callee country code): +86 → 0.10, +1 → 0.05, other → 0.50 CNY/min
2. **Customer Discount**: VIP → ×0.9, NORMAL → ×1.0
3. **Night Discount** (23:00–05:00): −0.02 CNY/min, clamped to ≥ 0

Calculation order is **immutable**: base rate → customer discount → night discount.

## AI Strategy — How I Drove Quality

This project was built using "Vibe Coding" — AI as a tool, human as the driver:

1. **Decompose problems finely**: Each commit targets a single concept (one value object, one rule). AI generates minimal, testable code.
2. **Enforce traceability**: Every AI interaction is logged in PROMPTS.md with adoption decisions.
3. **Review boundary cases manually**: AI often mishandles boundaries (e.g., 23:00 inclusive, 05:00 exclusive). Boundary tests were hand-written first, then AI was forced to fix logic.
4. **Reject over-engineering**: Instructions explicitly forbid unnecessary frameworks, factories, or builders. Pure POJOs (plain Python classes) only.
5. **Verify with test matrix**: The test matrix in DESIGN.md serves as a contract — all scenarios must pass before code is accepted.

## Code Quality Highlights

- **Immutability**: All value objects use `@dataclass(frozen=True)` — no setters, no side effects
- **Precision**: `Decimal` with `ROUND_HALF_UP`, never `float` for money
- **Single Responsibility**: `Money` handles arithmetic, `TimeSlot` handles night detection, `RateCalculator` orchestrates — each class has one reason to change
- **Testable Edge Cases**: Injectable rate table enables testing the negative-clamp scenario without polluting production config
- **Stateless Domain Service**: `RateCalculator` holds no mutable state; repeated calls always return the same result for the same input

## Design Documents

- [DESIGN.md](DESIGN.md) — Domain model, architecture, invariants, test matrix
- [PROMPTS.md](PROMPTS.md) — AI interaction log with decisions and noise-filtering checklist
