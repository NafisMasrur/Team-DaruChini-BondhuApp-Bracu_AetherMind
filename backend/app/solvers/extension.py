"""Narrow, deterministic recognizers for standalone exercises."""
import re
import sympy as sp
from .base import Solver, Result, Step, register

def digits(text):
    return text.translate(str.maketrans("০১২৩৪৫৬৭৮৯−", "0123456789-"))

def circuit(text):
    t = digits(text).lower()
    parallel = bool(re.search(r"parallel|সমান্তরাল|সমান্তর|somantoral", t))
    series = bool(re.search(r"series|শ্রেণি|শ্রেণী|সিরিজ", t))
    if parallel == series:
        return
    if not re.search(r"(?:equivalent|effective|net|total|combined|overall|resultant)\s+resistance|"
                     r"(?:what(?:'s| is)?|how much|find|calculate|determine)\s+(?:the\s+)?resistance\b|"
                     r"resistance\s+(?:do|will|koto)|তুল্য\s*রোধ|মোট রোধ|কার্যকর রোধ|রোধ কত|tullo\s*rodh", t):
        return
    # Do not treat an arbitrary preceding number (battery voltage, count,
    # question index, etc.) as ohms. Share units only inside a numeric list.
    values = []
    pending = []
    end = 0
    for m in re.finditer(r"(\d+(?:\.\d+)?)(?:\s*(k|কিলো)?\s*(ohms?\b|ω|ওহম|ওম))?", t):
        if m.start() and t[m.start()-1] in "-./":
            return
        if pending and not re.fullmatch(r"\s*(?:,|and|ও|এবং|আর|&)\s*", t[end:m.start()]):
            return
        pending.append(m[1])
        end = m.end()
        if m[3]:
            factor = 1000 if m[2] else 1
            values.extend(str(sp.Rational(x)*factor) for x in pending)
            pending.clear()
    if not pending and len(values) >= 2 and all(sp.Rational(x) > 0 for x in values):
        return dict(values=values, parallel=parallel)

def resistance(p):
    nums=[sp.Rational(str(v)) for v in p['values']]
    if not all(x>0 for x in nums):
        raise ValueError()
    if p['parallel']:
        rule='1/R = '+' + '.join(f'1/({x})' for x in nums)
        result=1/sum(1/x for x in nums)
    else:
        rule='R = '+' + '.join(map(str,nums))
        result=sum(nums)
    ans=f'R = {result} Ω'
    return Result('phy_network',ans,ans,[Step(rule,rule),Step(ans,ans)],'সংযোগের ধরন দেখো।','Check the connection type.',result)

register(Solver('phy_network',11,'তুল্যরোধ','Equivalent resistance',{'values':'positive resistances in ohms','parallel':'boolean'},circuit,resistance,subject='physics'))

def polynomial(text):
    t=digits(text).lower().strip().rstrip('।?')
    # Common phrasings: "Differentiate X with respect to x", "Find the integral
    # of X dx", "Find the derivative of X", "X এর অন্তরীকরণ করো".
    t=re.sub(r'\s+with respect to x$','',t)
    t=re.sub(r'^find (the )?(integral|derivative) of ',r'\2 ',t)
    t=t.replace('integral ','integrate ',1).replace('derivative ','differentiate ',1)
    m=re.fullmatch(r'(differentiate|integrate|অন্তরীকরণ করো?|যোগজীকরণ করো?)\s+(.+)',t)
    if not m:
        m2=re.fullmatch(r'(.+?)\s+এর\s+(অন্তরীকরণ|যোগজীকরণ)\s*করো?',t)
        if m2:
            m=(m2[0],m2[2],m2[1])
    if not m or len(t)>200:
        return
    x=sp.Symbol('x')
    expr=0
    if re.search(r'\d\s+\d',m[2]):
        return
    raw=m[2].replace(' ','')
    if m[1].startswith(('integrate','যোগ')):
        raw=raw.removesuffix('dx')
    terms=re.findall(r'[+-]?[^+-]+',raw)
    if not terms or ''.join(terms)!=raw:
        return
    for term in terms:
        match=re.fullmatch(r'([+-]?)(\d+(?:\.\d+)?)?(x(?:\^(\d{1,2}))?)?',term.replace('*x','x') if re.match(r'^[+-]?\d+(?:\.\d+)?\*x',term) and term.count('*')==1 else term)
        if not match or not (match[2] or match[3]):
            return
        expr+=(-1 if match[1]=='-' else 1)*sp.Rational(match[2] or '1')*x**(int(match[4] or 1) if match[3] else 0)
    return dict(expr=expr,integral=m[1].startswith(('integrate','যোগ')))

def calculus(p):
    x=sp.Symbol('x')
    integral=p['integral']
    apply=lambda t:sp.integrate(t,x) if integral else sp.diff(t,x)
    show=lambda t:str(t).replace('**','^')
    rule='∫ x^n dx = x^(n+1)/(n+1) + C' if integral else 'd(x^n)/dx = n x^(n−1)'
    steps=[Step(rule,rule)]
    for term in sp.Add.make_args(p['expr']):
        line=f'{show(term)} → {show(apply(term))}'
        steps.append(Step(line,line))
    ans=show(apply(p['expr']))+(' + C' if integral else '')
    return Result('poly_integral' if integral else 'poly_derivative',ans,ans,steps,rule,rule)

def register_polynomial(tid,chapter,bn,en,integral):
    def recognize(text):
        p=polynomial(text)
        return p if p and p['integral']==integral else None
    register(Solver(tid,chapter,bn,en,{},recognize,calculus))

register_polynomial('poly_derivative',9,'বহুপদীর অন্তরীকরণ','Polynomial differentiation',False)
register_polynomial('poly_integral',10,'বহুপদীর যোগজীকরণ','Polynomial integration',True)


def _probability(text):
    """Dice and coin probability: even/odd/prime/comparison/specific face, head/tail."""
    t = digits(text).lower()
    if not re.search(r'probability|সম্ভাবনা|sombhabona', t):
        return
    if re.search(r'dice|die|ছক্কা|chokka', t):
        faces = list(range(1, 7))
        if re.search(r'even|জোড়|jor', t):
            good = [f for f in faces if f % 2 == 0]; what = ('জোড় সংখ্যা', 'an even number')
        elif re.search(r'odd|বিজোড়|bijor', t):
            good = [f for f in faces if f % 2 == 1]; what = ('বিজোড় সংখ্যা', 'an odd number')
        elif re.search(r'prime|মৌলিক|moulik', t):
            good = [2, 3, 5]; what = ('মৌলিক সংখ্যা', 'a prime number')
        else:
            m = re.search(r'(greater than|more than|এর চেয়ে বড়|থেকে বড়|>)\s*(\d)', t) or re.search(r'(\d)\s*(এর চেয়ে বড়|থেকে বড়)', t)
            m2 = re.search(r'(less than|এর চেয়ে ছোট|থেকে ছোট|<)\s*(\d)', t) or re.search(r'(\d)\s*(এর চেয়ে ছোট|থেকে ছোট)', t)
            if m:
                n = int(re.search(r'\d', m[0]).group()); good = [f for f in faces if f > n]; what = (f'{n} এর চেয়ে বড় সংখ্যা', f'a number greater than {n}')
            elif m2:
                n = int(re.search(r'\d', m2[0]).group()); good = [f for f in faces if f < n]; what = (f'{n} এর চেয়ে ছোট সংখ্যা', f'a number less than {n}')
            else:
                m3 = re.search(r'\b([1-6])\b', t)
                if not m3:
                    return
                good = [int(m3[1])]; what = (f'{m3[1]} পাওয়া', f'getting {m3[1]}')
        return dict(good=good, total=6, what=what)
    if re.search(r'coin|মুদ্রা|mudra', t):
        if re.search(r'head|হেড', t):
            return dict(good=[1], total=2, what=('হেড', 'head'))
        if re.search(r'tail|টেল', t):
            return dict(good=[1], total=2, what=('টেল', 'tail'))
    return

def _solve_probability(p):
    import math
    g, total = len(p['good']), p['total']
    d = math.gcd(g, total)
    ans = f"{g // d}/{total // d}" if total // d != 1 else "1"
    steps = [Step('সম্ভাবনা = অনুকূল ফলাফল ÷ মোট ফলাফল', 'Probability = favourable outcomes ÷ total outcomes'),
             Step(f"{p['what'][0]}: {g}টি অনুকূল, মোট {total}টি → {g}/{total} = {ans}",
                  f"{p['what'][1]}: {g} favourable of {total} → {g}/{total} = {ans}")]
    return Result('probability', ans, ans, steps,
                  'আগে মোট ফলাফল গুনো, তারপর অনুকূলগুলো।',
                  'Count all outcomes first, then the favourable ones.', sp.Rational(g, total))

register(Solver('probability', 17, 'সম্ভাবনা (ছক্কা ও মুদ্রা)', 'Probability (dice and coin)',
                {'good': 'favourable faces', 'total': 'total outcomes'}, _probability, _solve_probability,
                ['একটি ছক্কা নিক্ষেপে জোড় সংখ্যা পাওয়ার সম্ভাবনা কত?',
                 'What is the probability of getting a prime number on a dice?']))

# ---- Book exercise types found unsolved in the chapter-by-chapter coverage pass ----

def _nums(t):
    return [float(x) for x in re.findall(r'\d+(?:\.\d+)?', digits(t))]

def _rec_ages_ratio(text):
    t = digits(text).lower()
    if not re.search(r'বয়স|age', t):
        return
    ratios = re.findall(r'(\d+)\s*:\s*(\d+)', t)
    age = re.search(r'বয়স\s*(\d+)\s*বছর|age is\s*(\d+)', t)
    if len(ratios) >= 2 and age and re.search(r'কত বছর পরে|after how many years|কত বছর পর', t):
        return dict(r1=[int(ratios[0][0]), int(ratios[0][1])],
                    r2=[int(ratios[1][0]), int(ratios[1][1])],
                    age=float(age.group(1) or age.group(2)))

def _solve_ages_ratio(p):
    (a, b), (c, d), age = p['r1'], p['r2'], sp.nsimplify(p['age'])
    unit = age / a
    first, second = age, unit * b
    x = sp.Symbol('x')
    sol = sp.solve(sp.Eq((first + x) / (second + x), sp.Rational(c, d)), x)
    if not sol or sol[0] < 0:
        raise ValueError('no future year')
    yrs = sp.nsimplify(sol[0])
    steps = [Step(f"বর্তমান বয়স {first} ও {second} বছর", f"Present ages are {first} and {second} years"),
             Step(f"({first} + x)/({second} + x) = {c}/{d} → x = {yrs}",
                  f"({first} + x)/({second} + x) = {c}/{d} → x = {yrs}")]
    return Result('ages_ratio_future', f"{yrs} years", f"{yrs} বছর পরে", steps,
                  'দুজনের বয়সেই একই x যোগ হয়।', 'The same x is added to both ages.', yrs)

register(Solver('ages_ratio_future', 11, 'বয়সের অনুপাত (ভবিষ্যৎ)', 'Age ratio in future years',
                {'r1': 'present ratio', 'r2': 'future ratio', 'age': 'first person age'},
                _rec_ages_ratio, _solve_ages_ratio,
                ['আরিফ ও আকিবের বয়সের অনুপাত 5 : 3, আরিফের বয়স 20 বছর হলে, কত বছর পরে তাদের বয়সের অনুপাত 7 : 5 হবে?']))

def _rec_perimeter_ratio(text):
    t = digits(text).lower()
    if not re.search(r'পরিসীমা|perimeter', t):
        return
    m = re.search(r'(\d+)\s*:\s*(\d+)\s*:\s*(\d+)', t)
    ns = _nums(t)
    if m and len(ns) >= 4:
        ratio = [int(m.group(i)) for i in (1, 2, 3)]
        per = max(n for n in ns if n not in ratio) if any(n not in ratio for n in ns) else None
        if per:
            return dict(perimeter=per, ratio=ratio)

def _solve_perimeter_ratio(p):
    per, ratio = sp.nsimplify(p['perimeter']), p['ratio']
    unit = per / sum(ratio)
    sides = [unit * r for r in ratio]
    ans = ', '.join(str(s) for s in sides)
    steps = [Step(f"অনুপাতের যোগফল {sum(ratio)}, এক ভাগ = {per}/{sum(ratio)} = {unit}",
                  f"Ratio sum {sum(ratio)}, one part = {per}/{sum(ratio)} = {unit}"),
             Step(f"বাহুগুলো {ans}", f"Sides are {ans}")]
    return Result('perimeter_ratio_sides', ans, ans, steps,
                  'পরিসীমাকে অনুপাতের যোগফল দিয়ে ভাগ করো।',
                  'Divide the perimeter by the sum of the ratio.', tuple(float(s) for s in sides))

register(Solver('perimeter_ratio_sides', 14, 'পরিসীমা ও বাহুর অনুপাত', 'Perimeter split by side ratio',
                {'perimeter': 'perimeter', 'ratio': 'side ratio'}, _rec_perimeter_ratio, _solve_perimeter_ratio,
                ['একটি ত্রিভুজের পরিসীমা 45 সে.মি.। বাহুগুলোর অনুপাত 3 : 5 : 7 হলে প্রত্যেক বাহু নির্ণয় করো।']))

_WORD_NUM = {'twice': 2, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}

def _rec_father_son(text):
    t = digits(text).lower()
    m = re.search(r'(\d+)\s*years ago.*?(\w+)\s*times.*?after\s*(\d+)\s*years.*?(twice|(\w+)\s*times)', t)
    if m and m.group(2) in _WORD_NUM and (m.group(4) == 'twice' or m.group(5) in _WORD_NUM):
        return dict(ago=int(m.group(1)), k1=_WORD_NUM[m.group(2)],
                    later=int(m.group(3)), k2=2 if m.group(4) == 'twice' else _WORD_NUM[m.group(5)])

def _solve_father_son(p):
    f, s = sp.symbols('f s')
    sol = sp.solve([sp.Eq(f - p['ago'], p['k1'] * (s - p['ago'])),
                    sp.Eq(f + p['later'], p['k2'] * (s + p['later']))], [f, s], dict=True)
    if not sol:
        raise ValueError('no solution')
    F, S = sol[0][f], sol[0][s]
    steps = [Step(f"f − {p['ago']} = {p['k1']}(s − {p['ago']}), f + {p['later']} = {p['k2']}(s + {p['later']})",
                  f"f − {p['ago']} = {p['k1']}(s − {p['ago']}), f + {p['later']} = {p['k2']}(s + {p['later']})"),
             Step(f"f = {F}, s = {S}", f"f = {F}, s = {S}")]
    return Result('ages_father_son', f"Father {F} years, son {S} years",
                  f"পিতা {F} বছর, পুত্র {S} বছর", steps,
                  'বর্তমান বয়স ধরে দুটি সমীকরণ লেখো।',
                  'Let present ages be f and s, write two equations.', (float(F), float(S)))

register(Solver('ages_father_son', 12, 'পিতা-পুত্রের বয়স', 'Father and son ages',
                {'ago': 'years ago', 'k1': 'multiple then', 'later': 'years later', 'k2': 'multiple later'},
                _rec_father_son, _solve_father_son,
                ["8 years ago, father's age was eight times the age of his son. After 10 years, father's age will be twice the age of the son. What are their present ages?"]))

def _rec_ap_sum_given(text):
    t = digits(text)
    pairs = re.findall(r'প্রথম\s*(\d+)\s*পদের সমষ্টি\s*(\d+)', t)
    ask = re.findall(r'প্রথম\s*(\d+)\s*পদের সমষ্টি', t)
    if len(pairs) >= 2 and len(ask) >= 3:
        return dict(given=[[int(a), int(b)] for a, b in pairs[:2]], k=int(ask[2]))

def _solve_ap_sum_given(p):
    (m, sm), (n, sn), k = p['given'][0], p['given'][1], p['k']
    a, d = sp.symbols('a d')
    sol = sp.solve([sp.Eq(m / 2 * (2 * a + (m - 1) * d), sm),
                    sp.Eq(n / 2 * (2 * a + (n - 1) * d), sn)], [a, d], dict=True)
    if not sol:
        raise ValueError('no solution')
    A, D = sol[0][a], sol[0][d]
    v = sp.nsimplify(k / 2 * (2 * A + (k - 1) * D))
    steps = [Step(f"Sₙ = n/2 × {{2a + (n−1)d}} দিয়ে a = {A}, d = {D}",
                  f"Using Sₙ = n/2 × (2a + (n−1)d), a = {A}, d = {D}"),
             Step(f"প্রথম {k} পদের সমষ্টি = {v}", f"Sum of first {k} terms = {v}")]
    return Result('ap_sum_given', str(v), str(v), steps,
                  'দুটি সমষ্টি থেকে a ও d বের করো।', 'Find a and d from the two sums.', v)

register(Solver('ap_sum_given', 13, 'সমান্তর ধারার সমষ্টি দেওয়া আছে', 'AP sum from given sums',
                {'given': '[[m, Sm], [n, Sn]]', 'k': 'terms asked'}, _rec_ap_sum_given, _solve_ap_sum_given,
                ['একটি সমান্তর ধারার প্রথম 12 পদের সমষ্টি 144 এবং প্রথম 20 পদের সমষ্টি 560 হলে, এর প্রথম 6 পদের সমষ্টি নির্ণয় করো।']))

_ORDINAL_BN = {'প্রথম': 1, 'দ্বিতীয়': 2, 'তৃতীয়': 3, 'চতুর্থ': 4, 'পঞ্চম': 5, 'ষষ্ঠ': 6, 'সপ্তম': 7, 'অষ্টম': 8, 'নবম': 9, 'দশম': 10}

def _rec_gp_first_second(text):
    t = digits(text)
    m = re.search(r'গুণোত্তর ধারার প্রথম ও দ্বিতীয় পদ যথাক্রমে\s*(\d+(?:\.\d+)?)\s*এবং\s*(\d+(?:\.\d+)?)', t)
    if not m:
        return
    n = None
    for word, val in _ORDINAL_BN.items():
        if word + ' পদ' in t.split('যথাক্রমে')[-1]:
            n = val
    if n and n > 2:
        return dict(a=float(m.group(1)), b=float(m.group(2)), n=n)

def _solve_gp_first_second(p):
    a, b, n = sp.nsimplify(p['a']), sp.nsimplify(p['b']), p['n']
    r = b / a
    v = sp.nsimplify(a * r ** (n - 1))
    steps = [Step(f"সাধারণ অনুপাত r = {b}/{a} = {r}", f"Common ratio r = {b}/{a} = {r}"),
             Step(f"{n}তম পদ = arⁿ⁻¹ = {a} × ({r})^{n - 1} = {v}",
                  f"Term {n} = arⁿ⁻¹ = {a} × ({r})^{n - 1} = {v}")]
    return Result('gp_first_second', str(v), str(v), steps,
                  'আগে সাধারণ অনুপাত বের করো।', 'Find the common ratio first.', v)

register(Solver('gp_first_second', 13, 'গুণোত্তর ধারা (প্রথম দুই পদ)', 'GP from first two terms',
                {'a': 'first term', 'b': 'second term', 'n': 'term asked'},
                _rec_gp_first_second, _solve_gp_first_second,
                ['একটি গুণোত্তর ধারার প্রথম ও দ্বিতীয় পদ যথাক্রমে 27 এবং 9 হলে, ধারাটির পঞ্চম পদ নির্ণয় করো।']))

def _rec_parallelogram_diagonal(text):
    t = digits(text).lower()
    if not re.search(r'সামান্তরিক|parallelogram', t) or not re.search(r'অপর কর্ণ|other diagonal|smaller diagonal|ক্ষুদ্রতম কর্ণ', t):
        return
    if re.search(r'ক্ষেত্রফল|area', t) or not re.search(r'বাহু|sides', t):
        return
    ns = _nums(t)
    if len(ns) >= 3:
        return dict(a=ns[0], b=ns[1], d1=ns[2])

def _solve_parallelogram_diagonal(p):
    a, b, d1 = (sp.nsimplify(p[k]) for k in ('a', 'b', 'd1'))
    d2 = sp.sqrt(2 * a**2 + 2 * b**2 - d1**2)
    v = sp.nsimplify(d2)
    steps = [Step('সামান্তরিকের কর্ণদ্বয়ের বর্গের যোগফল = বাহুদ্বয়ের বর্গের যোগফলের দ্বিগুণ',
                  'Sum of squares of diagonals = twice the sum of squares of sides'),
             Step(f"d₂ = √(2×{a}² + 2×{b}² − {d1}²) = {v} ≈ {float(d2):.2f}",
                  f"d₂ = √(2×{a}² + 2×{b}² − {d1}²) = {v} ≈ {float(d2):.2f}")]
    return Result('parallelogram_diagonal', f"{v} ≈ {float(d2):.2f}", f"{v} ≈ {float(d2):.2f}", steps,
                  'কর্ণের সূত্র: d₁² + d₂² = 2(a² + b²)।',
                  'Use d₁² + d₂² = 2(a² + b²).', float(d2))

register(Solver('parallelogram_diagonal', 16, 'সামান্তরিকের অপর কর্ণ', 'Other diagonal of a parallelogram',
                {'a': 'side', 'b': 'side', 'd1': 'known diagonal'},
                _rec_parallelogram_diagonal, _solve_parallelogram_diagonal,
                ['একটি সামান্তরিকের বাহুর দৈর্ঘ্য 12 মিটার ও 8 মিটার এবং ক্ষুদ্রতম কর্ণটি 10 মিটার হলে, অপর কর্ণটির দৈর্ঘ্য নির্ণয় করো।']))

def _rec_regular_polygon(text):
    t = digits(text).lower()
    shapes = {'পঞ্চভুজ': 5, 'pentagon': 5, 'সপ্তভুজ': 7, 'heptagon': 7, 'অষ্টভুজ': 8, 'octagon': 8}
    n = next((v for k, v in shapes.items() if k in t), None)
    if n and re.search(r'সুষম|regular', t) and re.search(r'ক্ষেত্রফল|area', t) and re.search(r'বাহু|side|কেন্দ্র থেকে|centre to the vertex|center to the vertex', t):
        ns = _nums(t)
        if ns:
            return dict(n=n, side=ns[0])

def _solve_regular_polygon(p):
    n, a = p['n'], sp.nsimplify(p['side'])
    v = n * a**2 / (4 * sp.tan(sp.pi / n))
    steps = [Step(f"সুষম {n}-ভুজের ক্ষেত্রফল = n·a²/(4·tan(π/n))",
                  f"Area of a regular {n}-gon = n·a²/(4·tan(π/n))"),
             Step(f"= {n}×{a}²/(4·tan(π/{n})) ≈ {float(v):.2f}",
                  f"= {n}×{a}²/(4·tan(π/{n})) ≈ {float(v):.2f}")]
    return Result('regular_polygon_area', f"≈ {float(v):.2f} (unit²)", f"≈ {float(v):.2f} (বর্গ একক)", steps,
                  'কেন্দ্র থেকে ত্রিভুজে ভাগ করে ভাবো।',
                  'Split it into triangles from the centre.', float(v))

register(Solver('regular_polygon_area', 16, 'সুষম বহুভুজের ক্ষেত্রফল', 'Area of a regular polygon',
                {'n': 'number of sides', 'side': 'side length'},
                _rec_regular_polygon, _solve_regular_polygon,
                ['একটি সুষম পঞ্চভুজের প্রতিবাহুর দৈর্ঘ্য 4 সে.মি. হলে, এর ক্ষেত্রফল নির্ণয় করো।']))

# ---- Figure maths: data stated in words (photo/figure values typed or OCR'd) ----
# A figure problem is only solved when the values that live in the picture are
# stated in words. When they are not, routers/ask.py asks the student to fill
# them in (figure-data confirm flow) instead of guessing.

def _num(t, *labels):
    for label in labels:
        m = re.search(label + r'[^\d]{0,24}(\d+(?:\.\d+)?)', t)
        if m:
            return float(m.group(1))

def _rec_circle_theorem(text):
    t = digits(text).lower()
    # Tangent-radius: radius to the point of contact is perpendicular to the tangent.
    if re.search(r'স্পর্শক|tangent', t) and re.search(r'ব্যাসার্ধ|radius|কেন্দ্র|centre|center', t) \
            and re.search(r'∠|angle|কোণ', t) and not re.search(r'দৈর্ঘ্য|length|ক্ষেত্রফল|area', t) \
            and not re.search(r'\d', t):
        return dict(kind='tangent_radius')
    # Cyclic quadrilateral: opposite angles are supplementary.
    if re.search(r'চক্রীয়|বৃত্তস্থ|cyclic', t) and re.search(r'চতুর্ভুজ|quadrilateral', t):
        m = re.search(r'=\s*(\d+(?:\.\d+)?)', t) or re.search(r'(\d+(?:\.\d+)?)\s*(?:°|degrees?|ডিগ্রি)', t)
        if m and 0 < float(m.group(1)) < 180:
            return dict(kind='cyclic', angle=float(m.group(1)))
    if not re.search(r'বৃত্ত|circle|aob|acb', t):
        return
    if re.search(r'ব্যাস|semicircle|diameter', t) and re.search(r'∠|angle|কোণ', t) \
            and not re.search(r'ক্ষেত্রফল|area|পরিধি|circumference', t):
        return dict(kind='semicircle')
    m = re.search(r'(?:∠|angle\s*)?aob\s*=\s*(\d+(?:\.\d+)?)', t)
    if m and re.search(r'acb|∠|angle|কোণ', t):
        return dict(kind='central', angle=float(m.group(1)))

def _solve_circle_theorem(p):
    if p['kind'] == 'semicircle':
        steps = [Step('অর্ধবৃত্তস্থ কোণ সবসময় এক সমকোণ', 'The angle in a semicircle is always a right angle'),
                 Step('∠ACB = 90°', '∠ACB = 90°')]
        return Result('circle_theorem_angle', '90°', '90°', steps,
                      'ব্যাসের উপর দাঁড়ানো কোণ মনে করো।', 'Recall the angle standing on a diameter.', 90.0)
    if p['kind'] == 'tangent_radius':
        steps = [Step('স্পর্শবিন্দুতে ব্যাসার্ধ স্পর্শকের উপর লম্ব', 'The radius to the point of contact is perpendicular to the tangent'),
                 Step('কোণ = 90°', 'Angle = 90°')]
        return Result('circle_theorem_angle', '90°', '90°', steps,
                      'স্পর্শবিন্দুতে ব্যাসার্ধ আর স্পর্শকের সম্পর্ক মনে করো।',
                      'Recall how the radius meets the tangent at the point of contact.', 90.0)
    a = sp.nsimplify(p['angle'])
    if p['kind'] == 'cyclic':
        v = 180 - a
        steps = [Step('চক্রীয় চতুর্ভুজের বিপরীত কোণদ্বয়ের যোগফল 180°',
                      'Opposite angles of a cyclic quadrilateral add up to 180°'),
                 Step(f'বিপরীত কোণ = 180° − {a}° = {v}°', f'Opposite angle = 180° − {a}° = {v}°')]
        return Result('circle_theorem_angle', f'{v}°', f'{v}°', steps,
                      'বিপরীত কোণের যোগফল মনে করো।', 'Recall the sum of opposite angles.', float(v))
    v = a / 2
    steps = [Step('একই চাপের উপর কেন্দ্রস্থ কোণ পরিধিস্থ কোণের দ্বিগুণ',
                  'The angle at the centre is twice the angle at the circumference on the same arc'),
             Step(f'∠ACB = {a}°/2 = {v}°', f'∠ACB = {a}°/2 = {v}°')]
    return Result('circle_theorem_angle', f'{v}°', f'{v}°', steps,
                  'কেন্দ্রের কোণকে অর্ধেক করো।', 'Halve the angle at the centre.', float(v))

register(Solver('circle_theorem_angle', 8, 'বৃত্তের কোণ (চিত্র)', 'Circle theorem angle from figure',
                {'kind': 'semicircle|central|cyclic|tangent_radius', 'angle': 'given angle'}, _rec_circle_theorem, _solve_circle_theorem,
                ['In the figure, O is the centre of the circle and angle AOB = 80 degrees. Find angle ACB.',
                 'চিত্রে O বৃত্তের কেন্দ্র, AB ব্যাস, ∠ACB = কত?',
                 'চিত্রে ABCD চক্রীয় চতুর্ভুজ, ∠A = 110° হলে ∠C = কত?']))

def _rec_figure_angle(text):
    t = digits(text).lower()
    # Parallel lines: only when the relation is named, never guessed from the picture.
    if re.search(r'সমান্তরাল|parallel|∥', t) and re.search(r'∠|angle|কোণ', t):
        m = re.search(r'=\s*(\d+(?:\.\d+)?)', t) or re.search(r'(\d+(?:\.\d+)?)\s*(?:°|degrees?|ডিগ্রি)', t)
        if not m:
            return
        if re.search(r'অনুরূপ|corresponding|একান্তর|alternate', t):
            return dict(kind='parallel_equal', angle=float(m.group(1)))
        if re.search(r'সহ-অন্তঃ|সহঅন্তঃ|co-interior|cointerior|same-side|একই পাশের অন্তঃ', t):
            return dict(kind='parallel_supplementary', angle=float(m.group(1)))
        return
    # Angles on a straight line / around a point, with one unknown x.
    if re.search(r'সরলরেখা|straight line|এক বিন্দুতে|around a point|বিন্দুর চারপাশে', t) and 'x' in t:
        known = [float(v) for v in re.findall(r'(\d+(?:\.\d+)?)\s*(?:°|degrees?|ডিগ্রি)', t)]
        if known:
            total = 360 if re.search(r'এক বিন্দুতে|around a point|বিন্দুর চারপাশে', t) else 180
            if sum(known) < total:
                return dict(kind='angle_sum', total=total, known=known)

def _solve_figure_angle(p):
    if p['kind'].startswith('parallel'):
        a = sp.nsimplify(p['angle'])
        if p['kind'] == 'parallel_equal':
            steps = [Step('সমান্তরাল রেখার অনুরূপ/একান্তর কোণ সমান',
                          'Corresponding/alternate angles between parallel lines are equal'),
                     Step(f'কোণ = {a}°', f'Angle = {a}°')]
            return Result('figure_angle', f'{a}°', f'{a}°', steps,
                          'কোণ দুটির অবস্থান দেখো — অনুরূপ নাকি একান্তর?',
                          'Look at where the two angles sit — corresponding or alternate?', float(a))
        v = 180 - a
        steps = [Step('সমান্তরাল রেখার সহ-অন্তঃকোণদ্বয়ের যোগফল 180°',
                      'Co-interior angles between parallel lines add up to 180°'),
                 Step(f'কোণ = 180° − {a}° = {v}°', f'Angle = 180° − {a}° = {v}°')]
        return Result('figure_angle', f'{v}°', f'{v}°', steps,
                      'একই পাশের অন্তঃকোণের যোগফল মনে করো।', 'Recall the co-interior sum.', float(v))
    total, known = p['total'], [sp.nsimplify(v) for v in p['known']]
    v = total - sum(known)
    rule_bn = 'এক বিন্দুতে কোণগুলোর যোগফল 360°' if total == 360 else 'সরলরেখার উপর কোণগুলোর যোগফল 180°'
    rule_en = 'Angles around a point add up to 360°' if total == 360 else 'Angles on a straight line add up to 180°'
    expr = ' + '.join(f'{k}°' for k in known)
    steps = [Step(rule_bn, rule_en), Step(f'x = {total}° − ({expr}) = {v}°', f'x = {total}° − ({expr}) = {v}°')]
    return Result('figure_angle', f'x = {v}°', f'x = {v}°', steps,
                  'যোগফল থেকে জানা কোণগুলো বাদ দাও।', 'Subtract the known angles from the total.', float(v))

register(Solver('figure_angle', 6, 'চিত্রের কোণ (সমান্তরাল রেখা/সরলরেখা)', 'Figure angle: parallel lines, straight line, around a point',
                {'kind': 'parallel_equal|parallel_supplementary|angle_sum', 'angle': 'given angle', 'known': 'known angles'},
                _rec_figure_angle, _solve_figure_angle,
                ['চিত্রে AB ∥ CD, অনুরূপ কোণ ∠EGB = 120° হলে ∠GHD = কত?',
                 'পাশের চিত্রে সরলরেখার উপর কোণগুলো 70°, x°, 60° হলে x এর মান কত?']))

def _rec_trapezium_area(text):
    t = digits(text).lower()
    if not re.search(r'ট্রাপিজিয়াম|ট্র্যাপিজিয়াম|trapezium|trapezoid', t):
        return
    if not re.search(r'ক্ষেত্রফল|area', t):
        return
    height = _num(t, r'উচ্চতা', r'height')
    sides = re.findall(r'(?:সমান্তরাল বাহু|parallel sides?)[^\d]{0,24}(\d+(?:\.\d+)?)[^\d]{0,16}(\d+(?:\.\d+)?)', t)
    if height and sides:
        return dict(a=float(sides[0][0]), b=float(sides[0][1]), h=height)

def _solve_trapezium_area(p):
    a, b, h = (sp.nsimplify(p[k]) for k in ('a', 'b', 'h'))
    v = (a + b) / 2 * h
    steps = [Step(f'ক্ষেত্রফল = ½ × (সমান্তরাল বাহুদ্বয়ের যোগফল) × উচ্চতা = ½ × ({a} + {b}) × {h}',
                  f'Area = ½ × (sum of parallel sides) × height = ½ × ({a} + {b}) × {h}'),
             Step(f'= {v} বর্গ একক', f'= {v} unit²')]
    return Result('trapezium_area', f'{v} (unit²)', f'{v} (বর্গ একক)', steps,
                  'সমান্তরাল বাহু দুটির গড় নিয়ে উচ্চতা দিয়ে গুণ করো।',
                  'Average the parallel sides, then multiply by the height.', float(v))

register(Solver('trapezium_area', 16, 'ট্রাপিজিয়ামের ক্ষেত্রফল (চিত্র)', 'Area of a trapezium from figure',
                {'a': 'one parallel side', 'b': 'other parallel side', 'h': 'height'},
                _rec_trapezium_area, _solve_trapezium_area,
                ['চিত্রে ট্রাপিজিয়ামের সমান্তরাল বাহু 10 সে.মি. ও 16 সে.মি., উচ্চতা 8 সে.মি. হলে ক্ষেত্রফল কত?']))

def _rec_shaded_area(text):
    t = digits(text).lower()
    if not re.search(r'ছায়া|গাঢ়|shaded|dark marked', t):
        return
    # Annulus / ring: outer circle minus inner circle.
    outer = _num(t, r'বাইরের (?:বৃত্তের )?ব্যাসার্ধ', r'outer (?:circle )?(?:has )?radius')
    inner = _num(t, r'ভিতরের (?:বৃত্তের )?ব্যাসার্ধ', r'inner (?:circle )?(?:has )?radius')
    if outer and inner and outer > inner:
        return dict(kind='annulus', outer=outer, inner=inner)
    # Rectangle with a semicircle/circle cut out.
    if re.search(r'আয়ত|rectangle', t) and re.search(r'অর্ধবৃত্ত|semicircle|বৃত্ত|circle', t):
        length = _num(t, r'দৈর্ঘ্য', r'length')
        width = _num(t, r'প্রস্থ', r'width', r'breadth')
        radius = _num(t, r'ব্যাসার্ধ', r'radius')
        if length and width and radius:
            return dict(kind='rectangle_minus_round', length=length, width=width, radius=radius,
                        half=bool(re.search(r'অর্ধবৃত্ত|semicircle', t)))
    # Square with a circle inside (the classic shaded corners).
    if not re.search(r'বর্গ|square', t) or not re.search(r'বৃত্ত|circle', t):
        return
    side = _num(t, r'বাহু', r'side')
    radius = _num(t, r'ব্যাসার্ধ', r'radius')
    if side and radius:
        return dict(kind='square_minus_circle', side=side, radius=radius)

def _solve_shaded_area(p):
    if p['kind'] == 'annulus':
        R, r = sp.nsimplify(p['outer']), sp.nsimplify(p['inner'])
        v = sp.pi * (R**2 - r**2)
        steps = [Step(f'ছায়াকৃত অংশ = πR² − πr² = π({R}² − {r}²) = {R**2 - r**2}π',
                      f'Shaded area = πR² − πr² = π({R}² − {r}²) = {R**2 - r**2}π'),
                 Step(f'≈ {float(v):.2f} বর্গ একক', f'≈ {float(v):.2f} unit²')]
        return Result('shaded_area', f'{R**2 - r**2}π ≈ {float(v):.2f} (unit²)',
                      f'{R**2 - r**2}π ≈ {float(v):.2f} (বর্গ একক)', steps,
                      'বড় বৃত্ত থেকে ছোট বৃত্তের ক্ষেত্রফল বাদ দাও।',
                      'Subtract the inner circle from the outer circle.', float(v))
    if p['kind'] == 'rectangle_minus_round':
        length, width, r = (sp.nsimplify(p[k]) for k in ('length', 'width', 'radius'))
        round_area = sp.pi * r**2 / 2 if p['half'] else sp.pi * r**2
        v = length * width - round_area
        round_txt = f"{r**2}π/2" if p['half'] else f"{r**2}π"
        name_bn = 'অর্ধবৃত্তের' if p['half'] else 'বৃত্তের'
        name_en = 'semicircle' if p['half'] else 'circle'
        steps = [Step(f'আয়তক্ষেত্রের ক্ষেত্রফল = {length} × {width} = {length * width}',
                      f'Area of rectangle = {length} × {width} = {length * width}'),
                 Step(f'{name_bn} ক্ষেত্রফল = {round_txt} ≈ {float(round_area):.2f}',
                      f'Area of {name_en} = {round_txt} ≈ {float(round_area):.2f}'),
                 Step(f'ছায়াকৃত অংশ = {length * width} − {round_txt} ≈ {float(v):.2f}',
                      f'Shaded area = {length * width} − {round_txt} ≈ {float(v):.2f}')]
        return Result('shaded_area', f'{length * width} − {round_txt} ≈ {float(v):.2f} (unit²)',
                      f'{length * width} − {round_txt} ≈ {float(v):.2f} (বর্গ একক)', steps,
                      'বড় ক্ষেত্র থেকে গোল অংশের ক্ষেত্রফল বাদ দাও।',
                      'Subtract the round part from the rectangle.', float(v))
    s, r = sp.nsimplify(p['side']), sp.nsimplify(p['radius'])
    v = s**2 - sp.pi * r**2
    steps = [Step(f'বর্গক্ষেত্রের ক্ষেত্রফল = {s}² = {s**2}', f'Area of square = {s}² = {s**2}'),
             Step(f'বৃত্তের ক্ষেত্রফল = π×{r}² = {r**2}π ≈ {float(sp.pi*r**2):.2f}',
                  f'Area of circle = π×{r}² = {r**2}π ≈ {float(sp.pi*r**2):.2f}'),
             Step(f'ছায়াকৃত অংশ = {s**2} − {r**2}π ≈ {float(v):.2f}',
                  f'Shaded area = {s**2} − {r**2}π ≈ {float(v):.2f}')]
    return Result('shaded_area', f'{s**2} − {r**2}π ≈ {float(v):.2f} (unit²)',
                  f'{s**2} − {r**2}π ≈ {float(v):.2f} (বর্গ একক)', steps,
                  'বড় ক্ষেত্র থেকে বৃত্তের ক্ষেত্রফল বাদ দাও।', 'Subtract the circle from the square.', float(v))

register(Solver('shaded_area', 16, 'ছায়াকৃত অংশের ক্ষেত্রফল (চিত্র)', 'Shaded area from figure',
                {'kind': 'square_minus_circle|annulus|rectangle_minus_round'},
                _rec_shaded_area, _solve_shaded_area,
                ['A circle has radius 7 cm inside a square of side 14 cm. Find the area of the shaded region.',
                 'গাঢ় চিহ্নিত অংশের ক্ষেত্রফল নির্ণয় করো। বাইরের বৃত্তের ব্যাসার্ধ 10 সে.মি., ভিতরের বৃত্তের ব্যাসার্ধ 6 সে.মি.']))


# ================================================================
# Math gap batch 1 (2026-12-17): routing guards + Ch7 constructions,
# Ch15 area relations, small count/classify types. Custom-type solvers:
# parameters come from the question, never from a fitted book question.
# ================================================================

def _bnd(s):
    return str(s).translate(str.maketrans("0123456789-", "০১২৩৪৫৬৭৮৯−"))

def _fmt(v):
    v = sp.nsimplify(v)
    return str(v).replace("**", "^").replace("sqrt", "√")

def _allnums(t):
    return [float(x) for x in re.findall(r"(?<![\d.])(\d+(?:\.\d+)?)", t)]

# ---- 1. Ch7/Ch8/Ch15 construction steps (pre-empts numeric solvers) ----

_CONSTRUCT = re.compile(r"আঁকো|আঁকতে|আঁকা|অঙ্কন|সম্পাদ্য|construct|draw\b|sketch|akon koro|ankon|sampadya|compass", re.I)

def _rec_construction(text):
    t = digits(text).lower()
    if not _CONSTRUCT.search(t):
        return
    if re.search(r"লেখচিত্র|graph|histogram|আয়তলেখ|frequency polygon|গণসংখ্যা বহুভুজ|ogive|অজিভ|polygon of|বহুভুজ চিত্র|truth table|pie chart|chart|dot and cross|dot-cross|logic gate|সম্ভব কি|is it possible", t):
        return  # graph drawing belongs to graph/stats solvers
    # 'to draw a right triangle ... what is the other side?' asks for a number (Pythagoras etc.), not the steps
    if re.search(r"কত\s*(?:সে\.?মি\.?|সেমি|মিটার|ডিগ্রি)?\s*[?।]?\s*$|কত হবে|কত হতে হবে|find the (?:length|value|area)|how (?:long|much|many)|what (?:is|must be) the (?:length|value)", t) \
            and not re.search(r"আঁকো|অঙ্কন কর|construct (?:a|an|the)|draw (?:a|an|the)\b", t):
        return
    nums = _allnums(t)
    kind = "generic"
    for k, pat in [
        ("equal_area", r"ক্ষেত্রফলের সমান|equal in area|same area"),
        ("angle_bisector", r"কোণের সমদ্বিখণ্ডক|কোণ সমদ্বিখণ্ডক|angle bisector"),
        ("perp_bisector", r"লম্ব সমদ্বিখণ্ডক|perpendicular bisector"),
        ("parallel", r"সমান্তরাল রেখা|parallel line"),
        ("tangent", r"স্পর্শক|tangent"),
        ("circumcircle", r"পরিবৃত্ত|circumcircle|circumscribed"),
        ("incircle", r"অন্তর্বৃত্ত|incircle|inscribed circle"),
        ("excircle", r"বহির্বৃত্ত|excircle|escribed"),
        ("centre", r"কেন্দ্র নির্ণয়|find the centre|find the center"),
        ("equilateral", r"সমবাহু|equilateral"),
        ("isosceles", r"সমদ্বিবাহু|isosceles"),
        ("right_triangle", r"সমকোণী|right[- ]angled|right triangle"),
        ("square", r"বর্গক্ষেত্র|বর্গ\b|square"),
        ("rectangle", r"আয়তক্ষেত্র|আয়ত\b|rectangle"),
        ("rhombus", r"রম্বস|rhombus"),
        ("parallelogram", r"সামান্তরিক|parallelogram"),
        ("trapezium", r"ট্রাপিজিয়াম|ট্র্যাপিজিয়াম|trapezium|trapezoid"),
        ("triangle", r"ত্রিভুজ|triangle"),
        ("angle_copy", r"কোণ|angle"),
    ]:
        if re.search(pat, t):
            kind = k
            break
    return dict(kind=kind, nums=nums, perimeter=bool(re.search(r"পরিসীমা|perimeter", t)),
                diagonal=bool(re.search(r"কর্ণ|diagonal", t)),
                sum_sides=bool(re.search(r"সমষ্টি|sum of", t)),
                diff_sides=bool(re.search(r"অন্তর|difference", t)))

def _solve_construction(p):
    kind, nums = p["kind"], [sp.nsimplify(n) for n in p["nums"]]
    n0 = _fmt(nums[0]) if nums else "a"
    S = {
     "equilateral": ([f"স্কেল দিয়ে {n0} সে.মি. মাপের ভূমি BC আঁকো।",
                      f"B ও C কে কেন্দ্র করে {n0} সে.মি. ব্যাসার্ধ নিয়ে দুটি বৃত্তচাপ আঁকো; ছেদবিন্দু A।",
                      "A, B ও A, C যোগ করো। AB = AC = BC, তাই ABC সমবাহু ত্রিভুজ।"],
                     [f"Draw base BC = {n0} cm with the ruler.",
                      f"With centres B and C and radius {n0} cm draw two arcs meeting at A.",
                      "Join AB and AC. AB = AC = BC, so ABC is equilateral."]),
     "isosceles": (["ভূমি BC স্কেল দিয়ে আঁকো।",
                    "B ও C কে কেন্দ্র করে সমান বাহুর মাপের ব্যাসার্ধ নিয়ে দুটি চাপ আঁকো; ছেদবিন্দু A।",
                    "A, B ও A, C যোগ করো। AB = AC বলে ত্রিভুজটি সমদ্বিবাহু।"],
                   ["Draw the base BC.",
                    "With centres B and C and radius equal to the equal side, draw arcs meeting at A.",
                    "Join AB and AC. AB = AC, so the triangle is isosceles."]),
     "right_triangle": (["ভূমি BC আঁকো এবং B বিন্দুতে লম্ব BA তোলো (কম্পাস দিয়ে 90° কোণ)।",
                         "লম্বের উপর লম্ব-বাহুর মাপ কেটে A নাও; A, C যোগ করো।",
                         "অতিভুজ AC; অথবা অতিভুজ জানা থাকলে BC কে ব্যাস ধরে অর্ধবৃত্ত আঁকো — পরিধির যেকোনো বিন্দুতে কোণ সমকোণ।"],
                        ["Draw base BC and erect a perpendicular at B (90° with compass).",
                         "Mark the perpendicular side on it to get A; join AC.",
                         "AC is the hypotenuse; if the hypotenuse is given instead, draw a semicircle on it — the angle in a semicircle is a right angle."]),
     "triangle": (["সবচেয়ে লম্বা বাহুকে ভূমি BC ধরে স্কেল দিয়ে আঁকো।",
                   "B কে কেন্দ্র করে দ্বিতীয় বাহু ও C কে কেন্দ্র করে তৃতীয় বাহুর ব্যাসার্ধ নিয়ে চাপ আঁকো; ছেদবিন্দু A।",
                   "A, B ও A, C যোগ করো। দুই বাহু ও অন্তর্ভুক্ত কোণ জানা থাকলে ভূমির এক প্রান্তে কোণটি বসিয়ে বাহু কেটে নাও (SAS); দুই কোণ জানা থাকলে দুই প্রান্তে কোণ বসাও (ASA)।"],
                  ["Draw the longest side as base BC.",
                   "Arcs centred at B and C with radii equal to the other two sides meet at A.",
                   "Join AB and AC. For SAS put the included angle at one end of the base; for ASA put the two angles at the two ends."]),
     "angle_bisector": (["কোণের শীর্ষ O কে কেন্দ্র করে একটি চাপ আঁকো, যা দুই বাহুকে P ও Q বিন্দুতে ছেদ করে।",
                         "P ও Q কে কেন্দ্র করে সমান ব্যাসার্ধের দুটি চাপ আঁকো; ছেদবিন্দু R।",
                         "OR যোগ করো — এটাই কোণের সমদ্বিখণ্ডক, ∠POR = ∠QOR।"],
                        ["Arc centred at the vertex O cuts the arms at P and Q.",
                         "Equal-radius arcs centred at P and Q meet at R.",
                         "Join OR — it bisects the angle, ∠POR = ∠QOR."]),
     "perp_bisector": (["রেখাংশ AB এর A ও B কে কেন্দ্র করে অর্ধেকের বেশি সমান ব্যাসার্ধ নিয়ে দুই পাশে চাপ আঁকো।",
                        "চাপগুলোর ছেদবিন্দু P ও Q যোগ করো।",
                        "PQ রেখাই AB এর লম্ব সমদ্বিখণ্ডক — AB কে সমদ্বিখণ্ডিত করে ও লম্ব হয়।"],
                       ["Arcs centred at A and B with equal radius more than half of AB, on both sides.",
                        "Join the intersection points P and Q.",
                        "PQ is the perpendicular bisector of AB."]),
     "parallel": (["দেওয়া রেখার বাইরের বিন্দু P দিয়ে একটি ছেদক আঁকো।",
                   "ছেদকের কাছে তৈরি অনুরূপ কোণটি কম্পাস দিয়ে P বিন্দুতে হুবহু বসাও।",
                   "নতুন কোণের বাহুই দেওয়া রেখার সমান্তরাল (অনুরূপ কোণ সমান)।"],
                  ["Draw a transversal through the outside point P.",
                   "Copy the corresponding angle at P with the compass.",
                   "The new arm is parallel to the given line (equal corresponding angles)."]),
     "tangent": (["স্পর্শবিন্দু P এর সঙ্গে কেন্দ্র O যোগ করো।",
                  "P বিন্দুতে OP এর উপর লম্ব তোলো।",
                  "এই লম্বই স্পর্শক — ব্যাসার্ধ স্পর্শবিন্দুতে স্পর্শকের উপর লম্ব। বহিঃস্থ বিন্দু থেকে হলে OP কে ব্যাস ধরে বৃত্ত আঁকো, ছেদবিন্দুতে স্পর্শক যোগ করো।"],
                 ["Join the centre O to the point of contact P.",
                  "Erect a perpendicular to OP at P.",
                  "That perpendicular is the tangent. From an external point, draw the circle on OP as diameter and join to the intersection."]),
     "circumcircle": (["ত্রিভুজের দুই বাহুর লম্ব সমদ্বিখণ্ডক আঁকো; ছেদবিন্দু O পরিকেন্দ্র।",
                       "O কে কেন্দ্র করে OA ব্যাসার্ধ নিয়ে বৃত্ত আঁকো।",
                       "বৃত্তটি তিন শীর্ষ দিয়েই যাবে — এটাই পরিবৃত্ত।"],
                      ["Perpendicular bisectors of two sides meet at the circumcentre O.",
                       "Circle centred O with radius OA.",
                       "It passes through all three vertices — the circumcircle."]),
     "incircle": (["ত্রিভুজের দুই কোণের সমদ্বিখণ্ডক আঁকো; ছেদবিন্দু I অন্তঃকেন্দ্র।",
                   "I থেকে একটি বাহুর উপর লম্ব টানো, দৈর্ঘ্যই অন্তঃব্যাসার্ধ r।",
                   "I কে কেন্দ্র করে r ব্যাসার্ধে বৃত্ত আঁকো — তিন বাহুকেই স্পর্শ করবে।"],
                  ["Angle bisectors of two angles meet at the incentre I.",
                   "Perpendicular from I to a side gives the inradius r.",
                   "Circle centred I radius r touches all three sides."]),
     "excircle": (["একটি বাহুকে বর্ধিত করো এবং দুই বহিঃস্থ কোণের সমদ্বিখণ্ডক আঁকো; ছেদবিন্দু বহিঃকেন্দ্র।",
                   "বহিঃকেন্দ্র থেকে বাহুর উপর লম্বই বহিঃব্যাসার্ধ।",
                   "সেই ব্যাসার্ধে বৃত্ত আঁকলে বহির্বৃত্ত পাওয়া যাবে।"],
                  ["Produce one side; external angle bisectors meet at the excentre.",
                   "Perpendicular from excentre to the side is the exradius.",
                   "Draw the circle with that radius — the excircle."]),
     "centre": (["বৃত্তের দুটি জ্যা আঁকো।",
                 "জ্যা দুটির লম্ব সমদ্বিখণ্ডক আঁকো।",
                 "তাদের ছেদবিন্দুই বৃত্তের কেন্দ্র।"],
                ["Draw two chords of the circle.",
                 "Draw their perpendicular bisectors.",
                 "Their intersection is the centre."]),
     "square": (["এক বাহু AB আঁকো (পরিসীমা দেওয়া থাকলে বাহু = পরিসীমা ÷ 4; কর্ণ দেওয়া থাকলে কর্ণকে ব্যাস ধরে অর্ধবৃত্তে শীর্ষ নাও)।",
                 "A ও B তে লম্ব তুলে বাহুর মাপ কেটে D ও C নাও।",
                 "C, D যোগ করো — ABCD বর্গ, চার বাহু সমান ও চার কোণ সমকোণ।"],
                ["Draw side AB (from perimeter: side = perimeter ÷ 4; from diagonal: use a semicircle on the diagonal).",
                 "Perpendiculars at A and B, cut off the side length to get D and C.",
                 "Join CD — ABCD is the square."]),
     "rectangle": (["দৈর্ঘ্য AB আঁকো।",
                    "A ও B তে লম্ব তুলে প্রস্থের মাপ কেটে D ও C নাও।",
                    "C, D যোগ করো — বিপরীত বাহু সমান ও সমান্তরাল, চার কোণ সমকোণ।"],
                   ["Draw the length AB.",
                    "Perpendiculars at A and B, cut off the width to get D and C.",
                    "Join CD — opposite sides equal and parallel, angles right angles."]),
     "rhombus": (["এক বাহু AB আঁকো; A বিন্দুতে দেওয়া কোণ বসিয়ে AD = AB কাটো।",
                  "B ও D কে কেন্দ্র করে AB ব্যাসার্ধে চাপ আঁকো; ছেদবিন্দু C।",
                  "B, C ও D, C যোগ করো — চার বাহু সমান, ABCD রম্বস। কর্ণ দেওয়া থাকলে কর্ণদ্বয় পরস্পরকে লম্বভাবে সমদ্বিখণ্ডিত করে বসাও।"],
                 ["Draw side AB; at A lay the given angle and cut AD = AB.",
                  "Arcs centred B and D with radius AB meet at C.",
                  "Join BC and DC — all sides equal, a rhombus. From diagonals: they bisect each other at right angles."]),
     "parallelogram": (["ভূমি AB আঁকো; A তে অন্তর্ভুক্ত কোণ বসিয়ে AD কাটো।",
                        "D দিয়ে AB এর সমান্তরাল ও B দিয়ে AD এর সমান্তরাল রেখা টানো; ছেদবিন্দু C।",
                        "ABCD সামান্তরিক — বিপরীত বাহু সমান ও সমান্তরাল। কর্ণ দেওয়া থাকলে একটি কর্ণকে সমদ্বিখণ্ডিত করে অর্ধ-কর্ণ দুটি কোণে বসাও।"],
                       ["Draw base AB; at A lay the included angle and cut AD.",
                        "Parallels through D and B meet at C.",
                        "ABCD is the parallelogram. From diagonals: bisect one diagonal and lay the half-diagonals at the given angle."]),
     "trapezium": (["বড় সমান্তরাল বাহু AB আঁকো, তার উপর ছোট বাহুর মাপ কেটে E নাও।",
                    "E বিন্দুতে ভূমি-কোণ বসিয়ে অসমান্তরাল বাহু টানো; শীর্ষ D।",
                    "D দিয়ে AB এর সমান্তরাল রেখায় ছোট বাহুর মাপ কেটে C নাও; B, C যোগ করো।"],
                   ["Draw the longer parallel side AB and cut the shorter length on it at E.",
                    "At E lay the base angle and draw the non-parallel side to D.",
                    "Parallel through D, cut the shorter length to C; join BC."]),
     "equal_area": (["ত্রিভুজের ভূমিকে সমদ্বিখণ্ডিত করো।",
                     "মধ্যবিন্দু দিয়ে ভূমির সমান্তরাল রেখা টানো এবং দেওয়া কোণ বসাও।",
                     "একই ভূমি ও একই সমান্তরাল যুগলের মধ্যে থাকায় সামান্তরিকের ক্ষেত্রফল ত্রিভুজের সমান (উপপাদ্য ৩৬)। চতুর্ভুজের ক্ষেত্রে কর্ণ টেনে সমান্তরাল রেখা দিয়ে ত্রিভুজে রূপান্তর করো।"],
                    ["Bisect the base of the triangle.",
                     "Through the midpoint draw a parallel to the base and lay the given angle.",
                     "Same base between the same parallels ⇒ equal area (Theorem 36). For a quadrilateral, use a diagonal and a parallel to convert it to a triangle."]),
     "angle_copy": (["দেওয়া কোণের শীর্ষে চাপ এঁকে দুই বাহুর ছেদবিন্দুর দূরত্ব কম্পাসে নাও।",
                     "নতুন শীর্ষে একই ব্যাসার্ধের চাপ এঁকে ওই দূরত্ব বসাও।",
                     "যোগ করলেই হুবহু সমান কোণ পাওয়া যাবে।"],
                    ["Arc at the given vertex; take the distance between its two cuts in the compass.",
                     "Same-radius arc at the new vertex; lay that distance on it.",
                     "Join — the copied angle is equal."]),
     "generic": (["কী আঁকতে হবে আর কোন কোন মাপ দেওয়া আছে আগে লিখে নাও।",
                  "স্কেল দিয়ে ভূমি/রেখাংশ আঁকো, তারপর কম্পাসের চাপ দিয়ে বাকি শীর্ষ বের করো।",
                  "শেষে মাপ মিলিয়ে যাচাই করো — কোন মাপটা দেওয়া আছে বললে ধাপগুলো ঠিক সেই অনুযায়ী সাজিয়ে দেব।"],
                 ["Write down what is to be drawn and which measurements are given.",
                  "Draw the base with the ruler, then locate the remaining vertices with compass arcs.",
                  "Check the measurements at the end — tell me the given data and I will tailor the steps."]),
    }
    bn_steps, en_steps = S.get(kind, S["generic"])
    extra_bn = extra_en = ""
    if kind == "triangle" and len(nums) >= 3:
        a, b, c = sorted(nums[:3])
        if a + b <= c:
            extra_bn = f" কিন্তু {_fmt(a)} + {_fmt(b)} ≤ {_fmt(c)} — এমন ত্রিভুজ আঁকা সম্ভব নয় (ত্রিভুজ অসমতা)।"
            extra_en = f" But {_fmt(a)} + {_fmt(b)} ≤ {_fmt(c)} — no such triangle exists (triangle inequality)."
    if kind in ("square", "equilateral") and p["perimeter"] and nums:
        side = nums[0] / 4 if kind == "square" else nums[0] / 3
        extra_bn = f" পরিসীমা {_fmt(nums[0])} হলে এক বাহু = {_fmt(side)}।"
        extra_en = f" Perimeter {_fmt(nums[0])} gives side = {_fmt(side)}."
    steps = [Step(b, e) for b, e in zip(bn_steps, en_steps)]
    ans_bn = "অঙ্কনের ধাপগুলো নিচে দেওয়া হলো।" + extra_bn
    ans_en = "Construction steps are given below." + extra_en
    return Result("construction_steps", ans_en, ans_bn, steps,
                  "আগে ভাবো কোন মাপগুলো দেওয়া আছে, তারপর ভূমি থেকে শুরু করো।",
                  "First list the given measurements, then start from the base.")

register(Solver("construction_steps", 7, "সম্পাদ্য: অঙ্কনের ধাপ", "Construction steps (compass and ruler)",
                {"kind": "construction type", "nums": "given measurements"},
                _rec_construction, _solve_construction,
                ["5 সে.মি. বাহুবিশিষ্ট একটি সমবাহু ত্রিভুজ আঁকো",
                 "Draw a square of side 6 cm"]))

# ---- 2. Geometry proof guide (pre-empts numeric solvers) ----

_PROOF = re.compile(r"প্রমাণ করো|প্রমাণ কর|দেখাও যে|prove|show that|proman koro|dekhao je", re.I)
_PROOF_TEMPLATES = [
 ("semicircle", r"অর্ধবৃত্ত|semicircle",
  ("AB ব্যাস হলে কেন্দ্র O তে ∠AOB = 180° (সরলকোণ)।", "বৃত্তস্থ কোণ কেন্দ্রস্থ কোণের অর্ধেক, তাই ∠ACB = ½ × 180° = 90°।"),
  ("AB is a diameter, so central angle AOB = 180°.", "The inscribed angle is half the central angle: ∠ACB = 90°.")),
 ("angle_sum", r"তিন কোণ|কোণের সমষ্টি|angle sum|180",
  ("A বিন্দু দিয়ে BC এর সমান্তরাল রেখা টানো।", "একান্তর কোণ সমান বলে ভূমির দুই কোণ A এর দুই পাশে আসে; সরলরেখায় যোগফল 180°।"),
  ("Draw a line through A parallel to BC.", "Alternate angles move B and C beside A; on a straight line they sum to 180°.")),
 ("cyclic", r"বৃত্তস্থ চতুর্ভুজ|চক্রীয়|cyclic|সমবৃত্ত|concyclic",
  ("কেন্দ্র O এর সঙ্গে A ও C যোগ করো।", "একদিকের কেন্দ্রস্থ কোণ + প্রতিবর্তী কেন্দ্রস্থ কোণ = 360°, তাদের অর্ধেক ∠B + ∠D = 180° — বিপরীত কোণ সম্পূরক।"),
  ("Join the centre O to A and C.", "Central + reflex central = 360°, so half of each gives ∠B + ∠D = 180°.")),
 ("central", r"কেন্দ্রস্থ|বৃত্তস্থ কোণ|central angle|inscribed",
  ("কেন্দ্র O এর সঙ্গে A, B, C যোগ করে CO বর্ধিত করো।", "সমদ্বিবাহু ত্রিভুজের বহিঃস্থ কোণ থেকে ∠AOB = 2∠ACB পাওয়া যায়।"),
  ("Join O to A, B, C and produce CO.", "Exterior angles of the isosceles triangles give ∠AOB = 2∠ACB.")),
 ("parallel", r"সমান্তরাল|parallel|অনুরূপ|একান্তর|সহ-অন্তঃ",
  ("ছেদকের এক পাশের কোণগুলো চিহ্নিত করো।", "অনুরূপ/একান্তর কোণ সমান, সহ-অন্তঃকোণের যোগফল 180° — এখান থেকে প্রমাণ শেষ।"),
  ("Mark the angles on one side of the transversal.", "Corresponding/alternate angles are equal; co-interior sum to 180°.")),
 ("isosceles", r"সমদ্বিবাহু|isosceles",
  ("শীর্ষ থেকে ভূমির উপর লম্ব/মধ্যমা টানো।", "দুই ত্রিভুজ সর্বসম (RHS/SSS) বলে ভূমি-সংলগ্ন কোণ দুটি সমান।"),
  ("Draw the perpendicular/median from the apex to the base.", "The two triangles are congruent (RHS/SSS), so base angles are equal.")),
 ("pythagoras", r"পিথাগোরাস|pythagoras|অতিভুজের উপর বর্গ",
  ("সমকোণী ত্রিভুজের বাহুগুলোর উপর বর্গ আঁকো অথবা অতিভুজে লম্ব টানো।", "সদৃশ ত্রিভুজ থেকে AB² = AC² + BC² (উপপাদ্য ৩৮)।"),
  ("Squares on the sides, or altitude to the hypotenuse.", "Similar triangles give AB² = AC² + BC² (Theorem 38).")),
 ("tangent", r"স্পর্শক|tangent",
  ("কেন্দ্র O থেকে স্পর্শবিন্দু P যোগ করো।", "OP সবচেয়ে ছোট দূরত্ব বলে স্পর্শকের উপর লম্ব; দুই স্পর্শক হলে ত্রিভুজ সর্বসম (RHS) বলে স্পর্শকদ্বয় সমান।"),
  ("Join centre O to point of contact P.", "OP is the shortest distance, hence perpendicular to the tangent; two tangents are equal by RHS congruence.")),
 ("area_equal", r"ক্ষেত্রফল সমান|equal area|একই ভূমি",
  ("দুই ত্রিভুজ/সামান্তরিকের শীর্ষ থেকে ভূমির উপর লম্ব টানো।", "একই সমান্তরাল যুগলের মধ্যে উচ্চতা সমান, ভূমিও একই — তাই ক্ষেত্রফল সমান (উপপাদ্য ৩৬/৩৭)।"),
  ("Perpendiculars from the vertices to the base.", "Same parallels ⇒ equal heights, same base ⇒ equal areas (Theorems 36/37).")),
 ("vertically_opposite", r"বিপ্রতীপ|vertically opposite",
  ("দুই সরলরেখা ছেদ করলে পাশাপাশি কোণদ্বয়ের যোগফল 180°।", "দুই জোড়া থেকেই সাধারণ কোণ বাদ দিলে বিপ্রতীপ কোণ সমান।"),
  ("Adjacent angles on a straight line sum to 180°.", "Subtract the common angle from both pairs: vertically opposite angles are equal.")),
]

def _rec_proof_guide(text):
    t = digits(text).lower()
    if not _PROOF.search(t):
        return
    # algebra/trig/log identities and irrational proofs have their own solvers
    if re.search(r"অভেদ|identity|অমূলদ সংখ্যা|irrational number|log|লগ", t):
        return
    if re.search(r"\b(sin|cos|tan|sec|cosec|cot)\b", t) and "=" in t:
        return
    if not re.search(r"ত্রিভুজ|কোণ|বৃত্ত|সামান্তরিক|চতুর্ভুজ|সমান্তরাল|স্পর্শক|জ্যা|ক্ষেত্রফল|triangle|angle|circle|parallelogram|quadrilateral|parallel|tangent|chord|area|isosceles|সমদ্বিবাহু|পিথাগোরাস|pythagoras", t):
        return
    for kind, pat, bn_steps, en_steps in _PROOF_TEMPLATES:
        if re.search(pat, t):
            return dict(kind=kind, bn_steps=bn_steps, en_steps=en_steps)
    return dict(kind="generic",
                bn_steps=("প্রদত্ত তথ্য আর প্রমাণের লক্ষ্য আলাদা করে লেখো।",
                          "কোন উপপাদ্য লাগবে ঠিক করো, তারপর ধাপে ধাপে যুক্তি দাও — প্রতিটি ধাপে কারণ লেখো।"),
                en_steps=("Separate the given data from what is to be proved.",
                          "Pick the theorem, then argue step by step with a reason for each step."))

def _solve_proof_guide(p):
    steps = [Step(b, e) for b, e in zip(p["bn_steps"], p["en_steps"])]
    return Result("proof_guide", "Proof outline is given in the steps below.",
                  "প্রমাণের ধাপগুলো নিচে দেওয়া হলো।", steps,
                  "আগে চিত্রটা মনে মনে আঁকো, কোন উপপাদ্য লাগবে ভাবো।",
                  "Picture the figure first; decide which theorem applies.")

register(Solver("proof_guide", 6, "জ্যামিতিক প্রমাণের ধাপ", "Geometry proof guide",
                {"kind": "theorem type"}, _rec_proof_guide, _solve_proof_guide,
                ["প্রমাণ করো অর্ধবৃত্তস্থ কোণ এক সমকোণ",
                 "Prove that the angles of a triangle add up to 180 degrees"]))

# ---- 3. Ch15 area relations (numeric) ----

def _rec_area_relation(text):
    t = digits(text).lower()
    if not re.search(r"ক্ষেত্রফল|area", t):
        return
    if re.search(r"বেলন|cylinder|শঙ্কু|cone|গোলক|sphere|ঘনক|cube|prism|প্রিজম|curved surface|বক্রতল", t):
        return  # solids belong to the mensuration solvers
    nums = _allnums(t)
    area = None
    m = re.search(r"ক্ষেত্রফল\s*(?:হলো|হল|is|=)?\s*(\d+(?:\.\d+)?)", t) or \
        re.search(r"area\s*(?:is|=)?\s*(\d+(?:\.\d+)?)", t)
    if m:
        area = float(m.group(1))
    elif nums:
        area = nums[0]
    # order matters: most specific first
    if re.search(r"কর্ণের উপর বর্গ|বর্গের কর্ণের উপর|square on the diagonal|diagonal.*square", t):
        return dict(kind="diag_square", area=area)
    if re.search(r"অভ্যন্তরে|অভ্যন্তরস্থ|interior point|inside the parallelogram", t) and re.search(r"সামান্তরিক|parallelogram", t):
        return dict(kind="interior_point", area=area)
    if re.search(r"কর্ণদ্বয়|দুই কর্ণ|diagonals", t) and re.search(r"সামান্তরিক|parallelogram|চারটি|four", t):
        return dict(kind="diagonals_four", area=area)
    if re.search(r"মধ্যবিন্দু.*যোগ|midpoint.*join|মধ্যবিন্দুগুলো", t):
        return dict(kind="midpoint_quarter", area=area)
    if re.search(r"মধ্যমা|median", t):
        return dict(kind="median_half", area=area)
    if re.search(r"একই ভূমি|same base", t):
        if re.search(r"সামান্তরিক|parallelogram", t) and re.search(r"ত্রিভুজ|triangle", t):
            # which area is given? the shape named before ক্ষেত্রফল/area value
            given_para = bool(re.search(r"সামান্তরিকের ক্ষেত্রফল|parallelogram.*area", t))
            return dict(kind="para_to_tri" if given_para else "tri_to_para", area=area)
        return dict(kind="equal_triangles", area=area)
    if re.search(r"একই সমান্তরাল|same parallels|between the same parallels", t):
        return dict(kind="equal_triangles", area=area)
    return

def _solve_area_relation(p):
    kind, area = p["kind"], p["area"]
    factors = {"para_to_tri": (sp.Rational(1, 2), "একই ভূমি ও একই সমান্তরাল যুগলের মধ্যে ত্রিভুজের ক্ষেত্রফল সামান্তরিকের অর্ধেক (উপপাদ্য ৩৬)।",
                                "On the same base between the same parallels, the triangle is half the parallelogram (Theorem 36)."),
               "tri_to_para": (2, "একই ভূমি ও একই সমান্তরাল যুগলের মধ্যে সামান্তরিকের ক্ষেত্রফল ত্রিভুজের দ্বিগুণ।",
                                "On the same base between the same parallels, the parallelogram is twice the triangle."),
               "median_half": (sp.Rational(1, 2), "মধ্যমা ত্রিভুজকে সমান ক্ষেত্রফলের দুই ভাগে ভাগ করে।",
                                "A median divides a triangle into two equal areas."),
               "diagonals_four": (sp.Rational(1, 4), "সামান্তরিকের কর্ণদ্বয় তাকে সমান ক্ষেত্রফলের চারটি ত্রিভুজে ভাগ করে।",
                                   "The diagonals divide a parallelogram into four equal-area triangles."),
               "midpoint_quarter": (sp.Rational(1, 4), "বাহুগুলোর মধ্যবিন্দু যোগ করলে মাঝের ত্রিভুজের ক্ষেত্রফল মূল ত্রিভুজের এক-চতুর্থাংশ।",
                                     "Joining the midpoints gives a triangle one quarter of the original area."),
               "interior_point": (sp.Rational(1, 2), "সামান্তরিকের অভ্যন্তরে P হলে বিপরীত দুই ত্রিভুজের ক্ষেত্রফলের যোগফল সামান্তরিকের অর্ধেক।",
                                   "For an interior point P, opposite triangle areas sum to half the parallelogram."),
               "diag_square": (2, "বর্গের কর্ণের উপর অঙ্কিত বর্গের ক্ষেত্রফল মূল বর্গের দ্বিগুণ (অনুপাত ১:২)।",
                                "The square on the diagonal has twice the area of the square (ratio 1:2)."),
               "equal_triangles": (1, "একই ভূমি ও একই সমান্তরাল যুগলের মধ্যে ত্রিভুজগুলোর ক্ষেত্রফল সমান (উপপাদ্য ৩৬)।",
                                    "Triangles on the same base between the same parallels have equal areas (Theorem 36).")}
    f, rule_bn, rule_en = factors[kind]
    if area is None:
        ans_en = f"Area ratio = {_fmt(f)} (no numeric area given)"
        ans_bn = f"ক্ষেত্রফলের অনুপাত = {_bnd(_fmt(f))} (সংখ্যায় ক্ষেত্রফল দেওয়া নেই)"
        return Result("area_relation", ans_en, ans_bn, [Step(rule_bn, rule_en)],
                      "ভূমি আর উচ্চতা একই কি না দেখো।", "Check whether base and height are the same.", float(f))
    v = sp.nsimplify(area) * f
    steps = [Step(rule_bn, rule_en),
             Step(f"ক্ষেত্রফল = {_bnd(_fmt(sp.nsimplify(area)))} × {_bnd(_fmt(f))} = {_bnd(_fmt(v))} বর্গ একক",
                  f"Area = {_fmt(sp.nsimplify(area))} × {_fmt(f)} = {_fmt(v)} unit²")]
    return Result("area_relation", f"{_fmt(v)} (unit²)", f"{_bnd(_fmt(v))} (বর্গ একক)", steps,
                  "ভূমি আর উচ্চতা একই কি না দেখো।", "Check whether base and height are the same.", float(v))

register(Solver("area_relation", 15, "ক্ষেত্রফলের সম্পর্ক", "Area relations (same base / median / diagonals)",
                {"kind": "relation type", "area": "given area"},
                _rec_area_relation, _solve_area_relation,
                ["একটি সামান্তরিকের ক্ষেত্রফল 60 বর্গ সে.মি. হলে একই ভূমির উপর ত্রিভুজের ক্ষেত্রফল কত?",
                 "A triangle has area 40. A median divides it; find the area of each part."]))

# ---- 4. Similar recurring decimals (সদৃশ আবৃত্ত দশমিক) ----

def _rec_similar_recurring(text):
    t = digits(text).lower()
    if not re.search(r"সদৃশ আবৃত্ত|similar recurring|sodrish abritto|sadrish abritto", t):
        return
    decs = re.findall(r"(\d+\.\d+(?:\(\d+\))?)", t)
    return dict(decs=decs)

def _solve_similar_recurring(p):
    decs = p["decs"]
    if not decs:
        steps = [Step("সদৃশ আবৃত্ত দশমিকে অনাবৃত্ত অংশের অঙ্কসংখ্যা সমান (সর্বোচ্চটি) আর আবৃত্ত অংশের অঙ্কসংখ্যা সমান (ল.সা.গু.) করা হয়।",
                      "Similar recurring decimals have equal non-repeating parts (the maximum) and equal repeating parts (the LCM)."),
                 Step("সংখ্যাগুলো দিলে রূপান্তর করে দেব।", "Give the numbers and I will convert them.")]
        return Result("similar_recurring", "Method given in steps; numbers needed.",
                      "নিয়ম ধাপে দেওয়া হলো; সংখ্যাগুলো দাও।", steps,
                      "অনাবৃত্ত অংশ সর্বোচ্চ, আবৃত্ত অংশ ল.সা.গু.।",
                      "Non-repeating part: maximum; repeating part: LCM.")
    parsed = []
    for d in decs:
        m = re.fullmatch(r"(\d+)\.(\d+?)(?:\((\d+)\))?", d)
        whole, frac, rep = m.group(1), m.group(2), m.group(3) or ""
        if rep:
            parsed.append((whole, frac, rep))
        else:
            parsed.append((whole, frac, "0"))
    nonrep = max(len(f) for _, f, _ in parsed)
    import math as _math
    lcm = 1
    for _, _, r in parsed:
        lcm = lcm * len(r) // _math.gcd(lcm, len(r))
    out = []
    for whole, frac, rep in parsed:
        frac2 = frac.ljust(nonrep, "0")
        rep2 = (rep * (lcm // len(rep) + 1))[:lcm]
        out.append(f"{whole}.{frac2}({rep2})")
    steps = [Step(f"অনাবৃত্ত অংশের অঙ্কসংখ্যা সর্বোচ্চ = {nonrep}, আবৃত্ত অংশের ল.সা.গু. = {lcm}।",
                  f"Non-repeating digits: maximum {nonrep}; repeating digits: LCM {lcm}."),
             Step("সদৃশ আবৃত্ত দশমিক: " + ", ".join(out), "Similar recurring decimals: " + ", ".join(out))]
    return Result("similar_recurring", ", ".join(out), _bnd(", ".join(out)), steps,
                  "অনাবৃত্ত অংশ সর্বোচ্চ, আবৃত্ত অংশ ল.সা.গু.।",
                  "Non-repeating part: maximum; repeating part: LCM.", out)

register(Solver("similar_recurring", 1, "সদৃশ আবৃত্ত দশমিক", "Similar recurring decimals",
                {"decs": "decimal numbers"}, _rec_similar_recurring, _solve_similar_recurring,
                ["0.3, 0.25, 0.125 কে সদৃশ আবৃত্ত দশমিকে পরিণত করো"]))

# ---- 5. Trig conjugate pair sec±tan / cosec±cot ----

def _rec_trig_conjugate(text):
    t = digits(text).lower().replace("−", "-")
    m = re.search(r"(sec|cosec|csc)\s*([a-zθ])\s*([+-])\s*(tan|cot)\s*\2\s*=\s*(\d+(?:\.\d+)?(?:\s*/\s*\d+(?:\.\d+)?)?)", t)
    if not m:
        return
    pair = (m.group(1), m.group(4))
    if pair not in (("sec", "tan"), ("cosec", "cot"), ("csc", "cot")):
        return
    val = sp.nsimplify(m.group(5).replace(" ", ""))
    if val == 0:
        return
    ask_other = bool(re.search(r"(sec|cosec|csc)\s*[a-zθ]\s*[-+]\s*(tan|cot)", t[m.end():]))
    return dict(f1=m.group(1), f2=m.group(4), var=m.group(2), sign=m.group(3), val=str(val), ask_other=ask_other)

def _solve_trig_conjugate(p):
    v = sp.nsimplify(p["val"])
    other = 1 / v
    f1, f2, var = p["f1"], p["f2"], p["var"]
    given = f"{f1} {var} {p['sign']} {f2} {var} = {_fmt(v)}"
    opp = "-" if p["sign"] == "+" else "+"
    other_txt = f"{f1} {var} {opp} {f2} {var} = 1/({_fmt(v)}) = {_fmt(other)}"
    steps = [Step(f"অনুবন্ধী জোড়ের গুণফল 1: ({f1} {var} + {f2} {var})({f1} {var} − {f2} {var}) = 1।",
                  f"Conjugate pair product is 1: ({f1} {var} + {f2} {var})({f1} {var} − {f2} {var}) = 1."),
             Step(_bnd(other_txt), other_txt)]
    if p["ask_other"]:
        ans = other_txt
        value = float(other)
    else:
        s = (v + other) / 2 if p["sign"] == "+" else (v + other) / 2
        d = (v - other) / 2 if p["sign"] == "+" else (other - v) / 2
        ans = f"{f1} {var} = {_fmt(s)}, {f2} {var} = {_fmt(d)}"
        steps.append(Step(_bnd(f"যোগ-বিয়োগ করে: {ans}"), f"Adding/subtracting: {ans}"))
        value = float(s)
    return Result("trig_conjugate", ans, _bnd(ans), steps,
                  "sec²−tan² = 1 মনে করো, অনুবন্ধী জোড়ের গুণফল 1।",
                  "Recall sec²−tan² = 1; conjugate product is 1.", value)

register(Solver("trig_conjugate", 9, "অনুবন্ধী জোড় (sec±tan)", "Conjugate pair sec±tan / cosec±cot",
                {"f1": "sec|cosec", "f2": "tan|cot", "val": "given value"},
                _rec_trig_conjugate, _solve_trig_conjugate,
                ["sec A + tan A = 5/2 হলে sec A - tan A = কত?"]))

# ---- 6. Series with last term (spaced sign fix) ----

def _rec_series_last(text):
    t = digits(text).lower()
    m = re.search(r"((?:-?\d+(?:\.\d+)?\s*[+,]\s*){2,})\s*(?:\.\.\.|…)\s*([+-])?\s*(\d+(?:\.\d+)?)", t)
    if not m:
        return
    terms = [float(x) for x in re.split(r"[+,]", m.group(1)) if x.strip()]
    last = float(m.group(3)) * (-1 if m.group(2) == "-" else 1)
    want = "count" if re.search(r"number of terms|how many terms|পদ\s*সংখ্যা|পদের সংখ্যা|কয়টি পদ|koyti pod|podosongkha|pod songkha", t) else "sum"
    return dict(terms=terms, last=last, want=want)

def _solve_series_last(p):
    t = [sp.nsimplify(x) for x in p["terms"]]
    last = sp.nsimplify(p["last"])
    d = t[1] - t[0]
    if all(t[i + 1] - t[i] == d for i in range(len(t) - 1)) and d != 0:
        n = (last - t[0]) / d + 1
        if not n.is_Integer or n < 1:
            raise ValueError("last term not in series")
        s = n * (t[0] + last) / 2
        steps = [Step(f"সমান্তর ধারা: a = {_bnd(_fmt(t[0]))}, d = {_bnd(_fmt(d))}, শেষ পদ = {_bnd(_fmt(last))}।",
                      f"Arithmetic series: a = {_fmt(t[0])}, d = {_fmt(d)}, last term = {_fmt(last)}."),
                 Step(f"a + (n−1)d = শেষ পদ ⇒ n = {_bnd(_fmt(n))}।", f"a + (n−1)d = last term ⇒ n = {_fmt(n)}.")]
    else:
        r = t[1] / t[0]
        n = sp.nsimplify(sp.log(last / t[0]) / sp.log(r) + 1)
        if not n.is_Integer or n < 1:
            raise ValueError("last term not in series")
        s = t[0] * (r ** n - 1) / (r - 1)
        steps = [Step(f"গুণোত্তর ধারা: a = {_bnd(_fmt(t[0]))}, r = {_bnd(_fmt(r))}।",
                      f"Geometric series: a = {_fmt(t[0])}, r = {_fmt(r)}."),
                 Step(f"arⁿ⁻¹ = শেষ পদ ⇒ n = {_bnd(_fmt(n))}।", f"arⁿ⁻¹ = last term ⇒ n = {_fmt(n)}.")]
    if p["want"] == "count":
        return Result("series_last", f"{_fmt(n)} terms", f"{_bnd(_fmt(n))}টি পদ", steps,
                      "শেষ পদের সূত্র a + (n−1)d ব্যবহার করো।", "Use the last-term formula.", int(n))
    steps.append(Step(f"সমষ্টি = n/2 × (প্রথম পদ + শেষ পদ) = {_bnd(_fmt(s))}।",
                      f"Sum = n/2 × (first + last) = {_fmt(s)}."))
    return Result("series_last", _fmt(s), _bnd(_fmt(s)), steps,
                  "আগে পদসংখ্যা n বের করো।", "Find the number of terms n first.", float(s))

register(Solver("series_last", 13, "ধারা: শেষ পদ জানা", "Series sum/count from last term",
                {"terms": "first terms", "last": "last term", "want": "sum|count"},
                _rec_series_last, _solve_series_last,
                ["29 + 25 + 21 + ... - 23 = what?"]))

# ---- 7. Balloon / two-post depression ----

def _rec_balloon(text):
    t = digits(text).lower()
    if not re.search(r"বেলুন|balloon|দুই.*পোস্ট|two posts|দুইটি পোস্ট", t):
        return
    if not re.search(r"অবনতি|depression|উন্নতি|elevation", t):
        return
    angles = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\s*(?:°|degree|ডিগ্রি)", t)]
    if len(angles) < 2:
        angles = [float(x) for x in re.findall(r"যথাক্রমে\s*(\d+)\D{0,12}?(\d+)", t)[0]] if re.search(r"যথাক্রমে\s*\d+\D{0,12}?\d+", t) else []
    if len(angles) < 2:
        return
    dist = None
    m = re.search(r"(\d+(?:\.\d+)?)\s*(কিলোমিটার|km|kilometre|kilometer|মিটার|metre|meter|m\b)", t)
    if m:
        dist = float(m.group(1)) * (1000 if m.group(2) in ("কিলোমিটার", "km", "kilometre", "kilometer") else 1)
    km_posts = dist is None and bool(re.search(r"কিলোমিটার পোস্ট|kilometre posts?|kilometer posts?|km posts?", t))
    if km_posts:
        dist = 1000.0  # two consecutive kilometre posts stand 1 km apart (the book's convention)
    return dict(a=angles[0], b=angles[1], dist=dist, km_posts=km_posts)

def _solve_balloon(p):
    import math as _math
    a, b, dist = p["a"], p["b"], p["dist"]
    if dist is None:
        steps = [Step("দুই পাশ থেকে অবনতি কোণ θ₁, θ₂ আর পোস্ট দুটির দূরত্ব s হলে উচ্চতা h = s ÷ (cot θ₁ + cot θ₂)।",
                      "With depression angles θ₁, θ₂ from two sides and post distance s, height h = s ÷ (cot θ₁ + cot θ₂)."),
                 Step("পোস্ট দুটির দূরত্বটা দিলে সংখ্যায় বের করে দেব।", "Give the distance between the posts for a numeric answer.")]
        return Result("balloon_two_post", "h = s/(cot θ₁ + cot θ₂); distance needed.",
                      "h = s/(cot θ₁ + cot θ₂); দূরত্বটা দাও।", steps,
                      "দুই পাশের অনুভূমিক দূরত্বের যোগফলই পোস্টের দূরত্ব।",
                      "The two horizontal distances add up to the post separation.")
    h = dist / (1 / _math.tan(_math.radians(a)) + 1 / _math.tan(_math.radians(b)))
    steps = [Step("পাশাপাশি দুটি কিলোমিটার পোস্টের দূরত্ব 1 কিমি = 1000 মিটার ধরা হলো।",
                  "Two consecutive kilometre posts are 1 km = 1000 m apart.")] if p.get("km_posts") else []
    steps += [Step(f"এক পাশের অনুভূমিক দূরত্ব = h cot {_bnd(_fmt(a))}°, অপর পাশের = h cot {_bnd(_fmt(b))}°।",
                  f"Horizontal distances: h cot {a:g}° and h cot {b:g}°."),
             Step(f"যোগফল = {_bnd(_fmt(dist))} মিটার ⇒ h = {_bnd(_fmt(dist))} ÷ (cot {_bnd(_fmt(a))}° + cot {_bnd(_fmt(b))}°) ≈ {_bnd(f'{h:.2f}')} মিটার।",
                  f"Sum = {dist:g} m ⇒ h = {dist:g} ÷ (cot {a:g}° + cot {b:g}°) ≈ {h:.2f} m.")]
    return Result("balloon_two_post", f"height ≈ {h:.2f} m", f"উচ্চতা ≈ {_bnd(f'{h:.2f}')} মিটার", steps,
                  "দুই পাশের অনুভূমিক দূরত্বের যোগফলই পোস্টের দূরত্ব।",
                  "The two horizontal distances add up to the post separation.", h)

register(Solver("balloon_two_post", 10, "বেলুন: দুই পাশে অবনতি কোণ", "Balloon between two posts (depression)",
                {"a": "angle 1", "b": "angle 2", "dist": "post distance in m"},
                _rec_balloon, _solve_balloon,
                ["বেলুনের অবনতি কোণ দুই পোস্ট থেকে যথাক্রমে 30° ও 60°, পোস্ট দুটির দূরত্ব 1000 মিটার হলে বেলুনের উচ্চতা কত?"]))

# ---- 8. Prime count/list in a range ----

def _rec_prime_count(text):
    t = digits(text).lower()
    if not re.search(r"মৌলিক সংখ্যা|prime number|primes|moulik songkha|moulik shongkha", t):
        return
    nums = [int(float(x)) for x in _allnums(t)]
    if len(nums) < 2:
        return
    lo, hi = min(nums[:2]), max(nums[:2])
    exclusive = bool(re.search(r"মধ্যে|between|majhe", t)) and not re.search(r"থেকে.*পর্যন্ত|from.*to|porjonto", t)
    return dict(lo=lo, hi=hi, exclusive=exclusive)

def _solve_prime_count(p):
    lo, hi = p["lo"], p["hi"]
    start, end = (lo + 1, hi - 1) if p["exclusive"] else (lo, hi)
    primes = [n for n in range(max(start, 2), end + 1)
              if all(n % d for d in range(2, int(n ** 0.5) + 1))]
    lst = ", ".join(map(str, primes)) if primes else "—"
    steps = [Step("1 মৌলিকও নয়, যৌগিকও নয় — গণনায় আসবে না।",
                  "1 is neither prime nor composite — it is not counted."),
             Step(f"মৌলিক সংখ্যাগুলো: {_bnd(lst)}।", f"The primes are: {lst}.")]
    return Result("prime_count", f"{len(primes)} primes: {lst}",
                  f"{_bnd(len(primes))}টি মৌলিক সংখ্যা: {_bnd(lst)}", steps,
                  "প্রতিটি সংখ্যা ছোট মৌলিক দিয়ে ভাগ যায় কি না দেখো।",
                  "Test divisibility by small primes.", len(primes))

register(Solver("prime_count", 1, "মৌলিক সংখ্যা গণনা", "Primes in a range",
                {"lo": "lower bound", "hi": "upper bound"},
                _rec_prime_count, _solve_prime_count,
                ["1 থেকে 10 পর্যন্ত মৌলিক সংখ্যা কয়টি?"]))

# ---- 9. Rational/irrational between two numbers ----

def _parse_endpoint(s):
    s = s.strip().replace("√", "sqrt")
    m = re.fullmatch(r"sqrt\(?(\d+(?:\.\d+)?)\)?", s)
    if m:
        return sp.sqrt(sp.nsimplify(m.group(1)))
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", s)
    if m:
        return sp.nsimplify(m.group(1)) / sp.nsimplify(m.group(2))
    if re.fullmatch(r"-?\d+(?:\.\d+)?", s):
        return sp.nsimplify(s)
    return None

def _rec_number_between(text):
    t = digits(text).lower()
    if not re.search(r"মধ্যে|between|majhe", t):
        return
    if not re.search(r"মূলদ|অমূলদ|rational|irrational|mulod|omulod", t):
        return
    toks = re.findall(r"√\s*\d+(?:\.\d+)?|sqrt\(?\d+(?:\.\d+)?\)?|-?\d+(?:\.\d+)?(?:\s*/\s*\d+(?:\.\d+)?)?", t)
    vals = [v for v in (_parse_endpoint(x) for x in toks) if v is not None]
    if len(vals) < 2:
        return
    a, b = sorted(vals[:2], key=lambda v: float(v))
    if a == b:
        return
    want_irr = bool(re.search(r"অমূলদ|irrational|omulod", t))
    return dict(a=str(a), b=str(b), want_irr=want_irr)

def _solve_number_between(p):
    a, b = sp.sympify(p["a"]), sp.sympify(p["b"])
    if not p["want_irr"]:
        cand = sp.nsimplify((a + b) / 2)
        if cand.is_rational is not True:
            # simplest decimal strictly between the bounds is rational
            lo, hi = float(a), float(b)
            cand = None
            for places in range(0, 7):
                step = 10 ** -places
                v = (int(lo / step) + 1) * step
                if lo < v < hi:
                    cand = sp.nsimplify(round(v, places))
                    break
            if cand is None:
                cand = sp.nsimplify(round((lo + hi) / 2, 6))
        steps = [Step(f"মধ্যবিন্দু ({_bnd(_fmt(a))} + {_bnd(_fmt(b))}) ÷ 2 নিলে তা দুটির মাঝে থাকে।",
                      f"The midpoint ({_fmt(a)} + {_fmt(b)}) ÷ 2 lies between them."),
                 Step(f"{_bnd(_fmt(a))} ≈ {_bnd(f'{float(a):.4f}')} < {_bnd(_fmt(cand))} < {_bnd(f'{float(b):.4f}')} ≈ {_bnd(_fmt(b))}, আর {_bnd(_fmt(cand))} মূলদ।",
                      f"{_fmt(a)} ≈ {float(a):.4f} < {_fmt(cand)} < {float(b):.4f} ≈ {_fmt(b)}, and {_fmt(cand)} is rational.")]
        return Result("number_between", f"{_fmt(cand)} (rational)", f"{_bnd(_fmt(cand))} (মূলদ)", steps,
                      "দুটি সংখ্যার গড় মাঝখানে থাকে।", "The average lies in between.", float(cand))
    cand = None
    if float(a) >= 0:
        c = sp.sqrt((a ** 2 + b ** 2) / 2)
        if float(a) < float(c) < float(b) and c.is_rational is False:
            cand = c
    for mult in (sp.sqrt(2) - 1, 1 / sp.sqrt(2), sp.sqrt(3) - 1, sp.sqrt(5) - 2):
        if cand is not None:
            break
        c = sp.simplify(a + (b - a) * mult)
        if float(a) < float(c) < float(b) and c.is_rational is False:
            cand = c
            break
    if cand is None:
        cand = sp.simplify((a + b) / 2)
    steps = [Step(f"{_bnd(_fmt(a))} ≈ {_bnd(f'{float(a):.4f}')} এবং {_bnd(_fmt(b))} ≈ {_bnd(f'{float(b):.4f}')}।",
                  f"{_fmt(a)} ≈ {float(a):.4f} and {_fmt(b)} ≈ {float(b):.4f}."),
             Step(f"{_bnd(_fmt(cand))} ≈ {_bnd(f'{float(cand):.4f}')} মাঝে আছে এবং অমূলদ (আবৃত্ত নয় এমন দশমিক/সার্ড)।",
                  f"{_fmt(cand)} ≈ {float(cand):.4f} lies between and is irrational.")]
    return Result("number_between", f"{_fmt(cand)} (irrational)", f"{_bnd(_fmt(cand))} (অমূলদ)", steps,
                  "আগে দশমিক মান বের করে মাঝের জায়গাটা দেখো।",
                  "First find decimal values to see the gap.", float(cand))

register(Solver("number_between", 1, "দুই সংখ্যার মধ্যে মূলদ/অমূলদ", "Rational/irrational between two numbers",
                {"a": "lower", "b": "upper", "want_irr": "bool"},
                _rec_number_between, _solve_number_between,
                ["√2 এবং √3 এর মধ্যে একটি মূলদ সংখ্যা নির্ণয় করো"]))

# ---- 10. Subsets / power set ----

def _rec_subsets(text):
    t = digits(text).lower()
    if not re.search(r"উপসেট|subset|শক্তি সেট|power set|uposet", t):
        return
    m = re.search(r"\{([^{}]*)\}", text.translate(str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")))
    elems = None
    if m and m.group(1).strip():
        elems = [e.strip() for e in m.group(1).split(",") if e.strip()]
        elems = list(dict.fromkeys(elems))
    n = len(elems) if elems is not None else None
    if n is None:
        m2 = re.search(r"(\d+)\s*(?:টি|ti)?\s*(?:উপাদান|elements?|member)", t)
        if m2:
            n = int(m2.group(1))
    if n is None:
        return
    return dict(elems=elems, n=n, proper=bool(re.search(r"প্রকৃত|proper|prokrito", t)))

def _solve_subsets(p):
    from itertools import combinations
    n, elems, proper = p["n"], p["elems"], p["proper"]
    count = 2 ** n - 1 if proper else 2 ** n
    steps = [Step(f"উপাদান সংখ্যা n = {_bnd(n)} হলে উপসেট সংখ্যা 2ⁿ = {_bnd(2 ** n)}"
                  + ("; প্রকৃত উপসেটে সেট নিজে বাদ, তাই এক কম।" if proper else " (ফাঁকা সেট ∅ ও সেট নিজেও ধরা হয়)।"),
                  f"With n = {n} elements there are 2ⁿ = {2 ** n} subsets"
                  + ("; proper subsets exclude the set itself." if proper else " (including ∅ and the set itself)."))]
    listing = ""
    if elems is not None and n <= 5:
        subs = []
        for r in range(n + 1):
            for c in combinations(elems, r):
                if proper and r == n:
                    continue
                subs.append("{" + ", ".join(c) + "}" if c else "∅")
        listing = ", ".join(subs)
        steps.append(Step("উপসেটগুলো: " + _bnd(listing), "The subsets: " + listing))
    ans_en = f"{count} {'proper ' if proper else ''}subsets" + (f": {listing}" if listing else "")
    ans_bn = f"{_bnd(count)}টি {'প্রকৃত ' if proper else ''}উপসেট" + (f": {_bnd(listing)}" if listing else "")
    return Result("subsets", ans_en, ans_bn, steps,
                  "প্রতিটি উপাদান হয় থাকবে, নয় থাকবে না — তাই 2ⁿ।",
                  "Each element is either in or out — hence 2ⁿ.", count)

register(Solver("subsets", 2, "উপসেট ও শক্তি সেট", "Subsets and power set",
                {"elems": "elements", "n": "count", "proper": "bool"},
                _rec_subsets, _solve_subsets,
                ["A = {1,2,3} হলে A এর উপসেট কয়টি?"]))

# ---- 11. Symmetry lines / rotational order, named shapes ----

_SYM_SHAPES = [
    (r"সমবাহু ত্রিভুজ|equilateral", "সমবাহু ত্রিভুজ", "equilateral triangle", 3, 3),
    (r"সমদ্বিবাহু ত্রিভুজ|isosceles triangle", "সমদ্বিবাহু ত্রিভুজ", "isosceles triangle", 1, 1),
    (r"বিষমবাহু|scalene", "বিষমবাহু ত্রিভুজ", "scalene triangle", 0, 1),
    (r"বর্গক্ষেত্র|বর্গ\b|square|borgo", "বর্গ", "square", 4, 4),
    (r"আয়তক্ষেত্র|আয়ত\b|rectangle|ayoto", "আয়তক্ষেত্র", "rectangle", 2, 2),
    (r"রম্বস|rhombus|rombos", "রম্বস", "rhombus", 2, 2),
    (r"সামান্তরিক|parallelogram|samantarik", "সামান্তরিক", "parallelogram", 0, 2),
    (r"সমদ্বিবাহু ট্রাপিজিয়াম|isosceles trapezium|isosceles trapezoid", "সমদ্বিবাহু ট্রাপিজিয়াম", "isosceles trapezium", 1, 1),
    (r"ট্রাপিজিয়াম|ট্র্যাপিজিয়াম|trapezium|trapezoid", "ট্রাপিজিয়াম (সাধারণ)", "trapezium (general)", 0, 1),
    (r"ঘুড়ি|kite", "ঘুড়ি", "kite", 1, 1),
    (r"অর্ধবৃত্ত|semicircle", "অর্ধবৃত্ত", "semicircle", 1, 1),
    (r"বৃত্ত|circle", "বৃত্ত", "circle", None, None),
]
_SYM_POLY = {3: "ত্রিভুজ", 4: "চতুর্ভুজ", 5: "পঞ্চভুজ", 6: "ষড়ভুজ", 7: "সপ্তভুজ", 8: "অষ্টভুজ", 9: "নবভুজ", 10: "দশভুজ"}
_SYM_POLY_EN = {3: "triangle", 4: "quadrilateral", 5: "pentagon", 6: "hexagon", 7: "heptagon", 8: "octagon", 9: "nonagon", 10: "decagon"}

def _rec_symmetry_named(text):
    t = digits(text).lower()
    if not re.search(r"প্রতিসম|প্রতিসাম্য|symmetry|symmetric|ঘূর্ণন|rotational|protisom|ghurnon", t):
        return
    rotational = bool(re.search(r"ঘূর্ণন|rotational|ghurnon", t))
    m = re.search(r"সুষম\s*(ত্রিভুজ|চতুর্ভুজ|পঞ্চভুজ|ষড়ভুজ|সপ্তভুজ|অষ্টভুজ|নবভুজ|দশভুজ)|regular\s*(triangle|quadrilateral|pentagon|hexagon|heptagon|octagon|nonagon|decagon)", t)
    if m:
        name = m.group(1) or m.group(2)
        n = [k for k, v in _SYM_POLY.items() if v == name] or [k for k, v in _SYM_POLY_EN.items() if v == name]
        if n:
            n = n[0]
            return dict(name_bn=f"সুষম {_SYM_POLY[n]}", name_en=f"regular {_SYM_POLY_EN[n]}",
                        lines=n, order=n, rotational=rotational)
    m = re.search(r"সুষম\s*(\d+)\s*ভুজ|regular\s*(\d+)[- ]?gon", t)
    if m:
        n = int(m.group(1) or m.group(2))
        return dict(name_bn=f"সুষম {_bnd(n)}-ভুজ", name_en=f"regular {n}-gon",
                    lines=n, order=n, rotational=rotational)
    for pat, name_bn, name_en, lines, order in _SYM_SHAPES:
        if re.search(pat, t):
            return dict(name_bn=name_bn, name_en=name_en, lines=lines, order=order, rotational=rotational)
    return

def _solve_symmetry_named(p):
    if p["lines"] is None:
        steps = [Step("বৃত্তের যেকোনো ব্যাসই প্রতিসম রেখা — তাই অসীম সংখ্যক।",
                      "Every diameter of a circle is a line of symmetry — infinitely many.")]
        return Result("symmetry_named", "infinitely many lines of symmetry",
                      "অসীম সংখ্যক প্রতিসম রেখা", steps,
                      "ভাঁজ করলে দুই অংশ হুবহু মিলে যায় কি না ভাবো।",
                      "Imagine folding it — do the halves match exactly?")
    if p["rotational"]:
        angle = 360 // p["order"] if p["order"] else 360
        steps = [Step(f"{p['name_bn']} কে {_bnd(angle)}° ঘোরালে আবার একই রকম দেখায়; 360° তে এমন হয় {_bnd(p['order'])} বার।",
                      f"{p['name_en']} looks the same after {angle}°; that happens {p['order']} times in 360°.")]
        return Result("symmetry_named", f"rotational order {p['order']} (angle {angle}°)",
                      f"ঘূর্ণন প্রতিসাম্যের মাত্রা {_bnd(p['order'])} (কোণ {_bnd(angle)}°)", steps,
                      "কত ডিগ্রি ঘোরালে আবার একই দেখায় ভাবো।",
                      "Think how far to turn before it looks the same.", p["order"])
    steps = [Step(f"{p['name_bn']} কে ভাঁজ করে দুই অংশ হুবহু মেলানো যায় {_bnd(p['lines'])} ভাবে।",
                  f"{p['name_en']} can be folded so the halves match in {p['lines']} ways.")]
    return Result("symmetry_named", f"{p['lines']} lines, rotational order {p['order']}, angle {360 // p['order'] if p['order'] else 360}°",
                  f"{_bnd(p['lines'])}টি প্রতিসম রেখা", steps,
                  "ভাঁজ করলে দুই অংশ হুবহু মিলে যায় কি না ভাবো।",
                  "Imagine folding it — do the halves match exactly?", p["lines"])

register(Solver("symmetry_named", 14, "প্রতিসম রেখা (নামযুক্ত আকৃতি)", "Symmetry lines of named shapes",
                {"name_bn": "shape", "lines": "count", "rotational": "bool"},
                _rec_symmetry_named, _solve_symmetry_named,
                ["একটি বর্গের প্রতিসম রেখা কয়টি?", "সুষম ষড়ভুজের প্রতিসম রেখা কয়টি?"]))

# ---- 12. Classify a number rational/irrational ----

def _rec_classify_number(text):
    t = digits(text).lower()
    if not re.search(r"মূলদ না অমূলদ|মূলদ কি না|অমূলদ কি না|rational or irrational|is .* rational|classify|শ্রেণিবিন্যাস|mulod na omulod|কোনটি অমূলদ|কোনটি মূলদ", t):
        return
    if re.search(r"মধ্যে|between", t):
        return
    toks = re.findall(r"√\s*\d+(?:\.\d+)?|sqrt\(?\d+(?:\.\d+)?\)?|-?\d+\.\d+\.\.\.|-?\d+(?:\.\d+)?(?:\s*/\s*\d+)?|π|\bpi\b", t)
    if not toks:
        return
    return dict(toks=toks)

def _classify_one(tok):
    tok = tok.strip()
    if tok in ("π", "pi"):
        return ("π", False, "π এর দশমিক মান অনাবৃত্ত ও অসীম।", "π has a non-terminating, non-recurring decimal.")
    if tok.endswith("..."):
        return (tok, True, "আবৃত্ত দশমিক সবসময় মূলদ।", "A recurring decimal is always rational.")
    v = _parse_endpoint(tok.replace("√", "sqrt"))
    if v is None:
        return None
    if v.is_rational:
        return (_fmt(v), True, f"{_fmt(v)} কে p/q আকারে লেখা যায়।", f"{_fmt(v)} can be written as p/q.")
    return (_fmt(v), False, f"{_fmt(v)} কে p/q আকারে লেখা যায় না; দশমিক অনাবৃত্ত।",
            f"{_fmt(v)} cannot be written as p/q; its decimal does not recur.")

def _solve_classify_number(p):
    results = [r for r in (_classify_one(t) for t in p["toks"]) if r]
    if not results:
        raise ValueError("nothing to classify")
    steps = [Step(_bnd(bn), en) for _, _, bn, en in results]
    ans_en = "; ".join(f"{name} is {'rational' if rat else 'irrational'}" for name, rat, _, _ in results)
    ans_bn = "; ".join(f"{_bnd(name)} {'মূলদ' if rat else 'অমূলদ'}" for name, rat, _, _ in results)
    return Result("classify_number", ans_en, ans_bn, steps,
                  "p/q আকারে লেখা যায় কি না, দশমিক আবৃত্ত কি না দেখো।",
                  "Check p/q form and whether the decimal recurs.",
                  results[0][1] if len(results) == 1 else None)

register(Solver("classify_number", 1, "সংখ্যার শ্রেণিবিন্যাস", "Classify rational/irrational",
                {"toks": "numbers"}, _rec_classify_number, _solve_classify_number,
                ["√5 মূলদ না অমূলদ?", "0.333... মূলদ না অমূলদ?"]))

# ---- 13. Weighted mean ----

def _rec_weighted_mean(text):
    t = digits(text).lower()
    if not re.search(r"গুরুত্বযুক্ত গড়|weighted mean|guruttopurno gor|weighted average", t):
        return
    pairs = [(float(a), float(b)) for a, b in
             re.findall(r"(\d+(?:\.\d+)?)\s*%?\s*\(\s*(\d+(?:\.\d+)?)", t)]
    if len(pairs) < 2:
        # book table form: rates listed first, then student counts
        nums = _allnums(t)
        if re.search(r"পাশের হার", t) and len(nums) >= 4 and len(nums) % 2 == 0:
            half = len(nums) // 2
            pairs = list(zip(nums[:half], nums[half:]))
    if len(pairs) < 2:
        nums = _allnums(t)
        if len(nums) >= 4 and len(nums) % 2 == 0:
            half = len(nums) // 2
            pairs = list(zip(nums[:half], nums[half:]))
    if len(pairs) < 2 or any(w <= 0 for _, w in pairs):
        return
    return dict(pairs=pairs)

def _solve_weighted_mean(p):
    pairs = [(sp.nsimplify(x), sp.nsimplify(w)) for x, w in p["pairs"]]
    total_w = sum(w for _, w in pairs)
    mean = sum(x * w for x, w in pairs) / total_w
    terms = " + ".join(f"{_fmt(x)}×{_fmt(w)}" for x, w in pairs)
    steps = [Step(f"গুরুত্বযুক্ত গড় = Σwx ÷ Σw = ({_bnd(terms)}) ÷ {_bnd(_fmt(total_w))}।",
                  f"Weighted mean = Σwx ÷ Σw = ({terms}) ÷ {_fmt(total_w)}."),
             Step(f"= {_bnd(_fmt(mean))} ≈ {_bnd(f'{float(mean):.2f}')}",
                  f"= {_fmt(mean)} ≈ {float(mean):.2f}")]
    return Result("weighted_mean", f"weighted mean {float(mean):.2f}",
                  f"{_bnd(_fmt(mean))} ≈ {_bnd(f'{float(mean):.2f}')}", steps,
                  "শুধু হারগুলোর গড় নয় — শিক্ষার্থী সংখ্যা দিয়ে ওজন দাও।",
                  "Do not average the rates alone — weight by the counts.", float(mean))

register(Solver("weighted_mean", 17, "গুরুত্বযুক্ত গড়", "Weighted mean",
                {"pairs": "(value, weight) pairs"},
                _rec_weighted_mean, _solve_weighted_mean,
                ["পাশের হার ও শিক্ষার্থী সংখ্যা: 80% (50 জন), 60% (30 জন) হলে গুরুত্বযুক্ত গড় কত?"]))

# ---- Math gap batch 3: remaining taxonomy types (custom, not book-fitted) ----
import math as _math
from fractions import Fraction as _Frac

def _b3_nums(t):
    return [float(x) for x in re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?", t)]

def _b3_sympify(expr):
    expr = re.sub(r"(\d)([a-zA-Z])", r"\1*\2", expr.replace("^", "**"))
    expr = re.sub(r"([a-zA-Z])([a-zA-Z])", r"\1*\2", expr)
    return sp.sympify(expr)

def _b3_res(tid, ans_en, ans_bn, steps, hint_bn, hint_en, value=None):
    return Result(tid, ans_en, ans_bn, steps, hint_bn, hint_en, value)

# 1. Border / path around rectangle or square (inside or outside)
def _rec_border_path(text):
    t = digits(text).lower()
    if not re.search(r"রাস্তা|পাড়|পথ|path|border|fence|বেড়া|road", t):
        return
    if not re.search(r"বাগান|মাঠ|আয়ত|বর্গ|garden|field|rectangle|square|pond|পুকুর", t):
        return
    nums = _b3_nums(t)
    width = None
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:মিটার|m\b|সে\.?মি|cm)?\s*(?:চওড়া|wide|width)", t)
    if m: width = float(m.group(1))
    dims = [n for n in nums if n != width]
    if width is None or not dims:
        return
    inside = bool(re.search(r"ভিতরে|ভেতরে|inside|inner", t))
    if re.search(r"বর্গ|square", t) and len(dims) == 1:
        L = B = dims[0]
    elif len(dims) >= 2:
        L, B = dims[0], dims[1]
    else:
        return
    return dict(L=L, B=B, w=width, inside=inside)

def _solve_border_path(p):
    L, B, w = p["L"], p["B"], p["w"]
    if p["inside"]:
        inner = (L - 2*w) * (B - 2*w)
        if inner <= 0: raise ValueError()
        area = L*B - inner
        steps = [Step(f"ভিতরের অংশ = ({_bnd(_fmt(L))}−2×{_bnd(_fmt(w))})×({_bnd(_fmt(B))}−2×{_bnd(_fmt(w))}) = {_bnd(_fmt(inner))}",
                      f"Inner part = ({_fmt(L)}-2x{_fmt(w)})x({_fmt(B)}-2x{_fmt(w)}) = {_fmt(inner)}"),
                 Step(f"রাস্তার ক্ষেত্রফল = {_bnd(_fmt(L*B))} − {_bnd(_fmt(inner))} = {_bnd(_fmt(area))} বর্গ একক",
                      f"Path area = {_fmt(L*B)} - {_fmt(inner)} = {_fmt(area)} unit²")]
    else:
        outer = (L + 2*w) * (B + 2*w)
        area = outer - L*B
        steps = [Step(f"রাস্তাসহ বাইরের মাপ = ({_bnd(_fmt(L))}+2×{_bnd(_fmt(w))})×({_bnd(_fmt(B))}+2×{_bnd(_fmt(w))}) = {_bnd(_fmt(outer))}",
                      f"Outer size with path = ({_fmt(L)}+2x{_fmt(w)})x({_fmt(B)}+2x{_fmt(w)}) = {_fmt(outer)}"),
                 Step(f"রাস্তার ক্ষেত্রফল = {_bnd(_fmt(outer))} − {_bnd(_fmt(L*B))} = {_bnd(_fmt(area))} বর্গ একক",
                      f"Path area = {_fmt(outer)} - {_fmt(L*B)} = {_fmt(area)} unit²")]
    return _b3_res("border_path", f"{_fmt(area)}", f"{_bnd(_fmt(area))} বর্গ একক", steps,
                   "বড় ক্ষেত্র থেকে ছোট ক্ষেত্র বাদ দাও — পরিসীমা×প্রস্থ নয়, কোণাগুলো দুইবার গোনা হয়।",
                   "Subtract the smaller area from the larger; perimeter x width double-counts corners.", area)

register(Solver("border_path", 16, "পাড়/রাস্তার ক্ষেত্রফল", "Border/path area",
                {"L": "length", "B": "breadth", "w": "path width", "inside": "inside or outside"},
                _rec_border_path, _solve_border_path,
                ["বর্গাকার মাঠের বাইরে চারদিকে 3 মিটার চওড়া রাস্তা, মাঠের বাহু 20 মিটার। রাস্তার ক্ষেত্রফল কত?"]))

# 2. Cone inverse: slant from CSA, radius/height from slant
def _rec_cone_inverse(text):
    t = digits(text).lower()
    if not re.search(r"শঙ্কু|cone", t):
        return
    nums = _b3_nums(t)
    def near(*labels):
        for lab in labels:
            m = re.search(lab + r"[^0-9]{0,20}(\d+(?:\.\d+)?)", t)
            if m: return float(m.group(1))
            m = re.search(r"(\d+(?:\.\d+)?)\s*(?:সে\.?মি|cm|মিটার|m)?\s*" + lab, t)
            if m: return float(m.group(1))
    r = near(r"ব্যাসার্ধ", r"radius")
    h = near(r"(?<!হেলানো )উচ্চতা", r"(?<!slant )height")
    slant = near(r"হেলানো উচ্চতা", r"slant height", r"তীর্যক উচ্চতা")
    csa_pi = None
    m = re.search(r"বক্রতলের ক্ষেত্রফল[^0-9]{0,15}(\d+(?:\.\d+)?)\s*π|curved surface[^0-9]{0,15}(\d+(?:\.\d+)?)\s*(?:π|pi)", t)
    if m: csa_pi = float(m.group(1) or m.group(2))
    csa_num = None
    if csa_pi is None:
        m = re.search(r"বক্রতলের ক্ষেত্রফল[^0-9]{0,15}(\d+(?:\.\d+)?)|curved surface(?: area)?[^0-9]{0,15}(\d+(?:\.\d+)?)", t)
        if m: csa_num = float(m.group(1) or m.group(2))
    want = None
    if re.search(r"হেলানো উচ্চতা কত|slant height.*\?|তীর্যক উচ্চতা কত|find (?:the |its )?slant height", t): want = "slant"
    elif re.search(r"ব্যাসার্ধ কত|radius.*\?|find (?:the |its )?radius", t): want = "r"
    elif re.search(r"(?<!হেলানো )উচ্চতা কত|height.*\?|find (?:the |its )?(?<!slant )height", t): want = "h"
    if want == "slant" and r and csa_pi:
        return dict(kind="slant_from_csa", r=r, csa_pi=csa_pi)
    if want == "slant" and r and csa_num:
        return dict(kind="slant_from_csa_num", r=r, csa=csa_num)
    if want == "r" and slant and h:
        return dict(kind="r_from_slant_h", slant=slant, h=h)
    if want == "h" and slant and r:
        return dict(kind="h_from_slant_r", slant=slant, r=r)
    if want == "slant" and r and h:
        return dict(kind="slant_from_r_h", r=r, h=h)

def _solve_cone_inverse(p):
    if p["kind"] == "slant_from_csa_num":
        l7 = sp.nsimplify(p["csa"]) / (sp.Rational(22, 7) * sp.nsimplify(p["r"]))
        use7 = l7.is_Integer or (l7 * 10).is_Integer
        ans = float(l7) if use7 else p["csa"] / (_math.pi * p["r"])
        pi_s = "22/7" if use7 else "π"
        steps = [Step(f"বক্রতলের ক্ষেত্রফল = πrl ⇒ l = {_bnd(_fmt(p['csa']))} ÷ ({pi_s}×{_bnd(_fmt(p['r']))}) = {_bnd(_fmt(ans))}",
                      f"CSA = pi*r*l, so l = {_fmt(p['csa'])} / ({pi_s} x {_fmt(p['r'])}) = {_fmt(ans)}")]
        return _b3_res("cone_inverse", f"{_fmt(ans)}", f"{_bnd(_fmt(ans))}", steps,
                       "শঙ্কুতে বক্রতল = πrl।", "For a cone CSA = pi*r*l.", ans)
    if p["kind"] == "slant_from_csa":
        l = p["csa_pi"] / p["r"]
        steps = [Step(f"বক্রতলের ক্ষেত্রফল = πrl ⇒ l = {_bnd(_fmt(p['csa_pi']))}π ÷ (π×{_bnd(_fmt(p['r']))}) = {_bnd(_fmt(l))}",
                      f"CSA = pi*r*l, so l = {p['csa_pi']}pi/(pi x {p['r']}) = {_fmt(l)}")]
        ans = l
    elif p["kind"] == "r_from_slant_h":
        v = p["slant"]**2 - p["h"]**2
        if v <= 0: raise ValueError()
        ans = _math.sqrt(v)
        steps = [Step(f"l² = r² + h² ⇒ r = √({_bnd(_fmt(p['slant']))}² − {_bnd(_fmt(p['h']))}²) = {_bnd(_fmt(ans))}",
                      f"r = sqrt(l^2-h^2) = sqrt({p['slant']}^2-{p['h']}^2) = {_fmt(ans)}")]
    elif p["kind"] == "h_from_slant_r":
        v = p["slant"]**2 - p["r"]**2
        if v <= 0: raise ValueError()
        ans = _math.sqrt(v)
        steps = [Step(f"h = √(l² − r²) = {_bnd(_fmt(ans))}", f"h = sqrt(l^2-r^2) = {_fmt(ans)}")]
    else:
        ans = _math.hypot(p["r"], p["h"])
        steps = [Step(f"l = √(r² + h²) = {_bnd(_fmt(ans))}", f"l = sqrt(r^2+h^2) = {_fmt(ans)}")]
    return _b3_res("cone_inverse", f"{_fmt(ans)}", f"{_bnd(_fmt(ans))}", steps,
                   "শঙ্কুতে l² = r² + h², আর বক্রতল = πrl।",
                   "For a cone l^2 = r^2 + h^2 and CSA = pi*r*l.", ans)

register(Solver("cone_inverse", 16, "শঙ্কুর বিপরীত হিসাব", "Cone inverse (slant/radius/height)",
                {"kind": "which unknown"}, _rec_cone_inverse, _solve_cone_inverse,
                ["শঙ্কুর ব্যাসার্ধ 5 সে.মি. এবং বক্রতলের ক্ষেত্রফল 65π হলে হেলানো উচ্চতা কত?"]))

# 3. Three-digit number word form
def _rec_three_digit(text):
    t = digits(text).lower()
    if not re.search(r"তিন অঙ্ক|three-digit|three digit|tin onker|3-digit", t):
        return
    nums = _b3_nums(t)
    total = None
    m = re.search(r"সমষ্টি\s*(\d+)|sum\s*(?:is|=)?\s*(\d+)", t)
    if m: total = int(m.group(1) or m.group(2))
    rev_diff = None
    m = re.search(r"(?:বিপরীত|revers)[^0-9]{0,40}(\d+)\s*(কমে|বাড়ে|বেশি|কম|less|more|decrease|increase|greater|smaller)", t)
    if m: rev_diff = int(m.group(1)) * (-1 if m.group(2) in ("কমে", "কম", "less", "decrease", "smaller") else 1)
    mult = None
    m = re.search(r"শতক অঙ্ক একক অঙ্কের\s*(\d+)\s*গুণ|hundreds digit is\s*(\d+)\s*times", t)
    if m: mult = int(m.group(1) or m.group(2))
    if re.search(r"শতক অঙ্ক একক অঙ্কের দ্বিগুণ|hundreds digit is twice", t): mult = 2
    umult = None  # units digit = k × hundreds digit
    words = {"দ্বিগুণ": 2, "তিনগুণ": 3, "চারগুণ": 4, "twice": 2, "thrice": 3, "three times": 3, "four times": 4}
    m = re.search(r"একক অঙ্ক(?:টি)? শতক অঙ্কের\s*(\d+\s*গুণ|দ্বিগুণ|তিনগুণ|চারগুণ)|units? digit is\s*(\d+\s*times|twice|thrice|three times|four times)\s*the hundreds", t)
    if m:
        w = (m.group(1) or m.group(2)).strip()
        umult = words.get(w) or int(re.match(r"\d+", w).group(0))
    if total is None and rev_diff is None:
        return
    return dict(total=total, rev_diff=rev_diff, mult=mult, umult=umult)

def _solve_three_digit(p):
    sols = []
    for n in range(100, 1000):
        a, b, c = n//100, (n//10) % 10, n % 10
        if p["total"] is not None and a+b+c != p["total"]: continue
        if p["mult"] is not None and a != p["mult"]*c: continue
        if p.get("umult") is not None and c != p["umult"]*a: continue
        if p["rev_diff"] is not None and (100*c+10*b+a) - n != p["rev_diff"]: continue
        sols.append(n)
    if not sols or len(sols) > 3: raise ValueError("no unique number: a condition was not read")
    steps = [Step("ধরি সংখ্যাটি 100a+10b+c; শর্তগুলো বসিয়ে a, b, c বের করি।",
                  "Let the number be 100a+10b+c and apply the conditions.")]
    for n in sols:
        steps.append(Step(f"সংখ্যাটি {_bnd(str(n))} (অঙ্কের সমষ্টি {_bnd(str(sum(map(int,str(n)))))}).",
                          f"The number is {n} (digit sum {sum(map(int,str(n)))})."))
    ans = ", ".join(map(str, sols))
    return _b3_res("three_digit_number", ans, _bnd(ans), steps,
                   "শতক a, দশক b, একক c ধরে শর্তগুলো সমীকরণে সাজাও।",
                   "Let digits be a, b, c and turn each condition into an equation.", sols[0] if len(sols)==1 else sols)

register(Solver("three_digit_number", 12, "তিন অঙ্কের সংখ্যা", "Three-digit number word problem",
                {"total": "digit sum", "rev_diff": "reversal change", "mult": "hundreds multiple"},
                _rec_three_digit, _solve_three_digit,
                ["তিন অঙ্কবিশিষ্ট সংখ্যার অঙ্কগুলোর সমষ্টি 15, শতক অঙ্ক একক অঙ্কের দ্বিগুণ, বিপরীত করলে 198 কমে। সংখ্যাটি কত?"]))

# 4. Consecutive-number proof + surd nature + set finite/infinite
def _rec_consecutive_proof(text):
    t = digits(text).lower()
    if not re.search(r"ক্রমিক|consecutive|kromik", t): return
    if not re.search(r"প্রমাণ|বিভাজ্য|prove|divisible|proman", t): return
    m = re.search(r"ক্রমিক\s*(তিন|চার|দুই|পাঁচ|\d+)|(\d+)\s*consecutive", t)
    words = {"দুই":2,"তিন":3,"চার":4,"পাঁচ":5}
    n = 3
    if m:
        n = words.get(m.group(1), None) or (int(m.group(1)) if m.group(1) and m.group(1).isdigit() else None) or (int(m.group(2)) if m.group(2) else 3)
    d = None
    m2 = re.search(r"(\d+)\s*(?:দ্বারা|দিয়ে)?\s*বিভাজ্য|divisible by\s*(\d+)", t)
    if m2: d = int(m2.group(1) or m2.group(2))
    return dict(n=n, d=d or n)

def _solve_consecutive_proof(p):
    n, d = p["n"], p["d"]
    terms = "+".join(f"(x+{i})" if i else "x" for i in range(n))
    total = n*(n-1)//2
    steps = [Step(f"ধরি সংখ্যাগুলো x, x+1, …; সমষ্টি = {terms} = {_bnd(str(n))}x + {_bnd(str(total))}।",
                  f"Let them be x, x+1, ...; sum = {terms} = {n}x + {total}.")]
    if total % d == 0 and n % d == 0:
        steps.append(Step(f"= {_bnd(str(d))}({_bnd(str(n//d))}x + {_bnd(str(total//d))}), তাই {_bnd(str(d))} দ্বারা বিভাজ্য। ∎",
                          f"= {d}({n//d}x + {total//d}), so divisible by {d}. QED"))
        ans_en, ans_bn = f"Proved: sum divisible by {d}", f"প্রমাণিত: সমষ্টি {_bnd(str(d))} দ্বারা বিভাজ্য"
    else:
        steps.append(Step("সমষ্টির রূপ থেকে দেখা যায় সবসময় এই ভাজক দিয়ে বিভাজ্য নয়; x এর মান অনুযায়ী বদলায়।",
                          "The form shows it is not always divisible by that divisor; it depends on x."))
        ans_en, ans_bn = "Not always divisible", "সবসময় বিভাজ্য নয়"
    return _b3_res("consecutive_proof", ans_en, ans_bn, steps,
                   "প্রথম সংখ্যাটি x ধরে সমষ্টি সরল করো।", "Call the first number x and simplify the sum.")

register(Solver("consecutive_proof", 1, "ক্রমিক সংখ্যার প্রমাণ", "Consecutive-number proof",
                {"n": "count", "d": "divisor"}, _rec_consecutive_proof, _solve_consecutive_proof,
                ["ক্রমিক তিনটি স্বাভাবিক সংখ্যার সমষ্টি 3 দ্বারা বিভাজ্য প্রমাণ করো"]))

def _rec_surd_nature(text):
    t = digits(text)
    if not re.search(r"মূলদ না অমূলদ|মূলদ কি|মূলদ হবে|irrational or rational|rational or irrational|mulod na omulod", t.lower()):
        return
    if not re.search(r"√|sqrt", t):
        return
    if not re.search(r"√\d+\s*[+\-×*/]\s*√|√\d+\s*[+\-×*/]\s*\d", t):
        return  # single number classification belongs to classify_number
    expr = re.search(r"([√\d\s\+\-\*/×÷\(\)\.]+?)\s*(?:মূলদ|irrational|rational)", t)
    if not expr: return
    raw = expr.group(1).strip()
    try:
        val = sp.sympify(re.sub(r"√(\d+)", r"sqrt(\1)", raw).replace("×", "*").replace("÷", "/").replace(" ", ""))
    except Exception:
        return
    return dict(raw=raw, val=val)

def _solve_surd_nature(p):
    v = sp.simplify(p["val"])
    is_rat = v.is_rational
    if is_rat is None:
        is_rat = bool(sp.nsimplify(float(v), [sp.sqrt(2), sp.sqrt(3), sp.sqrt(5)]).is_rational) if v.free_symbols == set() else False
    steps = [Step(f"{p['raw']} = {sp.sstr(v)}", f"{p['raw']} = {sp.sstr(v)}")]
    if is_rat:
        steps.append(Step("এটি একটি মূলদ সংখ্যা (p/q আকারে লেখা যায়)।", "This is rational (writable as p/q)."))
        return _b3_res("surd_nature", f"{sp.sstr(v)} is rational", f"{sp.sstr(v)} মূলদ সংখ্যা", steps,
                       "আগে সরল করো — অমূলদের যোগফল/গুণফল মূলদও হতে পারে।",
                       "Simplify first; a sum/product of irrationals can be rational.", float(v))
    steps.append(Step("সরল করার পরও বর্গমূল থেকে যায়, তাই অমূলদ।", "A square root remains after simplifying, so it is irrational."))
    return _b3_res("surd_nature", f"{sp.sstr(v)} is irrational", f"{sp.sstr(v)} অমূলদ সংখ্যা", steps,
                   "আগে সরল করো — অমূলদের যোগফল/গুণফল মূলদও হতে পারে।",
                   "Simplify first; a sum/product of irrationals can be rational.", float(v))

register(Solver("surd_nature", 1, "সার্ডের প্রকৃতি", "Surd combination nature",
                {"raw": "expression"}, _rec_surd_nature, _solve_surd_nature,
                ["√3 + √12 মূলদ না অমূলদ?"]))

def _rec_set_finite(text):
    t = digits(text).lower()
    if not re.search(r"সসীম না অসীম|সসীম না কি অসীম|finite or infinite|soshim na oshim|ফাঁকা সেট|empty set", t):
        return
    return dict(text=text)

def _solve_set_finite(p):
    t = digits(p["text"]).lower()
    bounded = bool(re.search(r"<\s*\d+|≤\s*\d+|less than \d+|এর চেয়ে ছোট|পর্যন্ত", t))
    empty = bool(re.search(r"x\s*<\s*0.*স্বাভাবিক|natural.*x\s*<\s*0|জোড়.*বিজোড়.*একই|even and odd", t))
    named_empty = bool(re.search(r"ফাঁকা সেট|empty set|null set|শূন্য সেট|∅|\{\s*\}", t))
    if named_empty and not empty:
        ans_en, ans_bn = "The empty set is a finite set (it has 0 elements)", "ফাঁকা সেট একটি সসীম সেট (উপাদান সংখ্যা 0)"
        steps = [Step("ফাঁকা সেটে কোনো উপাদান নেই; উপাদান সংখ্যা 0, যা একটি নির্দিষ্ট সংখ্যা। তাই ফাঁকা সেট সসীম।",
                      "The empty set has no elements; its count is 0, a definite number, so it is finite.")]
    elif empty:
        ans_en, ans_bn = "Empty set (no such element)", "ফাঁকা সেট (এমন উপাদান নেই)"
        steps = [Step("শর্তটি কোনো সংখ্যাই মানে না, তাই সেটটি ফাঁকা (∅)।", "No number satisfies the condition, so the set is empty.")]
    elif bounded:
        ans_en, ans_bn = "Finite set", "সসীম সেট"
        steps = [Step("শর্তে উপাদানের সংখ্যা সীমাবদ্ধ, গুনে শেষ করা যায় — তাই সসীম।",
                      "The condition bounds the elements; they can be counted, so it is finite.")]
    else:
        ans_en, ans_bn = "Infinite set", "অসীম সেট"
        steps = [Step("শর্ত মানা উপাদান শেষ হয় না — তাই অসীম।", "Elements satisfying it never end, so it is infinite.")]
    return _b3_res("set_finite_infinite", ans_en, ans_bn, steps,
                   "উপাদান গুনে শেষ করা যায় কি না দেখো।", "Check whether the elements can be counted to an end.")

register(Solver("set_finite_infinite", 2, "সসীম/অসীম/ফাঁকা সেট", "Finite/infinite/empty set",
                {"text": "set description"}, _rec_set_finite, _solve_set_finite,
                ["A = {x : x স্বাভাবিক সংখ্যা এবং x < 5} সেটটি সসীম না অসীম?"]))

# 5. Ordered pair equality, remainder divisors, function identity
def _rec_ordered_pair(text):
    t = digits(text)
    m = re.search(r"\(\s*([^,()]+),\s*([^()]+)\)\s*=\s*\(\s*([^,()]+),\s*([^()]+)\)", t)
    if not m: return
    if not re.search(r"[xy]", t): return
    return dict(parts=[g.strip() for g in m.groups()])

def _solve_ordered_pair(p):
    x, y = sp.symbols("x y")
    def parse(s):
        return _b3_sympify(s)
    eqs = [sp.Eq(parse(p["parts"][0]), parse(p["parts"][2])),
           sp.Eq(parse(p["parts"][1]), parse(p["parts"][3]))]
    sol = sp.solve(eqs, (x, y), dict=True)
    if not sol: raise ValueError()
    s = sol[0]
    steps = [Step(f"ক্রমজোড় সমান হলে অনুরূপ উপাদান সমান: {p['parts'][0]} = {p['parts'][2]} এবং {p['parts'][1]} = {p['parts'][3]}।",
                  f"Equal ordered pairs have equal corresponding components: {p['parts'][0]} = {p['parts'][2]} and {p['parts'][1]} = {p['parts'][3]}."),
             Step(f"সমাধান: x = {s.get(x)}, y = {s.get(y)}।", f"Solution: x = {s.get(x)}, y = {s.get(y)}.")]
    return _b3_res("ordered_pair", f"x = {s.get(x)}, y = {s.get(y)}", f"x = {_bnd(str(s.get(x)))}, y = {_bnd(str(s.get(y)))}",
                   steps, "প্রথম উপাদান প্রথমের সাথে, দ্বিতীয় দ্বিতীয়ের সাথে মেলাও।",
                   "Match first with first, second with second.")

register(Solver("ordered_pair", 2, "ক্রমজোড়ের সমতা", "Ordered-pair equality",
                {"parts": "components"}, _rec_ordered_pair, _solve_ordered_pair,
                ["(x+2, 5) = (7, y-1) হলে x ও y এর মান কত?"]))

def _rec_remainder_divisors(text):
    t = digits(text).lower()
    if not re.search(r"অবশিষ্ট|remainder|oboshishto", t): return
    nums = [int(n) for n in _b3_nums(t)]
    m = re.search(r"(\d+)\s*অবশিষ্ট|remainder\s*(\d+)", t)
    if not m or len(nums) < 3: return
    rem = int(m.group(1) or m.group(2))
    divisors = [n for n in nums if n != rem]
    if len(divisors) < 2: return
    return dict(divisors=divisors, rem=rem)

def _solve_remainder_divisors(p):
    from math import gcd
    l = 1
    for d in p["divisors"]:
        l = l * d // gcd(l, d)
    ans = l + p["rem"]
    steps = [Step(f"ভাজকগুলোর ল.সা.গু = {_bnd(str(l))}।", f"LCM of the divisors = {l}."),
             Step(f"ক্ষুদ্রতম সংখ্যা = {_bnd(str(l))} + {_bnd(str(p['rem']))} = {_bnd(str(ans))}।",
                  f"Smallest such number = {l} + {p['rem']} = {ans}.")]
    return _b3_res("remainder_divisors", str(ans), _bnd(str(ans)), steps,
                   "আগে ল.সা.গু, তারপর অবশিষ্ট যোগ।", "LCM first, then add the remainder.", ans)

register(Solver("remainder_divisors", 2, "অবশিষ্টসহ ভাজক", "Smallest number with given remainder",
                {"divisors": "divisors", "rem": "remainder"}, _rec_remainder_divisors, _solve_remainder_divisors,
                ["কোন ক্ষুদ্রতম সংখ্যাকে 15 ও 25 দ্বারা ভাগ করলে প্রতিক্ষেত্রে 5 অবশিষ্ট থাকে?"]))

def _rec_function_identity(text):
    t = digits(text)
    if not re.search(r"f\(f\(x\)\)|f\(1/x\)|f\(1-x\)|দেখাও যে|show that|prove that", t.lower()):
        return
    m = re.search(r"f\(x\)\s*=\s*([^,।;]+)", t)
    if not m: return
    claim = re.search(r"(?:দেখাও যে|show that|prove that)\s*(.+?=.+?)(?:\s*[।?]|$)", t, re.I)
    return dict(expr=m.group(1).strip(), text=text, claim=claim.group(1).strip() if claim else None)

def _sub_f(s, f, x):
    """Replace every f(<arg>) in s by f with x := arg (balanced brackets), as a sympy-ready string."""
    out, i = "", 0
    while i < len(s):
        if s.startswith("f(", i):
            depth, j = 1, i + 2
            while j < len(s) and depth:
                depth += {"(": 1, ")": -1}.get(s[j], 0); j += 1
            arg = _sub_f(s[i + 2:j - 1], f, x)
            out += "(" + sp.sstr(f.subs(x, _b3_sympify(arg))) + ")"
            i = j
        else:
            out += s[i]; i += 1
    return out

def _solve_function_identity(p):
    x = sp.Symbol("x")
    f = _b3_sympify(re.split(r"\s+হলে|\s+then", p["expr"])[0])
    if p.get("claim") and not re.fullmatch(r"\s*f\(f\(x\)\)\s*=.*", p["claim"]):
        lhs_s, rhs_s = p["claim"].split("=", 1)
        lhs, rhs = sp.simplify(_b3_sympify(_sub_f(lhs_s, f, x))), sp.simplify(_b3_sympify(_sub_f(rhs_s, f, x)))
        ok = sp.simplify(lhs - rhs) == 0
        steps = [Step(f"f(x) = {p['expr']}। দুই পক্ষে x এর জায়গায় প্রদত্ত রাশি বসাই।",
                      f"f(x) = {p['expr']}. Substitute into both sides."),
                 Step(f"বামপক্ষ {lhs_s.strip()} = {sp.sstr(lhs)}", f"LHS {lhs_s.strip()} = {sp.sstr(lhs)}"),
                 Step(f"ডানপক্ষ {rhs_s.strip()} = {sp.sstr(rhs)}", f"RHS {rhs_s.strip()} = {sp.sstr(rhs)}"),
                 Step("দুই পক্ষ সমান। (দেখানো হলো)" if ok else "দুই পক্ষ সমান নয়।",
                      "Both sides are equal. (Shown)" if ok else "The two sides are not equal.")]
        ans = f"{p['claim']} is {'true' if ok else 'not true'}: both sides = {sp.sstr(lhs)}" if ok else \
              f"{p['claim']} is not true: LHS = {sp.sstr(lhs)}, RHS = {sp.sstr(rhs)}"
        ans_bn = f"{p['claim']} সত্য: দুই পক্ষই {sp.sstr(lhs)}" if ok else f"{p['claim']} সত্য নয়"
        return _b3_res("function_identity", ans, ans_bn, steps,
                       "প্রতিটি f(…) এ x এর জায়গায় বন্ধনীর রাশি বসাও।", "In each f(...), put the bracket's expression for x.")
    ff = sp.simplify(f.subs(x, f))
    steps = [Step(f"f(x) = {p['expr']}। f(f(x))-তে x এর জায়গায় f(x) বসাই।",
                  f"f(x) = {p['expr']}. Substitute f(x) for x in f(f(x))."),
             Step(f"সরল করলে f(f(x)) = {sp.sstr(ff)}।", f"Simplifying, f(f(x)) = {sp.sstr(ff)}.")]
    return _b3_res("function_identity", f"f(f(x)) = {sp.sstr(ff)}", f"f(f(x)) = {sp.sstr(ff)}", steps,
                   "ভিতরের f আগে, তারপর বাইরেরটিতে বসাও।", "Inner f first, then substitute into the outer one.")

register(Solver("function_identity", 2, "ফাংশন অভেদ", "Function identity f(f(x))",
                {"expr": "f(x)"}, _rec_function_identity, _solve_function_identity,
                ["f(x) = x/(x-1) হলে দেখাও যে f(f(x)) = x"]))

# 6. Cost sharing, condition MCQ, degree/roots, bench/queue
def _rec_cost_sharing(text):
    t = digits(text).lower()
    if not re.search(r"চাঁদা|ভাড়া|অনুপস্থিত|absent|contribution|chada|shared? .*equally|fewer (?:people|persons|members|students|friends)", t): return
    nums = _b3_nums(t)
    if len(nums) < 3: return
    total = None
    m = re.search(r"(?:মোট|total)\s*(\d+(?:\.\d+)?)", t)
    if m: total = float(m.group(1))
    absent = None
    m = re.search(r"(\d+)\s*জন অনুপস্থিত|(\d+)\s*(?:students? )?absent", t)
    if m: absent = float(m.group(1) or m.group(2))
    extra = None
    m = re.search(r"প্রত্যেকে(?:র)?\s*(\d+(?:\.\d+)?)\s*টাকা বেশি|each pays?\s*(\d+(?:\.\d+)?)\s*more", t)
    if m: extra = float(m.group(1) or m.group(2))
    if total is None:
        m = re.search(r"(?:shared?|bill of|cost of|costs?)\s*(\d+(?:\.\d+)?)\s*(?:taka|tk)?|(\d+(?:\.\d+)?)\s*টাকা\s*(?:সমানভাবে|ভাগ)", t)
        if m: total = float(m.group(1) or m.group(2))
    if absent is None:
        m = re.search(r"(\d+)\s*(?:fewer|less)\s*(?:people|persons|members|students|friends)|(\d+)\s*জন\s*কম", t)
        if m: absent = float(m.group(1) or m.group(2))
    if extra is None:
        m = re.search(r"(?:paid|pay)\s*(\d+(?:\.\d+)?)\s*(?:taka|tk)?\s*more|(\d+(?:\.\d+)?)\s*(?:taka|tk)\s*more|(\d+(?:\.\d+)?)\s*টাকা\s*বেশি", t)
        if m: extra = float(m.group(1) or m.group(2) or m.group(3))
    if None in (total, absent, extra): return
    return dict(total=total, absent=absent, extra=extra)

def _solve_cost_sharing(p):
    x = sp.Symbol("x", positive=True)
    eq = sp.Eq(p["total"]/(x-p["absent"]) - p["total"]/x, p["extra"])
    sols = [s for s in sp.solve(eq, x) if s.is_real and float(s) > p["absent"]]
    if not sols: raise ValueError()
    n = float(sols[0])
    steps = [Step(f"ধরি মোট সদস্য x জন। {_bnd(_fmt(p['total']))}/(x−{_bnd(_fmt(p['absent']))}) − {_bnd(_fmt(p['total']))}/x = {_bnd(_fmt(p['extra']))}।",
                  f"Let members be x. {p['total']}/(x-{p['absent']}) - {p['total']}/x = {p['extra']}."),
             Step(f"সমাধান করে x = {_bnd(_fmt(n))} (ঋণাত্মক মূল বাতিল)।", f"Solving, x = {_fmt(n)} (negative root rejected).")]
    return _b3_res("cost_sharing", f"{_fmt(n)} members", f"{_bnd(_fmt(n))} জন", steps,
                   "মাথাপিছু = মোট ÷ উপস্থিত জন।", "Per head = total / those present.", n)

register(Solver("cost_sharing", 3, "চাঁদা ভাগাভাগি", "Cost-sharing with dropouts",
                {"total": "total", "absent": "absent", "extra": "extra per head"},
                _rec_cost_sharing, _solve_cost_sharing,
                ["মোট 500 টাকা চাঁদা, 5 জন অনুপস্থিত থাকায় প্রত্যেকের 5 টাকা বেশি দিতে হলো। মোট সদস্য কত?"]))

_CONDITIONS = [
    (r"a\^0|a⁰|শূন্য ঘাত", "a ≠ 0 হলে a⁰ = 1 (a = 0 হলে অনির্ধারিত)", "a^0 = 1 when a ≠ 0 (undefined for a = 0)"),
    (r"log_a a|logₐa", "a > 0, a ≠ 1 হলে log_a a = 1", "log_a a = 1 when a > 0, a ≠ 1"),
    (r"log_a 1|logₐ1", "a > 0, a ≠ 1 হলে log_a 1 = 0", "log_a 1 = 0 when a > 0, a ≠ 1"),
    (r"বৈজ্ঞানিক|scientific form", "a × 10ⁿ আকারে 1 ≤ a < 10 হতে হবে", "Scientific form a x 10^n needs 1 ≤ a < 10"),
]
def _rec_condition_mcq(text):
    t = digits(text).lower()
    if not re.search(r"কোন শর্তে|শর্তে সত্য|condition|kon shorte", t): return
    for pat, bn, en in _CONDITIONS:
        if re.search(pat, t):
            return dict(bn=bn, en=en)

def _solve_condition_mcq(p):
    return _b3_res("condition_mcq", p["en"], p["bn"],
                   [Step(p["bn"], p["en"])], "সংজ্ঞার শর্ত মনে রাখো।", "Recall the condition in the definition.")

register(Solver("condition_mcq", 4, "শর্তের সংজ্ঞা", "Condition definitions (a^0, log)",
                {"bn": "answer bn", "en": "answer en"}, _rec_condition_mcq, _solve_condition_mcq,
                ["a^0 = 1 কোন শর্তে সত্য?"]))

def _rec_degree_roots(text):
    t = digits(text).lower()
    if not re.search(r"ঘাত কত|মূল কয়টি|degree|how many roots|ghat koto", t): return
    m = re.search(r"([0-9x\+\-\^\s\*\.=]+?)\s*(?:সমীকরণের|equation)", t) or \
        re.search(r"(?:equation|সমীকরণ)\s*([0-9x\+\-\^\s\*\.=]+?)(?:\s*(?:,|\.|\?|এর|হলে|is|has)|$)", t)
    if not m or "x" not in m.group(1): return
    return dict(expr=m.group(1).strip())

def _solve_degree_roots(p):
    x = sp.Symbol("x")
    lhs, _, rhs = p["expr"].partition("=")
    poly = sp.Poly(_b3_sympify(lhs) - (_b3_sympify(rhs) if rhs.strip() else 0), x)
    deg = poly.degree()
    if deg < 1: raise ValueError("no x term")
    steps = [Step(f"সর্বোচ্চ ঘাত {_bnd(str(deg))}, তাই ঘাত {_bnd(str(deg))} এবং মূল {_bnd(str(deg))}টি (পুনরাবৃত্তি সহ)।",
                  f"Highest power is {deg}, so degree {deg} and {deg} roots counting multiplicity.")]
    return _b3_res("degree_roots", f"degree {deg}, {deg} roots", f"ঘাত {_bnd(str(deg))}, মূল {_bnd(str(deg))}টি",
                   steps, "x এর সর্বোচ্চ ঘাতই সমীকরণের ঘাত।", "The highest power of x is the degree.", deg)

register(Solver("degree_roots", 5, "ঘাত ও মূলের সংখ্যা", "Degree and number of roots",
                {"expr": "polynomial"}, _rec_degree_roots, _solve_degree_roots,
                ["x^3 - 2x + 5 সমীকরণের ঘাত কত এবং মূল কয়টি?"]))

def _rec_bench_queue(text):
    t = digits(text).lower()
    if re.search(r"বেঞ্চ|bench", t):
        nums = _b3_nums(t)
        m1 = re.search(r"(\d+)\s*জন করে বসলে\s*(\d+)\s*টি বেঞ্চ খালি|(\d+)\s*(?:students?\s*)?(?:per bench|sit on each bench|on each bench)[^0-9]*(\d+)\s*bench(?:es)?\s*(?:remain |are |left |stay )?empty", t)
        m2 = re.search(r"(\d+)\s*জন করে বসলে\s*(\d+)\s*জন দাঁড়িয়ে|(\d+)\s*(?:students?\s*)?(?:per bench|sit on each bench|on each bench)[^0-9]*(\d+)\s*(?:students?\s*)?(?:are |have to |must |left )?stand", t)
        if m1 and m2:
            a = int(m1.group(1) or m1.group(3)); empty = int(m1.group(2) or m1.group(4))
            b = int(m2.group(1) or m2.group(3)); standing = int(m2.group(2) or m2.group(4))
            return dict(kind="bench", a=a, empty=empty, b=b, standing=standing)
    if re.search(r"সারিতে|queue|line e", t):
        m = re.search(r"সামনে\s*(\d+).*পিছনে\s*(\d+)|(\d+)\s*in front.*?(\d+)\s*behind", t)
        if m:
            front = int(m.group(1) or m.group(3)); behind = int(m.group(2) or m.group(4))
            return dict(kind="queue", front=front, behind=behind)
    return None

def _solve_bench_queue(p):
    if p["kind"] == "queue":
        total = p["front"] + p["behind"] + 1
        steps = [Step(f"মোট = সামনে {_bnd(str(p['front']))} + নিজে ১ + পিছনে {_bnd(str(p['behind']))} = {_bnd(str(total))} জন।",
                      f"Total = {p['front']} in front + 1 + {p['behind']} behind = {total}.")]
        return _b3_res("bench_queue", f"{total} people", f"{_bnd(str(total))} জন", steps,
                       "নিজেকে গুনতে ভুলো না।", "Do not forget to count the person themself.", total)
    # a*(benches-empty) = b*benches + standing
    benches = (p["a"]*p["empty"] + p["standing"]) / (p["a"] - p["b"]) if p["a"] != p["b"] else None
    if not benches or benches <= 0: raise ValueError()
    students = p["b"]*benches + p["standing"]
    steps = [Step(f"ধরি বেঞ্চ xটি: {_bnd(str(p['a']))}(x−{_bnd(str(p['empty']))}) = {_bnd(str(p['b']))}x + {_bnd(str(p['standing']))}।",
                  f"Let benches be x: {p['a']}(x-{p['empty']}) = {p['b']}x + {p['standing']}."),
             Step(f"x = {_bnd(_fmt(benches))}টি বেঞ্চ, ছাত্র {_bnd(_fmt(students))} জন।",
                  f"x = {_fmt(benches)} benches, {_fmt(students)} students.")]
    return _b3_res("bench_queue", f"{_fmt(students)} students, {_fmt(benches)} benches",
                   f"ছাত্র {_bnd(_fmt(students))} জন, বেঞ্চ {_bnd(_fmt(benches))}টি", steps,
                   "দুই ক্ষেত্রেই ছাত্র সংখ্যা সমান।", "Student count is the same in both cases.", students)

register(Solver("bench_queue", 5, "বেঞ্চ/সারির হিসাব", "Bench and queue word problems",
                {"kind": "bench or queue"}, _rec_bench_queue, _solve_bench_queue,
                ["একটি বেঞ্চে 4 জন করে বসলে 3টি বেঞ্চ খালি থাকে, 3 জন করে বসলে 6 জন দাঁড়িয়ে থাকে। ছাত্র কতজন?"]))

# 7. Trig complementary, A±B, two-point height, shadow angle
def _rec_trig_complementary(text):
    t = digits(text).lower()
    if not re.search(r"90\s*°?\s*[-−]\s*(?:θ|theta|[a-z])\b|পূরক কোণ|complementary|purak kon", t): return
    pairs = [("sin", "cos"), ("cos", "sin"), ("tan", "cot"), ("cot", "tan"), ("sec", "cosec"), ("cosec", "sec")]
    found = []
    for fn, co in pairs:
        if re.search(fn + r"\s*\(\s*90", t):
            found.append((fn, co))
    letter = re.search(r"90\s*°?\s*[-−]\s*([a-z])\b", t)
    letter = letter.group(1).upper() if letter and letter.group(1) not in "θ" else "θ"
    if found:
        return dict(pairs=found, v=letter)
    if re.search(r"পূরক কোণে|complementary angle ratio", t):
        return dict(pairs=pairs[:2], v=letter)

def _solve_trig_complementary(p):
    v = p.get("v", "θ")
    lines_bn = [f"{fn}(90°−{v}) = {co}{v}" for fn, co in p["pairs"]]
    lines_en = lines_bn[:]
    steps = [Step("পূরক কোণে অনুপাত বদলে যায়: " + ", ".join(lines_bn) + "।",
                  "Complementary angles swap the ratio: " + ", ".join(lines_en) + ".")]
    ans = ", ".join(lines_en)
    return _b3_res("trig_complementary", ans, ans, steps,
                   "sin↔cos, tan↔cot, sec↔cosec।", "sin<->cos, tan<->cot, sec<->cosec.")

register(Solver("trig_complementary", 9, "পূরক কোণের অনুপাত", "Complementary-angle ratios",
                {"pairs": "functions"}, _rec_trig_complementary, _solve_trig_complementary,
                ["sin(90°-θ) = ? cos(90°-θ) এর মান কী?"]))

def _rec_ab_sumdiff(text):
    t = digits(text)
    m1 = re.search(r"A\s*\+\s*B\s*=\s*(\d+(?:\.\d+)?)", t)
    m2 = re.search(r"A\s*-\s*B\s*=\s*(\d+(?:\.\d+)?)", t)
    if m1 and m2:
        return dict(s=float(m1.group(1)), d=float(m2.group(1)))
    # sin(A+B) = 1, cos(A-B) = √3/2, tan(A+B) = √3 ... : read each angle back from its exact ratio value
    m1 = re.search(r"(sin|cos|tan)\s*\(\s*A\s*\+\s*B\s*\)\s*=\s*([0-9./√]+)", t)
    m2 = re.search(r"(sin|cos|tan)\s*\(\s*A\s*[-−]\s*B\s*\)\s*=\s*([0-9./√]+)", t)
    if m1 and m2:
        def inv(fn, v):
            val = float(sp.sympify(re.sub(r"√(\d+)", r"sqrt(\1)", v)))
            ang = {"sin": _math.asin, "cos": _math.acos, "tan": _math.atan}[fn](val)
            return round(_math.degrees(ang), 6)
        try:
            return dict(s=inv(m1.group(1), m1.group(2)), d=inv(m2.group(1), m2.group(2)))
        except (ValueError, TypeError):
            return None

def _solve_ab_sumdiff(p):
    A = (p["s"] + p["d"]) / 2; B = (p["s"] - p["d"]) / 2
    steps = [Step(f"A = ({_bnd(_fmt(p['s']))}+{_bnd(_fmt(p['d']))})/2 = {_bnd(_fmt(A))}°, B = ({_bnd(_fmt(p['s']))}−{_bnd(_fmt(p['d']))})/2 = {_bnd(_fmt(B))}°।",
                  f"A = ({p['s']}+{p['d']})/2 = {_fmt(A)}°, B = ({p['s']}-{p['d']})/2 = {_fmt(B)}°.")]
    return _b3_res("ab_sumdiff", f"A = {_fmt(A)}°, B = {_fmt(B)}°", f"A = {_bnd(_fmt(A))}°, B = {_bnd(_fmt(B))}°",
                   steps, "যোগ করে 2A, বিয়োগ করে 2B।", "Add for 2A, subtract for 2B.")

register(Solver("ab_sumdiff", 9, "A+B ও A−B থেকে A, B", "Find A, B from A+B and A-B",
                {"s": "sum", "d": "difference"}, _rec_ab_sumdiff, _solve_ab_sumdiff,
                ["A+B=90°, A-B=30° হলে A ও B কত?"]))

def _rec_two_point_height(text):
    t = digits(text).lower()
    if not re.search(r"পিছিয়ে|এগিয়ে|move back|moves back|walks? (?:back|towards)|নদীর|river|apart|same side|দুইটি বিন্দু|দুটি বিন্দু|two points", t): return
    if not re.search(r"উন্নতি|elevation|টাওয়ার|tower|গাছ|tree", t): return
    angs = [float(a) for a in re.findall(r"(\d+(?:\.\d+)?)\s*°", t)]
    dist = None
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:মিটার|m\b|metre|meter)\s*(?:পিছিয়ে|এগিয়ে|back|forward)?", t)
    if m: dist = float(m.group(1))
    if len(angs) >= 2 and dist:
        return dict(near=max(angs), far=min(angs), dist=dist)

def _solve_two_point_height(p):
    h = p["dist"] / (1/_math.tan(_math.radians(p["far"])) - 1/_math.tan(_math.radians(p["near"])))
    steps = [Step(f"h = দূরত্ব ÷ (cot {_bnd(_fmt(p['far']))}° − cot {_bnd(_fmt(p['near']))}°) = {_bnd(_fmt(p['dist']))} ÷ {_bnd(f'{p['dist']/h:.4f}')} ≈ {_bnd(f'{h:.2f}')} মিটার।",
                  f"h = distance / (cot {p['far']}° - cot {p['near']}°) ≈ {h:.2f} m.")]
    return _b3_res("two_point_height", f"{h:.2f} m", f"{_bnd(f'{h:.2f}')} মিটার", steps,
                   "কাছের কোণ বড়, দূরের কোণ ছোট — cot এর বিয়োগফল নাও।",
                   "Near angle is larger; use the difference of cotangents.", h)

register(Solver("two_point_height", 10, "দুই অবস্থান থেকে উচ্চতা", "Height from two observation points",
                {"near": "near angle", "far": "far angle", "dist": "separation"},
                _rec_two_point_height, _solve_two_point_height,
                ["টাওয়ারের উন্নতি কোণ 60° থেকে পিছিয়ে গিয়ে 30° হলো, সে 40 মিটার পিছিয়েছে। টাওয়ারের উচ্চতা কত?"]))

def _rec_shadow_angle(text):
    t = digits(text).lower()
    if not re.search(r"ছায়া|shadow|chhaya", t): return
    if not re.search(r"উন্নতি কোণ|সূর্যের কোণ|angle of elevation|sun.*angle", t): return
    ratio = None
    if re.search(r"√3\s*গুণ|sqrt\(?3\)?\s*times", t): ratio = _math.sqrt(3)
    elif re.search(r"সমান|equal", t): ratio = 1.0
    else:
        m = re.search(r"(\d+(?:\.\d+)?)\s*গুণ|(\d+(?:\.\d+)?)\s*times", t)
        if m: ratio = float(m.group(1) or m.group(2))
    if ratio:
        return dict(ratio=ratio)

def _solve_shadow_angle(p):
    ang = _math.degrees(_math.atan(1/p["ratio"]))
    steps = [Step(f"tan θ = উচ্চতা ÷ ছায়া = 1/{_bnd(_fmt(p['ratio']))} ⇒ θ = {_bnd(_fmt(round(ang,2)))}°।",
                  f"tan θ = height/shadow = 1/{p['ratio']:.3f}, so θ = {ang:.2f}°.")]
    return _b3_res("shadow_angle", f"{ang:.0f}°" if abs(ang-round(ang))<0.01 else f"{ang:.2f}°",
                   f"{_bnd(_fmt(round(ang,2)))}°", steps,
                   "tan θ = উচ্চতা ÷ ছায়ার দৈর্ঘ্য।", "tan θ = height / shadow length.", ang)

register(Solver("shadow_angle", 10, "ছায়া থেকে সূর্যের কোণ", "Sun angle from shadow ratio",
                {"ratio": "shadow/height"}, _rec_shadow_angle, _solve_shadow_angle,
                ["ছায়ার দৈর্ঘ্য উচ্চতার √3 গুণ হলে সূর্যের উন্নতি কোণ কত?"]))

# 8. Ratio transform, percent scaling, literal system, salary
def _rec_ratio_transform(text):
    t = digits(text)
    m = re.search(r"a\s*:\s*b\s*=\s*(\d+(?:\.\d+)?)\s*:\s*(\d+(?:\.\d+)?)", t)
    if not m: return
    tgt = re.search(r"\(([0-9ab+\-\s*]+)\)\s*:\s*\(([0-9ab+\-\s*]+)\)", t[m.end():])
    if tgt and not re.fullmatch(r"\s*a\s*\+\s*b\s*", tgt.group(1)) or (tgt and not re.fullmatch(r"\s*a\s*-\s*b\s*", tgt.group(2))):
        return dict(a=float(m.group(1)), b=float(m.group(2)), num=tgt.group(1), den=tgt.group(2))
    if not re.search(r"\(a\+b\)|\(a-b\)|a\+b.*a-b", t): return
    return dict(a=float(m.group(1)), b=float(m.group(2)))

def _solve_ratio_transform(p):
    a, b = p["a"], p["b"]
    if p.get("num"):
        A, B = sp.symbols("a b")
        k = sp.Symbol("k", positive=True)
        num = _b3_sympify(p["num"]).subs({A: sp.nsimplify(a) * k, B: sp.nsimplify(b) * k})
        den = _b3_sympify(p["den"]).subs({A: sp.nsimplify(a) * k, B: sp.nsimplify(b) * k})
        r = sp.nsimplify(sp.simplify(num / den))
        if r.free_symbols: raise ValueError("not homogeneous")
        n_, d_ = sp.fraction(r)
        steps = [Step(f"a = {_bnd(_fmt(a))}k, b = {_bnd(_fmt(b))}k ধরি।", f"Let a = {_fmt(a)}k and b = {_fmt(b)}k."),
                 Step(f"({p['num']}) = {_bnd(sp.sstr(num))}, ({p['den']}) = {_bnd(sp.sstr(den))}",
                      f"({p['num']}) = {sp.sstr(num)}, ({p['den']}) = {sp.sstr(den)}"),
                 Step(f"অনুপাত = {_bnd(str(n_))} : {_bnd(str(d_))} (k কেটে যায়)।", f"Ratio = {n_} : {d_} (k cancels).")]
        return _b3_res("ratio_transform", f"{n_} : {d_}", f"{_bnd(str(n_))} : {_bnd(str(d_))}", steps,
                       "a, b কে অনুপাতের সংখ্যার k গুণ ধরো।", "Write a and b as k times the ratio numbers.")
    from math import gcd
    s, d = int(a+b), int(a-b)
    g = gcd(abs(s), abs(d)) or 1
    steps = [Step(f"a:b = {_bnd(_fmt(a))}:{_bnd(_fmt(b))} ধরলে a+b = {_bnd(str(s))}, a−b = {_bnd(str(d))} (একই এককে)।",
                  f"With a:b = {a}:{b}, a+b = {s} and a-b = {d} in the same unit."),
             Step(f"(a+b):(a−b) = {_bnd(str(s//g))}:{_bnd(str(d//g))}।", f"(a+b):(a-b) = {s//g}:{d//g}.")]
    return _b3_res("ratio_transform", f"{s//g} : {d//g}", f"{_bnd(str(s//g))} : {_bnd(str(d//g))}", steps,
                   "অনুপাতের সংখ্যা দুটিকেই a, b ধরে যোগ-বিয়োগ করো (যোজন-বিয়োজন)।",
                   "Treat the ratio numbers as a and b, then add/subtract (componendo-dividendo).")

register(Solver("ratio_transform", 11, "যোজন-বিয়োজন অনুপাত", "Componendo-dividendo ratio",
                {"a": "a", "b": "b"}, _rec_ratio_transform, _solve_ratio_transform,
                ["a:b = 3:4 হলে (a+b):(a-b) কত?"]))

def _rec_percent_scaling(text):
    t = digits(text).lower()
    if not re.search(r"শতকরা|percent|shotkora|%", t): return
    if not re.search(r"ক্ষেত্রফল|area|দৈর্ঘ্য|length", t): return
    inc = re.search(r"(\d+(?:\.\d+)?)%\s*(?:বাড়া|বৃদ্ধি|increase|more)|increase[sd]?\s*(?:by\s*)?(\d+(?:\.\d+)?)%", t)
    dec = re.search(r"(\d+(?:\.\d+)?)%\s*(?:কমা|হ্রাস|decrease|less)|decrease[sd]?\s*(?:by\s*)?(\d+(?:\.\d+)?)%", t)
    val = lambda m: float(m.group(1) or m.group(2))
    if inc and dec:
        return dict(inc=val(inc), dec=val(dec))
    # every side of a square (or the radius of a circle) changes by the same percent: area changes by that factor squared
    same = re.search(r"each side|every side|প্রতিটি বাহু|প্রত্যেক বাহু|বাহুর দৈর্ঘ্য|radius|ব্যাসার্ধ|side of (?:a|the) square|বর্গের বাহু", t)
    if same and re.search(r"ক্ষেত্রফল|area", t) and (inc or dec) and not (inc and dec):
        pct = val(inc or dec)
        return dict(inc=pct, dec=-pct) if inc else dict(inc=-pct, dec=pct)

def _solve_percent_scaling(p):
    f1, f2 = 1 + p["inc"]/100, 1 - p["dec"]/100
    factor = f1 * f2
    change = (factor - 1) * 100
    word_bn = "হ্রাস" if change < 0 else "বৃদ্ধি"
    word_en = "decrease" if change < 0 else "increase"
    steps = [Step(f"নতুন ক্ষেত্রফল = {_bnd(_fmt(f1))} × {_bnd(_fmt(f2))} = {_bnd(f'{factor:.4f}')} গুণ।",
                  f"New area factor = {_fmt(f1)} × {_fmt(f2)} = {factor:.4f}."),
             Step(f"পরিবর্তন = {_bnd(_fmt(abs(round(change,2))))}% {word_bn}। (+10% ও −10% মিলে 0 হয় না!)",
                  f"Change = {abs(change):.2f}% {word_en}. (+10% and -10% do not cancel!)")]
    return _b3_res("percent_scaling", f"{abs(change):.2f}% {word_en}", f"{_bnd(_fmt(abs(round(change,2))))}% {word_bn}",
                   steps, "শতকরা যোগ হয় না, গুণ হয়।", "Percentages multiply, they do not add.", change)

register(Solver("percent_scaling", 11, "শতকরা স্কেলিং", "Percent change and area scaling",
                {"inc": "increase %", "dec": "decrease %"}, _rec_percent_scaling, _solve_percent_scaling,
                ["দৈর্ঘ্য 10% বাড়ালে ও প্রস্থ 10% কমালে ক্ষেত্রফলের শতকরা পরিবর্তন কত?"]))

def _rec_literal_system(text):
    t = digits(text)
    if not re.search(r"ax\s*[+\-]\s*by|bx\s*[+\-]\s*ay|ax\s*[+\-]\s*ay|bx\s*[+\-]\s*by", t): return
    eqs = re.findall(r"([abxy0-9\+\-\s=]+)", t)
    parts = [e.strip() for e in t.split(",") if "=" in e]
    if len(parts) < 2: return
    return dict(parts=parts[:2])

def _solve_literal_system(p):
    x, y, a, b = sp.symbols("x y a b")
    eqs = []
    for part in p["parts"]:
        lhs, rhs = part.split("=", 1)
        rhs = re.split(r"\s*(?:সমাধান|solve|হলে|find|[।?])", rhs)[0]
        eqs.append(sp.Eq(_b3_sympify(lhs), _b3_sympify(re.sub(r"[^abxy0-9+\-\s^()*/].*$", "", rhs))))
    sol = sp.solve(eqs, (x, y), dict=True)
    if not sol: raise ValueError()
    s = {k: sp.simplify(v) for k, v in sol[0].items()}
    steps = [Step("আড়গুণন/অপনয়ন পদ্ধতিতে a, b কে ধ্রুবক ধরে সমাধান করি (a ≠ b ধরে)।",
                  "Treat a, b as constants and eliminate (assuming a ≠ b)."),
             Step(f"x = {sp.sstr(s.get(x))}, y = {sp.sstr(s.get(y))}।", f"x = {sp.sstr(s.get(x))}, y = {sp.sstr(s.get(y))}.")]
    return _b3_res("literal_system", f"x = {sp.sstr(s.get(x))}, y = {sp.sstr(s.get(y))}",
                   f"x = {sp.sstr(s.get(x))}, y = {sp.sstr(s.get(y))}", steps,
                   "a, b সংখ্যার মতোই — শুধু অক্ষরে লেখা।", "a and b behave like numbers written as letters.")

register(Solver("literal_system", 12, "আক্ষরিক সহগের সহসমীকরণ", "Literal-coefficient system",
                {"parts": "equations"}, _rec_literal_system, _solve_literal_system,
                ["ax + by = a+b, bx + ay = a-b সমাধান করো"]))

def _rec_salary(text):
    t = digits(text).lower()
    if not re.search(r"বেতন|salary|beton", t): return
    inc = re.search(r"(?:প্রতি বছর|yearly|per year)[^0-9]{0,15}(\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)\s*টাকা বাড়ে|increase[^0-9]{0,10}(\d+(?:\.\d+)?)", t)
    yrs = re.search(r"(\d+)\s*বছর পর|after\s*(\d+)\s*years", t)
    final = re.search(r"বেতন\s*(\d+(?:\.\d+)?)\s*টাকা|salary\s*(?:is|=)?\s*(\d+(?:\.\d+)?)", t)
    start = re.search(r"(?:starting|initial|first|শুরুর|প্রারম্ভিক)\s*(?:monthly\s*)?(?:salary|বেতন)\s*(?:is|was|=)?\s*(\d+(?:\.\d+)?)", t)
    inc2 = re.search(r"increases?\s*(?:by\s*)?(\d+(?:\.\d+)?)\s*(?:taka|tk)?\s*(?:every|each|per)\s*year|(\d+(?:\.\d+)?)\s*টাকা\s*(?:করে\s*)?বাড়ে", t)
    nth = re.search(r"(?:in|of)\s*the\s*(\d+)(?:st|nd|rd|th)\s*year|(\d+)\s*(?:তম|ম|র্থ|ষ্ঠ)\s*বছরে", t)
    after = re.search(r"after\s*(\d+)\s*years|(\d+)\s*বছর পর", t)
    if start and inc2 and (nth or after):
        n = int((nth or after).group(1) or (nth or after).group(2))
        return dict(kind="forward", start=float(start.group(1)), inc=float(inc2.group(1) or inc2.group(2)),
                    years=n - 1 if nth else n, label=("nth" if nth else "after"), n=n)
    if inc and yrs and final:
        return dict(inc=float(next(g for g in inc.groups() if g)),
                    yrs=int(yrs.group(1) or yrs.group(2)),
                    final=float(final.group(1) or final.group(2)))

def _solve_salary(p):
    if p.get("kind") == "forward":
        sal = p["start"] + p["years"] * p["inc"]
        when_bn = f"{_bnd(str(p['n']))}তম বছরে" if p["label"] == "nth" else f"{_bnd(str(p['n']))} বছর পর"
        when_en = f"in year {p['n']}" if p["label"] == "nth" else f"after {p['n']} years"
        steps = [Step(f"{when_bn} মোট বৃদ্ধি হয় {_bnd(str(p['years']))} বার (প্রথম বছরে শুরুর বেতন)।",
                      f"{when_en.capitalize()} the increment has been added {p['years']} times (year 1 is the starting salary)."),
                 Step(f"বেতন = {_bnd(_fmt(p['start']))} + {_bnd(str(p['years']))}×{_bnd(_fmt(p['inc']))} = {_bnd(_fmt(sal))} টাকা।",
                      f"Salary = {_fmt(p['start'])} + {p['years']}x{_fmt(p['inc'])} = {_fmt(sal)} taka.")]
        return _b3_res("salary_increment", f"{_fmt(sal)} taka", f"{_bnd(_fmt(sal))} টাকা", steps,
                       "সমান্তর ধারা: n-তম পদ = a + (n−1)d।", "An arithmetic sequence: n-th term = a + (n-1)d.", sal)
    start = p["final"] - p["yrs"] * p["inc"]
    steps = [Step(f"শুরুর বেতন = {_bnd(_fmt(p['final']))} − {_bnd(str(p['yrs']))}×{_bnd(_fmt(p['inc']))} = {_bnd(_fmt(start))} টাকা।",
                  f"Starting salary = {p['final']} - {p['yrs']}x{p['inc']} = {_fmt(start)} taka.")]
    return _b3_res("salary_increment", f"{_fmt(start)} taka", f"{_bnd(_fmt(start))} টাকা", steps,
                   "প্রতি বছরের বৃদ্ধি × বছর, শেষ বেতন থেকে বাদ।",
                   "Yearly increment x years, subtracted from final salary.", start)

register(Solver("salary_increment", 12, "বেতন বৃদ্ধির হিসাব", "Salary increment model",
                {"inc": "yearly increment", "yrs": "years", "final": "final salary"},
                _rec_salary, _solve_salary,
                ["বেতন প্রতি বছর 500 টাকা বাড়ে, 4 বছর পর বেতন 15000 টাকা হলে শুরুর বেতন কত?"]))

# 9. Series general term, AP inverse n, GP term ratio
def _rec_series_general(text):
    t = digits(text).lower()
    m = re.search(r"সাধারণ পদ\s*([0-9n\+\-\s\*\^]+)|general term\s*(?:is\s*)?([0-9n\+\-\s\*\^]+)", t) or \
        re.search(r"n-?th term(?: of (?:a|the) (?:sequence|series))?\s*(?:is|=)\s*()([0-9n\+\-\s\*\^]+)", t) or \
        re.search(r"n\s*তম পদ\s*()([0-9n\+\-\s\*\^]+)", t)
    if not m: return
    expr = (m.group(1) or m.group(2)).strip()
    nth = re.search(r"(\d+)\s*(?:ম|তম)?\s*পদ|(\d+)(?:st|nd|rd|th)\s*term", t)
    if not nth: return
    return dict(expr=expr, n=int(nth.group(1) or nth.group(2)))

def _solve_series_general(p):
    n = sp.Symbol("n")
    val = _b3_sympify(p["expr"]).subs(n, p["n"])
    steps = [Step(f"সাধারণ পদে n = {_bnd(str(p['n']))} বসালে পদটি = {_bnd(str(val))}।",
                  f"Put n = {p['n']} in the general term: {val}.")]
    return _b3_res("series_general_term", str(val), _bnd(str(val)), steps,
                   "n এর জায়গায় পদের নম্বর বসাও।", "Substitute the term number for n.", float(val))

register(Solver("series_general_term", 13, "সাধারণ পদ থেকে পদ", "Term from general term",
                {"expr": "general term", "n": "term number"}, _rec_series_general, _solve_series_general,
                ["সমান্তর ধারার সাধারণ পদ 3n+2 হলে 10ম পদ কত?"]))

def _rec_ap_inverse_n(text):
    t = digits(text).lower()
    if not re.search(r"কতটি পদের সমষ্টি|how many terms.*(?:sum|make|give|add up)|koyti poder somosti", t): return
    m = re.search(r"([\d,\s]+)\.\.\.|([\d,\s]+),?\s*\.\.\.", t)
    target = re.search(r"সমষ্টি\s*(\d+(?:\.\d+)?)|sum\s*(?:is|=|to)?\s*(\d+(?:\.\d+)?)|(?:make|give|add up to)\s*(\d+(?:\.\d+)?)", t)
    if not target: return
    nums = _b3_nums(t.split("...")[0])
    if len(nums) < 2 or not all(abs((y-x)-(nums[1]-nums[0])) < 1e-9 for x, y in zip(nums, nums[1:])):
        return
    return dict(a=nums[0], d=nums[1]-nums[0], target=float(target.group(1) or target.group(2) or target.group(3)))

def _solve_ap_inverse_n(p):
    n = sp.Symbol("n", positive=True)
    eq = sp.Eq(n/2 * (2*p["a"] + (n-1)*p["d"]), p["target"])
    roots = sp.solve(eq, n)
    sols = [round(float(s)) for s in roots if s.is_real and float(s) > 0 and abs(float(s)-round(float(s))) < 1e-9]
    if not sols:
        step = Step(f"সমষ্টির সূত্রে n(2×{p['a']} + (n−1)×{p['d']})/2 = {p['target']}।",
                    f"Set n(2×{p['a']} + (n−1)×{p['d']})/2 = {p['target']}.")
        return Result("ap_inverse_n", "No positive integer number of terms gives that sum.",
                      "কোনো ধনাত্মক পূর্ণসংখ্যক পদ নিলে ওই সমষ্টি হয় না।",
                      [step, Step("সমীকরণের কোনো ধনাত্মক পূর্ণসংখ্যা মূল নেই।",
                                  "The equation has no positive integer root.")],
                      "পদসংখ্যা ধনাত্মক পূর্ণসংখ্যা হতে হবে।", "The term count must be a positive integer.")
    steps = [Step(f"Sₙ = n/2[2a+(n−1)d], a={_bnd(_fmt(p['a']))}, d={_bnd(_fmt(p['d']))} বসিয়ে n এর দ্বিঘাত সমীকরণ পাই।",
                  f"S_n = n/2[2a+(n-1)d] with a={p['a']}, d={p['d']} gives a quadratic in n."),
             Step(f"ধনাত্মক পূর্ণসংখ্যা মূল: n = {', '.join(map(str,sols))}। (দুটি মূল থাকলে দুটিই উত্তর।)",
                  f"Positive integer roots: n = {', '.join(map(str,sols))}. (Both count if two.)")]
    ans = ", ".join(map(str, sols))
    return _b3_res("ap_inverse_n", f"n = {ans}", f"n = {_bnd(ans)}", steps,
                   "সমষ্টির সূত্রে n অজ্ঞাত ধরে দ্বিঘাত সমাধান করো।",
                   "Treat n as unknown in the sum formula.", sols[0])

register(Solver("ap_inverse_n", 13, "সমষ্টি থেকে পদসংখ্যা", "AP: find n from sum",
                {"a": "first term", "d": "difference", "target": "sum"},
                _rec_ap_inverse_n, _solve_ap_inverse_n,
                ["5, 8, 11, ... ধারার কতটি পদের সমষ্টি 155?"]))

def _rec_gp_term_ratio(text):
    t = digits(text).lower()
    if not re.search(r"গুণোত্তর|geometric|gunottor", t): return
    terms = re.findall(r"(\d+)\s*(?:য়|র্থ|ম|তম|ষ্ঠ)?\s*পদ\s*(\d+(?:\.\d+)?)|(\d+)(?:st|nd|rd|th)\s*term\s*(?:is|=)?\s*(\d+(?:\.\d+)?)", t)
    pairs = []
    for g in terms:
        if g[0]: pairs.append((int(g[0]), float(g[1])))
        elif g[2]: pairs.append((int(g[2]), float(g[3])))
    if len(pairs) < 2: return
    return dict(pairs=pairs[:2])

def _solve_gp_term_ratio(p):
    (n1, v1), (n2, v2) = sorted(p["pairs"])
    r = (v2/v1) ** (1/(n2-n1))
    a = v1 / r**(n1-1)
    steps = [Step(f"r^({_bnd(str(n2))}−{_bnd(str(n1))}) = {_bnd(_fmt(v2))}/{_bnd(_fmt(v1))} ⇒ r = {_bnd(_fmt(round(r,4)))}।",
                  f"r^({n2}-{n1}) = {v2}/{v1}, so r = {r:.4g}."),
             Step(f"প্রথম পদ a = {_bnd(_fmt(round(a,4)))}।", f"First term a = {a:.4g}.")]
    return _b3_res("gp_term_ratio", f"r = {_fmt(round(r,4))}, a = {_fmt(round(a,4))}",
                   f"r = {_bnd(_fmt(round(r,4)))}, a = {_bnd(_fmt(round(a,4)))}", steps,
                   "দুই পদের ভাগফল = r^(পদের ব্যবধান)।", "Ratio of two terms = r^(gap in term numbers).", r)

register(Solver("gp_term_ratio", 13, "গুণোত্তর ধারার অনুপাত", "GP ratio from two terms",
                {"pairs": "(term no, value)"}, _rec_gp_term_ratio, _solve_gp_term_ratio,
                ["গুণোত্তর ধারায় 3য় পদ 12, 6ষ্ঠ পদ 96 হলে সাধারণ অনুপাত কত?"]))

# 10. Parallel cut / angle bisector division
def _rec_parallel_cut(text):
    t = digits(text)
    tl = t.lower()
    vals = {}
    for name in ("AD", "DB", "AE", "EC", "AB", "AC", "BC", "BD", "DC"):
        m = re.search(name + r"\s*=\s*(\d+(?:\.\d+)?)", t)
        if m: vals[name] = float(m.group(1))
    if re.search(r"সমদ্বিখণ্ডক|bisector", tl) and {"AB", "AC", "BC"} <= set(vals):
        return dict(kind="bisector", vals=vals)
    if re.search(r"∥|parallel|সমান্তরাল", tl) and len(vals) >= 3:
        return dict(kind="parallel", vals=vals)
    return None

def _solve_parallel_cut(p):
    v = p["vals"]
    if p["kind"] == "bisector":
        bd = v["BC"] * v["AB"] / (v["AB"] + v["AC"])
        dc = v["BC"] - bd
        steps = [Step(f"কোণের সমদ্বিখণ্ডক বিপরীত বাহুকে সন্নিহিত বাহুদ্বয়ের অনুপাতে ভাগ করে: BD:DC = AB:AC = {_bnd(_fmt(v['AB']))}:{_bnd(_fmt(v['AC']))}।",
                      f"Angle bisector divides opposite side in ratio of adjacent sides: BD:DC = AB:AC = {v['AB']}:{v['AC']}."),
                 Step(f"BD = {_bnd(_fmt(round(bd,4)))}, DC = {_bnd(_fmt(round(dc,4)))}।",
                      f"BD = {bd:.4g}, DC = {dc:.4g}.")]
        return _b3_res("parallel_cut_bisector", f"BD = {_fmt(round(bd,4))}, DC = {_fmt(round(dc,4))}",
                       f"BD = {_bnd(_fmt(round(bd,4)))}, DC = {_bnd(_fmt(round(dc,4)))}", steps,
                       "BD:DC = AB:AC মনে রাখো।", "Remember BD:DC = AB:AC.", bd)
    # AD/DB = AE/EC, solve missing one
    known = {k: v[k] for k in ("AD", "DB", "AE", "EC") if k in v}
    if len(known) == 3:
        missing = [k for k in ("AD", "DB", "AE", "EC") if k not in known][0]
        if missing == "EC": ans = known["AE"] * known["DB"] / known["AD"]
        elif missing == "AE": ans = known["AD"] * known["EC"] / known["DB"]
        elif missing == "DB": ans = known["AD"] * known["EC"] / known["AE"]
        else: ans = known["DB"] * known["AE"] / known["EC"]
        steps = [Step("DE ∥ BC হলে AD/DB = AE/EC (সমান্তরাল বিভাজন উপপাদ্য)।",
                      "DE parallel BC gives AD/DB = AE/EC (parallel-cut theorem)."),
                 Step(f"{missing} = {_bnd(_fmt(round(ans,4)))}।", f"{missing} = {ans:.4g}.")]
        return _b3_res("parallel_cut_bisector", f"{missing} = {_fmt(round(ans,4))}",
                       f"{missing} = {_bnd(_fmt(round(ans,4)))}", steps,
                       "অংশ/অংশ = অংশ/অংশ — পুরো বাহু নয়।", "Part/part = part/part, not whole side.", ans)
    raise ValueError()

register(Solver("parallel_cut_bisector", 14, "সমান্তরাল বিভাজন ও সমদ্বিখণ্ডক", "Parallel cut and angle-bisector division",
                {"kind": "parallel or bisector", "vals": "segment lengths"},
                _rec_parallel_cut, _solve_parallel_cut,
                ["ত্রিভুজে DE ∥ BC, AD=2, DB=4, AE=3 হলে EC কত?"]))

# 11. Wheel revolutions, solids applied, triangle feasibility
def _rec_wheel(text):
    t = digits(text).lower()
    if not re.search(r"চাকা|wheel|chaka", t): return
    if not re.search(r"ঘুরবে|ঘোরে|revolution|turn|koybar|কত\s*বার|কতবার", t): return
    dia = re.search(r"ব্যাস(?!ার্ধ)\s*(\d+(?:\.\d+)?)\s*(সে\.?মি|cm|মিটার|m\b)?|diameter\s*(?:of\s*|is\s*)?(\d+(?:\.\d+)?)\s*(cm|m\b)?", t)
    rad = re.search(r"ব্যাসার্ধ\s*(\d+(?:\.\d+)?)\s*(সে\.?মি|cm|মিটার|m\b)?|radius\s*(?:of\s*|is\s*)?(\d+(?:\.\d+)?)\s*(cm|m\b)?", t)
    if not dia and not rad: return
    src = dia or rad
    d = float(src.group(1) or src.group(3)) * (1 if dia else 2)
    d_unit = src.group(2) or src.group(4) or "cm"
    rest = t[:src.start()] + " " + t[src.end():]
    dist = re.search(r"(\d+(?:\.\d+)?)\s*(কিমি|km|মিটার|m\b)", rest)
    if not dist: return
    if "সে" in d_unit or d_unit == "cm": d_m = d/100
    else: d_m = d
    dist_v = float(dist.group(1)); dist_u = dist.group(2)
    dist_m = dist_v*1000 if dist_u in ("কিমি", "km") else dist_v
    return dict(d_m=d_m, dist_m=dist_m)

def _solve_wheel(p):
    n7 = sp.nsimplify(p["dist_m"]) / (sp.Rational(22, 7) * sp.nsimplify(p["d_m"]))
    if n7.is_Integer:  # the book's numbers are made for π = 22/7
        circ, n = float(sp.Rational(22, 7) * sp.nsimplify(p["d_m"])), float(n7)
        pi_bn, pi_en = "22/7", "22/7"
    else:
        circ = _math.pi * p["d_m"]
        n = p["dist_m"] / circ
        pi_bn, pi_en = "π", "pi"
    steps = [Step(f"চাকার পরিধি = π×ব্যাস = {pi_bn}×{_bnd(_fmt(p['d_m']))} ≈ {_bnd(f'{circ:.3f}')} মিটার।",
                  f"Circumference = {pi_en} x diameter ≈ {circ:.3f} m."),
             Step(f"ঘূর্ণন সংখ্যা = {_bnd(_fmt(p['dist_m']))} ÷ {_bnd(f'{circ:.3f}')} ≈ {_bnd(_fmt(round(n,2)))} বার।",
                  f"Revolutions = {p['dist_m']} / {circ:.3f} ≈ {n:.2f}.")]
    return _b3_res("wheel_revolutions", f"{n:.0f} revolutions" if abs(n-round(n))<0.01 else f"{n:.2f} revolutions",
                   f"{_bnd(_fmt(round(n,2)))} বার", steps,
                   "এক ঘূর্ণনে চাকা পরিধির সমান পথ যায়।", "One turn covers one circumference.", n)

register(Solver("wheel_revolutions", 16, "চাকার ঘূর্ণন", "Wheel revolutions",
                {"d_m": "diameter m", "dist_m": "distance m"}, _rec_wheel, _solve_wheel,
                ["চাকার ব্যাস 70 সে.মি., 1.1 কিমি পথ যেতে চাকা কত বার ঘুরবে?"]))

def _rec_solids_applied(text):
    t = digits(text).lower()
    if re.search(r"পুরুত্ব|thickness|purutto", t) and re.search(r"বাক্স|box", t):
        dims = re.search(r"(\d+(?:\.\d+)?)\s*[×x]\s*(\d+(?:\.\d+)?)\s*[×x]\s*(\d+(?:\.\d+)?)", t)
        th = re.search(r"পুরুত্ব\s*(\d+(?:\.\d+)?)|thickness\s*(?:is\s*|of\s*)?(\d+(?:\.\d+)?)", t)
        if dims and th:
            return dict(kind="box", dims=[float(dims.group(i)) for i in (1,2,3)],
                        th=float(th.group(1) or th.group(2)))
        lab = [re.search(pat + r"\s*(\d+(?:\.\d+)?)", t) for pat in (r"(?:দৈর্ঘ্য|length)", r"(?:প্রস্থ|breadth|width)", r"(?:উচ্চতা|height)")]
        if all(lab) and th:
            return dict(kind="box", dims=[float(m.group(1)) for m in lab], th=float(th.group(1) or th.group(2)))
    cut = re.search(r"cubes? of (?:side|edge)\s*(\d+(?:\.\d+)?)\s*(?:cm|m)?\s*(?:can be )?(?:cut|made|formed)\s*from\s*(?:a|the)\s*cube of (?:side|edge)\s*(\d+(?:\.\d+)?)", t) \
        or re.search(r"(\d+(?:\.\d+)?)\s*(?:সে\.?মি\.?|cm)?\s*বাহুবিশিষ্ট (?:একটি )?ঘনক থেকে\s*(\d+(?:\.\d+)?)\s*(?:সে\.?মি\.?|cm)?\s*বাহুবিশিষ্ট", t)
    if cut:
        small, big = (float(cut.group(1)), float(cut.group(2))) if "cut" in cut.group(0) or "from" in cut.group(0) else (float(cut.group(2)), float(cut.group(1)))
        if re.search(r"ঘনক থেকে", cut.group(0)): small, big = float(cut.group(2)), float(cut.group(1))
        if small > 0 and big >= small:
            return dict(kind="cut", small=small, big=big)
    if re.search(r"গলিয়ে|গলানো|melt", t) and re.search(r"ঘনক|cube", t):
        m = re.search(r"(\d+)\s*টি ঘনক|(\d+)\s*cubes", t)
        edge = re.search(r"(\d+(?:\.\d+)?)\s*(?:সে\.?মি\.?|cm)?\s*ধার|edge\s*(\d+(?:\.\d+)?)", t)
        if m and edge:
            return dict(kind="melt", count=int(m.group(1) or m.group(2)),
                        edge=float(edge.group(1) or edge.group(2)))
    if re.search(r"বেলন|cylinder", t) and re.search(r"বক্রতল|curved surface", t) and re.search(r"আয়তন|volume", t):
        # Given dimensions with two requested outputs are the forward problem.
        if re.search(r"(?:radius|diameter|height|ব্যাসার্ধ|ব্যাস|উচ্চতা)\s*(?:is|of|=)?\s*\d", t):
            return
        nums = _b3_nums(t)
        if len(nums) >= 2:
            return dict(kind="cyl_inv", csa=nums[0], vol=nums[1])
    return None

def _solve_solids_applied(p):
    if p["kind"] == "cut":
        k = int(p["big"] // p["small"])
        n = k ** 3
        steps = [Step(f"প্রতিটি ধার বরাবর {_bnd(_fmt(p['big']))} ÷ {_bnd(_fmt(p['small']))} = {_bnd(str(k))}টি ছোট ঘনক বসে।",
                      f"Along each edge, {_fmt(p['big'])} ÷ {_fmt(p['small'])} = {k} small cubes fit."),
                 Step(f"মোট ঘনক = {_bnd(str(k))}³ = {_bnd(str(n))}টি।", f"Total cubes = {k}³ = {n}.")]
        return _b3_res("solids_applied", f"{n} cubes", f"{_bnd(str(n))}টি ঘনক", steps,
                       "তিন দিকেই একই সংখ্যক ছোট ঘনক বসে।", "The same number fits along each of the three edges.", n)
    if p["kind"] == "box":
        inner = [d - 2*p["th"] for d in p["dims"]]
        if min(inner) <= 0: raise ValueError()
        vol = inner[0]*inner[1]*inner[2]
        steps = [Step(f"ভিতরের মাপ = {_bnd('×'.join(_fmt(i) for i in inner))} (প্রতিটি দিকে 2×পুরুত্ব বাদ)।",
                      f"Inner size = {'x'.join(_fmt(i) for i in inner)} (subtract 2x thickness each way)."),
                 Step(f"ভিতরের আয়তন = {_bnd(_fmt(vol))} ঘন একক।", f"Inner volume = {_fmt(vol)} unit³.")]
        return _b3_res("solids_applied", f"{_fmt(vol)} (unit³)", f"{_bnd(_fmt(vol))} ঘন একক", steps,
                       "পুরুত্ব দুই পাশেই থাকে।", "Thickness is on both sides.", vol)
    if p["kind"] == "melt":
        total = p["count"] * p["edge"]**3
        edge = round(total ** (1/3), 6)
        steps = [Step(f"মোট আয়তন = {_bnd(str(p['count']))}×{_bnd(_fmt(p['edge']))}³ = {_bnd(_fmt(total))}।",
                      f"Total volume = {p['count']}x{p['edge']}^3 = {_fmt(total)}."),
                 Step(f"নতুন ধার = ∛{_bnd(_fmt(total))} = {_bnd(_fmt(edge))}।", f"New edge = cube root of {_fmt(total)} = {_fmt(edge)}.")]
        return _b3_res("solids_applied", f"edge {_fmt(edge)}", f"ধার {_bnd(_fmt(edge))}", steps,
                       "গলালে আয়তন একই থাকে।", "Melting conserves volume.", edge)
    r = 2*p["vol"]/p["csa"]
    h = p["csa"]/(2*_math.pi*r)
    steps = [Step(f"V = ½r × বক্রতল ⇒ r = 2V/বক্রতল = 2×{_bnd(_fmt(p['vol']))}/{_bnd(_fmt(p['csa']))} = {_bnd(_fmt(round(r,4)))}।",
                  f"V = (r/2) x CSA, so r = 2V/CSA = {r:.4g}."),
             Step(f"h = বক্রতল/(2πr) ≈ {_bnd(f'{h:.2f}')}।", f"h = CSA/(2 pi r) ≈ {h:.2f}.")]
    return _b3_res("solids_applied", f"r = {_fmt(round(r,4))}, h = {h:.2f}",
                   f"r = {_bnd(_fmt(round(r,4)))}, h = {_bnd(f'{h:.2f}')}", steps,
                   "আয়তন = ½ × ব্যাসার্ধ × বক্রতলের ক্ষেত্রফল।", "Volume = half radius x curved surface area.", r)

register(Solver("solids_applied", 16, "ঘনবস্তুর প্রয়োগ", "Applied solids (box, melting, cylinder inverse)",
                {"kind": "box/melt/cyl_inv"}, _rec_solids_applied, _solve_solids_applied,
                ["বাক্সের বাইরের মাপ 10×8×6, পুরুত্ব 1 সে.মি. হলে ভিতরের আয়তন কত?"]))

def _rec_triangle_feasibility(text):
    t = digits(text).lower()
    if not re.search(r"অঙ্কন সম্ভব|সম্ভব কি|possible|feasible|shombhob|can a triangle|is a triangle|আঁকা যাবে|আঁকা সম্ভব", t): return
    if not re.search(r"ত্রিভুজ|triangle", t): return
    angs = [float(a) for a in re.findall(r"(\d+(?:\.\d+)?)\s*°", t)]
    if len(angs) >= 2:
        return dict(kind="angles", angs=angs[:2])
    nums = _b3_nums(t)
    if len(nums) >= 3:
        return dict(kind="three_sides", sides=nums[:3])
    if len(nums) >= 2:
        return dict(kind="sides", sides=nums[:2])

def _solve_triangle_feasibility(p):
    if p["kind"] == "angles":
        a, b = p["angs"]; third = 180 - a - b
        if third > 0:
            steps = [Step(f"দুই কোণের সমষ্টি {_bnd(_fmt(a+b))}° < 180°, তাই সম্ভব; তৃতীয় কোণ = 180°−{_bnd(_fmt(a+b))}° = {_bnd(_fmt(third))}°।",
                          f"Sum {a+b}° < 180°, so possible; third angle = {third}°.")]
            return _b3_res("triangle_feasibility", f"Possible, third angle {_fmt(third)}°",
                           f"সম্ভব, তৃতীয় কোণ {_bnd(_fmt(third))}°", steps,
                           "দুই কোণের সমষ্টি 180° এর কম হতে হবে।", "Two angles must sum to less than 180°.", third)
        steps = [Step(f"সমষ্টি {_bnd(_fmt(a+b))}° ≥ 180°, তাই ত্রিভুজ অঙ্কন সম্ভব নয়।",
                      f"Sum {a+b}° ≥ 180°, so no such triangle.")]
        return _b3_res("triangle_feasibility", "Not possible", "সম্ভব নয়", steps,
                       "দুই কোণের সমষ্টি 180° এর কম হতে হবে।", "Two angles must sum to less than 180°.")
    if p["kind"] == "three_sides":
        a, b, c = sorted(p["sides"])
        ok = a + b > c
        steps = [Step(f"ছোট দুই বাহুর সমষ্টি {_bnd(_fmt(a+b))} {'>' if ok else '≤'} বড় বাহু {_bnd(_fmt(c))}।",
                      f"Two smaller sides sum to {_fmt(a+b)}, {'more' if ok else 'not more'} than the largest {_fmt(c)}.")]
        return _b3_res("triangle_feasibility",
                       "Yes, a triangle is possible" if ok else "No, a triangle is not possible",
                       "হ্যাঁ, ত্রিভুজ অঙ্কন সম্ভব" if ok else "না, ত্রিভুজ অঙ্কন সম্ভব নয়", steps,
                       "ছোট দুই বাহুর সমষ্টি বড় বাহুর চেয়ে বড় হতে হবে।",
                       "The two smaller sides must sum to more than the largest.")
    a, b = p["sides"]
    lo, hi = abs(a-b), a+b
    steps = [Step(f"তৃতীয় বাহু c হলে |{_bnd(_fmt(a))}−{_bnd(_fmt(b))}| < c < {_bnd(_fmt(a))}+{_bnd(_fmt(b))}, অর্থাৎ {_bnd(_fmt(lo))} < c < {_bnd(_fmt(hi))}।",
                  f"Third side c satisfies |{a}-{b}| < c < {a}+{b}, i.e. {lo} < c < {hi}.")]
    return _b3_res("triangle_feasibility", f"{_fmt(lo)} < c < {_fmt(hi)}", f"{_bnd(_fmt(lo))} < c < {_bnd(_fmt(hi))}",
                   steps, "যেকোনো দুই বাহুর সমষ্টি তৃতীয় বাহুর চেয়ে বড়।",
                   "Any two sides sum to more than the third.")

register(Solver("triangle_feasibility", 7, "ত্রিভুজ অঙ্কনের সম্ভাব্যতা", "Triangle construction feasibility",
                {"kind": "angles or sides"}, _rec_triangle_feasibility, _solve_triangle_feasibility,
                ["দুইটি কোণ 50° ও 60° হলে ত্রিভুজ অঙ্কন সম্ভব কি? তৃতীয় কোণ কত?"]))
