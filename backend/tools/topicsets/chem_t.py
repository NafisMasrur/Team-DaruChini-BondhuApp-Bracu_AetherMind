"""Chemistry (class 9-10 NCTB) MCQ templates. Answers are computed (molar masses, electron counts, balancing checked by
atom counting). A few items use small fact tables (src='fact')."""
import math
import re
from collections import Counter
from fractions import Fraction as Fr

from .core import Bad, mcq, num, sci, sub

T = {}
MASS = {'H': 1, 'He': 4, 'C': 12, 'N': 14, 'O': 16, 'F': 19, 'Ne': 20, 'Na': 23, 'Mg': 24, 'Al': 27, 'Si': 28, 'P': 31, 'S': 32, 'Cl': 35.5,
        'Ar': 40, 'K': 39, 'Ca': 40, 'Fe': 56, 'Cu': 63.5, 'Zn': 65, 'Ag': 108, 'Br': 80, 'I': 127, 'Mn': 55, 'Cr': 52, 'Ba': 137, 'Pb': 207}
ELEMENTS = [None, ('H', 'হাইড্রোজেন'), ('He', 'হিলিয়াম'), ('Li', 'লিথিয়াম'), ('Be', 'বেরিলিয়াম'), ('B', 'বোরন'), ('C', 'কার্বন'), ('N', 'নাইট্রোজেন'),
            ('O', 'অক্সিজেন'), ('F', 'ফ্লোরিন'), ('Ne', 'নিয়ন'), ('Na', 'সোডিয়াম'), ('Mg', 'ম্যাগনেসিয়াম'), ('Al', 'অ্যালুমিনিয়াম'), ('Si', 'সিলিকন'),
            ('P', 'ফসফরাস'), ('S', 'সালফার'), ('Cl', 'ক্লোরিন'), ('Ar', 'আর্গন'), ('K', 'পটাশিয়াম'), ('Ca', 'ক্যালসিয়াম')]
MASSNO = {1: 1, 2: 4, 3: 7, 4: 9, 5: 11, 6: 12, 7: 14, 8: 16, 9: 19, 10: 20, 11: 23, 12: 24, 13: 27, 14: 28, 15: 31, 16: 32, 17: 35, 18: 40, 19: 39, 20: 40}
NA = 6.022e23


def t(ch, qtype):
    def deco(fn):
        fn.qtype = qtype
        T.setdefault(ch, []).append(fn)
        return fn
    return deco


def atoms(formula: str) -> Counter:
    """Count atoms in a formula like Ca(OH)2, Al2(SO4)3 or CuSO4.5H2O."""
    total = Counter()
    for part in formula.split('.'):
        m = re.match(r'^(\d+)(.*)$', part)
        mult, part = (int(m.group(1)), m.group(2)) if m else (1, part)
        toks = re.findall(r'[A-Z][a-z]?|\d+|\(|\)', part)
        pos = 0

        def group():
            nonlocal pos
            c = Counter()
            while pos < len(toks) and toks[pos] != ')':
                tok = toks[pos]
                pos += 1
                if tok == '(':
                    inner = group()
                    pos += 1  # ')'
                else:
                    inner = Counter({tok: 1})
                n = 1
                if pos < len(toks) and toks[pos].isdigit():
                    n = int(toks[pos])
                    pos += 1
                for k, v in inner.items():
                    c[k] += v * n
            return c
        for k, v in group().items():
            total[k] += v * mult
    return total


def molar(formula):
    return sum(MASS[k] * v for k, v in atoms(formula).items())


assert molar('H2O') == 18 and molar('Ca(OH)2') == 74 and molar('H2SO4') == 98 and molar('CuSO4.5H2O') == 249.5 and molar('Al2(SO4)3') == 342


def config(z):
    shells, cap = [], [2, 8, 8, 2]
    for c in cap:
        if z <= 0:
            break
        shells.append(min(c, z))
        z -= min(c, z)
    return shells


def cfg(z):
    return ', '.join(map(str, config(z)))


def group_period(z):
    sh = config(z)
    period = len(sh)
    v = sh[-1]
    if z == 2:
        return 18, 1
    group = v if v <= 2 else v + 10
    if v == 8:
        group = 18
    return group, period


# ---------------------------------------------------------------- 2 States of matter
GASES = [('H2', 2, 'হাইড্রোজেন'), ('He', 4, 'হিলিয়াম'), ('CH4', 16, 'মিথেন'), ('NH3', 17, 'অ্যামোনিয়া'), ('N2', 28, 'নাইট্রোজেন'), ('O2', 32, 'অক্সিজেন'),
         ('HCl', 36.5, 'হাইড্রোজেন ক্লোরাইড'), ('CO2', 44, 'কার্বন ডাইঅক্সাইড'), ('SO2', 64, 'সালফার ডাইঅক্সাইড'), ('Cl2', 71, 'ক্লোরিন')]


@t('chemistry-2', 'ব্যাপনের হার তুলনা')
def c2a(r):
    gs = r.sample(GASES, 4)
    fast = min(gs, key=lambda g: g[1])
    return mcq(r, 'একই তাপমাত্রা ও চাপে নিচের কোন গ্যাসটির ব্যাপনের হার সবচেয়ে বেশি?', f'{sub(fast[0])} ({fast[2]})', [f'{sub(g[0])} ({g[2]})' for g in gs if g != fast],
               'যার আণবিক ভর কম, তার ব্যাপন দ্রুত।', [f'{sub(g[0])} = {num(g[1])}' for g in gs])


@t('chemistry-2', 'গ্রাহামের সূত্র')
def c2b(r):
    (a, ma, na), (b, mb, nb) = r.choice([(GASES[0], GASES[5]), (GASES[2], GASES[5]), (GASES[1], GASES[2]), (GASES[0], GASES[2]), (GASES[0], GASES[3] if False else GASES[5]), (GASES[1], GASES[7] if False else GASES[5])])
    ratio = math.sqrt(mb / ma)
    if abs(ratio - round(ratio)) > 1e-9:
        raise Bad('irrational')
    return mcq(r, f'একই অবস্থায় {sub(a)} ও {sub(b)} গ্যাসের ব্যাপনের হারের অনুপাত কত? ({sub(a)} = {num(ma)}, {sub(b)} = {num(mb)})', f'{int(round(ratio))} : 1',
               [f'1 : {int(round(ratio))}', f'{num(mb / ma)} : 1', f'{num(mb / ma)} : {int(round(ratio)) + 1}', f'{int(round(ratio)) + 1} : 1'],
               'গ্রাহামের সূত্র: r₁/r₂ = √(M₂/M₁)', [f'√({num(mb)}/{num(ma)}) = {num(ratio)}'])


@t('chemistry-2', 'কেলভিন ও সেলসিয়াস')
def c2c(r):
    C = r.randint(-50, 400)
    if r.random() < .5:
        return mcq(r, f'{C} °C তাপমাত্রা কত কেলভিন?', f'{C + 273} K', [f'{C - 273} K', f'{273 - C} K' if C else '1 K', f'{C + 373} K', f'{C * 9 // 5 + 32} K'], 'K = °C + 273', [f'{C} + 273 = {C + 273} K'])
    K_ = C + 273
    return mcq(r, f'{K_} K তাপমাত্রা কত ডিগ্রি সেলসিয়াস?', f'{C} °C', [f'{K_ + 273} °C', f'{273 - K_} °C' if 273 - K_ != C else f'{C + 10} °C', f'{K_} °C', f'{C + 100} °C'], '°C = K − 273', [f'{K_} − 273 = {C} °C'])


@t('chemistry-2', 'সমান ভরের গ্যাসে অণুর সংখ্যা')
def c2d(r):
    gs = r.sample(GASES, 4)
    most = min(gs, key=lambda g: g[1])
    return mcq(r, 'সমান ভরের নিচের কোন গ্যাসে অণুর সংখ্যা সবচেয়ে বেশি?', sub(most[0]), [sub(g[0]) for g in gs if g != most],
               'মোল = ভর ÷ আণবিক ভর; আণবিক ভর কম হলে মোল বেশি।', [f'{sub(g[0])}: M = {num(g[1])}' for g in gs])


# ---------------------------------------------------------------- 3 Structure of matter
@t('chemistry-3', 'নিউট্রন সংখ্যা')
def c3a(r):
    z = r.randint(1, 20)
    if z == 1:
        raise Bad('no n')
    a = MASSNO[z]
    s, n_ = ELEMENTS[z]
    return mcq(r, f'{n_} ({s}) পরমাণুর পারমাণবিক সংখ্যা {z} এবং ভরসংখ্যা {a}। এর নিউক্লিয়াসে নিউট্রন কয়টি?', a - z, [a, z, a + z, a - z + 1],
               'নিউট্রন = ভরসংখ্যা − পারমাণবিক সংখ্যা', [f'{a} − {z} = {a - z}'])


@t('chemistry-3', 'ইলেকট্রন বিন্যাস')
def c3b(r):
    z = r.randint(3, 20)
    s, n_ = ELEMENTS[z]
    c = cfg(z)
    wrong = set()
    sh = config(z)
    if len(sh) > 1:
        alt = sh[:]
        alt[-1] += 1
        wrong.add(', '.join(map(str, alt)))
        alt2 = sh[:-1] + [sh[-1] - 1] if sh[-1] > 1 else sh[:-1]
        wrong.add(', '.join(map(str, alt2)) or '1')
    wrong.add(', '.join(map(str, [2, z - 2])) if z > 4 else '1, 2')
    wrong.add(', '.join(map(str, [2, 8, z - 10])) if z > 10 and z != 18 else '2, 6, 2')
    wrong.add(', '.join(map(str, [2, 8, 8])))
    return mcq(r, f'{n_} ({s}, Z = {z}) এর শেল অনুযায়ী ইলেকট্রন বিন্যাস কোনটি?', c, [w for w in wrong if w != c],
               'K শেলে সর্বোচ্চ 2, L শেলে 8, M শেলে (এ স্তরে) 8 টি।', [f'{z} = {" + ".join(map(str, sh))}'])


@t('chemistry-3', 'যোজ্যতা ইলেকট্রন')
def c3c(r):
    z = r.randint(3, 20)
    if z in (2, 10, 18):
        raise Bad('noble')
    s, n_ = ELEMENTS[z]
    v = config(z)[-1]
    return mcq(r, f'{n_} ({s}, Z = {z}) এর সর্ববহিঃস্থ শেলে কয়টি ইলেকট্রন আছে?', v, [x for x in r.sample(range(1, 9), 8) if x != v],
               'ইলেকট্রন বিন্যাস লিখে শেষ শেলটি দেখো।', [f'বিন্যাস: {cfg(z)}', f'শেষ শেলে {v}টি'])


IONS = [('Na⁺', 11, 1), ('Mg²⁺', 12, 2), ('Al³⁺', 13, 3), ('K⁺', 19, 1), ('Ca²⁺', 20, 2), ('Cl⁻', 17, -1), ('O²⁻', 8, -2), ('F⁻', 9, -1), ('S²⁻', 16, -2), ('N³⁻', 7, -3)]


@t('chemistry-3', 'আয়নের ইলেকট্রন সংখ্যা')
def c3d(r):
    ion, z, q = r.choice(IONS)
    e = z - q
    return mcq(r, f'{ion} আয়নে (পরমাণুর Z = {z}) মোট কয়টি ইলেকট্রন আছে?', e, [z, z + q, e + 1 if e + 1 != z else e + 2, e - 2],
               'ধনাত্মক আয়ন ইলেকট্রন ত্যাগ করে, ঋণাত্মক আয়ন গ্রহণ করে।', [f'{z} − ({q:+d}) = {e}'])


ISO = [('ক্লোরিন', 35, 75, 37, 25), ('বোরন', 10, 20, 11, 80), ('ব্রোমিন', 79, 50, 81, 50), ('কপার', 63, 70, 65, 30), ('লিথিয়াম', 6, 10, 7, 90), ('নিয়ন', 20, 90, 22, 10), ('একটি মৌল X', 24, 80, 26, 20)]


@t('chemistry-3', 'গড় আপেক্ষিক পারমাণবিক ভর')
def c3e(r):
    name, a1, p1, a2, p2 = r.choice(ISO)
    v = (a1 * p1 + a2 * p2) / 100
    return mcq(r, f'{name}-এর দুটি আইসোটোপ {a1} ({p1}%) ও {a2} ({p2}%)। গড় আপেক্ষিক পারমাণবিক ভর কত?', num(v), [num((a1 + a2) / 2) if abs((a1 + a2) / 2 - v) > 0.2 else num(v + 0.5), num((a1 * p2 + a2 * p1) / 100), num(v + 1), str(a2)],
               'গড় ভর = Σ(ভর × শতকরা প্রাচুর্য) ÷ 100', [f'({a1}×{p1} + {a2}×{p2}) ÷ 100 = {num(v)}'])


@t('chemistry-3', 'প্রোটন-ইলেকট্রন-নিউট্রন')
def c3f(r):
    z = r.randint(3, 20)
    a = MASSNO[z]
    s, n_ = ELEMENTS[z]
    return mcq(r, f'{s} (Z = {z}, A = {a}) পরমাণুতে প্রোটন, ইলেকট্রন ও নিউট্রনের সংখ্যা যথাক্রমে কত?', f'{z}, {z}, {a - z}',
               [f'{z}, {a - z}, {z}', f'{a}, {z}, {a - z}', f'{z}, {z}, {a}', f'{a - z}, {a - z}, {z}' if a - z != z else f'{z + 1}, {z}, {a - z - 1}'],
               'প্রোটন = ইলেকট্রন = Z; নিউট্রন = A − Z', [f'p = e = {z}, n = {a} − {z} = {a - z}'])


# ---------------------------------------------------------------- 4 Periodic table
@t('chemistry-4', 'পর্যায় নির্ণয়')
def c4a(r):
    z = r.randint(1, 20)
    s, n_ = ELEMENTS[z]
    g, p = group_period(z)
    return mcq(r, f'{n_} ({s}, Z = {z}) পর্যায় সারণির কোন পর্যায়ে অবস্থিত?', f'{p} নং পর্যায়', [f'{x} নং পর্যায়' for x in (1, 2, 3, 4, 5) if x != p],
               'শেল সংখ্যা = পর্যায় নম্বর', [f'বিন্যাস: {cfg(z)}', f'{len(config(z))}টি শেল → {p} নং পর্যায়'])


@t('chemistry-4', 'গ্রুপ নির্ণয়')
def c4b(r):
    z = r.randint(1, 20)
    s, n_ = ELEMENTS[z]
    g, p = group_period(z)
    opts = [1, 2, 13, 14, 15, 16, 17, 18]
    return mcq(r, f'{n_} ({s}, Z = {z}) পর্যায় সারণির কোন গ্রুপে অবস্থিত?', f'গ্রুপ {g}', [f'গ্রুপ {x}' for x in r.sample(opts, len(opts)) if x != g],
               'যোজ্যতা ইলেকট্রন 1-2 হলে গ্রুপ = সেই সংখ্যা; 3-8 হলে গ্রুপ = সংখ্যা + 10', [f'বিন্যাস: {cfg(z)}', f'গ্রুপ {g}'])


@t('chemistry-4', 'বিন্যাস থেকে মৌল')
def c4c(r):
    z = r.randint(3, 20)
    s, n_ = ELEMENTS[z]
    others = [ELEMENTS[x] for x in r.sample([y for y in range(3, 21) if y != z], 4)]
    return mcq(r, f'কোনো মৌলের ইলেকট্রন বিন্যাস {cfg(z)}। মৌলটি কোনটি?', f'{n_} ({s})', [f'{b} ({a})' for a, b in others],
               'ইলেকট্রনগুলো যোগ করলে পারমাণবিক সংখ্যা পাওয়া যায়।', [f'{" + ".join(map(str, config(z)))} = {z}', f'Z = {z} → {n_}'])


FAMILY = [(1, 'ক্ষার ধাতু', ['Li', 'Na', 'K']), (2, 'মৃৎক্ষার ধাতু', ['Be', 'Mg', 'Ca']), (17, 'হ্যালোজেন', ['F', 'Cl', 'Br', 'I']), (18, 'নিষ্ক্রিয় গ্যাস', ['He', 'Ne', 'Ar'])]


@t('chemistry-4', 'মৌলের পরিবার')
def c4d(r):
    g, name, els = r.choice(FAMILY)
    e = r.choice(els)
    return mcq(r, f'{e} কোন পরিবারের সদস্য?', name, [f[1] for f in FAMILY if f[1] != name] + ['অবস্থান্তর মৌল'], 'গ্রুপ 1: ক্ষার ধাতু, 2: মৃৎক্ষার ধাতু, 17: হ্যালোজেন, 18: নিষ্ক্রিয় গ্যাস', [f'{e} গ্রুপ {g}-এ'], src='fact')


@t('chemistry-4', 'একই গ্রুপের মৌল')
def c4e(r):
    z = r.choice([3, 4, 5, 6, 7, 8, 9, 11, 12])
    s, _ = ELEMENTS[z]
    same = ELEMENTS[z + 8][0]
    g, _p = group_period(z)
    wrong = [ELEMENTS[x][0] for x in r.sample([y for y in range(1, 21) if group_period(y)[0] != g], 4)]
    return mcq(r, f'নিচের কোন মৌলটি {s} (Z = {z})-এর সাথে একই গ্রুপে অবস্থিত?', same, wrong,
               'যোজ্যতা ইলেকট্রন সমান হলে একই গ্রুপ।', [f'{s}: {cfg(z)}', f'{same}: {cfg(z + 8)}'])


@t('chemistry-4', 'পর্যায়ে আকারের প্রবণতা')
def c4f(r):
    period = r.choice([2, 3])
    zs = list(range(3, 11)) if period == 2 else list(range(11, 19))
    zs = [z for z in zs if z not in (10, 18)]
    pick = sorted(r.sample(zs, 4))
    big = ELEMENTS[pick[0]][0]
    return mcq(r, f'{period} নং পর্যায়ের নিচের মৌলগুলোর মধ্যে কোনটির পারমাণবিক আকার সবচেয়ে বড়?', big, [ELEMENTS[z][0] for z in pick[1:]],
               'একই পর্যায়ে বাম থেকে ডানে পারমাণবিক আকার কমে।', [f'সবচেয়ে বামে {big} (Z = {pick[0]})'])


# ---------------------------------------------------------------- 5 Chemical bond
CATIONS = [('Na', 1, 'Na'), ('K', 1, 'K'), ('Mg', 2, 'Mg'), ('Ca', 2, 'Ca'), ('Al', 3, 'Al'), ('Zn', 2, 'Zn'), ('NH4', 1, 'NH₄'), ('Fe', 3, 'Fe'), ('Ba', 2, 'Ba')]
ANIONS = [('Cl', 1, 'Cl'), ('O', 2, 'O'), ('SO4', 2, 'SO₄'), ('NO3', 1, 'NO₃'), ('OH', 1, 'OH'), ('CO3', 2, 'CO₃'), ('PO4', 3, 'PO₄'), ('S', 2, 'S')]
POLY = {'NH₄', 'SO₄', 'NO₃', 'OH', 'CO₃', 'PO₄'}


def formula(c, a):
    (_, vc, sc), (_, va, sa) = c, a
    l = math.lcm(vc, va)
    nc, na_ = l // vc, l // va

    def part(sym, n):
        if n == 1:
            return sym
        return (f'({sym})' if sym in POLY else sym) + str(n).translate(str.maketrans('0123456789', '₀₁₂₃₄₅₆₇₈₉'))
    return part(sc, nc) + part(sa, na_), nc, na_


@t('chemistry-5', 'যোজনী থেকে সংকেত')
def c5a(r):
    c, a = r.choice(CATIONS), r.choice(ANIONS)
    if c[0] == 'NH4' and a[0] == 'OH':
        raise Bad('NH4OH')
    f, nc, na_ = formula(c, a)
    wrong = {formula((c[0], a[1], c[2]), (a[0], c[1], a[2]))[0] if c[1] != a[1] else None, c[2] + a[2] if f != c[2] + a[2] else None}
    wrong |= {formula((c[0], c[1] + 1, c[2]), a)[0], formula(c, (a[0], a[1] + 1, a[2]))[0]}
    return mcq(r, f'{c[2]} এর যোজনী {c[1]} এবং {a[2]} এর যোজনী {a[1]}। যৌগটির সংকেত কোনটি?', f, [w for w in wrong if w and w != f],
               'যোজনী আড়াআড়ি বিনিময় করো, তারপর সরল করো।', [f'{c[2]}: {c[1]}, {a[2]}: {a[1]}', f'সংকেত = {f}'])


BONDS = [('NaCl', 'আয়নিক'), ('KCl', 'আয়নিক'), ('MgO', 'আয়নিক'), ('CaCl2', 'আয়নিক'), ('Na2O', 'আয়নিক'), ('H2O', 'সমযোজী'), ('CH4', 'সমযোজী'), ('NH3', 'সমযোজী'),
         ('CO2', 'সমযোজী'), ('HCl', 'সমযোজী'), ('Cl2', 'সমযোজী'), ('O2', 'সমযোজী'), ('Cu', 'ধাতব'), ('Fe', 'ধাতব'), ('Al', 'ধাতব')]


@t('chemistry-5', 'বন্ধনের ধরন')
def c5b(r):
    f, kind = r.choice(BONDS)
    return mcq(r, f'{sub(f)}-এ কোন ধরনের বন্ধন বিদ্যমান?', f'{kind} বন্ধন', [f'{k} বন্ধন' for k in ('আয়নিক', 'সমযোজী', 'ধাতব', 'হাইড্রোজেন') if k != kind],
               'ধাতু + অধাতু → আয়নিক; অধাতু + অধাতু → সমযোজী; ধাতুর পরমাণুগুলোর মধ্যে → ধাতব', src='fact')


MULT = [('H2', 'একক'), ('Cl2', 'একক'), ('O2', 'দ্বি'), ('N2', 'ত্রি'), ('C2H4', 'দ্বি'), ('C2H2', 'ত্রি'), ('CO2', 'দ্বি'), ('HCl', 'একক')]


@t('chemistry-5', 'বন্ধনের সংখ্যা')
def c5c(r):
    f, k = r.choice(MULT)
    word = {'N2': 'দুটি N পরমাণুর', 'O2': 'দুটি O পরমাণুর', 'H2': 'দুটি H পরমাণুর', 'Cl2': 'দুটি Cl পরমাণুর', 'C2H4': 'দুটি C পরমাণুর', 'C2H2': 'দুটি C পরমাণুর',
            'CO2': 'C ও প্রতিটি O পরমাণুর', 'HCl': 'H ও Cl পরমাণুর'}[f]
    return mcq(r, f'{sub(f)} অণুতে {word} মধ্যে কোন ধরনের সমযোজী বন্ধন থাকে?', f'{k}বন্ধন', [f'{x}বন্ধন' for x in ('একক', 'দ্বি', 'ত্রি', 'চতুর্') if x != k],
               'অষ্টক পূরণে কয় জোড়া ইলেকট্রন শেয়ার করতে হয় গোনো।', src='fact')


@t('chemistry-5', 'আয়ন গঠনে ইলেকট্রন আদান-প্রদান')
def c5d(r):
    z = r.choice([3, 11, 19, 12, 20, 13, 9, 17, 8, 16, 7])
    s, n_ = ELEMENTS[z]
    v = config(z)[-1]
    if v <= 3:
        c = f'{v}টি ইলেকট্রন ত্যাগ করে'
    else:
        c = f'{8 - v}টি ইলেকট্রন গ্রহণ করে'
    pool = [f'{k}টি ইলেকট্রন {w} করে' for k in (1, 2, 3) for w in ('ত্যাগ', 'গ্রহণ')]
    return mcq(r, f'{n_} ({s}, Z = {z}) নিষ্ক্রিয় গ্যাসের বিন্যাস পেতে কী করে?', c, [p for p in r.sample(pool, len(pool)) if p != c],
               'সর্ববহিঃস্থ শেলে 1-3টি ইলেকট্রন থাকলে ত্যাগ, 5-7টি থাকলে গ্রহণ করে।', [f'বিন্যাস: {cfg(z)}'])


@t('chemistry-5', 'যৌগের আয়ন সংখ্যা')
def c5e(r):
    c, a = r.choice([x for x in CATIONS if x[0] != 'NH4']), r.choice([x for x in ANIONS if x[0] not in ('OH',)])
    f, nc, na_ = formula(c, a)
    tot = nc + na_
    return mcq(r, f'একটি {f} এককে মোট কয়টি আয়ন থাকে?', tot, [x for x in (1, 2, 3, 4, 5, 6) if x != tot],
               'সংকেতে ধনাত্মক ও ঋণাত্মক আয়ন কয়টি করে আছে গোনো।', [f'{nc}টি ধনাত্মক + {na_}টি ঋণাত্মক = {tot}'])


# ---------------------------------------------------------------- 6 Mole concept
COMPOUNDS = ['H2O', 'CO2', 'NaCl', 'CaCO3', 'H2SO4', 'NH3', 'CH4', 'HCl', 'NaOH', 'Ca(OH)2', 'MgO', 'HNO3', 'C6H12O6', 'Na2CO3', 'KMnO4', 'CuSO4', 'Al2O3', 'SO2', 'O2', 'N2']


@t('chemistry-6', 'আণবিক ভর')
def c6a(r):
    f = r.choice(COMPOUNDS)
    m = molar(f)
    return mcq(r, f'{sub(f)} এর আণবিক ভর কত?', num(m), [num(m + 16), num(m - 1), num(m * 2), num(sum(atoms(f).values()) * 12)],
               'প্রতিটি পরমাণুর আপেক্ষিক পারমাণবিক ভর যোগ করো।', [' + '.join(f'{k}×{v}' for k, v in atoms(f).items()) + f' = {num(m)}'])


@t('chemistry-6', 'ভর থেকে মোল')
def c6b(r):
    f = r.choice(COMPOUNDS)
    m = molar(f)
    n = r.choice([0.1, 0.2, 0.25, 0.5, 1, 2, 3, 5])
    mass = m * n
    return mcq(r, f'{num(mass)} g {sub(f)}-এ কত মোল {sub(f)} আছে? ({sub(f)} = {num(m)})', f'{num(n)} mol', [f'{num(mass * m)} mol', f'{num(n * 2)} mol', f'{num(n / 2)} mol', f'{num(m / mass, 3)} mol' if abs(m / mass - n) > 0.02 * n else f'{num(n * 3)} mol'],
               'মোল = ভর ÷ আণবিক ভর', [f'{num(mass)} ÷ {num(m)} = {num(n)} mol'])


@t('chemistry-6', 'মোল থেকে অণুর সংখ্যা')
def c6c(r):
    f = r.choice(COMPOUNDS)
    n = r.choice([0.1, 0.2, 0.5, 1, 2, 3, 5])
    N = n * NA
    return mcq(r, f'{num(n)} মোল {sub(f)}-এ কতটি অণু আছে?', sci(N, 4), [sci(N * 10, 4), sci(NA / n if n != 1 else NA * 2, 4), sci(N / 2, 4) if n != 1 else sci(N * 3, 4), sci(n * 3.0e8, 4)],
               '1 মোল = 6.022 × 10²³ টি কণা', [f'{num(n)} × 6.022 × 10²³ = {sci(N, 4)}'])


@t('chemistry-6', 'মোলারিটি')
def c6d(r):
    f = r.choice(['NaOH', 'NaCl', 'HCl', 'H2SO4', 'Na2CO3', 'KOH' if 'K' in MASS else 'NaOH', 'HNO3', 'C6H12O6'])
    m = molar(f)
    M = r.choice([0.1, 0.2, 0.25, 0.5, 1, 2])
    V = r.choice([0.1, 0.25, 0.5, 1, 2])
    mass = M * V * m
    return mcq(r, f'{num(mass)} g {sub(f)} পানিতে দ্রবীভূত করে {num(V * 1000)} mL দ্রবণ তৈরি করা হলো। দ্রবণের ঘনমাত্রা কত? ({sub(f)} = {num(m)})', f'{num(M)} M',
               [f'{num(M * 2)} M', f'{num(M / 2)} M', f'{num(mass / V)} M', f'{num(M * 10)} M'],
               'মোলারিটি = মোল ÷ দ্রবণের আয়তন (লিটার)', [f'মোল = {num(mass)} ÷ {num(m)} = {num(M * V)}', f'M = {num(M * V)} ÷ {num(V)} = {num(M)} M'])


@t('chemistry-6', 'দ্রবের ভর')
def c6e(r):
    f = r.choice(['NaOH', 'NaCl', 'Na2CO3', 'C6H12O6', 'CuSO4'])
    m = molar(f)
    M, V = r.choice([0.1, 0.2, 0.5, 1]), r.choice([0.1, 0.25, 0.5, 1])
    mass = M * V * m
    return mcq(r, f'{num(V * 1000)} mL {num(M)} M {sub(f)} দ্রবণ তৈরি করতে কত গ্রাম {sub(f)} লাগবে? ({sub(f)} = {num(m)})', f'{num(mass)} g',
               [f'{num(M * m)} g' if V != 1 else f'{num(mass * 2)} g', f'{num(mass * 10)} g', f'{num(M * V * 1000 * m)} g' if M * V * 1000 * m < 1e6 else f'{num(mass / 2)} g', f'{num(mass / 2)} g'],
               'ভর = মোলারিটি × আয়তন (L) × আণবিক ভর', [f'{num(M)} × {num(V)} × {num(m)} = {num(mass)} g'])


@t('chemistry-6', 'শতকরা সংযুতি')
def c6f(r):
    f, el = r.choice([('H2O', 'O'), ('CO2', 'C'), ('NaCl', 'Na'), ('CaCO3', 'Ca'), ('NH3', 'N'), ('CH4', 'C'), ('H2SO4', 'S'), ('MgO', 'Mg'), ('SO2', 'S'), ('Fe2O3', 'Fe')])
    m = molar(f)
    p = MASS[el] * atoms(f)[el] / m * 100
    return mcq(r, f'{sub(f)}-এ {el}-এর শতকরা পরিমাণ কত?', f'{num(p)}%', [f'{num(100 - p)}%', f'{num(MASS[el] / m * 100 * 2)}%' if atoms(f)[el] == 1 else f'{num(MASS[el] / m * 100)}%', f'{num(p / 2)}%', f'{num(min(p + 12, 99))}%'],
               'শতকরা = (মৌলের মোট ভর ÷ আণবিক ভর) × 100', [f'{atoms(f)[el]} × {num(MASS[el])} ÷ {num(m)} × 100 = {num(p)}%'])


@t('chemistry-6', 'পরমাণুর সংখ্যা')
def c6g(r):
    f = r.choice(['H2O', 'CO2', 'NH3', 'CH4', 'SO2', 'O2', 'N2'])
    n = r.choice([0.5, 1, 2])
    k = sum(atoms(f).values())
    N = n * k * NA
    return mcq(r, f'{num(n)} মোল {sub(f)}-এ মোট কতটি পরমাণু আছে?', sci(N, 4), [sci(n * NA, 4), sci(N * 2, 4), sci(k * NA, 4) if n != 1 else sci(N / 2, 4), sci(N / k / 2, 4) if k > 2 else sci(N * 3, 4)],
               'প্রতিটি অণুতে কয়টি পরমাণু আছে তা দিয়ে গুণ করো।', [f'প্রতি অণুতে {k}টি পরমাণু', f'{num(n)} × {k} × 6.022 × 10²³ = {sci(N, 4)}'])


# ---------------------------------------------------------------- 7 Chemical reactions
REACTIONS = [  # (reactants, products) with coefficients; checked by atom counting below
    ([(2, 'H2'), (1, 'O2')], [(2, 'H2O')], 'সংযোজন'),
    ([(1, 'N2'), (3, 'H2')], [(2, 'NH3')], 'সংযোজন'),
    ([(1, 'CH4'), (2, 'O2')], [(1, 'CO2'), (2, 'H2O')], 'দহন'),
    ([(2, 'Mg'), (1, 'O2')], [(2, 'MgO')], 'সংযোজন'),
    ([(4, 'Al'), (3, 'O2')], [(2, 'Al2O3')], 'সংযোজন'),
    ([(1, 'CaCO3')], [(1, 'CaO'), (1, 'CO2')], 'বিয়োজন'),
    ([(2, 'KClO3')], [(2, 'KCl'), (3, 'O2')], 'বিয়োজন'),
    ([(1, 'Zn'), (2, 'HCl')], [(1, 'ZnCl2'), (1, 'H2')], 'প্রতিস্থাপন'),
    ([(1, 'Fe'), (1, 'CuSO4')], [(1, 'FeSO4'), (1, 'Cu')], 'প্রতিস্থাপন'),
    ([(1, 'NaOH'), (1, 'HCl')], [(1, 'NaCl'), (1, 'H2O')], 'প্রশমন'),
    ([(2, 'NaOH'), (1, 'H2SO4')], [(1, 'Na2SO4'), (2, 'H2O')], 'প্রশমন'),
    ([(1, 'C3H8'), (5, 'O2')], [(3, 'CO2'), (4, 'H2O')], 'দহন'),
    ([(2, 'Na'), (2, 'H2O')], [(2, 'NaOH'), (1, 'H2')], 'প্রতিস্থাপন'),
    ([(1, 'AgNO3'), (1, 'NaCl')], [(1, 'AgCl'), (1, 'NaNO3')], 'অধঃক্ষেপণ'),
    ([(1, 'BaCl2'), (1, 'Na2SO4')], [(1, 'BaSO4'), (2, 'NaCl')], 'অধঃক্ষেপণ'),
    ([(2, 'H2O2')], [(2, 'H2O'), (1, 'O2')], 'বিয়োজন'),
    ([(1, 'C2H5OH'), (3, 'O2')], [(2, 'CO2'), (3, 'H2O')], 'দহন'),
    ([(1, 'Fe2O3'), (3, 'CO')], [(2, 'Fe'), (3, 'CO2')], 'জারণ-বিজারণ'),
    ([(1, 'CaO'), (1, 'H2O')], [(1, 'Ca(OH)2')], 'সংযোজন'),
    ([(1, 'Mg'), (2, 'HCl')], [(1, 'MgCl2'), (1, 'H2')], 'প্রতিস্থাপন'),
]
MASS.update({'K': 39})
for lhs, rhs, _k in REACTIONS:
    L, R = Counter(), Counter()
    for c, f in lhs:
        for k, v in atoms(f).items():
            L[k] += c * v
    for c, f in rhs:
        for k, v in atoms(f).items():
            R[k] += c * v
    assert L == R, (lhs, rhs)


def eq_text(lhs, rhs, hide=None):
    def side(s):
        return ' + '.join(('x' if f == hide else (str(c) if c > 1 else '')) + sub(f) for c, f in s)
    return f'{side(lhs)} → {side(rhs)}'


@t('chemistry-7', 'সমীকরণ সমতাকরণ')
def c7a(r):
    lhs, rhs, _k = r.choice(REACTIONS)
    c, f = r.choice(lhs + rhs)
    return mcq(r, f'সমতাকৃত সমীকরণ {eq_text(lhs, rhs, hide=f)} -এ x এর মান কত?', c, [x for x in (1, 2, 3, 4, 5, 6) if x != c],
               'দুই পাশে প্রতিটি মৌলের পরমাণু সংখ্যা সমান করো।', ['সমতাকৃত: ' + eq_text(lhs, rhs)])


@t('chemistry-7', 'বিক্রিয়ার ধরন')
def c7b(r):
    lhs, rhs, k = r.choice(REACTIONS)
    pool = ['সংযোজন', 'বিয়োজন', 'প্রতিস্থাপন', 'প্রশমন', 'দহন', 'অধঃক্ষেপণ']
    return mcq(r, f'{eq_text(lhs, rhs)} বিক্রিয়াটি কোন ধরনের?', f'{k} বিক্রিয়া', [f'{p} বিক্রিয়া' for p in r.sample(pool, len(pool)) if p != k and not (k == 'জারণ-বিজারণ' and p == 'দহন')],
               'বিক্রিয়ক ও উৎপাদ দেখে ধরন ঠিক করো।', src='fact')


OXSTATE = {'O': -2, 'H': 1, 'Na': 1, 'K': 1, 'Ca': 2, 'Mg': 2, 'Cl': -1, 'F': -1, 'Ba': 2, 'Al': 3}
OXQ = [('KMnO4', 'Mn'), ('K2Cr2O7', 'Cr'), ('H2SO4', 'S'), ('SO2', 'S'), ('HNO3', 'N'), ('NH3', 'N'), ('Fe2O3', 'Fe'), ('CO2', 'C'), ('CH4', 'C'), ('H2O2', 'O'),
       ('NaClO3', 'Cl'), ('HClO4', 'Cl'), ('Na2SO3', 'S'), ('NO2', 'N'), ('CaCO3', 'C'), ('MnO2', 'Mn')]


@t('chemistry-7', 'জারণ সংখ্যা')
def c7c(r):
    f, el = r.choice(OXQ)
    a = atoms(f)
    known = 0
    for k, v in a.items():
        if k == el:
            continue
        known += OXSTATE[k] * v
    ox = Fr(-known, a[el])
    if f == 'H2O2':
        ox = Fr(-1)
    if ox.denominator != 1:
        raise Bad('frac')
    o = int(ox)
    fmt = lambda x: f'{x:+d}'
    return mcq(r, f'{sub(f)} যৌগে {el}-এর জারণ সংখ্যা কত?', fmt(o), [fmt(x) for x in (o - 2, o + 2, -o if o else 1, o - 1, o + 1) if x != o],
               'যৌগে সব পরমাণুর জারণ সংখ্যার যোগফল শূন্য। O = −2, H = +1, ক্ষার ধাতু = +1' + (' (পারঅক্সাইডে O = −1)' if f == 'H2O2' else ''),
               [f'{el}-এর জারণ সংখ্যা = {fmt(o)}'])


@t('chemistry-7', 'উৎপাদের ভর')
def c7d(r):
    lhs, rhs, _k = r.choice(REACTIONS)
    if any(f not in MASS and any(e not in MASS for e in atoms(f)) for _c, f in lhs + rhs):
        raise Bad('mass')
    (c1, f1), (c2, f2) = r.choice(lhs), r.choice(rhs)
    m1, m2 = molar(f1), molar(f2)
    n1 = r.choice([1, 2, 0.5])
    given = n1 * c1 * m1
    out = n1 * c2 * m2
    return mcq(r, f'{eq_text(lhs, rhs)} বিক্রিয়ায় {num(given)} g {sub(f1)} সম্পূর্ণ বিক্রিয়া করলে কত গ্রাম {sub(f2)} উৎপন্ন হবে?', f'{num(out)} g',
               [f'{num(n1 * m2)} g' if c2 != 1 else f'{num(out * 2)} g', f'{num(given)} g' if abs(given - out) > 0.02 * out else f'{num(out / 2)} g', f'{num(out * 2)} g', f'{num(out / 2)} g'],
               'সমতাকৃত সমীকরণের মোল অনুপাত ব্যবহার করো।', [f'{sub(f1)} = {num(m1)}, {sub(f2)} = {num(m2)}', f'{c1}×{num(m1)} g → {c2}×{num(m2)} g', f'{num(given)} g → {num(out)} g'])


# ---------------------------------------------------------------- 8 Chemistry and energy
BE = {'H-H': 436, 'Cl-Cl': 242, 'H-Cl': 431, 'O=O': 498, 'O-H': 463, 'N≡N': 945, 'N-H': 391, 'C-H': 414, 'C=O': 803, 'Br-Br': 193, 'H-Br': 366, 'I-I': 151, 'H-I': 299, 'F-F': 158, 'H-F': 565}
BEQ = [('H₂ + Cl₂ → 2HCl', {'H-H': 1, 'Cl-Cl': 1}, {'H-Cl': 2}), ('2H₂ + O₂ → 2H₂O', {'H-H': 2, 'O=O': 1}, {'O-H': 4}), ('N₂ + 3H₂ → 2NH₃', {'N≡N': 1, 'H-H': 3}, {'N-H': 6}),
       ('CH₄ + 2O₂ → CO₂ + 2H₂O', {'C-H': 4, 'O=O': 2}, {'C=O': 2, 'O-H': 4}), ('H₂ + Br₂ → 2HBr', {'H-H': 1, 'Br-Br': 1}, {'H-Br': 2}), ('H₂ + I₂ → 2HI', {'H-H': 1, 'I-I': 1}, {'H-I': 2}),
       ('H₂ + F₂ → 2HF', {'H-H': 1, 'F-F': 1}, {'H-F': 2})]


@t('chemistry-8', 'বন্ধন শক্তি থেকে ΔH')
def c8a(r):
    eq, br, fm = r.choice(BEQ)
    b = sum(BE[k] * v for k, v in br.items())
    f = sum(BE[k] * v for k, v in fm.items())
    dh = b - f
    data = ', '.join(f'{k} = {BE[k]}' for k in list(br) + list(fm))
    return mcq(r, f'{eq} বিক্রিয়ার ΔH কত? (বন্ধন শক্তি kJ/mol: {data})', f'{dh:+d} kJ/mol', [f'{-dh:+d} kJ/mol', f'{b + f:+d} kJ/mol', f'{dh // 2:+d} kJ/mol' if dh // 2 != dh else f'{dh - 50:+d} kJ/mol', f'{dh * 2:+d} kJ/mol'],
               'ΔH = ভাঙা বন্ধনের মোট শক্তি − গঠিত বন্ধনের মোট শক্তি', [f'ভাঙা = {b} kJ', f'গঠিত = {f} kJ', f'ΔH = {b} − {f} = {dh:+d} kJ/mol'])


@t('chemistry-8', 'তাপোৎপাদী না তাপহারী')
def c8b(r):
    dh = r.choice([-890, -286, -184, -92, -57, 178, 90, 131, 52, -393, 44, -242])
    kind = 'তাপোৎপাদী' if dh < 0 else 'তাপহারী'
    return mcq(r, f'কোনো বিক্রিয়ার ΔH = {dh:+d} kJ/mol হলে বিক্রিয়াটি কোন ধরনের?', f'{kind} বিক্রিয়া', [f'{k} বিক্রিয়া' for k in ('তাপোৎপাদী', 'তাপহারী', 'প্রশমন', 'তড়িৎবিশ্লেষণ') if k != kind],
               'ΔH ঋণাত্মক হলে তাপ নির্গত হয় (তাপোৎপাদী)।', [f'ΔH {"< 0" if dh < 0 else "> 0"} → {kind}'])


@t('chemistry-8', 'দহন তাপ থেকে নির্গত তাপ')
def c8c(r):
    f, dh = r.choice([('CH4', 890), ('C', 393), ('H2', 286), ('C2H5OH', 1367), ('C3H8', 2220)])
    m = molar(f)
    n = r.choice([0.5, 1, 2, 3, 5])
    mass = n * m
    q = n * dh
    return mcq(r, f'{sub(f)}-এর মোলার দহন তাপ {dh} kJ/mol। {num(mass)} g {sub(f)} পোড়ালে কত তাপ নির্গত হবে? ({sub(f)} = {num(m)})', f'{num(q)} kJ',
               [f'{num(mass * dh)} kJ', f'{num(dh / n)} kJ', f'{num(q * 2)} kJ', f'{num(q / 2)} kJ' if n != 1 else f'{num(q + 100)} kJ'],
               'তাপ = মোল × মোলার দহন তাপ', [f'মোল = {num(mass)} ÷ {num(m)} = {num(n)}', f'{num(n)} × {dh} = {num(q)} kJ'])


ELYSIS = [('গলিত NaCl', 'Na (ধাতু)', 'Cl₂ (গ্যাস)'), ('অম্লায়িত পানি', 'H₂ গ্যাস', 'O₂ গ্যাস'), ('গলিত PbBr₂', 'Pb (ধাতু)', 'Br₂'), ('CuSO₄ দ্রবণ (Cu তড়িৎদ্বার)', 'Cu জমা হয়', 'Cu দ্রবীভূত হয়')]


@t('chemistry-8', 'তড়িৎবিশ্লেষণে উৎপাদ')
def c8d(r):
    s, cat, an = r.choice(ELYSIS)
    which = r.choice(['ক্যাথোডে', 'অ্যানোডে'])
    c = cat if which == 'ক্যাথোডে' else an
    pool = [x for e in ELYSIS for x in e[1:]]
    return mcq(r, f'{s}-এর তড়িৎবিশ্লেষণে {which} কী পাওয়া যায়?', c, [p for p in r.sample(pool, len(pool)) if p != c],
               'ক্যাথোডে বিজারণ (ধনাত্মক আয়ন ইলেকট্রন পায়), অ্যানোডে জারণ।', src='fact')


@t('chemistry-8', 'জারণ ও বিজারণ চেনা')
def c8e(r):
    half, kind = r.choice([('Zn → Zn²⁺ + 2e⁻', 'জারণ'), ('Cu²⁺ + 2e⁻ → Cu', 'বিজারণ'), ('Fe²⁺ → Fe³⁺ + e⁻', 'জারণ'), ('Cl₂ + 2e⁻ → 2Cl⁻', 'বিজারণ'),
                           ('Na → Na⁺ + e⁻', 'জারণ'), ('2H⁺ + 2e⁻ → H₂', 'বিজারণ'), ('2Cl⁻ → Cl₂ + 2e⁻', 'জারণ'), ('Ag⁺ + e⁻ → Ag', 'বিজারণ')])
    return mcq(r, f'{half} অর্ধবিক্রিয়াটি কোন ধরনের?', kind, [k for k in ('জারণ', 'বিজারণ', 'প্রশমন', 'অধঃক্ষেপণ') if k != kind],
               'ইলেকট্রন ত্যাগ = জারণ, ইলেকট্রন গ্রহণ = বিজারণ', ['e⁻ ডান পাশে → ত্যাগ (জারণ); বাম পাশে → গ্রহণ (বিজারণ)'])


# ---------------------------------------------------------------- 9 Acids, bases and neutralisation
@t('chemistry-9', 'pH নির্ণয়')
def c9a(r):
    n = r.randint(1, 13)
    return mcq(r, f'কোনো দ্রবণে [H⁺] = 10⁻{str(n).translate(str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹"))} mol/L হলে pH কত?', n, [14 - n if 14 - n != n else n + 2, -n, n + 1, n * 10],
               'pH = −log[H⁺]', [f'pH = −log 10^−{n} = {n}'])


@t('chemistry-9', 'pH থেকে প্রকৃতি')
def c9b(r):
    p = r.choice([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13])
    kind = 'অম্লীয়' if p < 7 else ('নিরপেক্ষ' if p == 7 else 'ক্ষারীয়')
    return mcq(r, f'কোনো দ্রবণের pH = {p}। দ্রবণটি কেমন?', kind, [k for k in ('অম্লীয়', 'নিরপেক্ষ', 'ক্ষারীয়', 'লবণাক্ত (অম্ল-ক্ষার নির্ণয় করা যায় না)') if k != kind],
               'pH < 7 অম্লীয়, = 7 নিরপেক্ষ, > 7 ক্ষারীয় (25 °C)', [f'pH {p} → {kind}'])


@t('chemistry-9', 'pOH ও pH')
def c9c(r):
    p = r.randint(1, 13)
    if p == 7:
        raise Bad('same')
    return mcq(r, f'একটি দ্রবণের pOH = {p} হলে pH কত? (25 °C)', 14 - p, [p, 14 + p, 7 - p if 7 - p != 14 - p else 1, 14 - p + 1],
               'pH + pOH = 14', [f'14 − {p} = {14 - p}'])


@t('chemistry-9', 'প্রশমন (M₁V₁ = M₂V₂)')
def c9d(r):
    M1, V1 = r.choice([0.1, 0.2, 0.5, 1]), r.choice([10, 20, 25, 50])
    M2 = r.choice([0.1, 0.2, 0.25, 0.5, 1])
    V2 = M1 * V1 / M2
    if V2 != int(V2):
        raise Bad('frac')
    return mcq(r, f'{V1} mL {num(M1)} M NaOH দ্রবণকে প্রশমিত করতে {num(M2)} M HCl দ্রবণ কত mL লাগবে?', f'{num(V2)} mL',
               [f'{num(M2 * V1 / M1)} mL' if abs(M2 * V1 / M1 - V2) > 0.1 else f'{num(V2 * 3)} mL', f'{num(V1)} mL' if V1 != V2 else f'{num(V2 * 2)} mL', f'{num(V2 * 2)} mL', f'{num(V2 / 2)} mL'],
               'একক ক্ষারকীয়/একক অম্লে M₁V₁ = M₂V₂', [f'V₂ = {num(M1)} × {V1} ÷ {num(M2)} = {num(V2)} mL'])


INDICATORS = [('লিটমাস', 'অম্লে', 'লাল'), ('লিটমাস', 'ক্ষারে', 'নীল'), ('ফেনলফথালিন', 'ক্ষারে', 'গোলাপি'), ('ফেনলফথালিন', 'অম্লে', 'বর্ণহীন'), ('মিথাইল অরেঞ্জ', 'অম্লে', 'লাল'), ('মিথাইল অরেঞ্জ', 'ক্ষারে', 'হলুদ')]


@t('chemistry-9', 'নির্দেশকের বর্ণ')
def c9e(r):
    ind, med, col = r.choice(INDICATORS)
    return mcq(r, f'{ind} নির্দেশক {med} কোন বর্ণ ধারণ করে?', col, [c for c in ('লাল', 'নীল', 'গোলাপি', 'বর্ণহীন', 'হলুদ', 'সবুজ') if c != col][:5],
               'অম্ল-ক্ষার নির্দেশকের বর্ণ পরিবর্তনের সারণি মনে করো।', src='fact')


@t('chemistry-9', 'প্রশমনে লবণ')
def c9f(r):
    acid, base, salt = r.choice([('HCl', 'NaOH', 'NaCl'), ('H2SO4', 'KOH', 'K2SO4'), ('HNO3', 'NaOH', 'NaNO3'), ('HCl', 'KOH', 'KCl'), ('H2SO4', 'NaOH', 'Na2SO4'), ('HCl', 'Ca(OH)2', 'CaCl2'), ('HNO3', 'KOH', 'KNO3')])
    pool = ['NaCl', 'K2SO4', 'NaNO3', 'KCl', 'Na2SO4', 'CaCl2', 'KNO3', 'NaOH', 'H2O2']
    return mcq(r, f'{sub(acid)} ও {sub(base)}-এর প্রশমন বিক্রিয়ায় কোন লবণ উৎপন্ন হয়?', sub(salt), [sub(p) for p in r.sample(pool, len(pool)) if p != salt],
               'অম্লের ঋণাত্মক মূলক + ক্ষারকের ধনাত্মক মূলক = লবণ; সাথে পানি', [f'{sub(acid)} + {sub(base)} → {sub(salt)} + H₂O'])


# ---------------------------------------------------------------- 10 Mineral resources: metals and non-metals
ORES = [('Fe2O3', 'Fe', 'হেমাটাইট', 'লোহা'), ('Fe3O4', 'Fe', 'ম্যাগনেটাইট', 'লোহা'), ('Al2O3', 'Al', 'বক্সাইট (Al₂O₃)', 'অ্যালুমিনিয়াম'), ('ZnS', 'Zn', 'জিংক ব্লেন্ড', 'জিংক'),
        ('Cu2S', 'Cu', 'কপার গ্লান্স', 'কপার'), ('ZnCO3', 'Zn', 'ক্যালামাইন', 'জিংক'), ('PbS', 'Pb', 'গ্যালেনা', 'লেড'), ('CaCO3', 'Ca', 'চুনাপাথর', 'ক্যালসিয়াম')]


@t('chemistry-10', 'আকরিকে ধাতুর শতকরা পরিমাণ')
def c10a(r):
    f, el, name, metal = r.choice(ORES)
    m = molar(f)
    p = MASS[el] * atoms(f)[el] / m * 100
    return mcq(r, f'{name} ({sub(f)}) আকরিকে {metal}-এর শতকরা পরিমাণ কত?', f'{num(p)}%', [f'{num(100 - p)}%', f'{num(MASS[el] / m * 100)}%' if atoms(f)[el] > 1 else f'{num(p / 2)}%', f'{num(min(p + 10, 99))}%', f'{num(p - 8)}%'],
               'শতকরা = (ধাতুর মোট ভর ÷ আকরিকের আণবিক ভর) × 100', [f'{atoms(f)[el]} × {num(MASS[el])} ÷ {num(m)} × 100 = {num(p)}%'])


@t('chemistry-10', 'আকরিক চেনা')
def c10b(r):
    f, el, name, metal = r.choice(ORES[:-1])
    return mcq(r, f'{name} কোন ধাতুর আকরিক?', metal, list(dict.fromkeys(o[3] for o in ORES if o[3] != metal)) + ['সোডিয়াম'],
               'প্রধান আকরিকগুলোর নাম মনে রাখো।', [f'{name}: {sub(f)}'], src='fact')


@t('chemistry-10', 'আকরিক থেকে ধাতুর ভর')
def c10c(r):
    f, el, name, metal = r.choice(ORES[:5])
    m = molar(f)
    mass = r.choice([100, 200, 320, 480, 500, 1000])
    out = mass * MASS[el] * atoms(f)[el] / m
    return mcq(r, f'{mass} kg বিশুদ্ধ {sub(f)} থেকে সর্বোচ্চ কত kg {metal} পাওয়া সম্ভব?', f'{num(out)} kg',
               [f'{num(mass - out)} kg', f'{num(mass * MASS[el] / m)} kg' if atoms(f)[el] > 1 else f'{num(out / 2)} kg', f'{num(out * 1.2)} kg', f'{num(mass)} kg'],
               'ধাতুর ভর = আকরিকের ভর × (ধাতুর মোট ভর ÷ আণবিক ভর)', [f'{mass} × {atoms(f)[el]}×{num(MASS[el])} ÷ {num(m)} = {num(out)} kg'])


ACTIVITY = ['K', 'Na', 'Ca', 'Mg', 'Al', 'Zn', 'Fe', 'Pb', 'H', 'Cu', 'Ag', 'Au']


@t('chemistry-10', 'সক্রিয়তা সিরিজ')
def c10d(r):
    a, b = sorted(r.sample([x for x in ACTIVITY if x != 'H'], 2), key=ACTIVITY.index)
    salt = {'Cu': 'CuSO₄', 'Ag': 'AgNO₃', 'Pb': 'Pb(NO₃)₂', 'Fe': 'FeSO₄', 'Zn': 'ZnSO₄', 'Mg': 'MgSO₄', 'Al': 'Al₂(SO₄)₃', 'Au': 'AuCl₃', 'Ca': 'CaCl₂', 'Na': 'NaCl', 'K': 'KCl'}[b]
    return mcq(r, f'{a} ধাতুর একটি টুকরা {salt} দ্রবণে রাখলে কী ঘটবে? (সক্রিয়তা সিরিজ: {" > ".join(ACTIVITY)})', f'{a}, {b}-কে প্রতিস্থাপন করবে',
               [f'{b}, {a}-কে প্রতিস্থাপন করবে', 'কোনো বিক্রিয়া হবে না', 'হাইড্রোজেন গ্যাস উৎপন্ন হবে না, শুধু দ্রবণ গরম হবে', f'{a} দ্রবণে ভেসে থাকবে'],
               'সক্রিয়তা সিরিজে ওপরের ধাতু নিচের ধাতুকে তার লবণ থেকে প্রতিস্থাপন করে।', [f'{a} সিরিজে {b}-এর ওপরে'])


# ---------------------------------------------------------------- 11 Mineral resources: fossils (hydrocarbons)
ALK = {1: 'মিথেন', 2: 'ইথেন', 3: 'প্রোপেন', 4: 'বিউটেন', 5: 'পেন্টেন', 6: 'হেক্সেন', 7: 'হেপটেন', 8: 'অকটেন'}
ENE = {2: 'ইথিন', 3: 'প্রোপিন', 4: 'বিউটিন', 5: 'পেন্টিন'}
YNE = {2: 'ইথাইন', 3: 'প্রোপাইন', 4: 'বিউটাইন'}


def cxhy(n, h):
    s = 'C' + (str(n) if n > 1 else '') + 'H' + str(h)
    return sub(s)


@t('chemistry-11', 'অ্যালকেনের সংকেত')
def c11a(r):
    n = r.randint(1, 8)
    return mcq(r, f'{ALK[n]}-এর আণবিক সংকেত কোনটি?', cxhy(n, 2 * n + 2), [cxhy(n, 2 * n), cxhy(n, 2 * n - 2) if n > 1 else cxhy(n, 3), cxhy(n, 2 * n + 4), cxhy(n + 1, 2 * n + 2)],
               'অ্যালকেনের সাধারণ সংকেত CₙH₂ₙ₊₂', [f'n = {n} → {cxhy(n, 2 * n + 2)}'])


@t('chemistry-11', 'হাইড্রোকার্বনের শ্রেণি')
def c11b(r):
    n = r.randint(2, 6)
    kind, h = r.choice([('অ্যালকেন', 2 * n + 2), ('অ্যালকিন', 2 * n), ('অ্যালকাইন', 2 * n - 2)])
    return mcq(r, f'{cxhy(n, h)} কোন শ্রেণির হাইড্রোকার্বন?', kind, [k for k in ('অ্যালকেন', 'অ্যালকিন', 'অ্যালকাইন', 'অ্যারোমেটিক') if k != kind],
               'CₙH₂ₙ₊₂ অ্যালকেন, CₙH₂ₙ অ্যালকিন, CₙH₂ₙ₋₂ অ্যালকাইন', [f'n = {n}, H = {h}'])


@t('chemistry-11', 'হাইড্রোকার্বনের আণবিক ভর')
def c11c(r):
    n = r.randint(1, 8)
    h = r.choice([2 * n + 2] + ([2 * n, 2 * n - 2] if n > 1 else []))
    m = 12 * n + h
    return mcq(r, f'{cxhy(n, h)}-এর আণবিক ভর কত?', m, [12 * n, 12 * n + 2 * h, m + 14, 6 * n + h],
               'C = 12, H = 1', [f'12×{n} + 1×{h} = {m}'])


@t('chemistry-11', 'দহনে অক্সিজেনের মোল')
def c11d(r):
    n = r.randint(1, 5)
    o2 = Fr(3 * n + 1, 2)
    return mcq(r, f'1 মোল {ALK[n]} ({cxhy(n, 2 * n + 2)}) সম্পূর্ণ দহনে কত মোল O₂ লাগে?', num(o2), [num(Fr(2 * n + 1, 2)) if Fr(2 * n + 1, 2) != o2 else num(o2 + 1), str(n), num(o2 + 1), num(2 * o2)],
               'CₙH₂ₙ₊₂ + (3n + 1)/2 O₂ → nCO₂ + (n + 1)H₂O', [f'(3×{n} + 1)/2 = {num(o2)}'])


@t('chemistry-11', 'দহনে CO₂ এর মোল')
def c11e(r):
    n = r.randint(1, 8)
    m = 12 * n + 2 * n + 2
    k = r.choice([1, 2, 3])
    return mcq(r, f'{k * m} g {ALK[n]} সম্পূর্ণ দহনে কত মোল CO₂ উৎপন্ন হবে? ({ALK[n]} = {m})', f'{k * n} mol', [f'{k * (n + 1)} mol', f'{k} mol' if n != 1 else f'{k + 2} mol', f'{k * n * 2} mol', f'{num(Fr(k * (3 * n + 1), 2))} mol'],
               'প্রতিটি C পরমাণু থেকে একটি CO₂ অণু', [f'মোল = {k * m} ÷ {m} = {k}', f'CO₂ = {k} × {n} = {k * n} mol'])


@t('chemistry-11', 'অ্যালকিন/অ্যালকাইনের নাম')
def c11f(r):
    if r.random() < .5:
        n = r.randint(2, 5)
        c, f = ENE[n], cxhy(n, 2 * n)
        pool = [ALK[n], YNE.get(n, 'পেন্টাইন'), ENE[n % 4 + 2] if ENE[n % 4 + 2] != c else 'হেক্সিন', ALK[n + 1]]
    else:
        n = r.randint(2, 4)
        c, f = YNE[n], cxhy(n, 2 * n - 2)
        pool = [ALK[n], ENE[n], YNE[n % 3 + 2] if YNE[n % 3 + 2] != c else 'পেন্টাইন', ALK[n + 1]]
    return mcq(r, f'{f} যৌগটির IUPAC নাম কী?', c, pool, 'কার্বন সংখ্যা ও বন্ধনের ধরন (-েন, -িন, -াইন) দেখো।', [f'{f} → {c}'])


# ---------------------------------------------------------------- 12 Chemistry in our lives
FERT = [('CO(NH2)2', 'ইউরিয়া'), ('NH4NO3', 'অ্যামোনিয়াম নাইট্রেট'), ('(NH4)2SO4', 'অ্যামোনিয়াম সালফেট'), ('NH4Cl', 'অ্যামোনিয়াম ক্লোরাইড'), ('NH3', 'অ্যামোনিয়া')]


@t('chemistry-12', 'সারে নাইট্রোজেনের শতকরা পরিমাণ')
def c12a(r):
    f, name = r.choice(FERT)
    m = molar(f)
    p = 14 * atoms(f)['N'] / m * 100
    return mcq(r, f'{name} ({sub(f)}) সারে নাইট্রোজেনের শতকরা পরিমাণ কত?', f'{num(p)}%', [f'{num(14 / m * 100)}%' if atoms(f)['N'] > 1 else f'{num(p * 2)}%', f'{num(100 - p)}%', f'{num(p + 10)}%', f'{num(p / 3)}%'],
               'শতকরা N = (N-এর মোট ভর ÷ আণবিক ভর) × 100', [f'{atoms(f)["N"]} × 14 ÷ {num(m)} × 100 = {num(p)}%'])


@t('chemistry-12', 'সার থেকে নাইট্রোজেনের ভর')
def c12b(r):
    f, name = r.choice(FERT[:4])
    m = molar(f)
    mass = r.choice([10, 20, 50, 60, 100, 132, 160])
    nmass = mass * 14 * atoms(f)['N'] / m
    return mcq(r, f'{mass} kg {name} ({sub(f)}) থেকে মাটিতে কত kg নাইট্রোজেন যোগ হয়?', f'{num(nmass)} kg', [f'{num(mass - nmass)} kg', f'{num(nmass * 2)} kg', f'{num(nmass / 2)} kg', f'{num(mass * 14 / m)} kg' if atoms(f)['N'] > 1 else f'{num(nmass * 3)} kg'],
               'N-এর ভর = সারের ভর × N-এর ভগ্নাংশ', [f'{mass} × {atoms(f)["N"] * 14} ÷ {num(m)} = {num(nmass)} kg'])


@t('chemistry-12', 'খাদ্যের অম্ল-ক্ষার')
def c12c(r):
    item, kind = r.choice([('লেবুর রস', 'অম্লীয়'), ('ভিনেগার', 'অম্লীয়'), ('টমেটোর রস', 'অম্লীয়'), ('চুনের পানি', 'ক্ষারীয়'), ('সাবান পানি', 'ক্ষারীয়'),
                           ('খাবার সোডার দ্রবণ', 'ক্ষারীয়'), ('বিশুদ্ধ পানি', 'নিরপেক্ষ'), ('মিল্ক অব ম্যাগনেসিয়া', 'ক্ষারীয়')])
    return mcq(r, f'{item} সাধারণত কেমন প্রকৃতির?', kind, [k for k in ('অম্লীয়', 'ক্ষারীয়', 'নিরপেক্ষ', 'জারক') if k != kind], 'নিত্য ব্যবহার্য দ্রব্যের pH মনে করো।', src='fact')


@t('chemistry-12', 'রাসায়নিক নাম ও সংকেত')
def c12d(r):
    pairs = [('খাবার লবণ', 'NaCl'), ('খাবার সোডা (বেকিং সোডা)', 'NaHCO3'), ('কাপড় কাচা সোডা', 'Na2CO3'), ('চুনাপাথর', 'CaCO3'), ('কস্টিক সোডা', 'NaOH'), ('ফিটকিরি', 'K2SO4.Al2(SO4)3.24H2O'),
             ('তুঁতে', 'CuSO4.5H2O'), ('চুন (কলিচুন)', 'CaO'), ('ভিনেগারের অম্ল', 'CH3COOH')]
    name, f = r.choice(pairs)
    return mcq(r, f'{name}-এর রাসায়নিক সংকেত কোনটি?', sub(f).replace('.', '·'), [sub(p[1]).replace('.', '·') for p in r.sample(pairs, len(pairs)) if p[1] != f], 'নিত্য ব্যবহার্য রাসায়নিক দ্রব্যের সংকেত।', src='fact')
