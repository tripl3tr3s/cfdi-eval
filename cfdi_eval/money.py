"""Decimal helpers. Every amount in the eval is a Decimal; floats never enter a calculation."""

from __future__ import annotations

from decimal import ROUND_DOWN, ROUND_HALF_UP, ROUND_UP, Decimal, InvalidOperation

Q2 = Decimal("0.01")
Q6 = Decimal("0.000001")
Q10 = Decimal("0.0000000001")


def to_decimal(value: object) -> Decimal:
    """Parse a model-supplied amount. Accepts int, float, Decimal or a string such as "1,234.50" or "$1,234.50".

    NaN and Infinity are rejected with ValueError, so a grader scores them as wrong instead of crashing.
    """
    parsed = _parse_decimal(value)
    if not parsed.is_finite():
        raise ValueError(f"not a finite amount: {value!r}")
    return parsed


def _parse_decimal(value: object) -> Decimal:
    if isinstance(value, bool) or value is None:
        raise ValueError(f"not an amount: {value!r}")
    if isinstance(value, Decimal):
        return value
    if isinstance(value, int):
        return Decimal(value)
    if isinstance(value, float):
        return Decimal(repr(value))
    if isinstance(value, str):
        cleaned = value.strip().replace(",", "").replace("$", "").replace(" ", "")
        if cleaned.upper().endswith(("MXN", "USD")):
            cleaned = cleaned[:-3]
        try:
            return Decimal(cleaned)
        except InvalidOperation as exc:
            raise ValueError(f"not an amount: {value!r}") from exc
    raise ValueError(f"not an amount: {value!r}")


def r2(value: Decimal) -> Decimal:
    return value.quantize(Q2, rounding=ROUND_HALF_UP)


def r6(value: Decimal) -> Decimal:
    return value.quantize(Q6, rounding=ROUND_HALF_UP)


def r10(value: Decimal) -> Decimal:
    return value.quantize(Q10, rounding=ROUND_HALF_UP)


def importe_limits(base: Decimal, rate: Decimal, decimals: int = 6) -> tuple[Decimal, Decimal]:
    """SAT validator range for a tax amount (PT/PM CRP20254, CRP20261; FAQ 41).

    Lower limit: (base - half a unit) x rate, truncated. Upper limit: (base + half a unit - 10^-12) x rate, rounded up.
    """
    unit = Decimal(1).scaleb(-decimals)
    half = unit / 2
    lower = ((base - half) * rate).quantize(unit, rounding=ROUND_DOWN)
    upper = ((base + half - Decimal("1e-12")) * rate).quantize(unit, rounding=ROUND_UP)
    return lower, upper


def fmt(value: Decimal, places: int = 2) -> str:
    return f"{value.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP):.{places}f}"
