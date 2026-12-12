"""Build the topic-wise question sets for every NCTB class 9-10 Math, Physics and Chemistry chapter.

    python -m tools.build_topic_sets            (run from the backend folder)

Writes ../topic-sets.js (used by questions.html, the student practice and the /college exam builder) and
data/topic_sets.json (same data, for the API or other tools). Per chapter:
  - a premade set of up to 30 MCQ and 5 CQ (creative questions, ক খ গ ঘ)
  - a larger pool the "make questions" option draws from
Each item says where it came from (src); verified = existing bank/book items or answers computed by code;
generated = fact-table or AI-written from the NCTB text, marked for teacher review. A chapter that cannot reach
30 good MCQ is reported short, never padded: at most 6 items of one question type go into a set.
"""
import json
import random
import re
import sys
from collections import OrderedDict
from pathlib import Path

from .topicsets import chem_t, cq, math_t, phys_t
from .topicsets.core import VERIFIED, Bad, fix_bn, mcq, problems
from .topicsets.cq_pools import K, U
from .topicsets.written import WRITTEN

ROOT = Path(__file__).resolve().parents[1]          # backend/
FRONT = ROOT.parent                                  # app folder
SET_MCQ, SET_CQ, PER_TYPE, PER_TEMPLATE_POOL, CQ_POOL = 30, 5, 6, 10, 10
SUBJECTS = ['math', 'physics', 'chemistry']
BOOK = {'math': ('NCTB গণিত (৯ম-১০ম), ২০২৬', 'nctb_math_bn.json'), 'physics': ('NCTB পদার্থবিজ্ঞান (৯ম-১০ম), ২০২৬', 'nctb_physics_bn.json'),
        'chemistry': ('NCTB রসায়ন (৯ম-১০ম), ২০২৬', 'nctb_chemistry_bn.json')}
TEMPLATES = {**math_t.T, **phys_t.T, **chem_t.T}
BN = str.maketrans('0123456789', '০১২৩৪৫৬৭৮৯')


def load_bank():
    s = (FRONT / 'practice-bank.js').read_text(encoding='utf-8')
    return json.loads(s[s.index('{'):s.rstrip().rstrip(';').rindex('}') + 1])


def page_ranges(subject):
    data = json.loads((ROOT / 'data' / BOOK[subject][1]).read_text(encoding='utf-8'))
    out = {}
    for x in data:
        lo, hi = out.get(x['chapter_no'], (10 ** 6, 0))
        out[x['chapter_no']] = (min(lo, x['page']), max(hi, x['page']))
    return out


def build_written(key, item, idx):
    _w, stem, correct, wrongs, hint, page, qtype, src = item
    r = random.Random(f'{key}-w-{idx}')
    q = mcq(r, stem, correct, wrongs, hint, (), qtype or 'ধারণাগত প্রশ্ন', src=src)
    return q


def chapter(key, ch_name, subject, pages):
    pool, buckets = [], []
    # 1) existing Bondhu bank items for this chapter (already reviewed or solver-generated)
    bank_by_group = OrderedDict()
    for q in BANK_Q.get(key, []):
        if problems({**q, 'stem': {'bn': q['stem'].get('bn', '')}}):
            continue
        g = q.get('group') or q.get('legacy') or q['id']
        item = dict(id=q['id'], src=q['src'], qtype={'book': 'NCTB বইয়ের প্রশ্ন'}.get(q['src'], 'Bondhu প্রশ্নব্যাংক'), stem=dict(bn=q['stem'].get('bn', ''), en=q['stem'].get('en', '')),
                    opts=q['opts'], correct=q['correct'], hint=q.get('hint'), steps=[], cite=q.get('cite'))
        bank_by_group.setdefault(g if q['src'] != 'book' else 'book-' + q['id'], []).append(item)
    for g, items in bank_by_group.items():
        buckets.append(items[:PER_TEMPLATE_POOL])
        pool += items[:PER_TEMPLATE_POOL]
    # 2) computed templates
    for ti, fn in enumerate(TEMPLATES.get(key, [])):
        got, seen = [], set()
        for attempt in range(200):
            if len(got) >= PER_TEMPLATE_POOL:
                break
            r = random.Random(f'{key}-{fn.__name__}-{attempt}')
            try:
                q = fn(r)
            except Bad:
                continue
            sig = (q['stem']['bn'], q['correct'], tuple(sorted(q['opts'])))
            if sig in seen:
                continue
            seen.add(sig)
            q['qtype'] = fn.qtype
            q['id'] = f'{key}-{fn.__name__}-{len(got) + 1}'
            got.append(q)
        if got:
            buckets.append(got)
            pool += got
    # 3) hand-written / fact items (each its own type)
    for i, item in enumerate(WRITTEN.get(key, [])):
        q = build_written(key, item, i)
        q['id'] = f'{key}-w{i + 1}'
        buckets.append([q])
        pool.append(q)
    for q in pool:
        q['stem']['bn'] = fix_bn(q['stem']['bn'])
        q['steps'] = [fix_bn(x) for x in q.get('steps', [])]
        q['chapter'] = key
        q['cite'] = q.get('cite') or dict(bn=f'{BOOK[subject][0]}, অধ্যায় {str(ch_name["no"]).translate(BN)} (পৃষ্ঠা {str(pages[0]).translate(BN)}–{str(pages[1]).translate(BN)})')
        q['verified'] = q['src'] in VERIFIED
    # premade set: round-robin over question types, at most PER_TYPE of one type, book questions first
    buckets.sort(key=lambda b: 0 if b[0]['src'] == 'book' else 1)
    chosen, taken = [], [0] * len(buckets)
    while len(chosen) < SET_MCQ:
        moved = False
        for i, b in enumerate(buckets):
            if len(chosen) >= SET_MCQ:
                break
            if taken[i] < min(len(b), PER_TYPE):
                chosen.append(b[taken[i]]['id'])
                taken[i] += 1
                moved = True
        if not moved:
            break
    # CQs
    cqs = []
    gens = cq.S.get(key, [])
    for i in range(CQ_POOL):
        if key == 'chemistry-1':
            if i >= len(cq.CHEM1):
                break
            stim, g, d = cq.CHEM1[i]
            gd_src = 'written'
        else:
            for attempt in range(100):
                try:
                    stim, g, d = gens[0](random.Random(f'{key}-cq-{i}-{attempt}'))
                    if any(stim == c['stem'] for c in cqs):
                        continue
                    break
                except Bad:
                    continue
            else:
                break
            gd_src = 'computed'
        k, u = K[key][i % 5], U[key][(i + 1) % 5 if i >= 5 else i]
        parts = [dict(label='ক', marks=1, q=k[0], a=[k[1]], src='written'), dict(label='খ', marks=2, q=u[0], a=[u[1]], src='written'),
                 dict(label='গ', marks=3, q=g[0], a=[x for x in g[1] if x], src=gd_src), dict(label='ঘ', marks=4, q=d[0], a=[x for x in d[1] if x], src=gd_src)]
        for p_ in parts:
            p_['q'] = fix_bn(p_['q'])
            p_['a'] = [fix_bn(x) for x in p_['a']]
        cqs.append(dict(id=f'{key}-cq{i + 1}', chapter=key, stem=fix_bn(stim), parts=parts, verified=False, computed=gd_src == 'computed'))
    return pool, chosen, cqs


def main():
    global BANK_Q
    bank = load_bank()
    BANK_Q = {}
    for q in bank['questions']:
        BANK_Q.setdefault(q['chapter'], []).append(q)
    subjects, mcqs, cqs_all, report = [], [], [], []
    for sub in bank['subjects']:
        if sub['id'] not in SUBJECTS:
            continue
        pages = page_ranges(sub['id'])
        chs = []
        for c in sub['chapters']:
            pool, chosen, cqs = chapter(c['key'], c, sub['id'], pages.get(c['no'], (0, 0)))
            by_id = {q['id']: q for q in pool}
            setq = [by_id[i] for i in chosen]
            info = dict(key=c['key'], no=c['no'], name=c['name'], pages=list(pages.get(c['no'], (0, 0))), mcq_set=chosen, cq_set=[x['id'] for x in cqs[:SET_CQ]],
                        pool=len(pool), set_verified=sum(q['verified'] for q in setq), set_generated=sum(not q['verified'] for q in setq),
                        short=dict(mcq=max(0, SET_MCQ - len(chosen)), cq=max(0, SET_CQ - len(cqs[:SET_CQ]))))
            chs.append(info)
            mcqs += pool
            cqs_all += cqs
            report.append((sub['id'], c['no'], c['name']['en'], len(chosen), info['set_verified'], info['set_generated'], len(pool), len(cqs[:SET_CQ])))
        subjects.append(dict(id=sub['id'], icon=sub.get('icon', ''), name=sub['name'], chapters=chs))
    # final check of every MCQ
    bad = [(q['id'], problems(q)) for q in mcqs if problems(q)]
    if bad:
        print('INVALID MCQ:', bad[:10])
        sys.exit(1)
    ids = [q['id'] for q in mcqs]
    assert len(ids) == len(set(ids)), 'duplicate ids'
    for q in mcqs:
        q.pop('page', None)
        if not q.get('hint'):
            q.pop('hint', None)
    data = dict(version=1, note='Generated by backend/tools/build_topic_sets.py. Do not edit by hand.', set_size=dict(mcq=SET_MCQ, cq=SET_CQ),
                subjects=subjects, mcq=mcqs, cq=cqs_all)
    text = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    (ROOT / 'data' / 'topic_sets.json').write_text(text, encoding='utf-8')
    (FRONT / 'topic-sets.js').write_text('// Generated by backend/tools/build_topic_sets.py from backend/data. Do not edit by hand.\nwindow.BONDHU_TOPIC_SETS = ' + text + ';\n', encoding='utf-8')
    # report
    lines = ['subject,chapter,name,set_mcq,set_verified,set_generated,pool_mcq,set_cq']
    lines += [','.join(map(str, (a, b, f'"{c}"', d, e, f, g, h))) for a, b, c, d, e, f, g, h in report]
    (ROOT / 'data' / 'topic_sets_report.csv').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    for s_ in SUBJECTS:
        rows = [x for x in report if x[0] == s_]
        print(f'{s_}: {len(rows)} chapters, set MCQ {sum(x[3] for x in rows)} (verified {sum(x[4] for x in rows)}, generated {sum(x[5] for x in rows)}), pool MCQ {sum(x[6] for x in rows)}, set CQ {sum(x[7] for x in rows)}')
        for x in rows:
            if x[3] < SET_MCQ or x[7] < SET_CQ:
                print(f'   SHORT {s_}-{x[1]} {x[2]}: MCQ {x[3]}/{SET_MCQ}, CQ {x[7]}/{SET_CQ}')
    print('MCQ total', len(mcqs), 'CQ total', len(cqs_all), 'size', len(text) // 1024, 'KB')


if __name__ == '__main__':
    main()
