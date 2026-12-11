"""Common pieces for the problem-type solvers.

Every solver is one problem type from the NCTB class 9-10 General Math book. It has:
  * id, chapter number and names
  * params: what numbers/expressions it needs (used by the AI extractor when rules can't read the wording)
  * recognize(text) -> params or None   (rule-based, works offline)
  * solve(params) -> Result              (SymPy does the math, and writes guided steps in Bangla and English)
"""
import re
from dataclasses import dataclass, field
from typing import Callable

import sympy as sp
from sympy.parsing.sympy_parser import (convert_xor, implicit_multiplication_application, parse_expr,
                                        standard_transformations)

from ..textutil import to_ascii_digits, to_bn_digits

TRANSFORMS = standard_transformations + (implicit_multiplication_application, convert_xor)
FUNCS = {"sqrt", "sin", "cos", "tan", "cot", "sec", "cosec", "csc", "log", "pi"}
SAFE = re.compile(r"^[0-9a-z+\-*/^().=, ]+$")


@dataclass
class Step:
    bn: str
    en: str


@dataclass
class Result:
    type_id: str
    answer_en: str
    answer_bn: str
    steps: list[Step]
    hint_bn: str
    hint_en: str
    value: object = None  # machine-readable answer, for checking a student's answer
    extra: dict = field(default_factory=dict)

    def to_dict(self, lang: str) -> dict:
        return {"type": self.type_id, "answer": self.answer_bn if lang == "bn" else self.answer_en,
                "hint": self.hint_bn if lang == "bn" else self.hint_en,
                "steps": [s.bn if lang == "bn" else s.en for s in self.steps], **self.extra}


@dataclass
class Solver:
    id: str
    chapter: int
    name_bn: str
    name_en: str
    params: dict                      # name -> description, for the AI extractor
    recognize: Callable[[str], dict | None]
    solve: Callable[[dict], Result]
    examples: list[str] = field(default_factory=list)
    subject: str = "math"


REGISTRY: dict[str, Solver] = {}


def register(solver: Solver) -> Solver:
    REGISTRY[solver.id] = solver
    return solver


# ---------------------------------------------------------------- text helpers

def clean(text: str) -> str:
    t = to_ascii_digits(text)
    for a, b in (("×", "*"), ("÷", "/"), ("−", "-"), ("–", "-"), ("√", "sqrt"), ("²", "^2"), ("³", "^3"),
                 ("π", "pi"), ("°", ""), ("{", "("), ("}", ")"), ("[", "("), ("]", ")")):
        t = t.replace(a, b)
    return t


def parse(expr: str, variables: str | tuple = "abcxyzmnpqrst", degrees: bool = False) -> sp.Expr:
    """Parse a short math expression safely: only digits, operators, single-letter variables and a few functions."""
    e = clean(expr).lower().strip()
    e = re.sub(r"(sin|cos|tan|cot|sec|cosec|csc|sqrt)\s*(\d+(?:\.\d+)?)", r"\1(\2)", e)
    e = re.sub(r"(sin|cos|tan|cot|sec|cosec|csc)\s*\^\s*2\s*\(([^)]*)\)", r"(\1(\2))^2", e)  # sin^2(30)
    e = re.sub(r"(sin|cos|tan|cot|sec|cosec|csc)\s*\^\s*2\s*(\w+)", r"(\1(\2))^2", e)
    if not e or len(e) > 200 or not SAFE.match(e):
        raise ValueError("not a simple expression")
    letters = set(variables)
    for w in re.findall(r"[a-z]+", e):
        if w not in FUNCS and not all(ch in letters for ch in w):
            raise ValueError(f"unknown word {w!r}")
    local = {v: sp.Symbol(v) for v in letters}
    if degrees:
        d = lambda f: (lambda a: f(sp.pi * a / 180))
        local.update(sin=d(sp.sin), cos=d(sp.cos), tan=d(sp.tan), cot=d(sp.cot), sec=d(sp.sec),
                     cosec=d(sp.csc), csc=d(sp.csc))
    else:
        local.update(sin=sp.sin, cos=sp.cos, tan=sp.tan, cot=sp.cot, sec=sp.sec, cosec=sp.csc, csc=sp.csc)
    local.update(sqrt=sp.sqrt, pi=sp.pi, log=sp.log)
    return parse_expr(e, local_dict=local, global_dict={"__builtins__": {}, "Integer": sp.Integer, "Float": sp.Float,
                                                         "Rational": sp.Rational, "Symbol": sp.Symbol},
                      transformations=TRANSFORMS)


def show(x) -> str:
    """Readable math: x**2 -> x², sqrt(3) -> √3."""
    if isinstance(x, float):
        return f"{x:.4f}".rstrip("0").rstrip(".")
    s = sp.sstr(x)
    s = re.sub(r"\*\*2\b", "²", s)
    s = re.sub(r"\*\*3\b", "³", s)
    s = s.replace("**", "^").replace("sqrt", "√").replace("*", "").replace("pi", "π")
    s = re.sub(r"√\((\d+)\)", r"√\1", s)
    return s


def bn(text: str) -> str:
    return to_bn_digits(text)


def num(x) -> str:
    """Exact value, plus a decimal when it isn't a whole number."""
    x = sp.nsimplify(x) if not isinstance(x, sp.Basic) else x
    if x.is_Integer:
        return str(x)
    try:
        dec = float(x)
        return f"{show(x)} ≈ {dec:.2f}" if show(x) != f"{dec:g}" else f"{dec:g}"
    except TypeError:
        return show(x)


def numbers(text: str) -> list[float]:
    return [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", clean(text))]


def has(text: str, *words: str) -> bool:
    low = text.lower()
    return any(w in low for w in words)


_WORD = re.compile(r"[a-z]{2,}")


def math_spans(text: str, variables: str = "abcxyzmnpqrst") -> list[str]:
    """Pull the math out of a sentence: 'a + b = 5, ab = 6 hole a^2 + b^2 er man koto?' -> ['a + b = 5', 'ab = 6', 'a^2 + b^2']."""
    t = clean(text).lower()
    letters = set(variables)
    def keep(word: str) -> str:
        w = word.group()
        return w if w in FUNCS or all(ch in letters for ch in w) and len(w) <= 3 else " | "
    t = _WORD.sub(keep, t)
    t = re.sub(r"[^0-9a-z+\-*/^().=, ]", " | ", t)
    spans = []
    for part in re.split(r"\||,|;", t):
        part = part.strip(" .")
        if part and re.search(r"[0-9a-z]", part) and (re.search(r"[+\-*/^=]", part) or re.fullmatch(r"[a-z]{1,3}", part) is None):
            spans.append(re.sub(r"\s+", " ", part))
    return spans
