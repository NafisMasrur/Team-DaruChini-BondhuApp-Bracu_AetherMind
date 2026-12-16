"""Deterministic Bangla + English Theory & CQ Rubric Grader (Zero LLM).

Assists teachers in evaluating Knowledge (ক) and Understanding (খ) or short
theoretical answers by matching rubric steps, scientific keywords, and
bilingual synonym groups, then suggesting partial marks with transparent
matched/missing concept evidence. Teachers always retain final mark authority.
"""
from __future__ import annotations

import re
from typing import Any

# Common SSC/HSC Bangla-English scientific synonym groups (normalized lowercase)
SYNONYM_GROUPS: list[set[str]] = [
    {"সমান্তরাল", "parallel"},
    {"শ্রেণি", "শ্রেণী", "series"},
    {"রোধ", "resistance", "ohm", "ওহম"},
    {"বিভব", "ভোল্টেজ", "voltage", "potential", "পার্থক্য"},
    {"প্রবাহ", "তড়িৎপ্রবাহ", "current", "ampere", "অ্যাম্পিয়ার"},
    {"ক্ষমতা", "power", "watt", "ওয়াট"},
    {"জারণ", "oxidation", "ইলেকট্রন ত্যাগ", "ত্যাগ"},
    {"বিজারণ", "reduction", "ইলেকট্রন গ্রহণ", "গ্রহণ"},
    {"ইলেকট্রন", "electron", "electrons"},
    {"প্রোটন", "proton"},
    {"নিউট্রন", "neutron"},
    {"অম্ল", "এসিড", "acid"},
    {"ক্ষার", "ক্ষারক", "base", "alkali"},
    {"মোল", "mole", "mol"},
    {"বেগ", "velocity", "speed", "দ্রুতি"},
    {"ত্বরণ", "acceleration"},
    {"বল", "force", "newton", "নিউটন"},
    {"ভর", "mass", "kg"},
    {"কাজ", "work", "joule", "জুল"},
    {"শক্তি", "energy"},
    {"তাপ", "heat", "তাপমাত্রা", "temperature"},
    {"আলো", "light", "প্রতিফলন", "reflection", "প্রতিসরণ", "refraction"},
    {"সমকোণী", "right", "90°", "৯০°"},
    {"অতিভুজ", "hypotenuse"},
    {"লম্ব", "perpendicular", "height", "উচ্চতা"},
    {"ভূমি", "base"},
    {"ক্ষেত্রফল", "area"},
    {"আয়তন", "volume"},
    {"উৎপাদক", "factor"},
    {"সমান", "একই", "equal", "same", "constant", "ধ্রুব"},
    {"ভিন্ন", "আলাদা", "different"},
    {"ব্যস্তানুপাতিক", "inversely", "ব্যস্ত"},
    {"সমানুপাতিক", "directly", "proportional"},
]

_SYNONYM_MAP: dict[str, set[str]] = {}
for _grp in SYNONYM_GROUPS:
    for _term in _grp:
        _SYNONYM_MAP[_term] = _grp

_STOPWORDS = {
    "এবং", "ও", "বা", "যে", "যা", "তা", "এই", "সেই", "একটি", "দুটি", "হয়", "হয়",
    "করে", "করা", "হলে", "থেকে", "জন্য", "মধ্যে", "সাথে", "দিয়ে", "দিয়ে", "থাকে",
    "বলে", "বলা", "হয়ে", "হয়ে", "যায়", "যায়", "কারণ", "তাই", "তবে", "কিন্তু",
    "the", "is", "are", "was", "were", "a", "an", "and", "or", "of", "to", "in",
    "for", "with", "that", "this", "it", "as", "by", "on", "at", "be", "if",
}

_BN_SUFFIXES = (
    "গুলোর", "গুলো", "সমূহের", "সমূহ", "ভাবে", "টিতে", "টির", "টিকে", "টি",
    "দের", "য়ের", "য়ের", "এর", "তে", "কে", "রা", "য়ে", "য়ে", "ে", "র",
)


def _norm_bn_digits(text: str) -> str:
    return text.translate(str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789"))


def _stem_token(tok: str) -> str:
    if len(tok) > 3 and any("\u0980" <= ch <= "\u09ff" for ch in tok):
        for suf in _BN_SUFFIXES:
            if tok.endswith(suf) and len(tok) - len(suf) >= 2:
                return tok[: -len(suf)]
    return tok


def tokenize(text: str) -> list[str]:
    cleaned = _norm_bn_digits((text or "").lower())
    raw = re.findall(r"[\w\u0980-\u09ff]+", cleaned)
    out: list[str] = []
    for tok in raw:
        if tok in _STOPWORDS or len(tok) <= 1:
            continue
        out.append(tok)
        stemmed = _stem_token(tok)
        if stemmed != tok:
            out.append(stemmed)
    return out


def _expand_tokens(tokens: list[str]) -> set[str]:
    expanded = set(tokens)
    for t in tokens:
        if t in _SYNONYM_MAP:
            expanded |= _SYNONYM_MAP[t]
    return expanded


def _extract_model_concepts(model_answer: str, keywords: list[str] | None = None) -> list[dict[str, Any]]:
    if keywords:
        return [{"point": kw, "keywords": [kw], "weight": 1.0} for kw in keywords if str(kw).strip()]
    # Extract distinct informative tokens/phrases from model_answer
    clauses = [c.strip() for c in re.split(r"[।.;\n,]+", model_answer or "") if len(c.strip()) >= 3]
    if not clauses:
        return []
    concepts: list[dict[str, Any]] = []
    for cl in clauses[:6]:
        toks = []
        seen = set()
        for t in tokenize(cl):
            if t not in seen:
                seen.add(t)
                toks.append(t)
        if toks:
            concepts.append({"point": cl, "keywords": toks[:5], "weight": 1.0})
    return concepts


def grade_theory_answer(
    answer_text: str,
    model_answer: str = "",
    rubric: list[dict | str] | None = None,
    max_marks: float = 2.0,
    keywords: list[str] | None = None,
) -> dict[str, Any]:
    """Deterministically evaluate a student's theoretical / CQ (ক/খ) answer against
    rubric steps, keywords, and/or model answer using bilingual synonym matching."""
    ans = (answer_text or "").strip()
    max_m = max(0.5, float(max_marks or 2.0))

    if not ans:
        return {
            "suggested_marks": 0.0,
            "max_marks": max_m,
            "coverage_pct": 0.0,
            "matched_concepts": [],
            "missing_concepts": [],
            "rubric_breakdown": [],
            "feedback_bn": "উত্তর খালি রাখা হয়েছে (০ নম্বর প্রস্তাবিত)।",
            "feedback_en": "Answer is empty (0 marks suggested).",
            "needs_teacher_review": True,
        }

    ans_tokens = tokenize(ans)
    ans_expanded = _expand_tokens(ans_tokens)
    ans_norm = _norm_bn_digits(ans.lower())

    # Build rubric criteria
    criteria: list[dict[str, Any]] = []
    if rubric:
        for item in rubric:
            if isinstance(item, str):
                toks = tokenize(item)
                criteria.append({"point": item, "keywords": toks or [item.lower()], "weight": 1.0})
            elif isinstance(item, dict):
                pt = str(item.get("point") or item.get("label") or "").strip()
                kws = [str(k).strip().lower() for k in (item.get("keywords") or []) if str(k).strip()]
                if not kws and pt:
                    kws = tokenize(pt)
                w = float(item.get("marks") or item.get("weight") or 1.0)
                if pt or kws:
                    criteria.append({"point": pt or ", ".join(kws), "keywords": kws, "weight": max(0.25, w)})
    else:
        criteria = _extract_model_concepts(model_answer, keywords)

    if not criteria:
        # Length/effort fallback when teacher didn't provide rubric or model answer
        word_count = len(re.findall(r"[\w\u0980-\u09ff]+", ans))
        suggested = round(min(max_m, max_m * (0.5 if word_count >= 6 else 0.25)) * 2) / 2
        return {
            "suggested_marks": suggested,
            "max_marks": max_m,
            "coverage_pct": round((suggested / max_m) * 100, 1),
            "matched_concepts": [],
            "missing_concepts": [],
            "rubric_breakdown": [],
            "feedback_bn": "রুব্রিক বা আদর্শ উত্তর না থাকায় উত্তরটির দৈর্ঘ্য ও প্রাসঙ্গিকতার ভিত্তিতে প্রাথমিক নম্বর প্রস্তাব করা হয়েছে—শিক্ষকের চূড়ান্ত যাচাই প্রয়োজন।",
            "feedback_en": "No rubric/model answer configured; provisional mark suggested from response completeness—teacher review needed.",
            "needs_teacher_review": True,
        }

    total_weight = sum(c["weight"] for c in criteria)
    earned_weight = 0.0
    matched: list[str] = []
    missing: list[str] = []
    breakdown: list[dict[str, Any]] = []

    for c in criteria:
        kws = c["keywords"]
        hits = 0
        for kw in kws:
            kw_norm = _norm_bn_digits(kw.lower())
            kw_toks = tokenize(kw_norm) or [kw_norm]
            if kw_norm in ans_norm or any(t in ans_expanded for t in kw_toks):
                hits += 1
        ratio = hits / max(1, len(kws))
        # A rubric point is considered covered if >= 50% of its keywords (or >=1 when <=2 keywords) match
        passed = hits >= 1 if len(kws) <= 2 else ratio >= 0.5
        if passed:
            earned_weight += c["weight"] * (1.0 if ratio >= 0.5 else 0.6)
            matched.append(c["point"])
        else:
            missing.append(c["point"])
        breakdown.append(
            {
                "point": c["point"],
                "matched": passed,
                "keyword_hits": hits,
                "keyword_total": len(kws),
            }
        )

    raw_score = (earned_weight / total_weight) * max_m if total_weight > 0 else 0.0
    # Round to nearest 0.5
    suggested = round(min(max_m, max(0.0, raw_score)) * 2) / 2
    coverage = round((earned_weight / total_weight) * 100.0, 1) if total_weight > 0 else 0.0

    if not missing:
        fb_bn = f"মূল সব ধারণা ({len(matched)}/{len(criteria)}) সঠিকভাবে এসেছে। প্রস্তাবিত নম্বর: {suggested}/{max_m}।"
        fb_en = f"All key rubric points ({len(matched)}/{len(criteria)}) are covered. Suggested: {suggested}/{max_m}."
    elif matched:
        fb_bn = (
            f"{len(matched)}/{len(criteria)}টি মূল পয়েন্ট এসেছে; ঘাটতি রয়েছে: {', '.join(missing[:3])}। "
            f"প্রস্তাবিত আংশিক নম্বর: {suggested}/{max_m}।"
        )
        fb_en = (
            f"Covered {len(matched)}/{len(criteria)} key points; missing: {', '.join(missing[:3])}. "
            f"Suggested partial mark: {suggested}/{max_m}."
        )
    else:
        fb_bn = f"আদর্শ উত্তরের মূল ধারণাগুলো অনুপস্থিত ({', '.join(missing[:3])})। প্রস্তাবিত নম্বর: {suggested}/{max_m}।"
        fb_en = f"Key expected concepts missing ({', '.join(missing[:3])}). Suggested: {suggested}/{max_m}."

    return {
        "suggested_marks": suggested,
        "max_marks": max_m,
        "coverage_pct": coverage,
        "matched_concepts": matched,
        "missing_concepts": missing,
        "rubric_breakdown": breakdown,
        "feedback_bn": fb_bn,
        "feedback_en": fb_en,
        "needs_teacher_review": True,
    }
