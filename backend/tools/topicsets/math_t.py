"""Math (class 9-10 NCTB) MCQ templates. Every answer is computed from the drawn numbers."""
import math
from fractions import Fraction as Fr

from .core import Bad, frac, mcq, num

T = {}


def t(ch, qtype):
    def deco(fn):
        fn.qtype = qtype
        T.setdefault(ch, []).append(fn)
        return fn
    return deco


def nonsquare(r, lo, hi):
    while True:
        n = r.randint(lo, hi)
        if int(math.isqrt(n)) ** 2 != n:
            return n


# ---------------------------------------------------------------- 1 Real numbers
@t('math-1', 'আবৃত্ত দশমিককে ভগ্নাংশে')
def m1a(r):
    ab = r.randint(10, 98)
    if ab % 11 == 0:
        raise Bad('repeating')
    c = Fr(ab, 99)
    return mcq(r, f'0.{ab} (শেষ দুটি অঙ্কই আবৃত্ত, অর্থাৎ 0.{ab}{ab}{ab}...) কে ভগ্নাংশে প্রকাশ করলে কত?', frac(c),
               [frac(Fr(ab, 100)), frac(Fr(ab, 90)), frac(Fr(ab, 999)), frac(Fr(ab, 9))],
               'দুটি অঙ্ক আবৃত্ত হলে হর 99।', [f'x = 0.{ab}{ab}...', f'100x − x = {ab}', f'x = {ab}/99 = {frac(c)}'])


@t('math-1', 'একটি অঙ্ক আবৃত্ত')
def m1b(r):
    a = r.randint(1, 8)
    return mcq(r, f'0.{a}{a}{a}... (অর্থাৎ 0.{a} আবৃত্ত) এর ভগ্নাংশ রূপ কোনটি?', frac(Fr(a, 9)),
               [frac(Fr(a, 10)), frac(Fr(a, 99)), frac(Fr(a, 90)), frac(Fr(a + 1, 9))], 'একটি অঙ্ক আবৃত্ত হলে হর 9।',
               [f'x = 0.{a}{a}...', f'10x − x = {a}', f'x = {frac(Fr(a, 9))}'])


@t('math-1', 'মিশ্র আবৃত্ত দশমিক')
def m1c(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    if a == b:
        raise Bad('same')
    c = Fr(10 * a + b - a, 90)
    return mcq(r, f'0.{a}{b}{b}{b}... (শুধু {b} আবৃত্ত) কে ভগ্নাংশে প্রকাশ করো।', frac(c),
               [frac(Fr(10 * a + b, 99)), frac(Fr(10 * a + b, 90)), frac(Fr(10 * a + b, 100)), frac(Fr(10 * a + b - a, 99))],
               'মিশ্র আবৃত্ত: (সম্পূর্ণ অংশ − অনাবৃত্ত অংশ) ÷ 90',
               [f'({a}{b} − {a}) / 90 = {10 * a + b - a}/90 = {frac(c)}'])


@t('math-1', 'বর্গমূলের অবস্থান')
def m1d(r):
    n = nonsquare(r, 5, 200)
    a = math.isqrt(n)
    return mcq(r, f'√{n} কোন দুটি ক্রমিক পূর্ণসংখ্যার মধ্যে অবস্থিত?', f'{a} ও {a + 1}',
               [f'{a - 1} ও {a}', f'{a + 1} ও {a + 2}', f'{n // 2} ও {n // 2 + 1}', f'{a - 2} ও {a - 1}'],
               'কাছের দুটি পূর্ণবর্গ সংখ্যা খোঁজো।', [f'{a}² = {a * a} < {n} < {(a + 1) ** 2} = {a + 1}²', f'তাই {a} < √{n} < {a + 1}'])


@t('math-1', 'অমূলদ সংখ্যা চেনা')
def m1e(r):
    n = nonsquare(r, 2, 99)
    s = r.randint(2, 12)
    p, q = r.randint(1, 9), r.randint(2, 9)
    return mcq(r, 'নিচের কোনটি অমূলদ সংখ্যা?', f'√{n}', [f'√{s * s}', f'{p}/{q}', f'0.{p}{q}', f'{s}.{p}'],
               'যে সংখ্যাকে p/q আকারে লেখা যায় না সেটি অমূলদ।', [f'√{s * s} = {s} মূলদ', f'{n} পূর্ণবর্গ নয়, তাই √{n} অমূলদ'])


@t('math-1', 'মূলদ সংখ্যা চেনা')
def m1f(r):
    s = r.randint(2, 15)
    a, b = nonsquare(r, 2, 50), nonsquare(r, 51, 99)
    return mcq(r, 'নিচের কোনটি মূলদ সংখ্যা?', f'√{s * s}', [f'√{a}', f'√{b}', 'π', f'{s} + √{a}'],
               'পূর্ণবর্গ সংখ্যার বর্গমূল পূর্ণসংখ্যা।', [f'√{s * s} = {s} = {s}/1, তাই মূলদ'])


# ---------------------------------------------------------------- 2 Sets and functions
@t('math-2', 'উপসেট সংখ্যা')
def m2a(r):
    n = r.randint(2, 7)
    return mcq(r, f'একটি সেটে {n}টি উপাদান থাকলে এর উপসেটের সংখ্যা কত?', 2 ** n, [n * n, 2 * n, 2 ** n - 1, 2 ** (n + 1)],
               'n উপাদানের সেটের উপসেট সংখ্যা 2ⁿ।', [f'2^{n} = {2 ** n}'])


@t('math-2', 'প্রকৃত উপসেট সংখ্যা')
def m2b(r):
    n = r.randint(2, 7)
    return mcq(r, f'A সেটের উপাদান সংখ্যা {n} হলে A এর প্রকৃত উপসেটের সংখ্যা কত?', 2 ** n - 1, [2 ** n, 2 ** n - 2, n, n * n],
               'প্রকৃত উপসেট = মোট উপসেট − সেটটি নিজে।', [f'2^{n} − 1 = {2 ** n - 1}'])


@t('math-2', 'সংযোগ সেটের উপাদান সংখ্যা')
def m2c(r):
    a, b = r.randint(8, 40), r.randint(8, 40)
    c = r.randint(2, min(a, b) - 1)
    return mcq(r, f'n(A) = {a}, n(B) = {b} এবং n(A ∩ B) = {c} হলে n(A ∪ B) কত?', a + b - c, [a + b, a + b + c, a - c, b - c, a + b - 2 * c],
               'n(A ∪ B) = n(A) + n(B) − n(A ∩ B)', [f'{a} + {b} − {c} = {a + b - c}'])


@t('math-2', 'ফাংশনের মান (রৈখিক)')
def m2d(r):
    p, q, k = r.randint(2, 9), r.randint(-9, 9), r.randint(-5, 6)
    qs = f'+ {q}' if q >= 0 else f'− {-q}'
    v = p * k + q
    return mcq(r, f'f(x) = {p}x {qs} হলে f({k}) এর মান কত?', v, [p * k - q, p + k + q, p * (k + q), -v, v + p],
               'x এর জায়গায় মান বসাও।', [f'f({k}) = {p}×({k}) {qs} = {v}'])


@t('math-2', 'কার্তেসীয় গুণজ')
def m2e(r):
    m, n = r.randint(2, 6), r.randint(2, 6)
    return mcq(r, f'n(A) = {m} এবং n(B) = {n} হলে n(A × B) কত?', m * n, [m + n, m ** n, 2 ** (m * n), m * n + 1],
               'n(A × B) = n(A) × n(B)', [f'{m} × {n} = {m * n}'])


@t('math-2', 'ফাংশনের মান (দ্বিঘাত)')
def m2f(r):
    p, q, k = r.randint(1, 6), r.randint(-6, 9), r.randint(-4, 5)
    qs = f'+ {q}' if q >= 0 else f'− {-q}'
    v = k * k - p * k + q
    return mcq(r, f'f(x) = x² − {p}x {qs} হলে f({k}) কত?', v, [k * k + p * k + q, v + 2 * p, -v, 2 * k - p * k + q],
               'x এর জায়গায় মান বসিয়ে হিসাব করো।', [f'({k})² − {p}×({k}) {qs} = {v}'])


@t('math-2', 'শক্তি সেট')
def m2g(r):
    k = r.randint(3, 7)
    return mcq(r, f'A = {{x : x ∈ ℕ এবং x < {k}}} হলে P(A) এর উপাদান সংখ্যা কত?', 2 ** (k - 1), [2 ** k, k - 1, 2 * (k - 1), (k - 1) ** 2],
               'আগে A এর উপাদান গুনে নাও।', [f'A = {{1, ..., {k - 1}}}, n(A) = {k - 1}', f'n(P(A)) = 2^{k - 1} = {2 ** (k - 1)}'])


# ---------------------------------------------------------------- 3 Algebraic expressions
@t('math-3', 'a+b ও ab থেকে a²+b²')
def m3a(r):
    s, p = r.randint(3, 12), r.randint(2, 20)
    return mcq(r, f'a + b = {s} এবং ab = {p} হলে a² + b² এর মান কত?', s * s - 2 * p, [s * s + 2 * p, s * s - p, s * s, s * s - 4 * p],
               'a² + b² = (a + b)² − 2ab', [f'{s}² − 2×{p} = {s * s - 2 * p}'])


@t('math-3', 'a−b ও ab থেকে a²+b²')
def m3b(r):
    d, p = r.randint(1, 9), r.randint(2, 20)
    return mcq(r, f'a − b = {d} এবং ab = {p} হলে a² + b² = কত?', d * d + 2 * p, [d * d - 2 * p, d * d + p, d * d + 4 * p, d * d],
               'a² + b² = (a − b)² + 2ab', [f'{d}² + 2×{p} = {d * d + 2 * p}'])


@t('math-3', 'x+1/x থেকে x²+1/x²')
def m3c(r):
    k = r.randint(3, 10)
    return mcq(r, f'x + 1/x = {k} হলে x² + 1/x² এর মান কত?', k * k - 2, [k * k + 2, k * k, 2 * k, k * k - 1],
               '(x + 1/x)² = x² + 2 + 1/x²', [f'x² + 1/x² = {k}² − 2 = {k * k - 2}'])


@t('math-3', 'a³+b³')
def m3d(r):
    s, p = r.randint(2, 7), r.randint(1, 10)
    v = s ** 3 - 3 * p * s
    return mcq(r, f'a + b = {s} এবং ab = {p} হলে a³ + b³ এর মান কত?', v, [s ** 3 + 3 * p * s, s ** 3 - 3 * p, s ** 3, s ** 3 - p * s],
               'a³ + b³ = (a + b)³ − 3ab(a + b)', [f'{s}³ − 3×{p}×{s} = {v}'])


@t('math-3', 'x−1/x থেকে x²+1/x²')
def m3e(r):
    k = r.randint(2, 9)
    return mcq(r, f'x − 1/x = {k} হলে x² + 1/x² = কত?', k * k + 2, [k * k - 2, k * k, 2 * k + 2, k * k + 1],
               '(x − 1/x)² = x² − 2 + 1/x²', [f'x² + 1/x² = {k}² + 2 = {k * k + 2}'])


@t('math-3', 'উৎপাদকে বিশ্লেষণ')
def m3f(r):
    m, n = r.randint(1, 9), r.randint(1, 9)
    if m == n:
        raise Bad('same')
    b, c = m + n, m * n
    return mcq(r, f'x² + {b}x + {c} এর উৎপাদক কোনটি?', f'(x + {m})(x + {n})',
               [f'(x − {m})(x − {n})', f'(x + {m})(x − {n})', f'(x + {c})(x + 1)', f'(x + {b})(x + 1)'],
               'এমন দুটি সংখ্যা খোঁজো যাদের যোগফল মাঝের পদের সহগ, গুণফল ধ্রুবক পদ।', [f'{m} + {n} = {b}, {m} × {n} = {c}'])


@t('math-3', '(a+b)² − (a−b)²')
def m3g(r):
    p = r.randint(2, 25)
    return mcq(r, f'ab = {p} হলে (a + b)² − (a − b)² এর মান কত?', 4 * p, [2 * p, p, 8 * p, 0],
               '(a + b)² − (a − b)² = 4ab', [f'4 × {p} = {4 * p}'])


# ---------------------------------------------------------------- 4 Exponents and logarithms
@t('math-4', 'লগারিদমের মান')
def m4a(r):
    a = r.choice([2, 3, 5, 10])
    n = r.randint(2, 5 if a < 10 else 4)
    return mcq(r, f'log{a} {a ** n} এর মান কত? (ভিত্তি {a})', n, [a ** n // a, n + 1, a * n, n - 1],
               f'{a} কে কতবার গুণ করলে {a ** n} হয়?', [f'{a ** n} = {a}^{n}', f'log{a} {a}^{n} = {n}'])


@t('math-4', 'সূচকীয় সমীকরণ')
def m4b(r):
    a = r.choice([2, 3, 4, 5])
    x = r.randint(2, 5)
    return mcq(r, f'{a}^x = {a ** x} হলে x এর মান কত?', x, [x + 1, x - 1, a * x, a ** x // a],
               'দুই পাশকে একই ভিত্তির ঘাতে লেখো।', [f'{a ** x} = {a}^{x}', f'তাই x = {x}'])


@t('math-4', 'সূচকের নিয়ম')
def m4c(r):
    m, n, p = r.randint(2, 9), r.randint(2, 9), r.randint(1, 6)
    return mcq(r, f'aᵐ × aⁿ ÷ aᵖ আকারে a^{m} × a^{n} ÷ a^{p} = a^k হলে k কত?', m + n - p, [m * n - p, m + n + p, m * n // max(p, 1) + 1, m - n + p],
               'গুণে সূচক যোগ, ভাগে বিয়োগ।', [f'k = {m} + {n} − {p} = {m + n - p}'])


@t('math-4', '১০ ভিত্তিক লগারিদম')
def m4d(r):
    k = r.choice([-3, -2, -1, 2, 3, 4, 5])
    val = {-3: '0.001', -2: '0.01', -1: '0.1'}.get(k, str(10 ** k))
    return mcq(r, f'log₁₀ {val} এর মান কত?', k, [-k, k + 1, k - 1, 10 * k],
               f'{val} কে 10 এর ঘাত হিসেবে লেখো।', [f'{val} = 10^{k}', f'log₁₀ 10^{k} = {k}'])


@t('math-4', 'লগারিদমের যোগ')
def m4e(r):
    a = r.choice([2, 3])
    p, q = r.randint(1, 4), r.randint(1, 4)
    return mcq(r, f'log{a} {a ** p} + log{a} {a ** q} এর মান কত? (ভিত্তি {a})', p + q, [p * q, a ** (p + q), p + q + 1, abs(p - q) + 10],
               'logₐ M + logₐ N = logₐ (MN)', [f'= log{a} {a ** (p + q)} = {p + q}'])


@t('math-4', 'ভগ্নাংশ সূচক')
def m4f(r):
    b = r.choice([2, 3, 4, 5])
    n = r.choice([2, 3])
    m = r.randint(1, 3)
    if m == n:
        raise Bad('trivial')
    base = b ** n
    return mcq(r, f'({base})^({m}/{n}) এর মান কত?', b ** m, [b * m, base * m // n if base * m % n == 0 else base * m + 1, b ** (m + 1), b ** m + 1],
               f'{base} = {b}^{n}', [f'({b}^{n})^({m}/{n}) = {b}^{m} = {b ** m}'])


@t('math-4', 'শূন্য ও ঋণাত্মক সূচক')
def m4g(r):
    a = r.randint(2, 9)
    v = Fr(1) + Fr(1, a)
    return mcq(r, f'{a}⁰ + {a}⁻¹ এর মান কত?', frac(v), [frac(Fr(1, a)), str(a + 1), frac(Fr(a - 1)), frac(Fr(a + 1, a * a))],
               'a⁰ = 1 এবং a⁻¹ = 1/a', [f'1 + 1/{a} = {frac(v)}'])


# ---------------------------------------------------------------- 5 Equations in one variable
@t('math-5', 'সরল সমীকরণ')
def m5a(r):
    a, x, b = r.randint(2, 9), r.randint(-9, 12), r.randint(-15, 15)
    if b == 0:
        raise Bad('zero')
    c = a * x + b
    bs = f'+ {b}' if b >= 0 else f'− {-b}'
    return mcq(r, f'{a}x {bs} = {c} সমীকরণের সমাধান কত?', x, [x + 1, -x if x else 2, (c + b) // a if (c + b) % a == 0 else c + b, c - b],
               'ধ্রুবক পদ ডান পাশে নিয়ে x এর সহগ দিয়ে ভাগ করো।', [f'{a}x = {c} − ({b}) = {c - b}', f'x = {c - b}/{a} = {x}'])


@t('math-5', 'দ্বিঘাত সমীকরণের মূল')
def m5b(r):
    p, q = r.randint(-7, 8), r.randint(-7, 8)
    if p == q or p == -q or 0 in (p, q):
        raise Bad('degenerate')
    s, m = p + q, p * q
    ss = f'− {s}x' if s > 0 else (f'+ {-s}x' if s < 0 else '')
    ms = f'+ {m}' if m >= 0 else f'− {-m}'
    st = lambda a, b: '{' + ', '.join(str(v) for v in sorted((a, b))) + '}'
    return mcq(r, f'x² {ss} {ms} = 0 সমীকরণের সমাধান সেট কোনটি?', st(p, q), [st(-p, -q), st(p, -q), st(-p, q), st(s, m)],
               'উৎপাদকে বিশ্লেষণ করো।', [f'(x − ({p}))(x − ({q})) = 0', f'x = {p} অথবা x = {q}'])


@t('math-5', 'ভগ্নাংশযুক্ত সমীকরণ')
def m5c(r):
    b, c, a = r.randint(2, 6), r.randint(-6, 9), r.randint(-9, 9)
    x = b * c - a
    as_ = f'+ {a}' if a >= 0 else f'− {-a}'
    return mcq(r, f'(x {as_})/{b} = {c} হলে x = কত?', x, [b * c + a, c - a, x + b, b * c],
               'দুই পাশকে হর দিয়ে গুণ করো।', [f'x {as_} = {b * c}', f'x = {x}'])


@t('math-5', 'কথায় সমীকরণ')
def m5d(r):
    k, x, m = r.randint(2, 7), r.randint(3, 25), r.randint(1, 20)
    n = k * x + m
    return mcq(r, f'কোনো সংখ্যার {k} গুণের সাথে {m} যোগ করলে {n} হয়। সংখ্যাটি কত?', x, [x + 1, (n + m) // k if (n + m) % k == 0 else n - m, n // k, x + m],
               'সংখ্যাটি x ধরে সমীকরণ গঠন করো।', [f'{k}x + {m} = {n}', f'x = ({n} − {m})/{k} = {x}'])


@t('math-5', 'মূলদ্বয়ের যোগফল')
def m5e(r):
    a, b, c = r.randint(1, 5), r.randint(-12, 12), r.randint(-9, 9)
    if b == 0 or b * b - 4 * a * c < 0:
        raise Bad('zero or no real roots')
    bs = f'+ {b}x' if b > 0 else f'− {-b}x'
    cs = f'+ {c}' if c >= 0 else f'− {-c}'
    ac = f'{a}x²' if a > 1 else 'x²'
    return mcq(r, f'{ac} {bs} {cs} = 0 সমীকরণের মূলদ্বয়ের যোগফল কত?', frac(Fr(-b, a)), [frac(Fr(b, a)), frac(Fr(c, a)), frac(Fr(-c, a)), str(-b)],
               'মূলদ্বয়ের যোগফল = −b/a', [f'−({b})/{a} = {frac(Fr(-b, a))}'])


# ---------------------------------------------------------------- 6 Lines, angles and triangles
@t('math-6', 'ত্রিভুজের তৃতীয় কোণ')
def m6a(r):
    a, b = r.randint(20, 100), r.randint(20, 80)
    if a + b >= 170:
        raise Bad('too big')
    c = 180 - a - b
    return mcq(r, f'একটি ত্রিভুজের দুটি কোণ {a}° ও {b}° হলে তৃতীয় কোণ কত?', f'{c}°', [f'{a + b}°', f'{360 - a - b}°', f'{90 - (a + b) // 2}°', f'{c + 10}°'],
               'ত্রিভুজের তিন কোণের সমষ্টি 180°।', [f'180° − {a}° − {b}° = {c}°'])


@t('math-6', 'পূরক কোণ')
def m6b(r):
    a = r.randint(5, 85)
    if a == 45:
        raise Bad('same')
    return mcq(r, f'{a}° কোণের পূরক কোণ কত?', f'{90 - a}°', [f'{180 - a}°', f'{360 - a}°', f'{a}°', f'{90 + a}°'],
               'পূরক কোণের সমষ্টি 90°।', [f'90° − {a}° = {90 - a}°'])


@t('math-6', 'সম্পূরক কোণ')
def m6c(r):
    a = r.randint(10, 170)
    if a == 90:
        raise Bad('same')
    return mcq(r, f'{a}° কোণের সম্পূরক কোণ কত?', f'{180 - a}°', [f'{90 - a}°' if a < 90 else f'{a - 90}°', f'{360 - a}°', f'{a}°', f'{180 + a}°'],
               'সম্পূরক কোণের সমষ্টি 180°।', [f'180° − {a}° = {180 - a}°'])


@t('math-6', 'বহিঃস্থ কোণ')
def m6d(r):
    a, b = r.randint(25, 80), r.randint(25, 80)
    return mcq(r, f'ত্রিভুজের একটি বহিঃস্থ কোণের বিপরীত অন্তঃস্থ কোণদ্বয় {a}° ও {b}° হলে বহিঃস্থ কোণটি কত?', f'{a + b}°',
               [f'{180 - a - b}°', f'{abs(a - b)}°' if a != b else '0°', f'{360 - a - b}°', f'{(a + b) // 2}°'],
               'বহিঃস্থ কোণ = বিপরীত অন্তঃস্থ কোণদ্বয়ের সমষ্টি।', [f'{a}° + {b}° = {a + b}°'])


@t('math-6', 'সমদ্বিবাহু ত্রিভুজের ভূমি কোণ')
def m6e(r):
    v = r.choice(range(20, 161, 2))
    return mcq(r, f'একটি সমদ্বিবাহু ত্রিভুজের শীর্ষকোণ {v}° হলে প্রত্যেক ভূমি কোণ কত?', f'{(180 - v) // 2}°',
               [f'{180 - v}°', f'{v // 2}°', f'{(180 + v) // 2}°', f'{90 - v // 4}°'],
               'ভূমি কোণ দুটি সমান।', [f'(180° − {v}°) ÷ 2 = {(180 - v) // 2}°'])


@t('math-6', 'অনুপাতে কোণ')
def m6f(r):
    p, q, s = sorted(r.sample(range(1, 8), 3))
    tot = p + q + s
    if 180 % tot:
        raise Bad('not integer')
    k = 180 // tot
    return mcq(r, f'একটি ত্রিভুজের কোণগুলোর অনুপাত {p} : {q} : {s} হলে বৃহত্তম কোণটি কত?', f'{s * k}°',
               [f'{p * k}°', f'{q * k}°', f'{s * (360 // tot)}°' if 360 % tot == 0 else f'{s * k + 10}°', f'{s * k - 5}°'],
               'মোট অংশ দিয়ে 180° ভাগ করো।', [f'মোট অংশ = {tot}', f'বৃহত্তম কোণ = {s} × 180°/{tot} = {s * k}°'])


@t('math-6', 'সমকোণী ত্রিভুজের সূক্ষ্মকোণ')
def m6g(r):
    a = r.randint(15, 75)
    if a == 45:
        raise Bad('same')
    return mcq(r, f'একটি সমকোণী ত্রিভুজের একটি সূক্ষ্মকোণ {a}° হলে অপর সূক্ষ্মকোণটি কত?', f'{90 - a}°', [f'{180 - a}°', f'{a}°', f'{90 + a}°', f'{180 - 2 * a}°' if a < 90 else '1°'],
               'সূক্ষ্মকোণ দুটির সমষ্টি 90°।', [f'90° − {a}° = {90 - a}°'])


# ---------------------------------------------------------------- 7 Practical geometry
@t('math-7', 'তৃতীয় বাহুর সম্ভাব্য দৈর্ঘ্য')
def m7a(r):
    a, b = r.randint(3, 12), r.randint(3, 12)
    if a == b:
        raise Bad('same')
    lo, hi = abs(a - b), a + b
    ok = r.randint(lo + 1, hi - 1)
    return mcq(r, f'একটি ত্রিভুজের দুটি বাহু {a} সেমি ও {b} সেমি। তৃতীয় বাহুর দৈর্ঘ্য কোনটি হতে পারে?', f'{ok} সেমি',
               [f'{hi} সেমি', f'{lo} সেমি', f'{hi + r.randint(1, 4)} সেমি', f'{max(lo - 1, 1)} সেমি' if lo > 1 else f'{hi + 6} সেমি'],
               'যেকোনো দুই বাহুর সমষ্টি তৃতীয় বাহু অপেক্ষা বৃহত্তর।', [f'{lo} < তৃতীয় বাহু < {hi}'])


@t('math-7', 'ত্রিভুজ আঁকা সম্ভব কি না')
def m7b(r):
    while True:
        x, y, z = sorted(r.sample(range(2, 15), 3))
        if x + y > z:
            break
    bad = []
    while len(bad) < 3:
        p, q = sorted(r.sample(range(2, 10), 2))
        s = p + q + r.randint(0, 3)
        t3 = f'{p}, {q}, {s}'
        if t3 not in bad:
            bad.append(t3)
    return mcq(r, 'নিচের কোন তিনটি দৈর্ঘ্য (সেমি) দিয়ে ত্রিভুজ আঁকা সম্ভব?', f'{x}, {y}, {z}', bad,
               'ছোট দুই বাহুর যোগফল বড় বাহুর চেয়ে বেশি হতে হবে।', [f'{x} + {y} = {x + y} > {z}'])


@t('math-7', 'দুটি কোণ দিয়ে ত্রিভুজ')
def m7c(r):
    a = r.randint(30, 100)
    b = r.randint(20, 170 - a)
    bad = [f'{a}° ও {180 - a + r.randint(0, 20)}°', f'{90}° ও {90 + r.randint(0, 30)}°', f'{120}° ও {60 + r.randint(0, 40)}°']
    return mcq(r, 'কোন দুটি কোণ দেওয়া থাকলে একটি ত্রিভুজ আঁকা সম্ভব?', f'{a}° ও {b}°', bad,
               'দুটি কোণের সমষ্টি 180° এর কম হতে হবে।', [f'{a}° + {b}° = {a + b}° < 180°'])


@t('math-7', 'সামান্তরিকের সন্নিহিত কোণ')
def m7d(r):
    a = r.randint(40, 140)
    if a == 90:
        raise Bad('rect')
    return mcq(r, f'একটি সামান্তরিকের একটি কোণ {a}° হলে এর সন্নিহিত কোণটি কত?', f'{180 - a}°', [f'{a}°', f'{360 - a}°', f'{90 - a // 2}°', f'{180 - a // 2}°'],
               'সামান্তরিকের সন্নিহিত কোণদ্বয় সম্পূরক।', [f'180° − {a}° = {180 - a}°'])


@t('math-7', 'তৃতীয় বাহুর সীমা')
def m7e(r):
    a, b = r.randint(3, 14), r.randint(3, 14)
    if a == b:
        raise Bad('same')
    lo, hi = abs(a - b), a + b
    return mcq(r, f'ত্রিভুজের দুই বাহু {a} সেমি ও {b} সেমি হলে তৃতীয় বাহু x এর সীমা কোনটি?', f'{lo} < x < {hi}',
               [f'{lo} ≤ x ≤ {hi}', f'{min(a, b)} < x < {max(a, b)}', f'0 < x < {hi}', f'{lo} < x < {a * b}'],
               'বিয়োগফল < তৃতীয় বাহু < যোগফল', [f'|{a} − {b}| < x < {a} + {b}'])


@t('math-7', 'সমকোণী ত্রিভুজের বাহু')
def m7f(r):
    a, b, c = r.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (6, 8, 10), (9, 12, 15), (20, 21, 29), (12, 16, 20)])
    return mcq(r, f'সমকোণী ত্রিভুজ আঁকতে অতিভুজ {c} সেমি ও এক বাহু {a} সেমি দেওয়া আছে। অপর বাহুর দৈর্ঘ্য কত?', f'{b} সেমি',
               [f'{c - a} সেমি', f'{c + a} সেমি', f'{b + 1} সেমি', f'{(c + a) // 2} সেমি'],
               'পিথাগোরাসের উপপাদ্য।', [f'√({c}² − {a}²) = √{c * c - a * a} = {b}'])


# ---------------------------------------------------------------- 8 Circle
@t('math-8', 'কেন্দ্রস্থ কোণ থেকে বৃত্তস্থ কোণ')
def m8a(r):
    c = r.choice(range(40, 300, 2))
    return mcq(r, f'একটি বৃত্তচাপের ওপর দণ্ডায়মান কেন্দ্রস্থ কোণ {c}° হলে একই চাপের ওপর দণ্ডায়মান বৃত্তস্থ কোণ কত?', f'{c // 2}°',
               [f'{c * 2}°' if c * 2 < 360 else f'{c - 20}°', f'{180 - c // 2}°', f'{c}°', f'{360 - c}°'],
               'বৃত্তস্থ কোণ কেন্দ্রস্থ কোণের অর্ধেক।', [f'{c}° ÷ 2 = {c // 2}°'])


@t('math-8', 'বৃত্তস্থ কোণ থেকে কেন্দ্রস্থ কোণ')
def m8b(r):
    a = r.randint(20, 85)
    return mcq(r, f'একই চাপের ওপর দণ্ডায়মান বৃত্তস্থ কোণ {a}° হলে কেন্দ্রস্থ কোণ কত?', f'{2 * a}°', [f'{a // 2}°' if a % 2 == 0 else f'{a + 5}°', f'{a}°', f'{180 - a}°', f'{3 * a}°'],
               'কেন্দ্রস্থ কোণ = 2 × বৃত্তস্থ কোণ', [f'2 × {a}° = {2 * a}°'])


@t('math-8', 'বৃত্তস্থ চতুর্ভুজ')
def m8c(r):
    a = r.randint(50, 130)
    if a == 90:
        raise Bad('same')
    return mcq(r, f'বৃত্তে অন্তর্লিখিত চতুর্ভুজ ABCD এর ∠A = {a}° হলে ∠C কত?', f'{180 - a}°', [f'{a}°', f'{360 - a}°', f'{90 - a // 2}°' if a < 180 else '1°', f'{2 * a}°' if 2 * a < 360 else '10°'],
               'বৃত্তস্থ চতুর্ভুজের বিপরীত কোণদ্বয় সম্পূরক।', [f'180° − {a}° = {180 - a}°'])


TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (6, 8, 10), (7, 24, 25), (9, 12, 15), (12, 16, 20), (15, 20, 25), (20, 21, 29), (9, 40, 41)]


@t('math-8', 'জ্যা-এর দৈর্ঘ্য')
def m8d(r):
    d, h, rad = r.choice(TRIPLES)
    if r.random() < .5:
        d, h = h, d
    return mcq(r, f'{rad} সেমি ব্যাসার্ধের বৃত্তের কেন্দ্র থেকে একটি জ্যা-এর দূরত্ব {d} সেমি। জ্যা-টির দৈর্ঘ্য কত?', f'{2 * h} সেমি',
               [f'{h} সেমি', f'{2 * (rad - d)} সেমি', f'{rad + d} সেমি', f'{2 * rad} সেমি'],
               'কেন্দ্র থেকে জ্যা-এর ওপর লম্ব জ্যা-কে সমদ্বিখণ্ডিত করে।', [f'অর্ধ-জ্যা = √({rad}² − {d}²) = {h}', f'জ্যা = 2 × {h} = {2 * h} সেমি'])


@t('math-8', 'কেন্দ্র থেকে জ্যা-এর দূরত্ব')
def m8e(r):
    d, h, rad = r.choice(TRIPLES)
    if r.random() < .5:
        d, h = h, d
    return mcq(r, f'{rad} সেমি ব্যাসার্ধের বৃত্তে {2 * h} সেমি দৈর্ঘ্যের একটি জ্যা আছে। কেন্দ্র থেকে জ্যা-টির দূরত্ব কত?', f'{d} সেমি',
               [f'{rad - h} সেমি' if rad - h != d else f'{d + 2} সেমি', f'{2 * d} সেমি', f'{rad} সেমি', f'{h} সেমি'],
               'অর্ধ-জ্যা, দূরত্ব ও ব্যাসার্ধ একটি সমকোণী ত্রিভুজ বানায়।', [f'√({rad}² − {h}²) = {d} সেমি'])


@t('math-8', 'অর্ধবৃত্তস্থ কোণ')
def m8f(r):
    a = r.randint(20, 70)
    if a == 45:
        raise Bad('same')
    return mcq(r, f'AB বৃত্তের ব্যাস এবং C বৃত্তের ওপর একটি বিন্দু। ∠CAB = {a}° হলে ∠CBA কত?', f'{90 - a}°', [f'{180 - a}°', f'{a}°', f'{90 + a}°', f'{2 * a}°'],
               'অর্ধবৃত্তস্থ কোণ সমকোণ, তাই ∠ACB = 90°।', ['∠ACB = 90°', f'∠CBA = 180° − 90° − {a}° = {90 - a}°'])


@t('math-8', 'স্পর্শকের দৈর্ঘ্য')
def m8g(r):
    rad, tl, d = r.choice(TRIPLES)
    if r.random() < .5:
        rad, tl = tl, rad
    return mcq(r, f'{rad} সেমি ব্যাসার্ধের বৃত্তের কেন্দ্র থেকে {d} সেমি দূরের একটি বহিঃস্থ বিন্দু থেকে অঙ্কিত স্পর্শকের দৈর্ঘ্য কত?', f'{tl} সেমি',
               [f'{d - rad} সেমি', f'{d + rad} সেমি', f'{tl + 1} সেমি', f'{2 * tl} সেমি'],
               'স্পর্শবিন্দুতে ব্যাসার্ধ স্পর্শকের ওপর লম্ব।', [f'√({d}² − {rad}²) = {tl} সেমি'])


# ---------------------------------------------------------------- 9 Trigonometric ratio
EXACT = {0: ('0', '1', '0'), 30: ('1/2', '√3/2', '1/√3'), 45: ('1/√2', '1/√2', '1'), 60: ('√3/2', '1/2', '√3'), 90: ('1', '0', None)}
LABELS = {0: '0', 0.25: '1/4', 0.5: '1/2', 0.75: '3/4', 1: '1', 1.5: '3/2', 2: '2', 3: '3', 4: '4', 2.5: '5/2', 1.25: '5/4',
          math.sqrt(3) / 2: '√3/2', math.sqrt(3): '√3', 1 / math.sqrt(3): '1/√3', 1 / math.sqrt(2): '1/√2', math.sqrt(2): '√2',
          math.sqrt(3) / 4: '√3/4', 2 / math.sqrt(3): '2/√3', 0.5 / math.sqrt(2): '1/(2√2)', math.sqrt(6) / 4: '√6/4', 1 / 3: '1/3', 4 / 3: '4/3'}


def label(v):
    for k, s in LABELS.items():
        if abs(k - v) < 1e-9:
            return s
    raise Bad('no exact label')


TRIG = {'sin': lambda a: math.sin(math.radians(a)), 'cos': lambda a: math.cos(math.radians(a)), 'tan': lambda a: math.tan(math.radians(a))}


@t('math-9', 'আদর্শ কোণের মান')
def m9a(r):
    f = r.choice(['sin', 'cos', 'tan'])
    a = r.choice([0, 30, 45, 60] + ([90] if f != 'tan' else []))
    v = label(TRIG[f](a))
    pool = ['0', '1/2', '√3/2', '1/√2', '1', '√3', '1/√3', '2']
    return mcq(r, f'{f} {a}° এর মান কত?', v, [p for p in r.sample(pool, len(pool)) if p != v],
               'আদর্শ কোণের ত্রিকোণমিতিক মানের সারণি মনে করো।', [f'{f} {a}° = {v}'])


@t('math-9', 'দুই কোণের গুণফল/যোগফল')
def m9b(r):
    f1, f2 = r.choice(['sin', 'cos']), r.choice(['sin', 'cos', 'tan'])
    a1, a2 = r.choice([30, 45, 60]), r.choice([30, 45, 60])
    op = r.choice(['×', '+'])
    v = TRIG[f1](a1) * TRIG[f2](a2) if op == '×' else TRIG[f1](a1) + TRIG[f2](a2)
    c = label(v)
    pool = ['0', '1/4', '1/2', '3/4', '1', '√3/2', '√3', '1/√3', '√3/4', '3/2', '2', '√2', '1/√2', '5/4', '2/√3', '1/3', '4/3']
    return mcq(r, f'{f1} {a1}° {op} {f2} {a2}° এর মান কত?', c, [p for p in r.sample(pool, len(pool)) if p != c],
               'প্রতিটি মান আলাদাভাবে বসিয়ে হিসাব করো।', [f'{f1} {a1}° = {label(TRIG[f1](a1))}', f'{f2} {a2}° = {label(TRIG[f2](a2))}', f'ফল = {c}'])


@t('math-9', 'sin থেকে cos')
def m9c(r):
    a, b, c = r.choice(TRIPLES)
    return mcq(r, f'sin θ = {a}/{c} এবং θ সূক্ষ্মকোণ হলে cos θ = কত?', f'{b}/{c}', [f'{c}/{b}', f'{a}/{b}', f'{b}/{a}', f'{c - a}/{c}'],
               'sin²θ + cos²θ = 1', [f'cos θ = √(1 − {a * a}/{c * c}) = √({b * b}/{c * c}) = {b}/{c}'])


@t('math-9', 'tan থেকে sin')
def m9d(r):
    a, b, c = r.choice(TRIPLES)
    return mcq(r, f'tan θ = {a}/{b} এবং θ সূক্ষ্মকোণ হলে sin θ = কত?', f'{a}/{c}', [f'{b}/{c}', f'{c}/{a}', f'{a}/{a + b}', f'{b}/{a}'],
               'বিপরীত বাহু = ' + str(a) + ', সন্নিহিত বাহু = ' + str(b) + ' ধরে অতিভুজ বের করো।', [f'অতিভুজ = √({a}² + {b}²) = {c}', f'sin θ = {a}/{c}'])


@t('math-9', '1 + tan² = sec²')
def m9e(r):
    p, q = r.randint(1, 5), r.randint(1, 5)
    v = Fr(1) + Fr(p * p, q * q)
    return mcq(r, f'tan θ = {frac(Fr(p, q))} হলে sec²θ এর মান কত?', frac(v), [frac(Fr(p * p, q * q)), frac(Fr(1) - Fr(p * p, q * q)) if p != q else '0', frac(v + 1), frac(Fr(p, q) + 1)],
               'sec²θ = 1 + tan²θ', [f'1 + ({frac(Fr(p, q))})² = {frac(v)}'])


@t('math-9', 'মান থেকে কোণ')
def m9f(r):
    f, v, a = r.choice([('sin', '1/2', 30), ('cos', '1/2', 60), ('tan', '1', 45), ('tan', '√3', 60), ('sin', '√3/2', 60), ('cos', '√3/2', 30), ('tan', '1/√3', 30), ('sin', '1', 90), ('cos', '1', 0)])
    return mcq(r, f'{f} θ = {v} হলে θ এর মান কত? (0° ≤ θ ≤ 90°)', f'{a}°', [f'{x}°' for x in (0, 30, 45, 60, 90) if x != a],
               'আদর্শ কোণের মানের সারণি দেখো।', [f'{f} {a}° = {v}'])


# ---------------------------------------------------------------- 10 Distance and elevation (bank has many; a few more)
@t('math-10', 'উচ্চতা নির্ণয়')
def m10a(r):
    a = r.choice([30, 45, 60])
    d = r.choice([10, 12, 15, 20, 24, 25, 30, 40, 50, 60])
    h = d * math.tan(math.radians(a))
    return mcq(r, f'একটি খুঁটির পাদদেশ থেকে {d} মিটার দূরে ভূমির কোনো বিন্দুতে খুঁটির শীর্ষের উন্নতি কোণ {a}°। খুঁটির উচ্চতা কত? (√3 = 1.732)',
               f'{num(h)} মিটার', [f'{num(d / math.tan(math.radians(a)) if a != 45 else d * 2)} মিটার', f'{num(d * math.sin(math.radians(a)))} মিটার', f'{num(d * math.cos(math.radians(a)))} মিটার', f'{num(h * 2)} মিটার'],
               'tan(উন্নতি কোণ) = উচ্চতা ÷ ভূমির দূরত্ব', [f'h = {d} × tan {a}° = {num(h)} মিটার'])


@t('math-10', 'দূরত্ব নির্ণয়')
def m10b(r):
    a = r.choice([30, 45, 60])
    h = r.choice([10, 15, 20, 30, 45, 50, 60, 75])
    d = h / math.tan(math.radians(a))
    return mcq(r, f'{h} মিটার উঁচু একটি দালানের ছাদ থেকে ভূমির একটি বিন্দুর অবনতি কোণ {a}°। দালানের পাদদেশ থেকে বিন্দুটির দূরত্ব কত? (√3 = 1.732)',
               f'{num(d)} মিটার', [f'{num(h * math.tan(math.radians(a)) if a != 45 else h * 2)} মিটার', f'{num(h * math.sin(math.radians(a)))} মিটার', f'{num(2 * d)} মিটার', f'{num(d + h)} মিটার'],
               'অবনতি কোণ = একান্তর উন্নতি কোণ। দূরত্ব = উচ্চতা ÷ tan কোণ', [f'd = {h} ÷ tan {a}° = {num(d)} মিটার'])


# ---------------------------------------------------------------- 11 Ratio and proportion
@t('math-11', 'যৌগিক অনুপাত a:c')
def m11a(r):
    p, q, s, u = (r.randint(1, 9) for _ in range(4))
    a, c = Fr(p * s), Fr(q * u)
    g = math.gcd(p * s, q * u)
    return mcq(r, f'a : b = {p} : {q} এবং b : c = {s} : {u} হলে a : c = কত?', f'{p * s // g} : {q * u // g}',
               [f'{p * u} : {q * s}' if p * u * q * u != p * s * q * u else f'{p + s} : {q + u}', f'{p + s} : {q + u}', f'{q * u // g} : {p * s // g}', f'{p} : {u}'],
               'a/c = (a/b) × (b/c)', [f'a/c = ({p}/{q}) × ({s}/{u}) = {p * s}/{q * u} = {p * s // g}/{q * u // g}'])


@t('math-11', 'মধ্যসমানুপাতী')
def m11b(r):
    x, k1, k2 = r.randint(1, 6), r.randint(1, 6), r.randint(1, 6)
    if k1 == k2:
        raise Bad('same')
    a, b = x * k1 * k1, x * k2 * k2
    m = x * k1 * k2
    return mcq(r, f'{a} ও {b} এর মধ্যসমানুপাতী কত?', m, [(a + b) // 2 if (a + b) % 2 == 0 else a + b, a * b, m + 1, abs(b - a) or 1],
               'a ও b এর মধ্যসমানুপাতী = √(ab)', [f'√({a} × {b}) = √{a * b} = {m}'])


@t('math-11', 'চতুর্থ সমানুপাতী')
def m11c(r):
    a = r.randint(2, 9)
    b, k = r.randint(2, 15), r.randint(1, 6)
    c = a * k
    d = b * k
    return mcq(r, f'{a}, {b}, {c} এর চতুর্থ সমানুপাতী কত?', d, [a * c // b if (a * c) % b == 0 else d + 2, b * c, d + a, c + b - a],
               'a : b = c : d হলে d = bc/a', [f'd = {b} × {c} / {a} = {d}'])


@t('math-11', 'অনুপাতে ভাগ')
def m11d(r):
    p, q = r.sample(range(1, 10), 2)
    k = r.randint(20, 200)
    tot = (p + q) * k
    big = max(p, q) * k
    return mcq(r, f'{tot} টাকা দুই ভাইয়ের মধ্যে {p} : {q} অনুপাতে ভাগ করলে বড় অংশটি কত টাকা?', f'{big} টাকা',
               [f'{min(p, q) * k} টাকা', f'{tot // 2} টাকা', f'{tot * max(p, q) // 10} টাকা' if (tot * max(p, q)) % 10 == 0 else f'{big + k} টাকা', f'{big + k} টাকা'],
               'মোট অংশ দিয়ে ভাগ করে নিজের অংশ দিয়ে গুণ করো।', [f'মোট অংশ = {p + q}', f'{tot} × {max(p, q)}/{p + q} = {big}'])


@t('math-11', 'তৃতীয় সমানুপাতী')
def m11e(r):
    a = r.randint(1, 6)
    k = r.randint(2, 5)
    b = a * k
    c = b * k
    return mcq(r, f'{a} ও {b} এর তৃতীয় সমানুপাতী কত?', c, [a * b, b + (b - a), b * b, c + a],
               'a : b = b : c হলে c = b²/a', [f'c = {b}²/{a} = {c}'])


@t('math-11', 'যোজন-বিয়োজন')
def m11f(r):
    p, q = r.sample(range(1, 12), 2)
    if p < q:
        p, q = q, p
    s, d = p + q, p - q
    g = math.gcd(s, d)
    return mcq(r, f'a : b = {p} : {q} হলে (a + b) : (a − b) = কত?', f'{s // g} : {d // g}', [f'{d // g} : {s // g}', f'{p} : {q}', f'{p * q} : {s}', f'{s} : {p}'],
               'যোজন-বিয়োজন: (p + q) : (p − q)', [f'({p} + {q}) : ({p} − {q}) = {s} : {d}'])


# ---------------------------------------------------------------- 12 Simultaneous equations
def pair(x, y):
    return f'({x}, {y})'


@t('math-12', 'যোগ-বিয়োগ পদ্ধতি')
def m12a(r):
    x, y = r.randint(-5, 12), r.randint(-5, 12)
    if x == y:
        raise Bad('same')
    return mcq(r, f'x + y = {x + y} এবং x − y = {x - y} হলে (x, y) = কত?', pair(x, y), [pair(y, x), pair(x, -y), pair(-x, y), pair(x + y, x - y)],
               'দুটি সমীকরণ যোগ করো।', [f'2x = {2 * x}, x = {x}', f'y = {x + y} − {x} = {y}'])


@t('math-12', 'সহসমীকরণের সমাধান')
def m12b(r):
    a, b, d, e = r.randint(1, 5), r.randint(1, 5), r.randint(1, 5), r.randint(-5, 5)
    if a * e - b * d == 0 or e == 0:
        raise Bad('singular')
    x, y = r.randint(-4, 6), r.randint(-4, 6)
    if x == y:
        raise Bad('same')
    c, f = a * x + b * y, d * x + e * y
    term = lambda co, v: (f'{co}{v}' if co not in (1, -1) else ('' if co == 1 else '−') + v)
    eq2 = f'{term(d, "x")} {"+" if e > 0 else "−"} {term(abs(e), "y")} = {f}'
    return mcq(r, f'{term(a, "x")} + {term(b, "y")} = {c} এবং {eq2} সমীকরণজোটের সমাধান কোনটি?', pair(x, y),
               [pair(y, x), pair(x, -y), pair(-x, y), pair(x + 1, y - 1)], 'অপনয়ন বা প্রতিস্থাপন পদ্ধতি ব্যবহার করো। উত্তর দুই সমীকরণে বসিয়ে মিলিয়ে নাও।',
               [f'x = {x}, y = {y} বসালে: {a}×{x} + {b}×{y} = {c} এবং {d}×{x} + ({e})×{y} = {f}'])


@t('math-12', 'যোগফল ও অন্তর')
def m12c(r):
    x, y = r.randint(10, 60), r.randint(1, 40)
    if x <= y:
        x, y = y + 5, x
    return mcq(r, f'দুটি সংখ্যার যোগফল {x + y} এবং অন্তর {x - y}। বড় সংখ্যাটি কত?', x, [y, x + y, (x + y) // 2 if (x + y) // 2 != x else x + 3, x - y],
               'বড় = (যোগফল + অন্তর) ÷ 2', [f'({x + y} + {x - y}) ÷ 2 = {x}'])


KINDS = ['সমঞ্জস ও পরস্পর অনির্ভরশীল (একটিমাত্র সমাধান)', 'সমঞ্জস ও পরস্পর নির্ভরশীল (অসংখ্য সমাধান)', 'অসমঞ্জস (কোনো সমাধান নেই)', 'ঠিক দুটি সমাধান আছে']


@t('math-12', 'সমঞ্জসতা')
def m12d(r):
    a, b, c = r.randint(1, 5), r.randint(1, 5), r.randint(1, 9)
    k = r.randint(2, 4)
    kind = r.randint(0, 2)
    if kind == 0:
        a2, b2, c2 = a * k, b * k + 1, r.randint(1, 20)
    elif kind == 1:
        a2, b2, c2 = a * k, b * k, c * k
    else:
        a2, b2, c2 = a * k, b * k, c * k + 1
    return mcq(r, f'{a}x + {b}y = {c} এবং {a2}x + {b2}y = {c2} সমীকরণজোটটি কেমন?', KINDS[kind], [x for x in KINDS if x != KINDS[kind]],
               'a₁/a₂, b₁/b₂ ও c₁/c₂ তুলনা করো।', [f'a₁/a₂ = {a}/{a2}, b₁/b₂ = {b}/{b2}, c₁/c₂ = {c}/{c2}'])


@t('math-12', 'বয়সের সমস্যা')
def m12e(r):
    s, k = r.randint(5, 15), r.randint(2, 5)
    f = s * k
    return mcq(r, f'পিতার বয়স পুত্রের বয়সের {k} গুণ। তাদের বয়সের সমষ্টি {s + f} বছর হলে পুত্রের বয়স কত বছর?', f'{s} বছর',
               [f'{f} বছর', f'{(s + f) // k} বছর' if (s + f) // k != s else f'{s + 2} বছর', f'{(s + f) // 2} বছর', f'{s + k} বছর'],
               'পুত্রের বয়স x ধরলে x + ' + str(k) + 'x = মোট', [f'{k + 1}x = {s + f}', f'x = {s}'])


# ---------------------------------------------------------------- 13 Finite series
@t('math-13', 'সমান্তর ধারার n-তম পদ')
def m13a(r):
    a, d, n = r.randint(-5, 15), r.choice([-3, -2, 2, 3, 4, 5, 7]), r.randint(6, 25)
    v = a + (n - 1) * d
    return mcq(r, f'{a}, {a + d}, {a + 2 * d}, ... সমান্তর ধারার {n}-তম পদ কত?', v, [a + n * d, a + (n - 2) * d, n * d, v + a],
               'n-তম পদ = a + (n − 1)d', [f'a = {a}, d = {d}', f'{a} + ({n} − 1)×({d}) = {v}'])


@t('math-13', 'সমান্তর ধারার সমষ্টি')
def m13b(r):
    a, d, n = r.randint(1, 10), r.randint(1, 6), r.randint(5, 20)
    s = n * (2 * a + (n - 1) * d) // 2
    return mcq(r, f'{a} + {a + d} + {a + 2 * d} + ... ধারার প্রথম {n}টি পদের সমষ্টি কত?', s, [n * (2 * a + n * d) // 2, n * (a + (n - 1) * d), s + a, n * (2 * a + (n - 1) * d)],
               'Sₙ = n/2 {2a + (n − 1)d}', [f'{n}/2 × (2×{a} + {n - 1}×{d}) = {s}'])


@t('math-13', 'গুণোত্তর ধারার n-তম পদ')
def m13c(r):
    a, q, n = r.randint(1, 5), r.choice([2, 3, -2]), r.randint(4, 8)
    v = a * q ** (n - 1)
    return mcq(r, f'{a}, {a * q}, {a * q * q}, ... গুণোত্তর ধারার {n}-তম পদ কত?', v, [a * q ** n, a * q ** (n - 2), a * q * n, -v],
               'n-তম পদ = arⁿ⁻¹', [f'a = {a}, r = {q}', f'{a} × ({q})^{n - 1} = {v}'])


@t('math-13', 'স্বাভাবিক সংখ্যার সমষ্টি')
def m13d(r):
    n = r.randint(10, 100)
    return mcq(r, f'1 + 2 + 3 + ... + {n} = কত?', n * (n + 1) // 2, [n * n, n * (n - 1) // 2, n * (n + 1), n * (n + 1) // 2 + n],
               '1 থেকে n পর্যন্ত যোগফল = n(n + 1)/2', [f'{n} × {n + 1} / 2 = {n * (n + 1) // 2}'])


@t('math-13', 'বর্গের সমষ্টি')
def m13e(r):
    n = r.randint(4, 15)
    v = n * (n + 1) * (2 * n + 1) // 6
    return mcq(r, f'1² + 2² + 3² + ... + {n}² এর মান কত?', v, [(n * (n + 1) // 2) ** 2, n * n * n, v + n, n * (n + 1) * (2 * n + 1) // 3],
               'বর্গের সমষ্টি = n(n + 1)(2n + 1)/6', [f'{n}×{n + 1}×{2 * n + 1}/6 = {v}'])


@t('math-13', 'পদ সংখ্যা')
def m13f(r):
    a, d, n = r.randint(1, 20), r.randint(2, 9), r.randint(8, 30)
    l = a + (n - 1) * d
    return mcq(r, f'{a} + {a + d} + {a + 2 * d} + ... + {l} ধারাটির পদ সংখ্যা কত?', n, [n - 1, n + 1, (l - a) // d + 2, l // d],
               'শেষ পদ = a + (n − 1)d', [f'{l} = {a} + (n − 1)×{d}', f'n − 1 = {n - 1}, n = {n}'])


@t('math-13', 'গুণোত্তর ধারার সমষ্টি')
def m13g(r):
    a, q, n = r.randint(1, 4), r.choice([2, 3]), r.randint(3, 7)
    s = a * (q ** n - 1) // (q - 1)
    return mcq(r, f'{a} + {a * q} + {a * q * q} + ... ধারার প্রথম {n}টি পদের সমষ্টি কত?', s, [a * q ** n, a * (q ** (n + 1) - 1) // (q - 1), s - a, a * q ** (n - 1)],
               'Sₙ = a(rⁿ − 1)/(r − 1)', [f'{a}({q}^{n} − 1)/({q} − 1) = {s}'])


# ---------------------------------------------------------------- 14 Ratio, similarity and symmetry
@t('math-14', 'সদৃশ ত্রিভুজের ক্ষেত্রফলের অনুপাত')
def m14a(r):
    p, q = r.sample(range(1, 8), 2)
    return mcq(r, f'দুটি সদৃশ ত্রিভুজের অনুরূপ বাহুর অনুপাত {p} : {q} হলে ক্ষেত্রফলের অনুপাত কত?', f'{p * p} : {q * q}', [f'{p} : {q}', f'{p ** 3} : {q ** 3}', f'{2 * p} : {2 * q + 1}', f'{q * q} : {p * p}'],
               'সদৃশ ত্রিভুজের ক্ষেত্রফলের অনুপাত = অনুরূপ বাহুর বর্গের অনুপাত।', [f'{p}² : {q}² = {p * p} : {q * q}'])


@t('math-14', 'সদৃশ ত্রিভুজের বাহু')
def m14b(r):
    ab, k = r.randint(2, 9), r.choice([Fr(2), Fr(3), Fr(3, 2), Fr(5, 2), Fr(4)])
    bc = r.randint(3, 12)
    de, ef = ab * k, bc * k
    if de.denominator != 1 or ef.denominator != 1:
        raise Bad('frac')
    return mcq(r, f'ΔABC ও ΔDEF সদৃশ। AB = {ab} সেমি, BC = {bc} সেমি এবং DE = {de} সেমি হলে EF = কত?', f'{ef} সেমি',
               [f'{bc + (de - ab)} সেমি', f'{frac(Fr(bc) / k)} সেমি', f'{bc} সেমি', f'{ef + 2} সেমি'],
               'অনুরূপ বাহুগুলো সমানুপাতিক।', [f'EF/BC = DE/AB = {frac(k)}', f'EF = {bc} × {frac(k)} = {ef}'])


@t('math-14', 'প্রতিসাম্য রেখা')
def m14c(r):
    n, name = r.choice([(3, 'সমবাহু ত্রিভুজ'), (4, 'বর্গ'), (5, 'সুষম পঞ্চভুজ'), (6, 'সুষম ষড়ভুজ'), (8, 'সুষম অষ্টভুজ'), (10, 'সুষম দশভুজ')])
    return mcq(r, f'একটি {name}-এর কয়টি প্রতিসাম্য রেখা আছে?', n, [n - 1, n + 1, 2 * n, n // 2 if n > 3 else 0],
               'সুষম n-ভুজের n টি প্রতিসাম্য রেখা।', [f'{name}: n = {n}'])


@t('math-14', 'ঘূর্ণন প্রতিসাম্যের মাত্রা')
def m14d(r):
    n, name = r.choice([(3, 'সমবাহু ত্রিভুজ'), (4, 'বর্গ'), (5, 'সুষম পঞ্চভুজ'), (6, 'সুষম ষড়ভুজ'), (8, 'সুষম অষ্টভুজ')])
    return mcq(r, f'একটি {name}-এর ঘূর্ণন প্রতিসাম্যের মাত্রা কত?', n, [n - 1, 2 * n, n + 2, 1],
               'পূর্ণ ঘূর্ণনে কতবার আগের মতো দেখায় তা গোনো।', [f'360° ÷ {360 // n}° = {n}'])


@t('math-14', 'ক্ষুদ্রতম ঘূর্ণন কোণ')
def m14e(r):
    n, name = r.choice([(3, 'সমবাহু ত্রিভুজ'), (4, 'বর্গ'), (5, 'সুষম পঞ্চভুজ'), (6, 'সুষম ষড়ভুজ'), (8, 'সুষম অষ্টভুজ'), (10, 'সুষম দশভুজ')])
    return mcq(r, f'একটি {name}-কে ন্যূনতম কত ডিগ্রি ঘোরালে এটি আগের অবস্থানের মতো দেখাবে?', f'{360 // n}°', [f'{180 // n if 180 % n == 0 else 360 // n + 10}°', f'{360 // n * 2}°', '360°', f'{(n - 2) * 180 // n}°' if (n - 2) * 180 // n != 360 // n else '90°'],
               'ক্ষুদ্রতম ঘূর্ণন কোণ = 360° ÷ মাত্রা', [f'360° ÷ {n} = {360 // n}°'])


@t('math-14', 'ক্ষেত্রফল থেকে বাহুর অনুপাত')
def m14f(r):
    p, q = r.sample(range(1, 10), 2)
    return mcq(r, f'দুটি সদৃশ ত্রিভুজের ক্ষেত্রফলের অনুপাত {p * p} : {q * q} হলে এদের অনুরূপ বাহুর অনুপাত কত?', f'{p} : {q}', [f'{p * p} : {q * q}', f'{q} : {p}', f'{p * p // 2 or 1} : {q * q // 2 or 1}' if p * p // 2 != p else f'{p + 1} : {q}', f'{2 * p} : {q}'],
               'বাহুর অনুপাত = ক্ষেত্রফলের অনুপাতের বর্গমূল।', [f'√{p * p} : √{q * q} = {p} : {q}'])


# ---------------------------------------------------------------- 15 Area theorems and constructions
@t('math-15', 'ত্রিভুজের ক্ষেত্রফল')
def m15a(r):
    b, h = r.randint(4, 30), r.randint(3, 25)
    a = Fr(b * h, 2)
    return mcq(r, f'একটি ত্রিভুজের ভূমি {b} সেমি ও উচ্চতা {h} সেমি হলে ক্ষেত্রফল কত?', f'{num(a)} বর্গসেমি', [f'{b * h} বর্গসেমি', f'{num(Fr(b * h, 4))} বর্গসেমি', f'{b + h} বর্গসেমি', f'{2 * (b + h)} বর্গসেমি'],
               'ক্ষেত্রফল = ½ × ভূমি × উচ্চতা', [f'½ × {b} × {h} = {num(a)}'])


@t('math-15', 'সামান্তরিকের ক্ষেত্রফল')
def m15b(r):
    b, h = r.randint(4, 25), r.randint(3, 20)
    return mcq(r, f'একটি সামান্তরিকের ভূমি {b} সেমি ও উচ্চতা {h} সেমি। এর ক্ষেত্রফল কত?', f'{b * h} বর্গসেমি', [f'{num(Fr(b * h, 2))} বর্গসেমি', f'{2 * (b + h)} বর্গসেমি', f'{b * h * 2} বর্গসেমি', f'{b + h} বর্গসেমি'],
               'সামান্তরিকের ক্ষেত্রফল = ভূমি × উচ্চতা', [f'{b} × {h} = {b * h}'])


@t('math-15', 'একই ভূমি ও সমান্তরালের মধ্যে')
def m15c(r):
    p = r.randint(10, 120) * 2
    return mcq(r, f'একই ভূমির ওপর এবং একই সমান্তরাল রেখাযুগলের মধ্যে অবস্থিত একটি সামান্তরিকের ক্ষেত্রফল {p} বর্গসেমি হলে ত্রিভুজটির ক্ষেত্রফল কত?', f'{p // 2} বর্গসেমি',
               [f'{p} বর্গসেমি', f'{2 * p} বর্গসেমি', f'{p // 4 if p % 4 == 0 else p // 2 + 3} বর্গসেমি', f'{p // 2 + 10} বর্গসেমি'],
               'ত্রিভুজের ক্ষেত্রফল সামান্তরিকের অর্ধেক।', [f'{p} ÷ 2 = {p // 2}'])


@t('math-15', 'পিথাগোরাস: অতিভুজ')
def m15d(r):
    a, b, c = r.choice(TRIPLES)
    return mcq(r, f'একটি সমকোণী ত্রিভুজের সমকোণ সংলগ্ন বাহুদ্বয় {a} সেমি ও {b} সেমি হলে অতিভুজ কত?', f'{c} সেমি', [f'{a + b} সেমি', f'{c + 1} সেমি', f'{abs(b - a) + c // 2} সেমি', f'{c * 2} সেমি'],
               'অতিভুজ² = লম্ব² + ভূমি²', [f'√({a}² + {b}²) = √{a * a + b * b} = {c}'])


@t('math-15', 'ট্রাপিজিয়ামের ক্ষেত্রফল')
def m15e(r):
    a, b, h = r.randint(4, 20), r.randint(4, 20), r.randint(2, 12)
    if a == b:
        raise Bad('para')
    v = Fr((a + b) * h, 2)
    return mcq(r, f'একটি ট্রাপিজিয়ামের সমান্তরাল বাহুদ্বয় {a} সেমি ও {b} সেমি এবং এদের মধ্যবর্তী দূরত্ব {h} সেমি। ক্ষেত্রফল কত?', f'{num(v)} বর্গসেমি',
               [f'{(a + b) * h} বর্গসেমি', f'{a * b * h // 2 if a * b * h % 2 == 0 else a * b} বর্গসেমি', f'{num(Fr((a + b) * h, 4))} বর্গসেমি', f'{a + b + h} বর্গসেমি'],
               'ক্ষেত্রফল = ½ × (সমান্তরাল বাহুদ্বয়ের যোগফল) × উচ্চতা', [f'½ × ({a} + {b}) × {h} = {num(v)}'])


@t('math-15', 'রম্বসের ক্ষেত্রফল')
def m15f(r):
    d1, d2 = r.randint(4, 24), r.randint(4, 24)
    if d1 == d2:
        raise Bad('sq')
    v = Fr(d1 * d2, 2)
    return mcq(r, f'একটি রম্বসের কর্ণদ্বয় {d1} সেমি ও {d2} সেমি হলে ক্ষেত্রফল কত?', f'{num(v)} বর্গসেমি', [f'{d1 * d2} বর্গসেমি', f'{num(Fr(d1 * d2, 4))} বর্গসেমি', f'{d1 + d2} বর্গসেমি', f'{2 * (d1 + d2)} বর্গসেমি'],
               'রম্বসের ক্ষেত্রফল = ½ × কর্ণদ্বয়ের গুণফল', [f'½ × {d1} × {d2} = {num(v)}'])


@t('math-15', 'পিথাগোরাস: অপর বাহু')
def m15g(r):
    a, b, c = r.choice(TRIPLES)
    return mcq(r, f'সমকোণী ত্রিভুজের অতিভুজ {c} মিটার এবং একটি বাহু {b} মিটার হলে অপর বাহু কত?', f'{a} মিটার', [f'{c - b} মিটার' if c - b != a else f'{a + 2} মিটার', f'{c + b} মিটার', f'{a + 1} মিটার', f'{b} মিটার' if b != a else f'{a * 2} মিটার'],
               'বাহু² = অতিভুজ² − অপর বাহু²', [f'√({c}² − {b}²) = {a}'])


# ---------------------------------------------------------------- 16 Mensuration
@t('math-16', 'আয়তক্ষেত্রের পরিসীমা ও ক্ষেত্রফল')
def m16a(r):
    l, w = r.randint(5, 40), r.randint(3, 25)
    if l == w:
        raise Bad('sq')
    if r.random() < .5:
        return mcq(r, f'একটি আয়তক্ষেত্রের দৈর্ঘ্য {l} মিটার ও প্রস্থ {w} মিটার। ক্ষেত্রফল কত?', f'{l * w} বর্গমিটার', [f'{2 * (l + w)} বর্গমিটার', f'{l + w} বর্গমিটার', f'{l * w * 2} বর্গমিটার', f'{num(l * w / 2)} বর্গমিটার'],
                   'ক্ষেত্রফল = দৈর্ঘ্য × প্রস্থ', [f'{l} × {w} = {l * w}'])
    return mcq(r, f'একটি আয়তক্ষেত্রের দৈর্ঘ্য {l} মিটার ও প্রস্থ {w} মিটার। পরিসীমা কত?', f'{2 * (l + w)} মিটার', [f'{l * w} মিটার', f'{l + w} মিটার', f'{2 * l + w} মিটার', f'{4 * l} মিটার'],
               'পরিসীমা = 2(দৈর্ঘ্য + প্রস্থ)', [f'2 × ({l} + {w}) = {2 * (l + w)}'])


@t('math-16', 'বৃত্তের ক্ষেত্রফল ও পরিধি')
def m16b(r):
    rad = r.randint(2, 15)
    if r.random() < .5:
        return mcq(r, f'{rad} সেমি ব্যাসার্ধের বৃত্তের ক্ষেত্রফল কত?', f'{rad * rad}π বর্গসেমি', [f'{2 * rad}π বর্গসেমি', f'{4 * rad * rad}π বর্গসেমি', f'{rad}π বর্গসেমি', f'{rad * rad * 2}π বর্গসেমি'],
                   'ক্ষেত্রফল = πr²', [f'π × {rad}² = {rad * rad}π'])
    return mcq(r, f'{rad} সেমি ব্যাসার্ধের বৃত্তের পরিধি কত?', f'{2 * rad}π সেমি', [f'{rad}π সেমি', f'{rad * rad}π সেমি', f'{4 * rad}π সেমি', f'{2 * rad + 1}π সেমি'],
               'পরিধি = 2πr', [f'2π × {rad} = {2 * rad}π'])


@t('math-16', 'সিলিন্ডারের আয়তন')
def m16c(r):
    rad, h = r.randint(2, 10), r.randint(3, 20)
    return mcq(r, f'একটি সমবৃত্তভূমিক সিলিন্ডারের ভূমির ব্যাসার্ধ {rad} সেমি ও উচ্চতা {h} সেমি। এর আয়তন কত?', f'{rad * rad * h}π ঘনসেমি',
               [f'{2 * rad * h}π ঘনসেমি', f'{rad * h}π ঘনসেমি', f'{num(Fr(rad * rad * h, 3))}π ঘনসেমি', f'{2 * rad * (rad + h)}π ঘনসেমি'],
               'আয়তন = πr²h', [f'π × {rad}² × {h} = {rad * rad * h}π'])


@t('math-16', 'ঘনকের আয়তন ও তলের ক্ষেত্রফল')
def m16d(r):
    a = r.randint(2, 15)
    if r.random() < .5:
        return mcq(r, f'একটি ঘনকের এক ধার {a} সেমি হলে এর আয়তন কত?', f'{a ** 3} ঘনসেমি', [f'{6 * a * a} ঘনসেমি', f'{a * a} ঘনসেমি', f'{12 * a} ঘনসেমি', f'{3 * a} ঘনসেমি'],
                   'ঘনকের আয়তন = a³', [f'{a}³ = {a ** 3}'])
    return mcq(r, f'একটি ঘনকের এক ধার {a} সেমি হলে এর সমগ্রতলের ক্ষেত্রফল কত?', f'{6 * a * a} বর্গসেমি', [f'{a ** 3} বর্গসেমি', f'{4 * a * a} বর্গসেমি', f'{12 * a} বর্গসেমি', f'{a * a} বর্গসেমি'],
               'সমগ্রতলের ক্ষেত্রফল = 6a²', [f'6 × {a}² = {6 * a * a}'])


@t('math-16', 'আয়তাকার ঘনবস্তু')
def m16e(r):
    l, w, h = r.randint(3, 20), r.randint(2, 12), r.randint(2, 10)
    return mcq(r, f'একটি আয়তাকার ঘনবস্তুর দৈর্ঘ্য {l} সেমি, প্রস্থ {w} সেমি ও উচ্চতা {h} সেমি। আয়তন কত?', f'{l * w * h} ঘনসেমি',
               [f'{2 * (l * w + w * h + h * l)} ঘনসেমি', f'{l + w + h} ঘনসেমি', f'{l * w} ঘনসেমি', f'{4 * (l + w + h)} ঘনসেমি'],
               'আয়তন = দৈর্ঘ্য × প্রস্থ × উচ্চতা', [f'{l} × {w} × {h} = {l * w * h}'])


@t('math-16', 'গোলকের তলের ক্ষেত্রফল')
def m16f(r):
    rad = r.randint(2, 12)
    return mcq(r, f'{rad} সেমি ব্যাসার্ধের একটি গোলকের পৃষ্ঠতলের ক্ষেত্রফল কত?', f'{4 * rad * rad}π বর্গসেমি',
               [f'{rad * rad}π বর্গসেমি', f'{2 * rad * rad}π বর্গসেমি', f'{num(Fr(4 * rad ** 3, 3))}π বর্গসেমি', f'{4 * rad}π বর্গসেমি'],
               'গোলকের পৃষ্ঠতল = 4πr²', [f'4π × {rad}² = {4 * rad * rad}π'])


@t('math-16', 'হেরনের সূত্র')
def m16g(r):
    a, b, c, area = r.choice([(13, 14, 15, 84), (5, 5, 6, 12), (5, 12, 13, 30), (7, 15, 20, 42), (9, 10, 17, 36), (10, 13, 13, 60), (6, 8, 10, 24), (17, 25, 26, 204), (13, 20, 21, 126)])
    s = (a + b + c) // 2
    return mcq(r, f'একটি ত্রিভুজের বাহুগুলো {a} সেমি, {b} সেমি ও {c} সেমি হলে এর ক্ষেত্রফল কত?', f'{area} বর্গসেমি',
               [f'{a + b + c} বর্গসেমি', f'{area * 2} বর্গসেমি', f'{num(Fr(a * b, 2))} বর্গসেমি', f'{area + s} বর্গসেমি'],
               'হেরনের সূত্র: √{s(s−a)(s−b)(s−c)}', [f's = {s}', f'√({s}×{s - a}×{s - b}×{s - c}) = {area}'])


# ---------------------------------------------------------------- 17 Statistics
def dataset(r, n):
    return [r.randint(2, 60) for _ in range(n)]


@t('math-17', 'গড়')
def m17a(r):
    n = r.choice([4, 5, 6])
    xs = dataset(r, n - 1)
    rem = (-sum(xs)) % n
    xs.append(rem + n * r.randint(1, 8))
    m = sum(xs) // n
    return mcq(r, f'{", ".join(map(str, xs))} সংখ্যাগুলোর গাণিতিক গড় কত?', m, [sum(xs), m + 1, sorted(xs)[n // 2], m - 2],
               'গড় = সব সংখ্যার যোগফল ÷ সংখ্যা কয়টি', [f'যোগফল = {sum(xs)}', f'{sum(xs)} ÷ {n} = {m}'])


@t('math-17', 'মধ্যক (বিজোড়)')
def m17b(r):
    xs = r.sample(range(3, 80), r.choice([5, 7, 9]))
    s = sorted(xs)
    med = s[len(s) // 2]
    return mcq(r, f'{", ".join(map(str, xs))} উপাত্তগুলোর মধ্যক কত?', med, [xs[len(xs) // 2] if xs[len(xs) // 2] != med else s[0], round(sum(xs) / len(xs)), s[len(s) // 2 + 1], s[len(s) // 2 - 1]],
               'আগে মানের ক্রমে সাজাও, তারপর মাঝের পদ নাও।', [f'সাজানো: {", ".join(map(str, s))}', f'মধ্যক = {med}'])


@t('math-17', 'মধ্যক (জোড়)')
def m17c(r):
    xs = r.sample(range(2, 60), r.choice([4, 6, 8]))
    s = sorted(xs)
    k = len(s) // 2
    if (s[k - 1] + s[k]) % 2:
        raise Bad('half')
    med = (s[k - 1] + s[k]) // 2
    return mcq(r, f'{", ".join(map(str, xs))} উপাত্তগুলোর মধ্যক কত?', med, [s[k - 1], s[k], round(sum(xs) / len(xs)) if round(sum(xs) / len(xs)) != med else med + 3, xs[k]],
               'জোড় সংখ্যক পদ হলে মাঝের দুটি পদের গড়ই মধ্যক।', [f'সাজানো: {", ".join(map(str, s))}', f'({s[k - 1]} + {s[k]}) ÷ 2 = {med}'])


@t('math-17', 'প্রচুরক')
def m17d(r):
    vals = r.sample(range(1, 30), 4)
    mode = vals[0]
    xs = [mode, mode, mode] + [vals[1], vals[1]] + vals[2:]
    r.shuffle(xs)
    return mcq(r, f'{", ".join(map(str, xs))} উপাত্তগুলোর প্রচুরক কত?', mode, [vals[1], vals[2], vals[3], max(xs) + 1],
               'যে মান সবচেয়ে বেশিবার আসে সেটি প্রচুরক।', [f'{mode} এসেছে 3 বার'])


@t('math-17', 'শ্রেণি মধ্যবিন্দু')
def m17e(r):
    w = r.choice([5, 10, 20])
    lo = r.randint(1, 9) * w
    hi = lo + w - (0 if r.random() < .5 else 1)
    mid = Fr(lo + hi, 2)
    return mcq(r, f'{lo} − {hi} শ্রেণির মধ্যবিন্দু কত?', num(mid), [str(hi - lo), str(lo + hi), num(mid + w), str(lo)],
               'মধ্যবিন্দু = (নিম্নসীমা + উচ্চসীমা) ÷ 2', [f'({lo} + {hi}) ÷ 2 = {num(mid)}'])


@t('math-17', 'পরিসর')
def m17f(r):
    xs = r.sample(range(5, 99), 6)
    return mcq(r, f'{", ".join(map(str, xs))} উপাত্তগুলোর পরিসর কত?', max(xs) - min(xs) + 1, [max(xs) - min(xs), max(xs), max(xs) + min(xs), max(xs) - min(xs) + 2],
               'পরিসর = (সর্বোচ্চ মান − সর্বনিম্ন মান) + 1 (NCTB নিয়ম)', [f'({max(xs)} − {min(xs)}) + 1 = {max(xs) - min(xs) + 1}'])


@t('math-17', 'শ্রেণি সংখ্যা')
def m17g(r):
    lo, w = r.randint(10, 40), r.choice([5, 10])
    rng = r.randint(25, 70)
    hi = lo + rng - 1
    k = math.ceil(rng / w)
    return mcq(r, f'কোনো উপাত্তের সর্বনিম্ন মান {lo} ও সর্বোচ্চ মান {hi}। শ্রেণিব্যবধান {w} হলে শ্রেণি সংখ্যা কত?', k, [k + 1, k - 1, rng // w + 2 if rng // w + 2 != k + 1 else k + 2, rng],
               'শ্রেণি সংখ্যা = পরিসর ÷ শ্রেণিব্যবধান (পরের পূর্ণসংখ্যা)', [f'পরিসর = ({hi} − {lo}) + 1 = {rng}', f'{rng} ÷ {w} ≈ {num(rng / w)} → {k}'])
