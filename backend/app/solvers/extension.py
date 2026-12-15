"""Narrow, deterministic recognizers for standalone exercises."""
import re
import sympy as sp
from .base import Solver, Result, Step, register

def digits(text):
    return text.translate(str.maketrans("০১২৩৪৫৬৭৮৯−", "0123456789-"))

def circuit(text):
    t = digits(text).lower()
    parallel = bool(re.search('parallel|সমান্তরাল', t))
    series = bool(re.search('series|শ্রেণি|শ্রেণী', t))
    if parallel == series or not re.search('equivalent resistance|total resistance|combined resistance|তুল্য[ ]?রোধ|মোট রোধ', t):
        return
    values = re.findall(r'(?<![-.\d])(\d+(?:\.\d+)?)\s*(?:ohms?\b|ω|ওহম|ওম)', t)
    if len(values) >= 2 and len(values)==len(re.findall(r'\d+(?:\.\d+)?',t)) and all(float(x)>0 for x in values):
        return dict(values=values,parallel=parallel)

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
