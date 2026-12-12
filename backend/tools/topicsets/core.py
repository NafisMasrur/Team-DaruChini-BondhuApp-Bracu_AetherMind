"""Shared helpers for the topic-wise question sets (MCQ + CQ).

Every MCQ built here goes through `check_mcq`: exactly 4 options, all different (also as numbers, within 1 %),
the answer present exactly once. Sources:
  computed - the answer is calculated by code from the numbers in the question (formula or exact arithmetic)
  fact     - the answer comes from a small fact table typed in this repo (needs teacher review once)
  written  - AI-written from the NCTB textbook text (needs teacher review)
  bank/book/template/generator - existing Bondhu practice bank items (already in practice-bank.js)
"""
import math
import random
import re
import unicodedata
from fractions import Fraction

VERIFIED = {'computed', 'bank', 'book', 'template', 'generator'}
SUP = str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹')
SUB = str.maketrans('0123456789', '₀₁₂₃₄₅₆₇₈₉')


def sub(formula: str) -> str:
    """H2SO4 -> H₂SO₄ (digits after a letter or ')' become subscripts)."""
    return re.sub(r'(?<=[A-Za-z\)])(\d+)', lambda m: m.group(1).translate(SUB), formula)


def num(x, dp=2) -> str:
    """Plain number text: ints stay ints, others rounded to dp with trailing zeros removed."""
    if isinstance(x, Fraction):
        x = x.numerator if x.denominator == 1 else float(x)
    if isinstance(x, int):
        return str(x)
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    s = f'{x:.{dp}f}'.rstrip('0').rstrip('.')
    return s if s not in ('-0', '') else '0'


def sci(x, sig=3) -> str:
    """Scientific text like 6.02 × 10²³ (plain number when 0.01 <= |x| < 100000)."""
    if x == 0:
        return '0'
    if 0.01 <= abs(x) < 100000:
        return num(x, 3)
    e = int(math.floor(math.log10(abs(x))))
    m = x / 10 ** e
    if abs(round(m, sig - 1)) >= 10:
        e += 1
        m = x / 10 ** e
    ms = f'{m:.{sig - 1}f}'.rstrip('0').rstrip('.')
    return f'{ms} × 10{str(e).translate(SUP)}'


def frac(fr: Fraction) -> str:
    fr = Fraction(fr)
    return str(fr.numerator) if fr.denominator == 1 else f'{fr.numerator}/{fr.denominator}'


# ------------------------------------------------------------------ validation (same rules as practice-picker.js)
_SUPS = '⁻⁰¹²³⁴⁵⁶⁷⁸⁹'


def _norm(s):
    s = unicodedata.normalize('NFC', str(s))
    s = re.sub('[০-৯]', lambda m: str('০১২৩৪৫৬৭৮৯'.index(m.group(0))), s)
    return re.sub(r'\s+', ' ', s).strip().lower()


def as_number(s):
    t = _norm(s).replace('৳', '').replace(',', '')
    m = re.match(r'^(-?\d+(?:\.\d+)?)\s*×\s*10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)(\s+\S+)?$', t)
    if m:
        return float(m.group(1)) * 10 ** int(''.join('-0123456789'[_SUPS.index(c)] for c in m.group(2)))
    m = re.match(r'^(-?\d+(?:\.\d+)?)(°|\s+[a-zΩ/²μ]+)?$', t)
    return float(m.group(1)) if m else None


BROKEN = re.compile(r'[{}�]|undefined|\bnan\b|\bnull\b|\binf\b', re.I)


def problems(q):
    errs = []
    opts = q.get('opts') or []
    if len(opts) != 4:
        errs.append('needs 4 options')
    n = [_norm(o) for o in opts]
    if any(not o for o in n):
        errs.append('empty option')
    if len(set(n)) != len(n):
        errs.append('duplicate options')
    nums = [v for v in (as_number(o) for o in opts) if v is not None]
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if abs(nums[i] - nums[j]) <= 0.01 * max(abs(nums[i]), abs(nums[j]), 1e-9):
                errs.append('two options are the same number')
    if n.count(_norm(q.get('correct', ''))) != 1:
        errs.append('answer must appear exactly once')
    stem = (q.get('stem') or {}).get('bn', '')
    if len(stem.strip()) < 8 or BROKEN.search(stem):
        errs.append('broken stem')
    if any(BROKEN.search(str(o)) for o in opts):
        errs.append('broken option')
    return errs


class Bad(Exception):
    """A template drew numbers that do not give a clean question; the builder just draws again."""


def mcq(r: random.Random, stem, correct, wrongs, hint='', steps=(), qtype='', src='computed', page=None):
    """Build one MCQ. `wrongs` may hold more than 3 candidates; the first 3 usable ones are kept."""
    correct = str(correct)
    seen, picked = {_norm(correct)}, []
    cnum = as_number(correct)
    for w in wrongs:
        w = str(w)
        k = _norm(w)
        if not k or k in seen or BROKEN.search(w):
            continue
        wn = as_number(w)
        if cnum is not None and wn is not None and abs(cnum - wn) <= 0.011 * max(abs(cnum), abs(wn), 1e-9):
            continue
        if wn is not None and any(as_number(p) is not None and abs(as_number(p) - wn) <= 0.011 * max(abs(as_number(p)), abs(wn), 1e-9) for p in picked):
            continue
        seen.add(k)
        picked.append(w)
        if len(picked) == 3:
            break
    if len(picked) < 3:
        raise Bad('not enough distinct distractors')
    opts = picked + [correct]
    r.shuffle(opts)
    q = dict(src=src, qtype=qtype, stem=dict(bn=stem), opts=opts, correct=correct, hint=dict(bn=hint) if hint else None,
             steps=[s for s in steps if s])
    if page:
        q['page'] = page
    errs = problems(q)
    if errs:
        raise Bad('; '.join(errs))
    return q


def unit_opts(vals, unit):
    return [f'{v} {unit}'.strip() for v in vals]


def near(x, r: random.Random, kinds=('x2', 'half', 'p10', 'm10', 'p1', 'm1', 'x10')):
    """Plausible wrong numbers near x (used when a formula slip is not enough)."""
    out = []
    for k in kinds:
        out.append({'x2': x * 2, 'half': x / 2, 'p10': x * 1.1, 'm10': x * 0.9, 'p1': x + 1, 'm1': x - 1, 'x10': x * 10}[k])
    r.shuffle(out)
    return out


def W(stem, correct, wrongs, hint='', page=None, qtype='', src='written'):
    """A hand-written item (AI-written from the NCTB text). Built later with the chapter's RNG."""
    return ('W', stem, correct, list(wrongs), hint, page, qtype, src)


def F(stem, correct, wrongs, hint='', qtype=''):
    """A fact-table item."""
    return ('W', stem, correct, list(wrongs), hint, None, qtype, 'fact')


_GEN = {'পানি': ('পানির', 'পানিতে'), 'কাচ': ('কাচের', 'কাচে'), 'হীরা': ('হীরার', 'হীরায়'), 'বরফ': ('বরফের', 'বরফে'), 'পারদ': ('পারদের', 'পারদে'),
        'কেরোসিন': ('কেরোসিনের', 'কেরোসিনে'), 'একটি মাধ্যম': ('একটি মাধ্যমের', 'একটি মাধ্যমে'), 'লোহা': ('লোহার', 'লোহায়'), 'তামা': ('তামার', 'তামায়'),
        'অ্যালুমিনিয়াম': ('অ্যালুমিনিয়ামের', 'অ্যালুমিনিয়ামে'), 'সোনা': ('সোনার', 'সোনায়'), 'জিংক': ('জিংকের', 'জিংকে'), 'কপার': ('কপারের', 'কপারে'),
        'লেড': ('লেডের', 'লেডে'), 'ক্যালসিয়াম': ('ক্যালসিয়ামের', 'ক্যালসিয়ামে'), 'ইউরিয়া': ('ইউরিয়ার', 'ইউরিয়ায়')}


def fix_bn(text):
    """'পানি-এর' -> 'পানির', 'কাচ-এ' -> 'কাচে' (templates join names with a hyphen)."""
    if not isinstance(text, str):
        return text
    text = re.sub(r'(?<![\d.])1([xy])\b', r'\1', text)          # 1x -> x
    text = re.sub(r' [+−] 0(?=[ =।)]|$)', '', text)              # x² − 2x + 0 -> x² − 2x
    for w, (gen, loc) in _GEN.items():
        text = text.replace(w + '-এর', gen).replace(w + '-এ ', loc + ' ').replace(w + '-এ?', loc + '?')
    return text
