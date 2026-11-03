"""Shared grading primitives: answer extraction, field checks and the Grade result."""

from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass, field
from decimal import Decimal

from cfdi_eval.money import to_decimal

_JSON_BLOCK = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)


@dataclass(frozen=True)
class Check:
    path: str
    expected: str
    got: str
    ok: bool
    required: bool = True


@dataclass(frozen=True)
class Grade:
    task: str
    checks: tuple[Check, ...] = field(default_factory=tuple)
    parse_error: str | None = None

    @property
    def passed(self) -> bool:
        required = [c for c in self.checks if c.required]
        return self.parse_error is None and bool(required) and all(c.ok for c in required)

    @property
    def score(self) -> float:
        if self.parse_error is not None or not self.checks:
            return 0.0
        return sum(c.ok for c in self.checks) / len(self.checks)

    def failures(self) -> list[Check]:
        return [c for c in self.checks if not c.ok]

    def to_dict(self) -> dict:
        return {"task": self.task, "passed": self.passed, "score": round(self.score, 4),
                "parse_error": self.parse_error,
                "checks": [c.__dict__ for c in self.checks]}


def parse_answer(text: str, key: str | None = None) -> dict:
    """Return the model's final answer object.

    Candidates are the fenced JSON blocks, else the top-level bare objects; the last one that contains `key`
    (the task's top-level field) wins. Nested objects and unrelated JSON never count as the answer.
    """
    def wanted(value: object) -> bool:
        return isinstance(value, dict) and (key is None or key in value)

    for block in reversed(_JSON_BLOCK.findall(text)):
        try:
            value = json.loads(block)
        except json.JSONDecodeError:
            continue
        if wanted(value):
            return value
    decoder = json.JSONDecoder()
    found = None
    position = 0
    while (start := text.find("{", position)) != -1:
        try:
            value, length = decoder.raw_decode(text[start:])
        except json.JSONDecodeError:
            position = start + 1
            continue
        if wanted(value):
            found = value  # keep the last top-level object, skipping objects nested inside it
        position = start + length
    if found is None:
        raise ValueError(f"no JSON answer object{f' with key {key!r}' if key else ''} found")
    return found


def show(value: object) -> str:
    return "<missing>" if value is _MISSING else json.dumps(value, ensure_ascii=False, default=str)


class _Missing:
    def __repr__(self) -> str:
        return "<missing>"


_MISSING = _Missing()


def get(obj: object, key: str) -> object:
    if isinstance(obj, dict) and key in obj:
        return obj[key]
    return _MISSING


def find_by(items: object, key: str, value: object, normalize=lambda v: v) -> object:
    """First dict in a list whose `key` matches `value` after normalizing; _MISSING if none."""
    if not isinstance(items, list):
        return _MISSING
    for item in items:
        if isinstance(item, dict) and key in item:
            try:
                if normalize(item[key]) == normalize(value):
                    return item
            except (ValueError, TypeError):
                continue
    return _MISSING


def _norm_code(value: object) -> object:
    if value is None or value is _MISSING:
        return value
    if isinstance(value, str):
        stripped = value.strip()
        return None if stripped.lower() in ("", "null", "none") else stripped
    return value


def code_check(path: str, expected: object, got: object, required: bool = True) -> Check:
    """Exact match after trimming spaces. Codes must be strings; a JSON number never equals a string code."""
    ok = _norm_code(got) == _norm_code(expected) and got is not _MISSING
    if expected is None:
        ok = got is _MISSING or _norm_code(got) is None
    return Check(path, show(expected), show(got), ok, required)


def text_check(path: str, expected: str, got: object, required: bool = True) -> Check:
    """Case- and accent-insensitive comparison for free-text fields."""
    def fold(v: object) -> str:
        decomposed = unicodedata.normalize("NFKD", str(v))
        return "".join(ch for ch in decomposed if not unicodedata.combining(ch)).casefold().strip()

    ok = isinstance(got, str) and fold(got) == fold(expected)
    return Check(path, show(expected), show(got), ok, required)


def amount_check(path: str, expected: str | Decimal, got: object, tol: str, required: bool = True) -> Check:
    try:
        ok = abs(to_decimal(got) - to_decimal(expected)) <= Decimal(tol)
    except (ValueError, ArithmeticError):
        ok = False
    return Check(path, f"{expected} (+/- {tol})", show(got), ok, required)


def range_check(path: str, lower: Decimal, upper: Decimal, got: object, required: bool = True) -> Check:
    try:
        ok = lower <= to_decimal(got) <= upper
    except (ValueError, ArithmeticError):
        ok = False
    return Check(path, f"[{lower}, {upper}]", show(got), ok, required)


def int_check(path: str, expected: int, got: object, required: bool = True) -> Check:
    try:
        value = to_decimal(got)
        ok = value == expected and value == value.to_integral_value()
    except (ValueError, ArithmeticError):
        ok = False
    return Check(path, str(expected), show(got), ok, required)


def count_check(path: str, expected: int, items: object) -> Check:
    got = len(items) if isinstance(items, list) else _MISSING
    return Check(path, str(expected), show(got), got == expected)


MISSING = _MISSING
