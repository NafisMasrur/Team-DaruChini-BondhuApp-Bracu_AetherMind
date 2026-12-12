"""Physics (class 9-10 NCTB) MCQ templates. Every answer is computed from the drawn numbers (g = 9.8 m/s²)."""
import math
from fractions import Fraction as Fr

from .core import Bad, F, mcq, num, sci

T = {}
G = 9.8


def t(ch, qtype):
    def deco(fn):
        fn.qtype = qtype
        T.setdefault(ch, []).append(fn)
        return fn
    return deco


def u(v, unit, dp=2):
    return f'{num(v, dp)} {unit}'


# ---------------------------------------------------------------- 1 Physical quantities and measurement
PREFIX = [('কিলো', 'k', 3), ('মেগা', 'M', 6), ('গিগা', 'G', 9), ('মিলি', 'm', -3), ('মাইক্রো', 'μ', -6), ('ন্যানো', 'n', -9), ('সেন্টি', 'c', -2)]


@t('physics-1', 'উপসর্গ রূপান্তর')
def p1a(r):
    name, sym, e = r.choice(PREFIX)
    base, bname = r.choice([('m', 'মিটার'), ('g', 'গ্রাম'), ('s', 'সেকেন্ড'), ('Hz', 'হার্জ'), ('W', 'ওয়াট')])
    if sym == 'c' and base != 'm':
        raise Bad('cm only')
    x = r.choice([2, 3, 4, 5, 7, 8, 12, 25])
    val = x * 10 ** e
    return mcq(r, f'{x} {sym}{base} সমান কত {base}?', f'{sci(val)} {base}', [f'{sci(x * 10 ** (-e))} {base}', f'{sci(x * 10 ** (e + 1))} {base}', f'{sci(x * 10 ** (e - 1))} {base}', f'{sci(x * 10 ** (e + 3))} {base}'],
               f'{name} ({sym}) = 10{str(e).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))}', [f'{x} × 10^{e} = {sci(val)} {base}'])


@t('physics-1', 'ভার্নিয়ার ধ্রুবক')
def p1b(r):
    s = r.choice([1, 0.5])
    n = r.choice([10, 20, 25, 50])
    vc = s / n
    return mcq(r, f'একটি ভার্নিয়ার স্কেলে প্রধান স্কেলের ক্ষুদ্রতম এক ভাগ {num(s)} mm এবং ভার্নিয়ার স্কেলের ভাগসংখ্যা {n}। ভার্নিয়ার ধ্রুবক কত?', u(vc, 'mm', 3),
               [u(s * n, 'mm'), u(vc * 10, 'mm', 3), u(n / s / 100, 'mm', 3), u(vc / 10, 'mm', 4)],
               'ভার্নিয়ার ধ্রুবক = প্রধান স্কেলের ক্ষুদ্রতম ভাগ ÷ ভার্নিয়ার ভাগসংখ্যা', [f'{num(s)} ÷ {n} = {num(vc, 3)} mm'])


@t('physics-1', 'ভার্নিয়ার পাঠ')
def p1c(r):
    msr = r.randint(10, 80)
    v = r.randint(1, 9)
    vc = 0.1
    rd = msr + v * vc
    return mcq(r, f'ভার্নিয়ার স্লাইড ক্যালিপার্সে প্রধান স্কেল পাঠ {msr} mm, ভার্নিয়ার সমপাতন {v} এবং ভার্নিয়ার ধ্রুবক 0.1 mm। দৈর্ঘ্য কত?', u(rd, 'mm'),
               [u(msr + v, 'mm'), u(msr + v * 0.01, 'mm'), u(msr * 0.1 + v, 'mm'), u(msr - v * vc, 'mm')],
               'পাঠ = প্রধান স্কেল পাঠ + ভার্নিয়ার সমপাতন × ভার্নিয়ার ধ্রুবক', [f'{msr} + {v} × 0.1 = {num(rd)} mm'])


@t('physics-1', 'স্ক্রু গজের লঘিষ্ঠ গণন')
def p1d(r):
    p = r.choice([0.5, 1])
    n = r.choice([50, 100])
    lc = p / n
    return mcq(r, f'একটি স্ক্রু গজের পিচ {num(p)} mm এবং বৃত্তাকার স্কেলের ভাগসংখ্যা {n}। লঘিষ্ঠ গণন কত?', u(lc, 'mm', 3),
               [u(p * n, 'mm'), u(lc * 10, 'mm', 3), u(lc / 10, 'mm', 4), u(n / p / 1000, 'mm', 3) if abs(n / p / 1000 - lc) > 1e-9 else u(lc * 5, 'mm', 3)],
               'লঘিষ্ঠ গণন = পিচ ÷ বৃত্তাকার স্কেলের ভাগসংখ্যা', [f'{num(p)} ÷ {n} = {num(lc, 3)} mm'])


@t('physics-1', 'স্ক্রু গজ পাঠ')
def p1e(r):
    l = r.randint(2, 12)
    c = r.randint(5, 95)
    lc = 0.01
    rd = l + c * lc
    return mcq(r, f'স্ক্রু গজে রৈখিক স্কেল পাঠ {l} mm, বৃত্তাকার স্কেল পাঠ {c} এবং লঘিষ্ঠ গণন 0.01 mm। ব্যাস কত?', u(rd, 'mm'),
               [u(l + c * 0.1, 'mm'), u(l + c, 'mm'), u(l * 0.01 + c, 'mm'), u(rd + 0.5, 'mm')],
               'পাঠ = রৈখিক স্কেল পাঠ + বৃত্তাকার স্কেল পাঠ × লঘিষ্ঠ গণন', [f'{l} + {c} × 0.01 = {num(rd)} mm'])


FUND = ['দৈর্ঘ্য', 'ভর', 'সময়', 'তাপমাত্রা', 'তড়িৎ প্রবাহ', 'দীপন তীব্রতা', 'পদার্থের পরিমাণ']
DERIVED = ['বেগ', 'বল', 'ক্ষেত্রফল', 'ঘনত্ব', 'চাপ', 'কাজ', 'ত্বরণ', 'আয়তন', 'ক্ষমতা']


@t('physics-1', 'মৌলিক রাশি চেনা')
def p1f(r):
    c = r.choice(FUND)
    return mcq(r, 'নিচের কোনটি মৌলিক রাশি?', c, r.sample(DERIVED, 4), 'মৌলিক রাশি সাতটি: দৈর্ঘ্য, ভর, সময়, তাপমাত্রা, তড়িৎ প্রবাহ, দীপন তীব্রতা, পদার্থের পরিমাণ।', src='fact')


UNITS = [('বল', 'N (নিউটন)'), ('চাপ', 'Pa (প্যাসকেল)'), ('কাজ', 'J (জুল)'), ('ক্ষমতা', 'W (ওয়াট)'), ('কম্পাঙ্ক', 'Hz (হার্জ)'), ('আধান', 'C (কুলম্ব)'),
         ('তড়িৎ প্রবাহ', 'A (অ্যাম্পিয়ার)'), ('তাপমাত্রা', 'K (কেলভিন)'), ('পদার্থের পরিমাণ', 'mol (মোল)'), ('দীপন তীব্রতা', 'cd (ক্যান্ডেলা)'), ('রোধ', 'Ω (ওহম)'), ('বিভব পার্থক্য', 'V (ভোল্ট)')]


@t('physics-1', 'SI একক')
def p1g(r):
    q, unit = r.choice(UNITS)
    return mcq(r, f'{q}-এর SI একক কোনটি?', unit, [x[1] for x in r.sample(UNITS, 5) if x[0] != q], 'SI এককের সারণি দেখো।', src='fact')


# ---------------------------------------------------------------- 2 Motion
@t('physics-2', 'শেষ বেগ v = u + at')
def p2a(r):
    uu, a, tt = r.randint(0, 20), r.randint(1, 6), r.randint(2, 12)
    v = uu + a * tt
    return mcq(r, f'একটি গাড়ির আদিবেগ {uu} m/s এবং সমত্বরণ {a} m/s²। {tt} s পরে এর বেগ কত?', u(v, 'm/s'), [u(a * tt, 'm/s') if uu else u(v + a, 'm/s'), u(uu + a + tt, 'm/s'), u(uu * a * tt, 'm/s') if uu else u(2 * v, 'm/s'), u(v - uu // 2 + 3, 'm/s')],
               'v = u + at', [f'v = {uu} + {a} × {tt} = {v} m/s'])


@t('physics-2', 'অতিক্রান্ত দূরত্ব s = ut + ½at²')
def p2b(r):
    uu, a, tt = r.randint(0, 15), r.randint(1, 6), r.choice([2, 4, 6, 8, 10])
    s = uu * tt + a * tt * tt // 2
    start = 'স্থির অবস্থা থেকে' if uu == 0 else f'{uu} m/s আদিবেগ নিয়ে'
    return mcq(r, f'একটি বস্তু {start} {a} m/s² সমত্বরণে চলছে। {tt} s-এ এটি কত দূরত্ব অতিক্রম করবে?', u(s, 'm'),
               [u(uu * tt + a * tt * tt, 'm'), u(uu * tt + a * tt // 2, 'm'), u(a * tt * tt // 2, 'm') if uu else u(s * 2, 'm'), u(s + a * tt, 'm')],
               's = ut + ½at²', [f's = {uu}×{tt} + ½×{a}×{tt}² = {s} m'])


@t('physics-2', 'v² = u² + 2as')
def p2c(r):
    uu, a = r.randint(0, 10), r.choice([1, 2, 3, 4, 5])
    v = r.randint(uu + 2, uu + 20)
    if (v * v - uu * uu) % (2 * a):
        raise Bad('frac')
    s = (v * v - uu * uu) // (2 * a)
    return mcq(r, f'একটি বস্তু {uu} m/s থেকে {a} m/s² সমত্বরণে চলে {v} m/s বেগ পায়। এই সময়ে কত দূরত্ব অতিক্রম করে?', u(s, 'm'),
               [u((v * v - uu * uu) // a, 'm'), u((v - uu) // (2 * a) if (v - uu) // (2 * a) else s + 7, 'm'), u((v * v + uu * uu) // (2 * a), 'm') if uu else u(s + 10, 'm'), u(v * v // 2, 'm')],
               'v² = u² + 2as', [f's = ({v}² − {uu}²) ÷ (2 × {a}) = {s} m'])


@t('physics-2', 'গড় দ্রুতি')
def p2d(r):
    sp, tt = r.randint(2, 30), r.randint(2, 20)
    d = sp * tt
    return mcq(r, f'একজন সাইকেল আরোহী {tt} s-এ {d} m দূরত্ব অতিক্রম করে। গড় দ্রুতি কত?', u(sp, 'm/s'), [u(d * tt, 'm/s'), u(tt / d, 'm/s', 3) if tt / d >= 0.01 else u(sp + 5, 'm/s'), u(d + tt, 'm/s'), u(sp * 2, 'm/s')],
               'দ্রুতি = দূরত্ব ÷ সময়', [f'{d} ÷ {tt} = {sp} m/s'])


@t('physics-2', 'ত্বরণ নির্ণয়')
def p2e(r):
    uu, a, tt = r.randint(0, 20), r.randint(1, 8), r.randint(2, 10)
    v = uu + a * tt
    return mcq(r, f'একটি বস্তুর বেগ {tt} s-এ {uu} m/s থেকে বেড়ে {v} m/s হয়। ত্বরণ কত?', u(a, 'm/s²'), [u(Fr(v, tt), 'm/s²') if v % tt == 0 and v // tt != a else u(a + 2, 'm/s²'), u((v - uu) * tt, 'm/s²'), u(v - uu, 'm/s²'), u(a * 2 + 1, 'm/s²')],
               'a = (v − u) ÷ t', [f'a = ({v} − {uu}) ÷ {tt} = {a} m/s²'])


@t('physics-2', 'মুক্তভাবে পড়ন্ত বস্তুর বেগ')
def p2f(r):
    tt = r.randint(1, 8)
    v = G * tt
    return mcq(r, f'স্থির অবস্থা থেকে মুক্তভাবে পড়ন্ত একটি বস্তুর {tt} s পরে বেগ কত? (g = 9.8 m/s²)', u(v, 'm/s'), [u(G * tt * tt / 2, 'm/s') if tt != 2 else u(G * 3, 'm/s'), u(G / tt, 'm/s'), u(G * tt * tt, 'm/s') if tt != 1 else u(G * 2, 'm/s'), u(v + G, 'm/s') if tt != 1 else u(v / 2, 'm/s')],
               'v = gt', [f'v = 9.8 × {tt} = {num(v)} m/s'])


@t('physics-2', 'বেগ একক রূপান্তর')
def p2g(r):
    k = r.choice([18, 36, 54, 72, 90, 108, 126, 144])
    return mcq(r, f'{k} km/h বেগ কত m/s?', u(k * 5 // 18, 'm/s'), [u(k * 18 // 5, 'm/s'), u(k / 3.6 * 2, 'm/s'), u(k / 6, 'm/s'), u(k // 10, 'm/s')],
               '1 km/h = 1000 m ÷ 3600 s = 5/18 m/s', [f'{k} × 5/18 = {k * 5 // 18} m/s'])


# ---------------------------------------------------------------- 3 Force
@t('physics-3', 'F = ma')
def p3a(r):
    m, a = r.randint(2, 50), r.randint(1, 10)
    return mcq(r, f'{m} kg ভরের একটি বস্তুতে {a} m/s² ত্বরণ সৃষ্টি করতে কত বল লাগবে?', u(m * a, 'N'), [u(m + a, 'N'), u(Fr(m, a), 'N', 2) if m % a == 0 and m // a != m * a else u(m * a * 2, 'N'), u(m * G, 'N'), u(m * a + 10, 'N')],
               'F = ma', [f'F = {m} × {a} = {m * a} N'])


@t('physics-3', 'ভরবেগ p = mv')
def p3b(r):
    m, v = r.randint(1, 60), r.randint(2, 30)
    return mcq(r, f'{m} kg ভরের একটি বস্তু {v} m/s বেগে চলছে। এর ভরবেগ কত?', u(m * v, 'kg m/s'), [u(m + v, 'kg m/s'), u(m * v * v // 2, 'kg m/s'), u(m * v * 2, 'kg m/s'), u(m * v + v, 'kg m/s')],
               'ভরবেগ = ভর × বেগ', [f'p = {m} × {v} = {m * v} kg m/s'])


@t('physics-3', 'ত্বরণ a = F/m')
def p3c(r):
    m, a = r.randint(2, 40), r.randint(1, 12)
    F_ = m * a
    return mcq(r, f'{m} kg ভরের বস্তুর ওপর {F_} N বল প্রয়োগ করলে ত্বরণ কত হবে?', u(a, 'm/s²'), [u(F_ * m, 'm/s²'), u(F_ + m, 'm/s²'), u(F_ - m, 'm/s²') if F_ - m not in (a, 0) else u(a + 3, 'm/s²'), u(a * 2, 'm/s²')],
               'a = F ÷ m', [f'a = {F_} ÷ {m} = {a} m/s²'])


@t('physics-3', 'ভরবেগের পরিবর্তন')
def p3d(r):
    m, v1, v2 = r.randint(1, 20), r.randint(2, 10), r.randint(11, 30)
    d = m * (v2 - v1)
    return mcq(r, f'{m} kg ভরের একটি বস্তুর বেগ {v1} m/s থেকে {v2} m/s হলে ভরবেগের পরিবর্তন কত?', u(d, 'kg m/s'), [u(m * (v1 + v2), 'kg m/s'), u(m * v2, 'kg m/s'), u(v2 - v1, 'kg m/s'), u(d * 2, 'kg m/s')],
               'Δp = m(v − u)', [f'{m} × ({v2} − {v1}) = {d} kg m/s'])


@t('physics-3', 'বল ও সময় থেকে বেগ')
def p3e(r):
    m, F_, tt = r.randint(2, 20), r.randint(5, 60), r.randint(2, 10)
    if (F_ * tt) % m:
        raise Bad('frac')
    v = F_ * tt // m
    return mcq(r, f'স্থির অবস্থায় থাকা {m} kg ভরের বস্তুর ওপর {F_} N বল {tt} s ধরে ক্রিয়া করলে বস্তুটির বেগ কত হবে?', u(v, 'm/s'), [u(F_ * tt, 'm/s'), u(F_ // m if F_ // m != v else v + 4, 'm/s'), u(F_ * m // tt if F_ * m // tt != v else v * 2, 'm/s'), u(v + tt, 'm/s')],
               'বলের ঘাত = ভরবেগের পরিবর্তন: Ft = mv', [f'v = {F_} × {tt} ÷ {m} = {v} m/s'])


@t('physics-3', 'নিট বল (ঘর্ষণ)')
def p3f(r):
    m, a, f = r.randint(2, 20), r.randint(1, 6), r.randint(2, 30)
    F_ = m * a + f
    return mcq(r, f'{m} kg ভরের একটি বাক্সকে {F_} N বলে টানা হলো। ঘর্ষণ বল {f} N হলে বাক্সের ত্বরণ কত?', u(a, 'm/s²'), [u(Fr(F_, m), 'm/s²') if F_ % m == 0 else u(F_ / m, 'm/s²'), u(Fr(F_ + f, m), 'm/s²') if (F_ + f) % m == 0 else u((F_ + f) / m, 'm/s²'), u(a * 2 + 1, 'm/s²'), u(F_ - f, 'm/s²')],
               'নিট বল = প্রযুক্ত বল − ঘর্ষণ বল; a = নিট বল ÷ m', [f'নিট বল = {F_} − {f} = {m * a} N', f'a = {m * a} ÷ {m} = {a} m/s²'])


@t('physics-3', 'ওজন W = mg')
def p3g(r):
    m = r.randint(2, 80)
    return mcq(r, f'{m} kg ভরের একটি বস্তুর পৃথিবীপৃষ্ঠে ওজন কত? (g = 9.8 m/s²)', u(m * G, 'N'), [u(m, 'N'), u(m / G, 'N'), u(m * 10 * 2, 'N'), u(m * G / 6, 'N')],
               'ওজন = ভর × অভিকর্ষজ ত্বরণ', [f'W = {m} × 9.8 = {num(m * G)} N'])


# ---------------------------------------------------------------- 4 Work, power and energy
@t('physics-4', 'কাজ W = Fs')
def p4a(r):
    F_, s = r.randint(5, 100), r.randint(2, 30)
    return mcq(r, f'একটি বস্তুর ওপর {F_} N বল প্রয়োগ করায় বস্তুটি বলের দিকে {s} m সরে গেল। কাজের পরিমাণ কত?', u(F_ * s, 'J'), [u(F_ + s, 'J'), u(Fr(F_, s), 'J') if F_ % s == 0 and F_ // s != F_ * s else u(F_ * s * 2, 'J'), u(F_ * s // 2 if F_ * s % 2 == 0 else F_ * s + 5, 'J'), u(F_ * s + F_, 'J')],
               'কাজ = বল × বলের দিকে সরণ', [f'W = {F_} × {s} = {F_ * s} J'])


@t('physics-4', 'বিভব শক্তি mgh')
def p4b(r):
    m, h = r.randint(1, 30), r.randint(2, 50)
    return mcq(r, f'{m} kg ভরের একটি বস্তুকে {h} m উচ্চতায় তোলা হলো। বিভব শক্তি কত? (g = 9.8 m/s²)', u(m * G * h, 'J'), [u(m * h, 'J'), u(m * G * h / 2, 'J'), u(m * G + h, 'J'), u(m * h * 10 * 2, 'J')],
               'Eₚ = mgh', [f'{m} × 9.8 × {h} = {num(m * G * h)} J'])


@t('physics-4', 'গতি শক্তি ½mv²')
def p4c(r):
    m, v = r.randint(1, 40), r.randint(2, 20)
    k = Fr(m * v * v, 2)
    return mcq(r, f'{m} kg ভরের একটি বস্তু {v} m/s বেগে চলছে। এর গতিশক্তি কত?', u(k, 'J'), [u(m * v * v, 'J'), u(m * v, 'J') if m * v != k else u(k * 4, 'J'), u(Fr(m * v, 2), 'J') if Fr(m * v, 2) != k else u(k + 10, 'J'), u(k * 2 + m, 'J')],
               'Eₖ = ½mv²', [f'½ × {m} × {v}² = {num(k)} J'])


@t('physics-4', 'ক্ষমতা P = W/t')
def p4d(r):
    P, tt = r.randint(5, 200), r.randint(2, 20)
    W_ = P * tt
    return mcq(r, f'একটি মোটর {tt} s-এ {W_} J কাজ করে। মোটরটির ক্ষমতা কত?', u(P, 'W'), [u(W_ * tt, 'W'), u(W_ + tt, 'W'), u(W_ - tt, 'W'), u(P * 2, 'W')],
               'ক্ষমতা = কাজ ÷ সময়', [f'P = {W_} ÷ {tt} = {P} W'])


@t('physics-4', 'কর্মদক্ষতা')
def p4e(r):
    inp = r.choice([200, 250, 400, 500, 800, 1000, 1200, 2000])
    eff = r.choice([40, 50, 60, 75, 80, 90])
    out = inp * eff // 100
    return mcq(r, f'একটি যন্ত্রে {inp} J শক্তি দেওয়া হলে এটি {out} J কার্যকর কাজ করে। কর্মদক্ষতা কত?', f'{eff}%', [f'{100 - eff}%' if eff != 50 else '25%', f'{round(inp / out * 100)}%', f'{eff // 2}%', f'{min(eff + 15, 99)}%'],
               'কর্মদক্ষতা = (লভ্য কার্যকর শক্তি ÷ মোট প্রদত্ত শক্তি) × 100%', [f'({out} ÷ {inp}) × 100% = {eff}%'])


@t('physics-4', 'বেগ দ্বিগুণে গতিশক্তি')
def p4f(r):
    k = r.choice([2, 3, 4])
    word = {2: 'দ্বিগুণ', 3: 'তিনগুণ', 4: 'চারগুণ'}[k]
    return mcq(r, f'একটি বস্তুর বেগ {word} করা হলে এর গতিশক্তি কত গুণ হবে?', f'{k * k} গুণ', [f'{k} গুণ', f'{k ** 3} গুণ', f'{k * 2 + 1} গুণ' if k * 2 + 1 != k * k else f'{k + 1} গুণ', '1 গুণ'],
               'Eₖ ∝ v²', [f'নতুন Eₖ = ({k})² × পুরাতন Eₖ = {k * k} গুণ'])


@t('physics-4', 'উচ্চতা থেকে পতনের বেগ')
def p4g(r):
    h = r.choice([5, 10, 20, 40, 45, 80])
    v = math.sqrt(2 * G * h)
    return mcq(r, f'{h} m উচ্চতা থেকে একটি বস্তু ছেড়ে দিলে ভূমি স্পর্শের ঠিক আগে এর বেগ কত হবে? (g = 9.8 m/s²)', u(v, 'm/s'), [u(G * h, 'm/s'), u(math.sqrt(G * h), 'm/s'), u(2 * G * h, 'm/s'), u(v * 2, 'm/s')],
               'mgh = ½mv², তাই v = √(2gh)', [f'v = √(2 × 9.8 × {h}) = {num(v)} m/s'])


# ---------------------------------------------------------------- 5 State of matter and pressure
@t('physics-5', 'চাপ P = F/A')
def p5a(r):
    A = r.choice([0.5, 1, 2, 4, 5, 0.25])
    P = r.randint(2, 40) * 10
    F_ = P * A
    return mcq(r, f'{num(A)} m² ক্ষেত্রফলের তলে লম্বভাবে {num(F_)} N বল প্রয়োগ করলে চাপ কত?', u(P, 'Pa'), [u(F_ * A, 'Pa'), u(F_ + A, 'Pa'), u(P * 2, 'Pa'), u(P / 2, 'Pa')],
               'চাপ = বল ÷ ক্ষেত্রফল', [f'P = {num(F_)} ÷ {num(A)} = {num(P)} Pa'])


@t('physics-5', 'তরলের চাপ hρg')
def p5b(r):
    h = r.randint(1, 20)
    rho, name = r.choice([(1000, 'পানি'), (13600, 'পারদ'), (800, 'কেরোসিন')])
    if name == 'পারদ':
        h = r.choice([0.1, 0.2, 0.5, 0.76])
    P = h * rho * G
    return mcq(r, f'{name}-এর (ঘনত্ব {rho} kg/m³) {num(h)} m গভীরতায় তরলের চাপ কত? (g = 9.8 m/s²)', u(P, 'Pa'), [u(h * rho, 'Pa'), u(P / 2, 'Pa'), u(h * G, 'Pa'), u(P * 10, 'Pa')],
               'P = hρg', [f'{num(h)} × {rho} × 9.8 = {num(P)} Pa'])


@t('physics-5', 'ঘনত্ব ρ = m/V')
def p5c(r):
    rho = r.choice([500, 800, 1000, 2700, 7800, 8900, 11300])
    V = r.choice([0.001, 0.002, 0.005, 0.01, 0.02, 0.5, 2])
    m = rho * V
    return mcq(r, f'একটি বস্তুর ভর {num(m, 3)} kg এবং আয়তন {num(V, 3)} m³। এর ঘনত্ব কত?', u(rho, 'kg/m³'), [u(m * V, 'kg/m³', 5) if m * V >= 0.01 else u(rho * 2, 'kg/m³'), u(rho / 10, 'kg/m³'), u(rho * 10, 'kg/m³'), u(rho + 100, 'kg/m³') if rho >= 1000 else u(rho * 3, 'kg/m³')],
               'ঘনত্ব = ভর ÷ আয়তন', [f'{num(m, 3)} ÷ {num(V, 3)} = {rho} kg/m³'])


@t('physics-5', 'প্লবতা')
def p5d(r):
    V = r.choice([0.001, 0.002, 0.005, 0.01, 0.02, 0.05])
    Fb = V * 1000 * G
    return mcq(r, f'{num(V, 3)} m³ আয়তনের একটি বস্তু সম্পূর্ণভাবে পানিতে ডোবানো হলো। প্লবতা কত? (পানির ঘনত্ব 1000 kg/m³, g = 9.8 m/s²)', u(Fb, 'N'),
               [u(V * 1000, 'N'), u(Fb * 10, 'N'), u(Fb / 2, 'N'), u(V * G, 'N', 4) if V * G >= 0.01 else u(Fb * 3, 'N')],
               'প্লবতা = অপসারিত তরলের ওজন = Vρg', [f'{num(V, 3)} × 1000 × 9.8 = {num(Fb)} N'])


@t('physics-5', 'ভর থেকে আয়তন')
def p5e(r):
    rho, name = r.choice([(2700, 'অ্যালুমিনিয়াম'), (7800, 'লোহা'), (8900, 'তামা'), (1000, 'পানি'), (19300, 'সোনা')])
    V = r.choice([0.001, 0.002, 0.004, 0.005, 0.01])
    m = rho * V
    return mcq(r, f'{num(m, 2)} kg {name}-এর আয়তন কত? ({name}-এর ঘনত্ব {rho} kg/m³)', u(V, 'm³', 3), [u(m * rho, 'm³'), u(V * 10, 'm³', 3), u(V / 10, 'm³', 4), u(V * 2, 'm³', 3)],
               'আয়তন = ভর ÷ ঘনত্ব', [f'{num(m)} ÷ {rho} = {num(V, 3)} m³'])


@t('physics-5', 'চাপের পরিবর্তন')
def p5f(r):
    k = r.choice([2, 3, 4])
    word = {2: 'অর্ধেক', 3: 'এক-তৃতীয়াংশ', 4: 'এক-চতুর্থাংশ'}[k]
    return mcq(r, f'বল একই রেখে তলের ক্ষেত্রফল {word} করলে চাপ কত গুণ হবে?', f'{k} গুণ', [f'1/{k} গুণ', f'{k * k} গুণ', '1 গুণ', f'{k + 2} গুণ' if k + 2 != k * k else f'{k + 3} গুণ'],
               'P = F/A, তাই A কমলে P বাড়ে।', [f'নতুন চাপ = F ÷ (A/{k}) = {k}P'])


# ---------------------------------------------------------------- 6 Effect of heat on matter
@t('physics-6', 'তাপ Q = mcΔT')
def p6a(r):
    m = r.choice([0.5, 1, 2, 3, 5])
    dT = r.randint(5, 60)
    c, name = r.choice([(4200, 'পানি'), (900, 'অ্যালুমিনিয়াম'), (400, 'তামা'), (460, 'লোহা')])
    Q = m * c * dT
    return mcq(r, f'{num(m)} kg {name}-এর তাপমাত্রা {dT} K বাড়াতে কত তাপ লাগবে? ({name}-এর আপেক্ষিক তাপ {c} J kg⁻¹ K⁻¹)', u(Q, 'J'),
               [u(m * c, 'J'), u(c * dT, 'J') if m != 1 else u(Q * 2, 'J'), u(Q / 2, 'J'), u(Q * 10, 'J')],
               'Q = mcΔT', [f'Q = {num(m)} × {c} × {dT} = {num(Q)} J'])


@t('physics-6', 'সেলসিয়াস থেকে কেলভিন')
def p6b(r):
    C = r.randint(-40, 150)
    return mcq(r, f'{C} °C তাপমাত্রা কেলভিন স্কেলে কত?', u(C + 273, 'K'), [u(C - 273, 'K'), u(C * 9 / 5 + 32, 'K'), u(C + 373, 'K'), u(273 - C, 'K') if C else u(0, 'K')],
               'K = °C + 273', [f'{C} + 273 = {C + 273} K'])


@t('physics-6', 'সেলসিয়াস থেকে ফারেনহাইট')
def p6c(r):
    C = r.choice(range(-40, 121, 5))
    Fv = C * 9 // 5 + 32
    if C == -40:
        raise Bad('same')
    return mcq(r, f'{C} °C তাপমাত্রা ফারেনহাইট স্কেলে কত?', f'{Fv} °F', [f'{C + 32} °F', f'{C * 5 // 9 + 32} °F', f'{C + 273} °F', f'{Fv + 18} °F'],
               'F = (9/5)C + 32', [f'(9/5) × {C} + 32 = {Fv} °F'])


@t('physics-6', 'ফারেনহাইট থেকে সেলসিয়াস')
def p6d(r):
    C = r.choice(range(-30, 121, 5))
    Fv = C * 9 // 5 + 32
    return mcq(r, f'{Fv} °F তাপমাত্রা সেলসিয়াস স্কেলে কত?', f'{C} °C', [f'{Fv - 32} °C', f'{Fv * 5 // 9} °C', f'{C + 10} °C', f'{Fv - 273} °C'],
               'C = (5/9)(F − 32)', [f'(5/9) × ({Fv} − 32) = {C} °C'])


@t('physics-6', 'দৈর্ঘ্য প্রসারণ')
def p6e(r):
    alpha, name = r.choice([(12e-6, 'লোহা'), (17e-6, 'তামা'), (23e-6, 'অ্যালুমিনিয়াম')])
    L = r.choice([1, 2, 5, 10, 20])
    dT = r.choice([10, 20, 50, 100])
    dL = alpha * L * dT
    return mcq(r, f'{L} m লম্বা একটি {name}-এর দণ্ডের তাপমাত্রা {dT} K বাড়ানো হলো। দৈর্ঘ্য কতটুকু বাড়বে? (α = {sci(alpha)} K⁻¹)', f'{sci(dL)} m',
               [f'{sci(alpha * dT)} m', f'{sci(dL * 10)} m', f'{sci(dL / 10)} m', f'{sci(alpha * L)} m'],
               'ΔL = αLΔT', [f'{sci(alpha)} × {L} × {dT} = {sci(dL)} m'])


@t('physics-6', 'সুপ্ত তাপ')
def p6f(r):
    m = r.choice([0.1, 0.2, 0.5, 1, 2])
    L = 336000
    return mcq(r, f'0 °C তাপমাত্রার {num(m)} kg বরফকে 0 °C তাপমাত্রার পানিতে পরিণত করতে কত তাপ লাগবে? (বরফ গলনের আপেক্ষিক সুপ্ত তাপ 336000 J/kg)', u(m * L, 'J'),
               [u(m * 4200, 'J'), u(m * L * 2, 'J'), u(L / m, 'J'), u(m * 2260000, 'J')],
               'Q = mL', [f'{num(m)} × 336000 = {num(m * L)} J'])


@t('physics-6', 'আপেক্ষিক তাপ নির্ণয়')
def p6g(r):
    c = r.choice([400, 460, 900, 2100, 4200])
    m, dT = r.choice([1, 2, 5]), r.choice([10, 20, 25])
    Q = m * c * dT
    return mcq(r, f'{m} kg একটি পদার্থের তাপমাত্রা {dT} K বাড়াতে {Q} J তাপ লাগে। এর আপেক্ষিক তাপ কত?', u(c, 'J kg⁻¹ K⁻¹'), [u(Q / m, 'J kg⁻¹ K⁻¹'), u(Q / dT, 'J kg⁻¹ K⁻¹') if m != 1 else u(c * 2, 'J kg⁻¹ K⁻¹'), u(c * 10, 'J kg⁻¹ K⁻¹'), u(c / 2, 'J kg⁻¹ K⁻¹')],
               'c = Q ÷ (mΔT)', [f'{Q} ÷ ({m} × {dT}) = {c}'])


# ---------------------------------------------------------------- 7 Waves and sound
@t('physics-7', 'তরঙ্গবেগ v = fλ')
def p7a(r):
    f, lam = r.choice([50, 100, 200, 256, 330, 500, 512]), r.choice([0.5, 0.65, 1, 1.3, 2, 0.25])
    v = f * lam
    return mcq(r, f'একটি তরঙ্গের কম্পাঙ্ক {f} Hz এবং তরঙ্গদৈর্ঘ্য {num(lam)} m। তরঙ্গবেগ কত?', u(v, 'm/s'), [u(f / lam, 'm/s'), u(lam / f, 'm/s', 4) if lam / f >= 0.01 else u(v * 2, 'm/s'), u(f + lam, 'm/s'), u(v * 2, 'm/s')],
               'v = fλ', [f'{f} × {num(lam)} = {num(v)} m/s'])


@t('physics-7', 'তরঙ্গদৈর্ঘ্য λ = v/f')
def p7b(r):
    v = r.choice([330, 332, 340, 350])
    f = r.choice([110, 166, 170, 175, 200, 250, 500, 680, 1000])
    lam = v / f
    return mcq(r, f'বাতাসে শব্দের বেগ {v} m/s। {f} Hz কম্পাঙ্কের শব্দের তরঙ্গদৈর্ঘ্য কত?', u(lam, 'm', 3), [u(v * f, 'm'), u(f / v, 'm', 3), u(lam * 2, 'm', 3), u(lam / 2, 'm', 3)],
               'λ = v ÷ f', [f'{v} ÷ {f} = {num(lam, 3)} m'])


@t('physics-7', 'পর্যায়কাল T = 1/f')
def p7c(r):
    f = r.choice([2, 4, 5, 10, 20, 25, 50, 100, 200, 250, 500])
    return mcq(r, f'একটি কম্পমান বস্তুর কম্পাঙ্ক {f} Hz হলে এর পর্যায়কাল কত?', u(1 / f, 's', 3), [u(f, 's'), u(2 / f, 's', 3), u(1 / f / 10, 's', 4) if 1 / f / 10 >= 0.0001 else u(f / 2, 's'), u(f / 100, 's', 3) if abs(f / 100 - 1 / f) > 1e-9 else u(3 / f, 's', 3)],
               'T = 1 ÷ f', [f'1 ÷ {f} = {num(1 / f, 3)} s'])


@t('physics-7', 'প্রতিধ্বনি থেকে দূরত্ব')
def p7d(r):
    v = r.choice([330, 332, 340])
    tt = r.choice([0.5, 1, 1.5, 2, 3, 4])
    d = v * tt / 2
    return mcq(r, f'একজন লোক একটি দেয়ালের সামনে শব্দ করে {num(tt)} s পর প্রতিধ্বনি শুনল। শব্দের বেগ {v} m/s হলে দেয়ালটি কত দূরে?', u(d, 'm'), [u(v * tt, 'm'), u(v / tt, 'm'), u(d / 2, 'm'), u(v * tt * 2, 'm')],
               'শব্দ যায় ও ফিরে আসে: 2d = vt', [f'd = {v} × {num(tt)} ÷ 2 = {num(d)} m'])


@t('physics-7', 'প্রতিধ্বনির ন্যূনতম দূরত্ব')
def p7e(r):
    v = r.choice([330, 332, 340, 344, 350])
    d = v * 0.1 / 2
    return mcq(r, f'শব্দের বেগ {v} m/s হলে প্রতিধ্বনি শোনার জন্য প্রতিফলকের ন্যূনতম দূরত্ব কত? (শ্রুতির স্থায়িত্বকাল 0.1 s)', u(d, 'm'), [u(v * 0.1, 'm'), u(d * 10, 'm'), u(v / 2, 'm'), u(d / 2, 'm')],
               'd = v × 0.1 ÷ 2', [f'{v} × 0.1 ÷ 2 = {num(d)} m'])


@t('physics-7', 'কম্পাঙ্ক নির্ণয়')
def p7f(r):
    f, tt = r.choice([2, 5, 10, 20, 50, 100]), r.choice([2, 4, 5, 10])
    n = f * tt
    return mcq(r, f'একটি সুরশলাকা {tt} s-এ {n} বার কাঁপে। এর কম্পাঙ্ক কত?', u(f, 'Hz'), [u(n * tt, 'Hz'), u(tt / n, 'Hz', 3) if tt / n >= 0.01 else u(f * 2, 'Hz'), u(n, 'Hz'), u(f * 2, 'Hz')],
               'কম্পাঙ্ক = কম্পনসংখ্যা ÷ সময়', [f'{n} ÷ {tt} = {f} Hz'])


@t('physics-7', 'শ্রাব্যতার সীমা')
def p7g(r):
    f = r.choice([5, 10, 15, 25000, 30000, 50000, 100, 1000, 5000, 15000])
    kind = 'শব্দেতর (ইনফ্রাসোনিক)' if f < 20 else ('শব্দোত্তর (আল্ট্রাসোনিক)' if f > 20000 else 'শ্রাব্য শব্দ')
    return mcq(r, f'{f} Hz কম্পাঙ্কের শব্দ কোন ধরনের?', kind, [k for k in ['শব্দেতর (ইনফ্রাসোনিক)', 'শব্দোত্তর (আল্ট্রাসোনিক)', 'শ্রাব্য শব্দ', 'আলোক তরঙ্গ'] if k != kind],
               'মানুষের শ্রাব্যতার সীমা 20 Hz থেকে 20000 Hz', [f'{f} Hz → {kind}'])


# ---------------------------------------------------------------- 8 Reflection of light
@t('physics-8', 'সমতল দর্পণে প্রতিবিম্ব')
def p8a(r):
    d = r.randint(2, 60)
    return mcq(r, f'একটি সমতল দর্পণ থেকে {d} cm দূরে একটি বস্তু রাখা হলো। বস্তু ও প্রতিবিম্বের মধ্যবর্তী দূরত্ব কত?', u(2 * d, 'cm'), [u(d, 'cm'), u(d / 2, 'cm'), u(4 * d, 'cm'), u(2 * d + 10, 'cm')],
               'সমতল দর্পণে প্রতিবিম্ব দর্পণের পেছনে সমান দূরত্বে গঠিত হয়।', [f'{d} + {d} = {2 * d} cm'])


def mirror_pair(r):
    while True:
        f = r.choice([5, 6, 8, 10, 12, 15, 20])
        uu = r.randint(f + 1, 6 * f)
        if (uu * f) % (uu - f) == 0:
            return f, uu, uu * f // (uu - f)


@t('physics-8', 'দর্পণের সূত্র')
def p8b(r):
    f, uu, v = mirror_pair(r)
    if v == uu:
        raise Bad('2f')
    return mcq(r, f'{f} cm ফোকাস দূরত্বের একটি অবতল দর্পণের সামনে {uu} cm দূরে বস্তু রাখলে প্রতিবিম্ব দর্পণ থেকে কত দূরে গঠিত হবে?', u(v, 'cm'),
               [u(uu - f, 'cm'), u(uu + f, 'cm'), u(uu, 'cm'), u(f * 2, 'cm') if f * 2 != v else u(v + 5, 'cm')],
               '1/u + 1/v = 1/f (বাস্তব ধনাত্মক রীতি)', [f'1/v = 1/{f} − 1/{uu}', f'v = {v} cm'])


@t('physics-8', 'ফোকাস দূরত্ব ও বক্রতার ব্যাসার্ধ')
def p8c(r):
    R = r.choice(range(10, 81, 2))
    if r.random() < .5:
        return mcq(r, f'একটি অবতল দর্পণের বক্রতার ব্যাসার্ধ {R} cm। এর ফোকাস দূরত্ব কত?', u(R // 2, 'cm'), [u(R * 2, 'cm'), u(R, 'cm'), u(R // 4 if R % 4 == 0 else R // 2 + 3, 'cm'), u(R // 2 + 10, 'cm')],
                   'f = r ÷ 2', [f'{R} ÷ 2 = {R // 2} cm'])
    return mcq(r, f'একটি গোলীয় দর্পণের ফোকাস দূরত্ব {R // 2} cm। বক্রতার ব্যাসার্ধ কত?', u(R, 'cm'), [u(R // 4 if R % 4 == 0 else R + 6, 'cm'), u(R // 2, 'cm'), u(R * 2, 'cm'), u(R + 10, 'cm')],
               'r = 2f', [f'2 × {R // 2} = {R} cm'])


@t('physics-8', 'বিবর্ধন')
def p8d(r):
    f, uu, v = mirror_pair(r)
    m = Fr(v, uu)
    if m == 1:
        raise Bad('unit')
    return mcq(r, f'একটি অবতল দর্পণের সামনে {uu} cm দূরে বস্তু রাখলে {v} cm দূরে বাস্তব প্রতিবিম্ব গঠিত হয়। রৈখিক বিবর্ধন কত?', num(m), [num(1 / m), num(m * 2), num(v - uu) if abs(v - uu) not in (0,) else num(m + 1), num(m + 1)],
               'বিবর্ধন m = v ÷ u', [f'{v} ÷ {uu} = {num(m)}'])


@t('physics-8', 'দুটি দর্পণে প্রতিবিম্ব সংখ্যা')
def p8e(r):
    th = r.choice([30, 36, 40, 45, 60, 72, 90, 120])
    n = 360 // th - 1
    return mcq(r, f'দুটি সমতল দর্পণ পরস্পর {th}° কোণে আনত। এদের মাঝে রাখা একটি বস্তুর কয়টি প্রতিবিম্ব গঠিত হবে?', n, [n + 1, n + 2, 2 * n, n - 1 if n > 1 else 7],
               'প্রতিবিম্ব সংখ্যা = (360° ÷ θ) − 1 (যখন 360/θ জোড়)', [f'360 ÷ {th} − 1 = {n}'] if (360 // th) % 2 == 0 else [f'360 ÷ {th} = {360 // th} (বিজোড়); বস্তু সমদ্বিখণ্ডকের ওপর থাকলে {n}টি'])


@t('physics-8', 'প্রতিফলন কোণ')
def p8f(r):
    g = r.randint(10, 80)
    i = 90 - g
    return mcq(r, f'একটি আলোক রশ্মি সমতল দর্পণের তলের সাথে {g}° কোণে আপতিত হলো। প্রতিফলন কোণ কত?', f'{i}°', [f'{g}°' if g != i else f'{i + 10}°', f'{2 * g}°', f'{180 - g}°', f'{2 * i}°' if 2 * i != g else f'{i + 5}°'],
               'আপতন কোণ মাপা হয় অভিলম্ব থেকে, এবং আপতন কোণ = প্রতিফলন কোণ।', [f'আপতন কোণ = 90° − {g}° = {i}°', f'প্রতিফলন কোণ = {i}°'])


# ---------------------------------------------------------------- 9 Refraction of light
C_ = 3e8


@t('physics-9', 'প্রতিসরাঙ্ক থেকে বেগ')
def p9a(r):
    n, name = r.choice([(1.5, 'কাচ'), (1.33, 'পানি'), (2.42, 'হীরা'), (1.2, 'একটি মাধ্যম'), (1.25, 'একটি মাধ্যম'), (2, 'একটি মাধ্যম')])
    v = C_ / n
    return mcq(r, f'{name}-এর প্রতিসরাঙ্ক {num(n)}। এতে আলোর বেগ কত? (শূন্যস্থানে c = 3 × 10⁸ m/s)', f'{sci(v)} m/s', [f'{sci(C_ * n)} m/s', f'{sci(v / 10)} m/s', f'{sci(C_ / (n + 0.5))} m/s', f'{sci(C_)} m/s'],
               'n = c ÷ v, তাই v = c ÷ n', [f'v = 3 × 10⁸ ÷ {num(n)} = {sci(v)} m/s'])


@t('physics-9', 'বেগ থেকে প্রতিসরাঙ্ক')
def p9b(r):
    v = r.choice([2e8, 2.25e8, 1.5e8, 2.4e8, 1.25e8, 1.2e8])
    n = C_ / v
    return mcq(r, f'কোনো মাধ্যমে আলোর বেগ {sci(v)} m/s হলে মাধ্যমটির পরম প্রতিসরাঙ্ক কত? (c = 3 × 10⁸ m/s)', num(n), [num(v / C_), num(n + 0.5), num(n * 2), num(n - 0.25) if n - 0.25 > 1 else num(n + 1)],
               'n = c ÷ v', [f'3 × 10⁸ ÷ {sci(v)} = {num(n)}'])


@t('physics-9', 'লেন্সের ক্ষমতা')
def p9c(r):
    f = r.choice([10, 20, 25, 40, 50, 100, 200])
    P = 100 / f
    conv = r.random() < .5
    s = '' if conv else '−'
    kind = 'উত্তল' if conv else 'অবতল'
    return mcq(r, f'{f} cm ফোকাস দূরত্বের একটি {kind} লেন্সের ক্ষমতা কত?', f'{s}{num(P)} D', [f'{"−" if conv else ""}{num(P)} D', f'{s}{f} D', f'{s}{num(f / 100)} D' if f != 100 else f'{s}10 D', f'{s}{num(P * 10)} D'],
               'P = 1 ÷ f (মিটারে); উত্তল লেন্সের ক্ষমতা ধনাত্মক, অবতলের ঋণাত্মক', [f'f = {num(f / 100)} m', f'P = {s}1 ÷ {num(f / 100)} = {s}{num(P)} D'])


@t('physics-9', 'ক্ষমতা থেকে ফোকাস দূরত্ব')
def p9d(r):
    P = r.choice([1, 2, 2.5, 4, 5, 10])
    f = 100 / P
    return mcq(r, f'একটি উত্তল লেন্সের ক্ষমতা +{num(P)} D। এর ফোকাস দূরত্ব কত?', u(f, 'cm'), [u(P, 'cm'), u(f * 10, 'cm'), u(f / 10, 'cm'), u(P * 100, 'cm')],
               'f = 1 ÷ P মিটার', [f'1 ÷ {num(P)} = {num(f / 100)} m = {num(f)} cm'])


@t('physics-9', 'লেন্সের সূত্র')
def p9e(r):
    f, uu, v = mirror_pair(r)
    if v == uu:
        raise Bad('2f')
    return mcq(r, f'{f} cm ফোকাস দূরত্বের একটি উত্তল লেন্স থেকে {uu} cm দূরে বস্তু রাখলে প্রতিবিম্বের দূরত্ব কত?', u(v, 'cm'),
               [u(uu - f, 'cm'), u(uu + f, 'cm'), u(uu, 'cm'), u(2 * f, 'cm') if 2 * f != v else u(v + 4, 'cm')],
               '1/u + 1/v = 1/f (বাস্তব ধনাত্মক রীতি)', [f'1/v = 1/{f} − 1/{uu}', f'v = {v} cm'])


@t('physics-9', 'আপেক্ষিক প্রতিসরাঙ্ক')
def p9f(r):
    (n1, a), (n2, b) = r.sample([(1.33, 'পানি'), (1.5, 'কাচ'), (2.42, 'হীরা'), (1.2, 'বরফ')], 2)
    v = n2 / n1
    return mcq(r, f'{a}-এর প্রতিসরাঙ্ক {num(n1)} ও {b}-এর প্রতিসরাঙ্ক {num(n2)}। {a} সাপেক্ষে {b}-এর আপেক্ষিক প্রতিসরাঙ্ক কত?', num(v), [num(n1 / n2), num(n1 * n2), num(n2 - n1) if abs(n2 - n1) > 0.05 else num(v + 1), num(n1 + n2)],
               'ₐnᵦ = nᵦ ÷ nₐ', [f'{num(n2)} ÷ {num(n1)} = {num(v)}'])


@t('physics-9', 'সংকট কোণ ও পূর্ণ অভ্যন্তরীণ প্রতিফলন')
def p9g(r):
    n = r.choice([1.41, 2, 1.15])
    crit = {1.41: 45, 2: 30, 1.15: 60}[n]
    return mcq(r, f'একটি মাধ্যমের প্রতিসরাঙ্ক {num(n)} (≈ 1/sin θc)। মাধ্যম–বায়ু বিভেদতলে সংকট কোণ কত?', f'{crit}°', [f'{x}°' for x in (30, 45, 60, 90) if x != crit],
               'sin θc = 1 ÷ n', [f'sin θc = 1 ÷ {num(n)} ≈ {num(1 / n, 3)}', f'θc ≈ {crit}°'])


# ---------------------------------------------------------------- 10 Static electricity
K = 9e9


@t('physics-10', 'কুলম্বের সূত্র')
def p10a(r):
    q1, q2 = r.choice([1, 2, 3, 4, 5]), r.choice([1, 2, 3, 4, 5])
    d = r.choice([0.1, 0.2, 0.3, 0.5, 1])
    Fv = K * q1 * 1e-6 * q2 * 1e-6 / d ** 2
    return mcq(r, f'{q1} μC ও {q2} μC মানের দুটি আধান বায়ুতে {num(d)} m দূরে রাখা আছে। এদের মধ্যে ক্রিয়াশীল বল কত? (k = 9 × 10⁹ N m² C⁻²)', u(Fv, 'N', 3),
               [u(Fv * d, 'N', 3) if d != 1 else u(Fv * 2, 'N', 3), u(Fv * 10, 'N', 3), u(Fv / 10, 'N', 4), u(K * q1 * q2 * 1e-12 / d, 'N', 3) if d != 1 else u(Fv / 2, 'N', 3)],
               'F = k q₁q₂ ÷ r²', [f'9 × 10⁹ × {q1} × 10⁻⁶ × {q2} × 10⁻⁶ ÷ {num(d)}² = {num(Fv, 3)} N'])


@t('physics-10', 'দূরত্ব পরিবর্তনে বল')
def p10b(r):
    k = r.choice([2, 3, 4])
    word = {2: 'দ্বিগুণ', 3: 'তিনগুণ', 4: 'চারগুণ'}[k]
    return mcq(r, f'দুটি আধানের মধ্যবর্তী দূরত্ব {word} করা হলে তাদের মধ্যে ক্রিয়াশীল বল কত গুণ হবে?', f'1/{k * k} গুণ', [f'{k * k} গুণ', f'1/{k} গুণ', f'{k} গুণ', '1 গুণ'],
               'F ∝ 1/r²', [f'নতুন বল = F ÷ {k}² = F/{k * k}'])


@t('physics-10', 'আধান পরিবর্তনে বল')
def p10c(r):
    a, b = r.choice([2, 3]), r.choice([2, 3, 4])
    return mcq(r, f'দূরত্ব অপরিবর্তিত রেখে একটি আধান {a} গুণ ও অপরটি {b} গুণ করলে বল কত গুণ হবে?', f'{a * b} গুণ', [f'{a + b} গুণ', f'{(a * b) ** 2} গুণ', f'1/{a * b} গুণ', f'{max(a, b)} গুণ'],
               'F ∝ q₁q₂', [f'{a} × {b} = {a * b} গুণ'])


@t('physics-10', 'ইলেকট্রন সংখ্যা')
def p10d(r):
    q = r.choice([1.6e-18, 3.2e-18, 1.6e-17, 8e-19, 4.8e-19, 1.6e-16])
    n = round(q / 1.6e-19)
    return mcq(r, f'একটি বস্তুতে {sci(q)} C ঋণাত্মক আধান আছে। বস্তুটি কয়টি অতিরিক্ত ইলেকট্রন পেয়েছে? (e = 1.6 × 10⁻¹⁹ C)', str(n), [str(n * 10), str(n * 2) if n * 2 != n * 10 else str(n + 1), sci(q * 1.6e-19), str(n // 2) if n > 2 else str(n + 3)],
               'n = q ÷ e', [f'{sci(q)} ÷ 1.6 × 10⁻¹⁹ = {n}'])


@t('physics-10', 'আধানের ধরন')
def p10e(r):
    a, b, rule = r.choice([('কাচদণ্ড', 'রেশম', 'কাচদণ্ড ধনাত্মক'), ('এবোনাইট দণ্ড', 'ফ্লানেল/পশম', 'এবোনাইট দণ্ড ঋণাত্মক')])
    wrong = ['কাচদণ্ড ঋণাত্মক' if 'কাচ' in a else 'এবোনাইট দণ্ড ধনাত্মক', 'দুটিই ধনাত্মক', 'কোনোটিতে আধান জমে না']
    return mcq(r, f'{a}কে {b} দিয়ে ঘষলে {a}-এ কোন ধরনের আধান জমে?', rule, wrong, 'ঘর্ষণে ইলেকট্রন এক বস্তু থেকে অন্য বস্তুতে যায়।', src='fact')


@t('physics-10', 'তড়িৎক্ষেত্রের তীব্রতা')
def p10f(r):
    q = r.choice([1, 2, 4, 5])
    d = r.choice([0.1, 0.2, 0.3, 0.5, 1])
    E = K * q * 1e-6 / d ** 2
    return mcq(r, f'{q} μC আধান থেকে {num(d)} m দূরে তড়িৎক্ষেত্রের তীব্রতা কত? (k = 9 × 10⁹ N m² C⁻²)', f'{sci(E)} N/C',
               [f'{sci(E * d)} N/C' if d != 1 else f'{sci(E * 2)} N/C', f'{sci(E * 10)} N/C', f'{sci(E / 10)} N/C', f'{sci(E * 4)} N/C'],
               'E = kq ÷ r²', [f'9 × 10⁹ × {q} × 10⁻⁶ ÷ {num(d)}² = {sci(E)} N/C'])


# ---------------------------------------------------------------- 11 Current electricity
@t('physics-11', 'ওহমের সূত্র V = IR')
def p11a(r):
    I, R = r.choice([0.5, 1, 1.5, 2, 3, 4, 5]), r.randint(2, 60)
    V = I * R
    mode = r.randint(0, 2)
    if mode == 0:
        return mcq(r, f'{R} Ω রোধের মধ্য দিয়ে {num(I)} A তড়িৎ প্রবাহিত হলে দুই প্রান্তের বিভব পার্থক্য কত?', u(V, 'V'), [u(R / I, 'V'), u(I + R, 'V'), u(V * 2, 'V'), u(V / 2, 'V')], 'V = IR', [f'{num(I)} × {R} = {num(V)} V'])
    if mode == 1:
        return mcq(r, f'{num(V)} V বিভব পার্থক্যে {R} Ω রোধের মধ্য দিয়ে কত তড়িৎ প্রবাহ চলবে?', u(I, 'A'), [u(V * R, 'A'), u(R / V, 'A', 3), u(I * 2, 'A'), u(I + 1, 'A')], 'I = V ÷ R', [f'{num(V)} ÷ {R} = {num(I)} A'])
    return mcq(r, f'একটি পরিবাহীর দুই প্রান্তে {num(V)} V বিভব পার্থক্যে {num(I)} A তড়িৎ চলে। রোধ কত?', u(R, 'Ω'), [u(V * I, 'Ω'), u(I / V, 'Ω', 3), u(R * 2, 'Ω'), u(R + 5, 'Ω')], 'R = V ÷ I', [f'{num(V)} ÷ {num(I)} = {R} Ω'])


@t('physics-11', 'শ্রেণি সংযোগ')
def p11b(r):
    rs = [r.randint(2, 30) for _ in range(r.choice([2, 3]))]
    tot = sum(rs)
    par = 1 / sum(1 / x for x in rs)
    return mcq(r, f'{", ".join(str(x) + " Ω" for x in rs)} রোধগুলো শ্রেণিতে সংযুক্ত। তুল্য রোধ কত?', u(tot, 'Ω'), [u(par, 'Ω'), u(max(rs), 'Ω'), u(tot * 2, 'Ω'), u(tot - min(rs), 'Ω')],
               'শ্রেণি সংযোগে R = R₁ + R₂ + ...', [f'{" + ".join(map(str, rs))} = {tot} Ω'])


@t('physics-11', 'সমান্তরাল সংযোগ')
def p11c(r):
    a, b = r.choice([(2, 2), (3, 6), (4, 4), (4, 12), (6, 12), (10, 15), (12, 24), (20, 30), (6, 3), (8, 8), (5, 20), (10, 40)])
    p = Fr(a * b, a + b)
    return mcq(r, f'{a} Ω ও {b} Ω রোধ দুটি সমান্তরালে সংযুক্ত। তুল্য রোধ কত?', u(p, 'Ω'), [u(a + b, 'Ω'), u(Fr(a + b, 2), 'Ω') if Fr(a + b, 2) != p else u(p * 3, 'Ω'), u(a * b, 'Ω'), u(Fr(a + b, a * b), 'Ω', 3)],
               '1/R = 1/R₁ + 1/R₂, অর্থাৎ R = R₁R₂ ÷ (R₁ + R₂)', [f'{a} × {b} ÷ ({a} + {b}) = {num(p)} Ω'])


@t('physics-11', 'তড়িৎ ক্ষমতা')
def p11d(r):
    V, I = r.choice([6, 12, 110, 220, 230]), r.choice([0.5, 1, 2, 3, 5])
    P = V * I
    return mcq(r, f'{V} V সরবরাহে একটি যন্ত্রে {num(I)} A তড়িৎ চলে। যন্ত্রটির ক্ষমতা কত?', u(P, 'W'), [u(V / I, 'W'), u(V + I, 'W'), u(P * 2, 'W'), u(I * I * V, 'W') if I != 1 else u(P / 2, 'W')],
               'P = VI', [f'{V} × {num(I)} = {num(P)} W'])


@t('physics-11', 'বিদ্যুৎ বিল (kWh)')
def p11e(r):
    W_, h, n, rate = r.choice([40, 60, 100, 1000, 1500, 2000]), r.choice([2, 4, 5, 6, 8, 10]), r.choice([1, 2, 3, 4]), r.choice([4, 5, 6, 8, 10])
    kwh = W_ * h * n * 30 / 1000
    cost = kwh * rate
    return mcq(r, f'{n}টি {W_} W-এর যন্ত্র দৈনিক {h} ঘণ্টা করে চলে। প্রতি ইউনিট {rate} টাকা হলে 30 দিনে বিল কত?', f'{num(cost)} টাকা',
               [f'{num(cost * 1000)} টাকা' if cost * 1000 < 1e7 else f'{num(cost * 2)} টাকা', f'{num(cost / 30)} টাকা', f'{num(kwh)} টাকা' if abs(kwh - cost) > 0.5 else f'{num(cost * 3)} টাকা', f'{num(cost * 2)} টাকা'],
               '1 ইউনিট = 1 kWh; শক্তি (kWh) = ক্ষমতা (kW) × সময় (h)', [f'{n} × {W_} × {h} × 30 ÷ 1000 = {num(kwh)} kWh', f'{num(kwh)} × {rate} = {num(cost)} টাকা'])


@t('physics-11', 'আধান Q = It')
def p11f(r):
    I, tt = r.choice([0.5, 1, 2, 3, 5]), r.choice([10, 20, 30, 60, 120, 300])
    return mcq(r, f'একটি পরিবাহীর মধ্য দিয়ে {num(I)} A তড়িৎ {tt} s ধরে প্রবাহিত হলে কত আধান প্রবাহিত হবে?', u(I * tt, 'C'), [u(tt / I, 'C'), u(I + tt, 'C'), u(I * tt * 2, 'C'), u(I * tt / 60, 'C', 3) if I * tt / 60 >= 0.01 else u(I * tt / 2, 'C')],
               'Q = It', [f'{num(I)} × {tt} = {num(I * tt)} C'])


@t('physics-11', 'P = V²/R')
def p11g(r):
    V, R = r.choice([(220, 484), (220, 110), (220, 44), (12, 6), (12, 24), (6, 3), (220, 55), (110, 121)])
    P = V * V / R
    return mcq(r, f'{V} V লাইনে সংযুক্ত একটি হিটারের রোধ {R} Ω। হিটারের ক্ষমতা কত?', u(P, 'W'), [u(V / R, 'W'), u(V * R, 'W'), u(P / 2, 'W'), u(P * 2, 'W')],
               'P = V² ÷ R', [f'{V}² ÷ {R} = {num(P)} W'])


# ---------------------------------------------------------------- 12 Magnetic effects of current
@t('physics-12', 'ট্রান্সফর্মারের গৌণ ভোল্টেজ')
def p12a(r):
    Vp = r.choice([110, 220, 230, 440, 11000])
    Np, Ns = r.choice([(100, 50), (200, 20), (500, 50), (100, 400), (1000, 50), (50, 200), (400, 100), (1000, 100)])
    Vs = Vp * Ns / Np
    return mcq(r, f'একটি ট্রান্সফর্মারের মুখ্য কুণ্ডলীর পাক {Np}, গৌণ কুণ্ডলীর পাক {Ns}। মুখ্যে {Vp} V প্রয়োগ করলে গৌণ কুণ্ডলীতে ভোল্টেজ কত?', u(Vs, 'V'),
               [u(Vp * Np / Ns, 'V'), u(Vp, 'V'), u(Vs * 2, 'V'), u(Vs / 2, 'V')],
               'Vₛ/Vₚ = Nₛ/Nₚ', [f'Vₛ = {Vp} × {Ns} ÷ {Np} = {num(Vs)} V'])


@t('physics-12', 'স্টেপ-আপ না স্টেপ-ডাউন')
def p12b(r):
    Np, Ns = r.choice([(100, 500), (200, 50), (1000, 100), (50, 400), (300, 60), (120, 600)])
    kind = 'স্টেপ-আপ ট্রান্সফর্মার' if Ns > Np else 'স্টেপ-ডাউন ট্রান্সফর্মার'
    return mcq(r, f'একটি ট্রান্সফর্মারের মুখ্য কুণ্ডলীতে {Np} পাক ও গৌণ কুণ্ডলীতে {Ns} পাক আছে। এটি কোন ধরনের?', kind,
               [k for k in ['স্টেপ-আপ ট্রান্সফর্মার', 'স্টেপ-ডাউন ট্রান্সফর্মার', 'ডিসি জেনারেটর', 'বৈদ্যুতিক মোটর'] if k != kind],
               'গৌণে পাক বেশি হলে ভোল্টেজ বাড়ে (স্টেপ-আপ)।', [f'Nₛ = {Ns}, Nₚ = {Np}'])


@t('physics-12', 'ট্রান্সফর্মারের তড়িৎপ্রবাহ')
def p12c(r):
    Vp, Ip = r.choice([(220, 1), (220, 2), (110, 2), (220, 0.5), (440, 1)])
    Vs = r.choice([11, 22, 44, 55, 110])
    Is = Vp * Ip / Vs
    return mcq(r, f'একটি আদর্শ ট্রান্সফর্মারের মুখ্য কুণ্ডলীতে {Vp} V ও {num(Ip)} A। গৌণ কুণ্ডলীর ভোল্টেজ {Vs} V হলে গৌণ তড়িৎপ্রবাহ কত?', u(Is, 'A'),
               [u(Vs * Ip / Vp, 'A', 3), u(Ip, 'A'), u(Is * 2, 'A'), u(Is / 2, 'A')],
               'আদর্শ ট্রান্সফর্মারে VₚIₚ = VₛIₛ', [f'Iₛ = {Vp} × {num(Ip)} ÷ {Vs} = {num(Is)} A'])


@t('physics-12', 'পাক সংখ্যা নির্ণয়')
def p12d(r):
    Vp, Vs = r.choice([(220, 11), (220, 22), (220, 44), (220, 110), (110, 220), (220, 1100), (220, 12)])
    Np = r.choice([440, 1100, 2200, 1000, 550])
    Ns = Np * Vs / Vp
    if Ns != int(Ns):
        raise Bad('frac')
    return mcq(r, f'{Vp} V কে {Vs} V-এ রূপান্তরের জন্য একটি ট্রান্সফর্মারের মুখ্য কুণ্ডলীতে {Np} পাক আছে। গৌণ কুণ্ডলীতে কত পাক লাগবে?', str(int(Ns)),
               [str(int(Np * Vp / Vs)) if (Np * Vp) % Vs == 0 else str(int(Ns) * 3), str(Np), str(int(Ns) * 2), str(int(Ns) // 2 if Ns % 2 == 0 and Ns > 2 else int(Ns) + 7)],
               'Nₛ = Nₚ × Vₛ ÷ Vₚ', [f'{Np} × {Vs} ÷ {Vp} = {int(Ns)}'])


# ---------------------------------------------------------------- 13 Radioactivity and electronics
@t('physics-13', 'অর্ধায়ু: অবশিষ্ট পরিমাণ')
def p13a(r):
    N0 = r.choice([16, 32, 64, 80, 100, 128, 200, 256, 400, 800])
    T = r.choice([2, 5, 8, 10, 12, 20, 30])
    n = r.randint(1, 4)
    left = N0 / 2 ** n
    return mcq(r, f'একটি তেজস্ক্রিয় পদার্থের অর্ধায়ু {T} দিন। {N0} g পদার্থের {n * T} দিন পর কত অবশিষ্ট থাকবে?', u(left, 'g'),
               [u(N0 / 2 ** (n + 1), 'g'), u(N0 / 2 ** (n - 1), 'g') if n > 1 else u(N0 * 3 / 4, 'g'), u(N0 - N0 / 2 ** n, 'g'), u(N0 / (2 * n) if 2 * n != 2 ** n else N0 / 2 ** n * 3, 'g')],
               'প্রতি অর্ধায়ুতে পরিমাণ অর্ধেক হয়।', [f'{n * T} দিন = {n}টি অর্ধায়ু', f'{N0} ÷ 2^{n} = {num(left)} g'])


@t('physics-13', 'অর্ধায়ু নির্ণয়')
def p13b(r):
    T, n = r.choice([2, 3, 4, 5, 6, 10]), r.randint(2, 4)
    tot = T * n
    frac_ = 2 ** n
    return mcq(r, f'{tot} বছরে একটি তেজস্ক্রিয় পদার্থের পরিমাণ প্রাথমিক পরিমাণের 1/{frac_} অংশে নেমে আসে। এর অর্ধায়ু কত?', f'{T} বছর',
               [f'{tot // 2} বছর' if tot // 2 != T else f'{T * 3} বছর', f'{tot} বছর', f'{tot // frac_} বছর' if tot % frac_ == 0 and tot // frac_ != T else f'{T + 1} বছর', f'{T * 2} বছর'],
               '1/2ⁿ অংশ বাকি থাকলে n টি অর্ধায়ু পার হয়েছে।', [f'1/{frac_} = 1/2^{n}', f'অর্ধায়ু = {tot} ÷ {n} = {T} বছর'])


NUCLIDES = [('U', 92, 238), ('Ra', 88, 226), ('Th', 90, 232), ('Po', 84, 210), ('Rn', 86, 222), ('Pu', 94, 239)]


@t('physics-13', 'আলফা ক্ষয়')
def p13c(r):
    s, Z, A = r.choice(NUCLIDES)
    return mcq(r, f'{s} (Z = {Z}, A = {A}) থেকে একটি আলফা কণা নির্গত হলে নতুন নিউক্লিয়াসের পারমাণবিক সংখ্যা ও ভরসংখ্যা কত?', f'Z = {Z - 2}, A = {A - 4}',
               [f'Z = {Z - 4}, A = {A - 2}', f'Z = {Z + 1}, A = {A}', f'Z = {Z - 2}, A = {A}', f'Z = {Z}, A = {A - 4}'],
               'আলফা কণা = হিলিয়াম নিউক্লিয়াস (Z = 2, A = 4)', [f'Z: {Z} − 2 = {Z - 2}', f'A: {A} − 4 = {A - 4}'])


@t('physics-13', 'বিটা ক্ষয়')
def p13d(r):
    s, Z, A = r.choice(NUCLIDES + [('C', 6, 14), ('Co', 27, 60), ('Sr', 38, 90)])
    return mcq(r, f'{s} (Z = {Z}, A = {A}) থেকে একটি বিটা কণা নির্গত হলে নতুন নিউক্লিয়াসে কী হবে?', f'Z = {Z + 1}, A = {A}',
               [f'Z = {Z - 1}, A = {A}', f'Z = {Z - 2}, A = {A - 4}', f'Z = {Z}, A = {A - 1}', f'Z = {Z + 1}, A = {A + 1}'],
               'বিটা ক্ষয়ে একটি নিউট্রন প্রোটনে পরিণত হয়; ভরসংখ্যা অপরিবর্তিত।', [f'Z: {Z} + 1 = {Z + 1}', f'A = {A}'])


@t('physics-13', 'বাইনারি থেকে দশমিক')
def p13e(r):
    n = r.randint(5, 63)
    b = bin(n)[2:]
    return mcq(r, f'বাইনারি সংখ্যা ({b})₂ এর দশমিক মান কত?', n, [int(b[::-1], 2) if int(b[::-1], 2) != n else n + 2, n + 1, n - 1, int(b) % 100 if int(b) % 100 not in (n, n + 1, n - 1) else n * 2],
               'প্রতিটি অঙ্ককে 2 এর ঘাত দিয়ে গুণ করে যোগ করো।', [' + '.join(f'{d}×2^{len(b) - 1 - i}' for i, d in enumerate(b)) + f' = {n}'])
