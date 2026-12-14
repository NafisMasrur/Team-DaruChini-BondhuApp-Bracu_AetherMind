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
    m=re.fullmatch(r'(differentiate|integrate|অন্তরীকরণ করো?|যোগজীকরণ করো?)\s+(.+)',t)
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
