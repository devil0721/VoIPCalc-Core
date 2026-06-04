# PROMPTS.md — AI Interaction Log

This document records all AI interactions during the development of the VoIP Rate Calculator,
following the "Vibe Coding" strategy: small-step commits, human review, and mandatory traceability.

---

## Prompt 1 — Project Initialization (Python)

**Prompt:**
> "Create a Python project structure for a DDD-style VoIP rate calculator. Use pure Python with no frameworks (no Django, no Spring). Use pytest for testing. Package name: voipcalc. Structure: domain/model (Money, CountryCode, CustomerType, TimeSlot), domain/service (RateCalculator), application (CallContext), tests/."

**Decision:** Adopted. Adjusted from Java/Maven to Python/pytest to match the implementation language.

---

## Prompt 2 — Money Value Object

**Prompt:**
> "Implement a Money value object in Python using frozen dataclass. Wrap Decimal with 2 decimal places and HALF_UP rounding. Provide factory method Money.of(), arithmetic (add, subtract, multiply), min, max, and is_negative(). Add a Money.ZERO constant."

**Decision:** Adopted. Python's `Decimal` with `quantize` provides equivalent precision to Java's `BigDecimal`. `@dataclass(frozen=True)` gives immutability. Added `__post_init__` for automatic rounding on construction.

---

## Prompt 3 — CountryCode Value Object

**Prompt:**
> "Implement CountryCode value object: extract country code from phone number string (e.g., +86123... → '86', +1123... → '1', +44123... → '44'). Map to base rate: 86→0.10, 1→0.05, other→0.50 CNY/min. Handle numbers with or without leading '+'."

**Decision:** Adopted. Used dictionary-based rate table with fallback. Made the rate table a module-level constant for clarity. The extraction uses prefix matching with known patterns first.

---

## Prompt 4 — TimeSlot & Night Detection

**Prompt:**
> "Implement TimeSlot value object with is_night() method. Night is 23:00 (inclusive) to 05:00 (exclusive) the next day. Handle cross-midnight correctly. Write tests covering boundaries: 22:59, 23:00, 04:59, 05:00."

**Decision:** Adopted. Used `time >= 23:00 OR time < 05:00` which correctly handles the cross-midnight case without date arithmetic. Parametrized tests for boundary values.

---

## Prompt 5 — RateCalculator Integration

**Prompt:**
> "Implement RateCalculator domain service that integrates base rate → customer discount → night discount in that exact order. Make the base rate table injectable for testing. Use Money for all calculations. Add a test for negative clamping (when base=0.01, VIP, night → should return 0.00)."

**Decision:** Adopted. Injectable rate table enables testing the negative clamp scenario without altering production rates. The three-step calculation is clearly separated with comments indicating the immutable order.

---

## Prompt 6 — Comprehensive Test Suite

**Prompt:**
> "Write comprehensive tests covering all scenarios from the test matrix: China/US/other × VIP/NORMAL × day/night, plus boundary times (05:00, 04:59, 23:00, 22:59), negative clamping, calculation order verification, rounding, and immutability."

**Decision:** Adopted. Organized into test classes by concern. Used `make_context()` helper to reduce boilerplate. Each test name describes the scenario.

---

## Prompt 7 — Documentation

**Prompt:**
> "Generate DESIGN.md describing the domain model, package structure, core algorithm, business invariants, and design decisions. Generate PROMPTS.md with the interaction log. Generate README.md with project overview, run instructions, AI strategy, and code quality highlights."

**Decision:** Adopted. All three documents generated with consistent formatting.

---

## Noise Filtering Checklist (Applied)

| Check                                          | Result |
|------------------------------------------------|--------|
| Unused imports or dead code?                   | None   |
| Overly complex design patterns (Factory, Builder)? | None — simple factory methods only |
| Defensive null-checking everywhere?            | No — only meaningful validation (e.g., empty phone number) |
| Redundant comments?                            | No — docstrings are concise and purposeful |
| AI-generated equals/hashCode issues?           | Python dataclass auto-generates correct `__eq__`/`__hash__` |
