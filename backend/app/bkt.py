"""Bayesian Knowledge Tracing, written by hand so the team owns the logic.

Each topic has four numbers:
  p_init  - chance the student already knows it before any practice
  p_learn - chance they learn it after one practice opportunity
  p_guess - chance of a right answer without knowing it (about 1/options for MCQ)
  p_slip  - chance of a wrong answer even though they know it

Once the app has real attempts, fit these per topic with pyBKT (see README) and store them here.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class BktParams:
    p_init: float = 0.25
    p_learn: float = 0.15
    p_guess: float = 0.25
    p_slip: float = 0.10


DEFAULT = BktParams()
MASTERED = 0.80
WEAK = 0.55


def guess_for(qtype: str, n_options: int | None) -> float:
    if qtype == "mcq" and n_options:
        return 1.0 / n_options
    return 0.05  # typed numeric answers are hard to guess


def update(p_known: float, correct: bool, dont_know: bool = False, *, qtype: str = "mcq",
           n_options: int | None = 4, params: BktParams = DEFAULT) -> float:
    """Return the new probability that the student knows the topic after one answer."""
    guess = 0.0 if dont_know else guess_for(qtype, n_options)
    slip = params.p_slip
    if correct:
        num = p_known * (1 - slip)
        den = num + (1 - p_known) * guess
    else:
        # "জানি না" is honest: it can't be a slip, so it is stronger evidence than a wrong pick.
        slip_eff = slip * 0.3 if dont_know else slip
        num = p_known * slip_eff
        den = num + (1 - p_known) * (1 - guess)
    posterior = num / den if den > 0 else p_known
    learned = posterior + (1 - posterior) * params.p_learn
    return round(min(max(learned, 0.01), 0.99), 4)


def label(p: float) -> str:
    if p >= MASTERED:
        return "mastered"
    if p < WEAK:
        return "weak"
    return "learning"
