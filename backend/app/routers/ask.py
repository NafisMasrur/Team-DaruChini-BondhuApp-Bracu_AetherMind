"""Ask Bondhu: math is solved by SymPy, facts come from NCTB passages, and anything else gets an honest fallback."""
import os
import re
from pathlib import Path

from .. import ai_guard, ai_layer, creative, theory, meter, practice_answers
from ..ai_config import ai_config
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from .. import bookq, diagram_cv, figure_bank, hsc_books, importance, llm, ocr, search, solvers, tutor, understand
from ..auth import current_user
from ..config import settings
from ..db import get_db
from ..models import Doubt, NctbChunk, Question, User
from ..schemas import AskIn, ExplainIn, RecomputeIn
from ..textutil import detect_language, normalize_pdf_math, reply_lang, to_ascii_digits
from ..sim import sim_for

router = APIRouter(prefix="/ask", tags=["ask"])

SUBJECT_WORDS = {
    "math": ["sin", "cos", "tan", "angle", "height", "equation", "area", "কোণ", "উচ্চতা", "সমীকরণ", "ক্ষেত্রফল",
             "ছায়া", "chaya", "kon", "x=", "inequality", "interval", "modulus", "অসমতা", "ব্যবধি", "পরমমান", "≤", "≥", "∈",
             "matrix", "matrices", "determinant", "parabola", "ellipse", "hyperbola", "conic", "conics", "derivative", "integral",
             "binomial", "polynomial", "permutation", "combination", "statics", "ম্যাট্রিক্স", "নির্ণায়ক", "পরাবৃত্ত", "উপবৃত্ত",
             "অধিবৃত্ত", "কনিক", "অন্তরীকরণ", "যোগজীকরণ", "জটিল সংখ্যা", "বহুপদী", "দ্বিপদী", "বিন্যাস", "সমাবেশ", "স্থিতিবিদ্যা"],
    "physics": ["speed", "velocity", "force", "newton", "acceleration", "দ্রুতি", "বেগ", "বল", "ত্বরণ", "নিউটন",
                "druti", "beg", "toron", "momentum", "ভরবেগ", "energy", "শক্তি", "pressure", "চাপ", "heat", "তাপ", "wave", "তরঙ্গ", "sound", "শব্দ",
                "light", "আলো", "mirror", "দর্পণ", "lens", "লেন্স", "current", "প্রবাহ", "voltage", "বিভব", "resistance", "রোধ", "magnet", "চুম্বক",
                "radioactiv", "তেজস্ক্রিয়", "charge", "আধান", "physics", "পদার্থবিজ্ঞান",
                "thermodynamics", "entropy", "carnot", "planck", "clausius", "kelvin", "gauss", "kirchhoff", "lenz", "coulomb",
                "relativity", "quantum", "photoelectric", "diffraction", "interference", "capacitor", "transistor", "diode",
                "semiconductor", "pendulum", "projectile", "vector", "তাপগতিবিদ্যা", "এনট্রপি", "প্ল্যাঙ্ক", "প্লাঙ্ক", "ক্লসিয়াস",
                "কেলভিন", "কার্নো", "গাউস", "কার্শফ", "কির্শফ", "লেঞ্জ", "কুলম্ব", "ফটোতড়িৎ", "আপেক্ষিকতা", "ধারক", "ট্রানজিস্টর",
                "ব্যতিচার", "অপবর্তন", "প্রাস", "ভেক্টর"],
    "chemistry": ["mole", "avogadro", "molar", "মোল", "অ্যাভোগেড্রো", "atom", "পরমাণু", "element", "মৌল", "compound", "যৌগ", "reaction",
                  "বিক্রিয়া", "বিক্রিয়া", "acid", "এসিড", "base", "ক্ষারক", "ক্ষার", "bond", "বন্ধন", "periodic", "পর্যায় সারণি", "electron", "ইলেকট্রন",
                  "oxidation", "জারণ", "salt", "লবণ", "metal", "ধাতু", "chemistry", "রসায়ন", "রসায়ন", "isotope", "আইসোটোপ", "ph ",
                  "hybridization", "isomer", "markovnikov", "hund", "pauli", "aufbau", "chatelier", "hess", "buffer", "titration",
                  "electrolysis", "boyle", "charles", "alkane", "alkene", "alkyne", "benzene", "organic", "সংকরায়ণ", "সমানুতা",
                  "হুন্ড", "পাউলি", "আউফবাউ", "মার্কনিকভ", "বাফার", "তড়িৎ রসায়ন", "জৈব রসায়ন", "বয়েল", "চার্লস"],
    "biology": ["photosynthesis", "respiration", "cell", "chlorophyll", "সালোকসংশ্লেষণ", "শ্বসন", "কোষ", "salok",
                "shoshon"],
}


def detect_subject(text: str) -> str | None:
    import re as _re
    low = text.lower()
    toks = _re.findall(r"[a-z]+|[ঀ-৿]+", low)

    def hit(w: str) -> bool:
        w = w.strip()
        if " " in w or not w:
            return w in low if w else False
        if len(w) <= 3:          # short words ("বল", "ph") must be whole words, so "বলে" isn't "বল"
            return w in toks or (w in ("বল",) and any(t in ("বলের", "বলটি", "বলকে", "বলসমূহ") for t in toks))
        return any(t.startswith(w) for t in toks)
    scores = {s: sum(hit(w) for w in words) for s, words in SUBJECT_WORDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else None


def _source(chunk: NctbChunk | None) -> dict | None:
    if chunk is None:
        return None
    return {"id": chunk.id, "book": chunk.book, "class": chunk.klass, "chapter_no": chunk.chapter_no,
            "chapter": chunk.chapter, "chapter_en": chunk.chapter_en, "page": chunk.page, "language": chunk.language,
            "source_type": chunk.source_type,
            "verified": chunk.verified, "excerpt": chunk.text[:400]}


def _check_question(db: Session, topic_hint: str | None, lang: str) -> dict | None:
    if not topic_hint:
        return None
    q = db.query(Question).filter(Question.topic_id.like(f"{topic_hint}%"), Question.qtype == "mcq").first()
    if q is None:
        return None
    return {"id": q.id, "text": q.text_bn if lang == "bn" else q.text_en, "options": q.options}


MATH_TOPIC = {"height_distance": "math.trig.height", "trig_value": "math.trig.ratio", "trig_ratios_from_one": "math.trig.ratio",
              "trig_equation": "math.trig.ratio", "equation_one_var": "math.algebra", "mensuration": "math.mensuration"}
SUBJECT_TOPIC = {"math": "math.trig", "physics": "physics", "chemistry": "chem", "biology": "bio"}
EXPLAIN_OPTIONS = {
    "bn": ["আরও সহজ করে", "একটা উদাহরণ দাও", "ধাপে ধাপে", "পরীক্ষার মতো করে"],
    "en": ["Simpler", "Give an example", "Step by step", "Exam style"],
}


def _calculation_prompt(text: str, lang: str) -> str | None:
    """An unsolved calculation needs clarification, never a nearby book example."""
    if not re.search(r"\d", text):
        return None
    low = text.lower()
    if not re.search(r"\b(?:find|calculate|compute|determine|evaluate|solve|how many|how much|work out)\b|"
                     r"নির্ণ[য়য়]+|বের কর|সমাধান|কত|koto|nirnoy|[?？]", low):
        return None
    if re.search(r"ohms?\b|ω|ওহম|তুল্যরোধ|resistance", low):
        return ("প্রতিটি রোধের মান ও একক লিখে বলো কোনগুলো শ্রেণিতে আর কোনগুলো সমান্তরালে যুক্ত।"
                if lang == "bn" else "Give each resistance with its unit and say which resistors are in series or parallel.")
    if re.search(r"accelerat|ত্বরণ|মন্দন|toron|tworon", low):
        return ("আদিবেগ, শেষবেগ ও সময় এককসহ লিখো। শুরুতে স্থির থাকলে আদিবেগ ০ লিখো।"
                if lang == "bn" else "Give the initial velocity, final velocity and elapsed time with units. If it starts at rest, say so.")
    if re.search(r"cylinder|বেলন|সিলিন্ডার|cone\b|কোণক|শঙ্কু", low):
        return ("ব্যাসার্ধ বা ব্যাস এবং উচ্চতা এককসহ লিখো। বক্রতল, সমগ্রতল নাকি আয়তন বের করতে হবে সেটাও বলো।"
                if lang == "bn" else "Give the radius or diameter and the height with units. Specify curved area, total area or volume.")
    if re.search(r"\d\s*(?:mm|cm|km|m|kg|g|ml|mol|v|a|j|n|s|hz|w)\b|\d\s*(?:সেমি|মিটার|কেজি|গ্রাম|সেকেন্ড)|"
                 r"\d\s*[+×÷=*/^]|\b(?:calculate|compute|solve|evaluate)\b|নির্ণ[য়য়]+", low):
        return ("প্রশ্নটির সব মান ও একক লিখে কোন রাশি বের করতে হবে বলো। একাধিক অংশ থাকলে আলাদা করে পাঠাও।"
                if lang == "bn" else "Include the values and units, and name the quantity to find. Try one part at a time.")
    return None


def _looks_like_math_or_calc(text: str) -> bool:
    """True when text looks like a numerical/math problem rather than a plain theory definition."""
    t = to_ascii_digits(text)
    if re.search(r"[=<>≤≥|√^/*+]", t):
        return True
    if len(re.findall(r"\d+(?:\.\d+)?", t)) >= 2:
        return True
    if re.search(r"\b(?:solve|calculate|compute|evaluate|factorise|factorize|simplify|man\s+koto|ber\s+kor|somadhan|koto\s+hobe)\b|সমাধান|নির্ণ[য়য়]|মান\s+কত", t, re.I):
        return True
    return False


def _ai_understood_response(db: Session, user: User, text: str, lang_in: str, lang: str, subject: str | None, ai: dict) -> dict:
    if not ai["allowed"]:
        verdict = "support" if ai["category"] == "unsafe" else "refuse"
        return {**ai_guard.refusal_body(verdict, "classifier", lang), "language_detected": lang_in}
    answer = ("তোমার প্রশ্নটা আমি এভাবে বুঝেছি। ঠিক থাকলে 'ঠিক আছে, সমাধান করো' চাপো, ইঞ্জিন সমাধান করে যাচাই করবে।"
              if lang == "bn" else "Here is how I understood your question. If it's right, tap 'Looks right, solve it' "
              "and the engine will solve and check it.")
    body = {"kind": "fallback", "language_detected": lang_in, "reply_language": lang, "subject": subject,
            "answer": answer, "source": None, "can_report": True, "ai_understood": ai, "examples": []}
    return _save(db, user, text, lang_in, body, None)


def answer_question(db: Session, user: User, text: str, force_lang: str | None = None, subject_hint: str | None = None) -> dict:
    text = normalize_pdf_math(text)
    lang_in = detect_language(text)
    lang = force_lang if force_lang in ("bn", "en") else reply_lang(lang_in)
    subject = detect_subject(text) or subject_hint
    practice = practice_answers.lookup(text, lang)
    if practice:
        return _save(db, user, text, lang_in, {"language_detected": lang_in, **practice}, None)
    clarification = _calculation_prompt(text, lang)
    note = None if clarification else theory.concept(text, lang)
    if note:
        return _save(db, user, text, lang_in, {
            **note, "kind": "passage", "language_detected": lang_in, "reply_language": lang,
            "source": None, "ai_written": False, "from_book_scan": False,
            "explain_options": EXPLAIN_OPTIONS[lang],
        }, None)

    # 1. Math: a problem-type solver (SymPy) decides the answer.
    res = solvers.solve(text)
    if res:
        sv = solvers.REGISTRY[res.type_id]
        chapter_no, subj = sv.chapter, sv.subject
        chapter = solvers.chapter_name(subj, chapter_no, lang)
        calculus = res.type_id in ("poly_integral","poly_derivative")
        # Cite the page of that chapter whose text best matches the problem, in the reply language.
        hits = [] if calculus else search.search(db, text + " " + sv.name_bn + " " + sv.name_en, subject=subj, language=lang, chapter_no=chapter_no, k=1)
        chunk = None if calculus else hits[0][0] if hits else db.query(NctbChunk).filter(NctbChunk.subject == subj, NctbChunk.chapter_no == chapter_no,
                                                                     NctbChunk.language == lang).order_by(NctbChunk.page).first()
        d = res.to_dict(lang)
        facts = "\n".join(s.en for s in res.steps) + f"\nAnswer: {res.answer_en}"
        source = _source(chunk) or {"id": None, "book": solvers.BOOKS.get(subj), "class": "9-10", "chapter": chapter,
                                    "chapter_no": chapter_no, "page": None, "verified": False, "excerpt": None}
        if calculus:
            o = hsc_books.source_info("higher_math", 1, 9 if res.type_id == "poly_derivative" else 10,
                                      "অন্তরীকরণ" if res.type_id == "poly_derivative" else "যোগজীকরণ",
                                      "Differentiation" if res.type_id == "poly_derivative" else "Integration")
            source.update(o, book=o["book" if lang == "bn" else "book_en"], chapter=o["chapter" if lang == "bn" else "chapter_en"],
                          note=o["note" if lang == "bn" else "note_en"])
        if d.get("source_override"):   # a topic beyond the SSC book (hybridization): cite the HSC chapter and say so
            o = d["source_override"]
            source = dict(o, book=o["book" if lang == "bn" else "book_en"], chapter=o["chapter" if lang == "bn" else "chapter_en"],
                          note=o["note" if lang == "bn" else "note_en"])
        body = {
            "kind": "math" if subj == "math" else "numerical", "language_detected": lang_in, "reply_language": lang, "subject": subj,
            "problem_type": res.type_id, "problem_type_name": sv.name_bn if lang == "bn" else sv.name_en,
            "hint": d["hint"], "steps": d["steps"], "answer": d["answer"], "verified_by": "SymPy",
            "friendly": llm.rewrite_friendly(facts, lang, text), "source": source,
            "suggestions": [
                (f"এই ধরন ({sv.name_bn}) আরও অনুশীলন করো — {source.get('chapter') or chapter}" if lang == "bn"
                 else f"Practice more '{sv.name_en}' problems — {source.get('chapter') or chapter}"),
                ("নিচের সম্পর্কিত YouTube ক্লাসটি দেখে ধারণা ঝালিয়ে নাও।" if lang == "bn"
                 else "Watch the related YouTube lesson below to strengthen the concept."),
            ],
            "explain_options": EXPLAIN_OPTIONS[lang],
            "check_question": None if calculus else _check_question(db, MATH_TOPIC.get(res.type_id), lang),
        }
        if d.get("figure"):
            body["figure"] = d["figure"]
        try:   # teaching around the checked answer: never allowed to break the answer itself
            body["tutor"] = tutor.for_solved(text, res.type_id, subj, chapter_no, d["steps"], d["answer"], lang)
        except Exception:
            body["tutor"] = None
        given = understand.editable(text)
        if given:   # "মান বদলে দেখো": the student can change these and POST /ask/recompute solves again
            body["given"] = given
            body["solved_text"] = text
        sim = sim_for(res.type_id, text)   # interactive simulation (frontend sims.js) started with this question's numbers
        if sim:
            body["sim"] = sim
        return _save(db, user, text, lang_in, body, chunk)

    # 1a. Curated figure bank: a known figure whose data is tagged by hand.
    entry = figure_bank.pick(text) if figure_bank.BANK_ASK.search(text) else figure_bank.match(text)
    if entry:
        solved = answer_question(db, user, entry["solvable_bn" if lang == "bn" else "solvable_en"], lang)
        if solved.get("kind") in ("math", "numerical"):
            solved["figure_bank"] = {"id": entry["id"], "chapter": entry["chapter"],
                                     "title": entry["title_bn" if lang == "bn" else "title_en"],
                                     "figure": entry["figure_bn" if lang == "bn" else "figure_en"]}
            solved["intro"] = (f"চিত্র ব্যাংক থেকে: {entry['title_bn']}। চিত্রে দেওয়া আছে — {entry['figure_bn']}"
                               if lang == "bn" else
                               f"From the figure bank: {entry['title_en']}. The figure gives — {entry['figure_en']}")
            return solved

    # 1b. Figure maths whose data lives only in the picture: confirm values, never guess.
    fig = _figure_check(text, lang)
    if fig:
        return _save(db, user, text, lang_in, {
            **fig, "language_detected": lang_in, "reply_language": lang, "subject": subject or "math",
        }, None)

    # 1c. For math/calculation questions that Bondhu's rigid rules missed, let Gemini think & classify into a
    #     Bondhu solver BEFORE generic textbook passage search can swallow the problem.
    ai_tried = False
    if ai_config.enabled and (clarification or _looks_like_math_or_calc(text)):
        ai_tried = True
        ai = ai_layer.understand_question(text, user.id, [user.name or ""])
        if ai:
            return _ai_understood_response(db, user, text, lang_in, lang, subject, ai)

    # 2. Facts: answer directly from Bondhu's local SSC & HSC textbook database (zero external AI).
    hits = [] if clarification else _best_passage(db, text, subject, lang)
    if hits and hits[0][1] >= settings.search_min_score:
        chunk, score = hits[0]
        friendly = llm.rewrite_friendly(chunk.text, lang, text)
        selected = llm.select_sentences(_pick_language(chunk.text, lang) if chunk.source_type != "ocr" else chunk.text, text)
        body = {
            "kind": "passage", "language_detected": lang_in, "reply_language": lang, "subject": chunk.subject,
            "answer": selected or friendly or ((theory.extract(chunk.text, text) or _window(chunk.text, text))
                                   if chunk.source_type == "ocr" else _pick_language(chunk.text, lang)),
            "ai_written": friendly is not None, "from_book_scan": chunk.source_type == "ocr",
            "match_score": score, "source": _source(chunk), "explain_options": EXPLAIN_OPTIONS[lang],
            "check_question": _check_question(db, SUBJECT_TOPIC.get(chunk.subject), lang),
            "importance": None if chunk.klass == "11-12" else importance.chapter(chunk.subject, chunk.chapter_no),
        }
        return _save(db, user, text, lang_in, body, chunk)

    # 2b. Gemini helper (chatbot only, AI_LAYER=1 with a key): read a messy question into one clean problem the
    #     engine can solve. Nothing is solved here: the student sees "তোমার প্রশ্নটি আমি এভাবে বুঝেছি" and confirms.
    if not ai_tried:
        ai = ai_layer.understand_question(text, user.id, [user.name or ""])
        if ai:
            return _ai_understood_response(db, user, text, lang_in, lang, subject, ai)

    # 3. Honest fallback: no guessed answer, no fake source. If the message holds math that a small rewrite would
    #    solve, offer that rewrite first as a button ("did you mean ...?"), then the usual examples.
    if clarification:
        return _save(db, user, text, lang_in, {
            "kind": "fallback", "language_detected": lang_in, "reply_language": lang,
            "subject": subject, "answer": clarification, "source": None, "can_report": True,
            "examples": [], "guesses": [],
        }, None)
    guess = solvers.guesses(text)
    if guess:
        answer = ("এই প্রশ্নটা আমি পুরোপুরি ধরতে পারিনি। তুমি কি নিচের প্রথম বোতামের মতো কিছু বোঝাতে চেয়েছ? চাপলেই সমাধান দেখাব। "
                  "না হলে পুরো অংকটা আবার লিখে দেখো, বা Report চাপো।") if lang == "bn" else \
                 ("I couldn't fully read this one. Did you mean the first button below? Tap it and I'll solve it. "
                  "If not, write the whole sum again, or tap Report.")
        body = {
            "kind": "fallback", "language_detected": lang_in, "reply_language": lang, "subject": subject, "answer": answer,
            "source": None, "can_report": True, "guesses": guess,
            "examples": guess + [e for e in FALLBACK_EXAMPLES[lang] if e not in guess][: max(0, 5 - len(guess))],
        }
        return _save(db, user, text, lang_in, body, None)
    if ai_guard.study_signal(text) == 0 and not subject_hint:
        # nothing to study in it at all ("tumi ki khaiso?"): the polite study-only answer, not "I couldn't match"
        return {**ai_guard.refusal_body("refuse", "no_study_signal", lang), "language_detected": lang_in}
    body = {
        "kind": "fallback", "language_detected": lang_in, "reply_language": lang, "subject": subject,
        "answer": ("এই প্রশ্নটা আমি এখনো ঠিকমতো ধরতে পারিনি, তাই আন্দাজে উত্তর দেব না। সংখ্যাসহ পুরো অংকটা লিখে দেখো, "
                   "অথবা নিচের কোনো একটা চেষ্টা করো। চাইলে Report চাপো, একজন শিক্ষক দেখবেন।") if lang == "bn" else
                  ("I couldn't match this one yet, and I'd rather not guess. Try writing the whole sum with its numbers, "
                   "or tap one of these. You can also tap Report and a teacher will look at it."),
        "source": None, "can_report": True, "examples": FALLBACK_EXAMPLES[lang],
    }
    return _save(db, user, text, lang_in, body, None)


def _figure_check(text: str, lang: str) -> dict | None:
    """Figure maths with the data only inside the picture: ask the student to
    confirm/fill the figure values instead of guessing. The frontend renders
    the fields; the filled template comes back as a normal solvable question.

    Routing is deliberately narrow: a specific template is only offered when
    the wording names that figure type. Anything else keeps the student's own
    question and asks for the values written in the picture, so Bondhu never
    silently assumes e.g. every shaded region is a square minus a circle, or
    every figure angle is a central angle.
    """
    import re as _re
    low = text.lower()
    if not _re.search(r"চিত্র|figure|adjacent|পাশের|ছায়া|shaded|গাঢ়", low):
        return None
    bn = lang == "bn"
    if _re.search(r"ছায়া|shaded|গাঢ়|dark marked", low):
        if _re.search(r"বলয়|annulus|ring|বাইরের|ভিতরের|outer|inner", low):
            fields = [
                {"key": "outer", "label": "বাইরের বৃত্তের ব্যাসার্ধ (সে.মি.)" if bn else "Outer circle radius (cm)"},
                {"key": "inner", "label": "ভিতরের বৃত্তের ব্যাসার্ধ (সে.মি.)" if bn else "Inner circle radius (cm)"},
            ]
            template = ("গাঢ় চিহ্নিত অংশের ক্ষেত্রফল নির্ণয় করো। বাইরের বৃত্তের ব্যাসার্ধ {outer} সে.মি., "
                        "ভিতরের বৃত্তের ব্যাসার্ধ {inner} সে.মি." if bn else
                        "Find the shaded area. Outer circle radius {outer} cm, inner circle radius {inner} cm.")
        elif _re.search(r"আয়ত|rectangle", low):
            fields = [
                {"key": "length", "label": "আয়তক্ষেত্রের দৈর্ঘ্য (সে.মি.)" if bn else "Rectangle length (cm)"},
                {"key": "width", "label": "আয়তক্ষেত্রের প্রস্থ (সে.মি.)" if bn else "Rectangle width (cm)"},
                {"key": "radius", "label": "বৃত্ত/অর্ধবৃত্তের ব্যাসার্ধ (সে.মি.)" if bn else "Circle/semicircle radius (cm)"},
            ]
            half = bool(_re.search(r"অর্ধবৃত্ত|semicircle", low))
            template = (f"আয়তক্ষেত্রের দৈর্ঘ্য {{length}} সে.মি., প্রস্থ {{width}} সে.মি. এবং ভিতরে "
                        f"{'অর্ধবৃত্তের' if half else 'বৃত্তের'} ব্যাসার্ধ {{radius}} সে.মি. হলে ছায়াকৃত অংশের ক্ষেত্রফল কত?" if bn else
                        f"A rectangle is {{length}} cm by {{width}} cm with a {'semicircle' if half else 'circle'} "
                        f"of radius {{radius}} cm inside. Find the shaded area.")
        elif _re.search(r"বর্গ|square", low):
            fields = [
                {"key": "side", "label": "বর্গক্ষেত্রের বাহু (সে.মি.)" if bn else "Square side (cm)"},
                {"key": "radius", "label": "বৃত্তের ব্যাসার্ধ (সে.মি.)" if bn else "Circle radius (cm)"},
            ]
            template = ("বর্গক্ষেত্রের বাহু {side} সে.মি. ও বৃত্তের ব্যাসার্ধ {radius} সে.মি. হলে ছায়াকৃত অংশের ক্ষেত্রফল কত?"
                        if bn else
                        "A circle has radius {radius} cm inside a square of side {side} cm. Find the area of the shaded region.")
        else:
            # Unknown shaded shape: keep the question, ask for both shapes + values.
            fields = [{"key": "given",
                       "label": "বাইরের ও ভিতরের আকৃতি আর মান (যেমন: বর্গক্ষেত্রের বাহু 14, বৃত্তের ব্যাসার্ধ 7)" if bn
                       else "Outer and inner shapes with values (e.g. square side 14, circle radius 7)"}]
            template = f"{text.strip()} ছায়াকৃত অংশ: {{given}}।" if bn else f"{text.strip()} Shaded part: {{given}}."
    elif _re.search(r"চক্রীয়|বৃত্তস্থ|cyclic", low):
        fields = [{"key": "angle", "label": "দেওয়া কোণটি (°)" if bn else "The given angle (°)"}]
        template = ("চিত্রে ABCD চক্রীয় চতুর্ভুজ, ∠A = {angle}° হলে ∠C = কত?" if bn else
                    "In the figure ABCD is a cyclic quadrilateral and angle A = {angle} degrees. Find angle C.")
    elif _re.search(r"সমান্তরাল|parallel|∥", low):
        fields = [
            {"key": "relation", "label": "কোণ দুটির সম্পর্ক: অনুরূপ / একান্তর / সহ-অন্তঃ" if bn
             else "Relation: corresponding / alternate / co-interior"},
            {"key": "angle", "label": "দেওয়া কোণটি (°)" if bn else "The given angle (°)"},
        ]
        template = ("চিত্রে AB ∥ CD, {relation} কোণ = {angle}° হলে অপর কোণটি কত?" if bn else
                    "In the figure AB is parallel to CD and the {relation} angle is {angle} degrees. Find the other angle.")
    elif _re.search(r"সরলরেখা|straight line", low):
        fields = [{"key": "given", "label": "জানা কোণগুলো (যেমন: 70°, 60°)" if bn else "Known angles (e.g. 70°, 60°)"}]
        template = ("পাশের চিত্রে সরলরেখার উপর কোণগুলো {given}, x° হলে x এর মান কত?" if bn else
                    "In the figure the angles on a straight line are {given} and x°. Find x.")
    elif _re.search(r"ত্রিভুজ|triangle", low):
        fields = [
            {"key": "a", "label": "প্রথম কোণ ∠A (°)" if bn else "First angle A (°)"},
            {"key": "b", "label": "দ্বিতীয় কোণ ∠B (°)" if bn else "Second angle B (°)"},
        ]
        template = ("চিত্রে ত্রিভুজ ABC-তে ∠A = {a}°, ∠B = {b}° হলে ∠C = কত?" if bn else
                    "In the figure, triangle ABC has angle A = {a} degrees and angle B = {b} degrees. Find angle C.")
    elif _re.search(r"ট্রাপিজিয়াম|ট্র্যাপিজিয়াম|trapezium|trapezoid", low):
        fields = [
            {"key": "a", "label": "একটি সমান্তরাল বাহু (সে.মি.)" if bn else "One parallel side (cm)"},
            {"key": "b", "label": "অপর সমান্তরাল বাহু (সে.মি.)" if bn else "Other parallel side (cm)"},
            {"key": "h", "label": "উচ্চতা (সে.মি.)" if bn else "Height (cm)"},
        ]
        template = ("চিত্রে ট্রাপিজিয়ামের সমান্তরাল বাহু {a} সে.মি. ও {b} সে.মি., উচ্চতা {h} সে.মি. হলে ক্ষেত্রফল কত?"
                    if bn else
                    "In the figure, a trapezium has parallel sides {a} cm and {b} cm and height {h} cm. Find its area.")
    elif _re.search(r"কেন্দ্র|centre|center|aob|বৃত্ত|circle", low) and _re.search(r"∠|angle|কোণ", low):
        fields = [{"key": "angle", "label": "কেন্দ্রস্থ কোণ ∠AOB (°)" if bn else "Central angle ∠AOB (°)"}]
        template = ("চিত্রে O বৃত্তের কেন্দ্র এবং ∠AOB = {angle}° হলে ∠ACB = কত?"
                    if bn else
                    "In the figure, O is the centre of the circle and angle AOB = {angle} degrees. Find angle ACB.")
    else:
        # Unknown figure type: preserve the student's question verbatim and
        # append the values they read off the picture.
        fields = [{"key": "given", "label": "চিত্রে দেওয়া মানগুলো (যেমন: ∠A = 50°, ∠B = 60°)" if bn
                   else "Values given in the figure (e.g. angle A = 50°, angle B = 60°)"}]
        template = f"{text.strip()} চিত্রের মান: {{given}}।" if bn else f"{text.strip()} Figure values: {{given}}."
    answer = ("এটা চিত্রের অংক — চিত্রের ভিতরের মানগুলো আমি এখনো সরাসরি পড়তে পারি না, তাই আন্দাজে উত্তর দেব না। "
              "চিত্রে যে মানগুলো দেওয়া আছে সেগুলো নিচে বসাও, আমি hint দিয়ে সমাধান করে দিচ্ছি।") if bn else \
             ("This is a figure problem — I can't read the values inside the picture yet, so I won't guess. "
              "Fill in the values given in the figure below and I'll solve it with a hint first.")
    return {"kind": "figure_check", "answer": answer, "figure_fields": fields,
            "figure_template": template, "source": None, "can_report": True}


FALLBACK_EXAMPLES = {
    "bn": ["বই থেকে একটা অংক দাও", "ত্রিকোণমিতির একটা অংক দাও", "x^2 - 5x + 6 = 0 সমাধান কর",
           "একটি টাওয়ারের ছায়া ২৫ মিটার এবং সূর্যের উন্নতি কোণ ৪৫° হলে টাওয়ারের উচ্চতা কত?", "সালোকসংশ্লেষণ কী?"],
    "en": ["Give me a question from the NCTB book", "Give me a physics problem from the book",
           "Draw the graph of y = 2x + 1 and y = -x + 4", "A car starts from rest and reaches 20 m/s in 5 s. Find the acceleration.",
           "How many moles are in 36 g of water?"],
}


def _book_question(db: Session, user: User, text: str, force_lang: str | None) -> dict:
    """The student asked for a question from the book: pick a real, hand-checked exercise and solve it."""
    lang = force_lang if force_lang in ("bn", "en") else reply_lang(detect_language(text))
    recent = {d.question_text for d in db.query(Doubt).filter(Doubt.user_id == user.id).order_by(Doubt.id.desc()).limit(15)}
    q = bookq.pick(text, lang, recent)
    if q is None:
        return answer_question(db, user, text, force_lang)
    return _render_book_question(db, user, q, lang)


def _render_book_question(db: Session, user: User, q: dict, lang: str) -> dict:
    """Solve the checked original text; show the question in the reply language (that book's own wording where it has one)."""
    res = answer_question(db, user, q["text"], lang)
    if not res.get("hint"):  # a few solvers have no hint of their own; the student still gets one before the steps
        res["hint"] = ("কোন সূত্র লাগবে আগে ঠিক করো, তারপর প্রশ্নের মানগুলো বসাও।" if lang == "bn"
                       else "First decide which formula you need, then put in the values from the question.")
    shown =q.get(f"text_{lang}") or q["text"]
    book, page = q.get(f"book_{lang}"), q.get(f"page_{lang}")
    if not (book and page):
        book, page = q["book"], q["page"]
    chunk = db.query(NctbChunk).filter(NctbChunk.book == book, NctbChunk.page == page).first()
    res["source"] = _source(chunk) or res.get("source")
    chapter = q["chapter"] if lang == "bn" else (q.get("chapter_en") or q["chapter"])
    translated = bool(q.get(f"translated_{lang}"))
    res["book_question"] = {"text": shown, "book": book, "chapter_no": q["chapter_no"], "chapter": chapter, "page": page,
                            "language": lang, "translated": translated, "topic": bookq.topic_name(q, lang)}
    if lang == "bn":
        bn = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
        res["intro"] = (f"বই থেকে একটা প্রশ্ন নিলাম (অধ্যায় {str(q['chapter_no']).translate(bn)}, পৃষ্ঠা {str(page).translate(bn)})। "
                        + ("বাংলা বইয়ে হুবহু এটা পাইনি, তাই ইংরেজি বইয়ের প্রশ্নটা বাংলায় লিখে দিলাম। " if translated else "")
                        + "আগে হিন্ট দেখে নিজে চেষ্টা করো, তারপর ধাপগুলো খুলে মিলিয়ে নাও।")
    else:
        res["intro"] = (f"Here's a question from the book (Chapter {q['chapter_no']}, page {page}). "
                        + ("It's from the Bangla book, written here in English. " if translated else "")
                        + "Try it with the hint first, then open the steps to check.")
    return res


SWITCH_DONE = {"bn": "ঠিক আছে, এখন থেকে বাংলায় বলব।", "en": "Okay, I'll answer in English from now on."}


def _switch_language(db: Session, user: User, target: str) -> dict:
    """'in bangla' / 'বাংলায় বলো' / 'in English': remember the choice and give the last answer again in that language."""
    user.language = target
    db.commit()
    last = (db.query(Doubt).filter(Doubt.user_id == user.id, Doubt.kind != "language").order_by(Doubt.id.desc()).first())
    if last is None:
        body = {"kind": "language", "reply_language": target, "language_detected": target, "answer": SWITCH_DONE[target],
                "source": None}
        return {**_save(db, user, "(language)", target, body, None), "set_language": target}
    q = bookq.find(last.question_text)
    if q:
        res = _render_book_question(db, user, q, target)
    elif creative.is_creative(last.question_text):
        res = _creative(db, user, last.question_text, target)
    else:
        res = answer_question(db, user, last.question_text, target)
    res["set_language"] = target
    res["switch_note"] = SWITCH_DONE[target]
    return res


def _best_passage(db: Session, text: str, subject: str | None, lang: str) -> list[tuple[NctbChunk, float]]:
    """Search Bondhu's local textbook database across tiers without letting a weak same-language hit
    block a strong cross-language HSC textbook match (e.g. English 'Planck's statement' -> Bangla HSC Physics 2)."""
    min_score = settings.search_min_score
    best: list[tuple[NctbChunk, float]] = []
    # 1. Within the detected subject: check preferred language first, then cross-language (e.g. Bangla HSC books)
    if subject:
        for lg in (lang, None):
            hits = search.search(db, text, subject=subject, language=lg, k=2)
            if not hits:
                continue
            score = hits[0][1]
            if not best or score > best[0][1] + (0.12 if lg is None and best[0][0].language == lang else 0.0):
                best = hits
            if score >= 0.72 and lg == lang:
                return best
            if score >= 0.78:
                return best
        if best and best[0][1] >= min_score:
            return best
    # 2. Full library search (no subject filter). If a subject was already detected, require a strong
    #    cross-subject match (>= 0.65) so weak noise from another subject never fakes an answer.
    cross_floor = 0.65 if subject else min_score
    for lg in (lang, None):
        hits = search.search(db, text, subject=None, language=lg, k=2)
        if not hits:
            continue
        score = hits[0][1]
        if score >= cross_floor and (not best or score > best[0][1] + (0.12 if lg is None and best[0][0].language == lang else 0.0)):
            best = hits
        if score >= 0.78:
            return best
    return best if (best and best[0][1] >= min_score) else []


def _window(passage: str, question: str, size: int = 520) -> str:
    """The part of a book page around the asked term (including bilingual synonyms), starting at a sentence boundary."""
    import re
    from ..search import expand_terms_for_highlight
    terms = expand_terms_for_highlight(question)
    low = passage.lower()
    pos = -1
    for t in terms:
        tl = t.lower()
        pos = low.find(tl)
        if pos == -1 and len(tl) >= 5:
            pos = low.find(tl[:5])
        if pos != -1:
            break
    if pos <= 0:
        return passage[:size].rstrip() + ("…" if len(passage) > size else "")
    starts = [m.end() for m in re.finditer(r"[।.?!:]\s", passage[:pos])]
    start = starts[-1] if starts and pos - starts[-1] < 220 else max(0, pos - 50)
    piece = passage[start:start + size].strip()
    return ("…" if start > 0 else "") + piece + ("…" if start + size < len(passage) else "")


def _pick_language(text: str, lang: str) -> str:
    """Demo passages hold Bangla first, then an English summary. Return the part in the reply language."""
    import re
    m = re.search(r"\s([A-Z][a-z]+[^।]*)$", text)
    if m and re.search(r"[ঀ-৿]", text[: m.start()]):
        return m.group(1).strip() if lang == "en" else text[: m.start()].strip()
    return text


def _save(db: Session, user: User, text: str, lang: str, body: dict, chunk: NctbChunk | None) -> dict:
    d = Doubt(user_id=user.id, question_text=text, language=lang, kind=body["kind"], answer=body,
              source_chunk_id=chunk.id if chunk else None)
    db.add(d)
    db.commit()
    return {"doubt_id": d.id, **body}


@router.post("", dependencies=[Depends(meter.personal)])
def ask(body: AskIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    text = body.text.strip()
    target = bookq.language_switch(text)
    if target:
        return _switch_language(db, user, target)
    guarded = _guard(text, body.language)
    if guarded:
        return guarded
    if figure_bank.BANK_ASK.search(text):
        return answer_question(db, user, text, body.language)
    if bookq.is_request(text):
        return _book_question(db, user, text, body.language)
    if creative.is_creative(text):
        return _creative(db, user, text, body.language)
    return answer_question(db, user, text, body.language)


def _guard(text: str, force_lang: str | None) -> dict | None:
    """Study questions only: the rule layer of app/ai_guard.py, before any solver or AI runs. Free, never counted."""
    pre = ai_guard.prefilter(text)
    if pre["verdict"] in ("refuse", "danger", "support", "app_help", "greeting"):
        lang_in = detect_language(text)
        lang = force_lang if force_lang in ("bn", "en") else reply_lang(lang_in)
        if pre["verdict"] == "danger":
            # A distractor can name a dangerous subject in an otherwise benign
            # history question. Serve only the exact public reference, never
            # send the distractors to a model or release them to other routes.
            reference = practice_answers.lookup(text, lang)
            if reference and (reference.get("source") or {}).get("source_type") == "practice_set":
                stem, choices = practice_answers._options(text)
                safe_text = "\n".join([stem, reference["answer"], *reference["steps"]])
                if choices and ai_guard.prefilter(safe_text)["verdict"] in ("allow", "study"):
                    return {"language_detected": lang_in, **reference}
        if pre["verdict"] == "greeting":    # "Hi" / "ধন্যবাদ" / "bye": greet back and invite a study question
            lang_in = ai_guard.greeting_lang(text, lang_in)
            lang = force_lang if force_lang in ("bn", "en") else reply_lang(lang_in)
            return {**ai_guard.greeting_body(pre["reason"], lang), "language_detected": lang_in}
        return {**ai_guard.refusal_body(pre["verdict"], pre["reason"], lang), "language_detected": lang_in}
    return None


@router.post("/explain", dependencies=[Depends(meter.personal)])
def explain(body: ExplainIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """"সহজ বাংলায় বুঝিয়ে বলো": the engine's checked steps of one of the student's own answers, reworded in simple
    Bangla by Gemini. Every number must be one the engine wrote, or the plain steps come back (ai False)."""
    d = db.get(Doubt, body.doubt_id)
    if d is None or d.user_id != user.id:
        raise HTTPException(404, "Answer not found")
    a = d.answer or {}
    if a.get("kind") not in ("math", "numerical") or not a.get("steps"):
        raise HTTPException(422, "Only a solved sum has steps to explain")
    return ai_layer.explain_steps(d.question_text, [str(s) for s in a["steps"]], str(a.get("answer") or ""),
                                  user.id, [user.name or ""])


@router.get("/ai-status")
def ai_status(user: User = Depends(current_user)):
    """Whether the Gemini helper is on, and how many helps this student has left today."""
    return ai_layer.status(user.id)


@router.post("/recompute", dependencies=[Depends(meter.personal)])
def recompute(body: RecomputeIn, user: User = Depends(current_user)):
    """A student changed a given value in an answer: solve the edited question again with the same checked
    solver (rules only, no AI, nothing saved). ok is False, with a reason, when the new values do not give an
    answer of the same type, so the app keeps the last good answer and says why."""
    text = body.text.strip()
    lang = body.language if body.language in ("bn", "en") else reply_lang(detect_language(text))
    try:
        res = solvers.solve_rules(text)
    except Exception:
        res = None
    if res is None or (body.problem_type and res.type_id != body.problem_type):
        return {"ok": False, "reason": "no_solution"}
    d = res.to_dict(lang)
    out = {"ok": True, "problem_type": res.type_id, "answer": d["answer"], "hint": d["hint"], "steps": d["steps"],
           "figure": d.get("figure"), "given": understand.editable(text), "solved_text": text, "verified_by": "SymPy"}
    sim = sim_for(res.type_id, text)
    if sim:
        out["sim"] = sim
    return out


@router.post("/creative", dependencies=[Depends(meter.personal)])
def ask_creative(body: AskIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """A whole creative question (stem + ক/খ/গ/ঘ) in one go. Single parts also work through POST /ask."""
    text = body.text.strip()
    if not creative.is_creative(text):
        raise HTTPException(422, "Couldn't find the parts ক/খ/গ/ঘ (or a/b/c/d) after the stem")
    return _creative(db, user, text, body.language)


def _creative(db: Session, user: User, text: str, force_lang: str | None) -> dict:
    lang = force_lang if force_lang in ("bn", "en") else reply_lang(detect_language(text))
    practice = practice_answers.lookup(text, lang)
    if practice:
        lang_in = detect_language(text)
        return _save(db, user, text, lang_in, {"language_detected": lang_in, **practice}, None)
    hint = detect_subject(text)
    return creative.answer(text, lambda t: answer_question(db, user, t, lang, subject_hint=hint))


@router.post("/photo", dependencies=[Depends(meter.personal)])
async def ask_photo(image: UploadFile = File(...), user: User = Depends(current_user), db: Session = Depends(get_db)):
    if image.content_type not in PHOTO_TYPES:
        raise HTTPException(415, "Send a JPG, PNG or WEBP photo")
    data = await image.read()
    if len(data) > 6 * 1024 * 1024:
        raise HTTPException(413, "Photo is too large (max 6 MB)")
    if ai_config.enabled:
        ai_photo = ai_layer.understand_photo(data, image.content_type, user.id)
        if ai_photo:
            if not ai_photo["allowed"]:
                verdict = "support" if ai_photo["category"] == "unsafe" else "refuse"
                lang = user.language if user.language in ("bn", "en") else "bn"
                return {"read_text": "", "ocr_engine": "gemini", **ai_guard.refusal_body(verdict, "classifier", lang)}
            txt = ai_photo["text"]
            guarded = _guard(txt, None) if txt else None
            if guarded:
                return {"read_text": txt, "ocr_engine": "gemini", **guarded}
            return {
                "read_text": txt, "raw_text": ai_photo["raw_text"], "ocr_engine": "gemini",
                "ai_identified": ai_photo["ai_identified"], **answer_question(db, user, txt),
            }
    got = _read_photo(data, image.content_type)
    guarded = _guard(got["text"] or "", None) if got["text"] else None
    if guarded:
        return {"read_text": got["text"], "ocr_engine": got["engine"], **guarded}
    if not got["text"]:
        raise HTTPException(422, "Couldn't find any writing in the photo. Try again with better light.")
    if got.get("note") in ("unreadable", "garbled"):
        # don't solve a misread question and show a confident wrong answer: send the text back to be checked
        return {"read_text": got["text"], "ocr_engine": got["engine"], "note": got["note"], "check": True,
                "kind": "check_photo", "answer": "The photo was not read clearly. Check the read text, fix it, then ask again."}
    return {"read_text": got["text"], "ocr_engine": got["engine"], **answer_question(db, user, got["text"])}


@router.post("/photo/read", dependencies=[Depends(meter.personal)])
async def read_photo(image: UploadFile = File(...), user: User = Depends(current_user)):
    """Read the photo (via Gemini Vision + Bondhu solver identification when AI_LAYER is on, else local OCR);
    the app shows what was understood so the student can check/confirm, then sends it to POST /ask."""
    if image.content_type not in PHOTO_TYPES:
        raise HTTPException(415, "Send a JPG, PNG or WEBP photo")
    data = await image.read()
    if len(data) > 6 * 1024 * 1024:
        raise HTTPException(413, "Photo is too large (max 6 MB)")
    if ai_config.enabled:
        ai_photo = ai_layer.understand_photo(data, image.content_type, user.id)
        if ai_photo:
            if not ai_photo["allowed"]:
                verdict = "support" if ai_photo["category"] == "unsafe" else "refuse"
                lang = user.language if user.language in ("bn", "en") else "bn"
                return {
                    "read_text": "", "ocr_engine": "gemini", "note": "refused", "check": False,
                    "problems": [], "understood": None,
                    "refusal": ai_guard.refusal_body(verdict, "classifier", lang),
                }
            got_meta = {"engine": "gemini", "note": None, "check": not ai_photo["solvable_by_engine"], "text": ai_photo["text"]}
            _keep_last_photo(data, image.content_type, got_meta)
            return {
                "read_text": ai_photo["text"],
                "raw_text": ai_photo["raw_text"],
                "ocr_engine": "gemini",
                "note": None,
                "check": not ai_photo["solvable_by_engine"],
                "problems": ai_photo["problems"],
                "understood": ai_photo["understood"],
                "ai_identified": ai_photo["ai_identified"],
            }
    got = _read_photo(data, image.content_type)
    _keep_last_photo(data, image.content_type, got)
    problems = got.get("problems") or ([got["text"]] if got.get("text") else [])
    return {"read_text": got["text"], "ocr_engine": got["engine"], "note": got["note"], "check": got.get("check", False),
            "problems": problems, "understood": _understood(got, problems)}


def _understood(got: dict, problems: list[str]) -> dict | None:
    """"তোমার প্রশ্নটি আমি এভাবে বুঝেছি": subject, chapter, given values, what to find (see app/understand.py).
    Only for one question; a page of several problems keeps its own list. Never breaks reading the photo."""
    if not got.get("text") or len(problems) > 1 or got.get("note") == "unreadable":
        return None
    try:
        return understand.understand(got["text"], sure=not got.get("check", False), readings=got.get("readings"))
    except Exception:
        return None


def _keep_last_photo(data: bytes, mime: str, got: dict) -> None:
    """On a local run (BONDHU_KEEP_LAST_PHOTO set), keep the last photo and what was read, so a misread
    can be reproduced exactly. One file, overwritten each time; never on a server."""
    folder = os.getenv("BONDHU_KEEP_LAST_PHOTO")
    if not folder:
        return
    try:
        p = Path(folder)
        p.mkdir(parents=True, exist_ok=True)
        ext = {"image/jpeg": ".jpg", "image/webp": ".webp"}.get(mime, ".png")
        for old in p.glob("last_photo.*"):
            old.unlink()
        (p / f"last_photo{ext}").write_bytes(data)
        (p / "last_photo.txt").write_text(f"{got.get('engine')} | note={got.get('note')} | check={got.get('check')}\n{got.get('text')}\n", encoding="utf-8")
    except OSError:
        pass


@router.get("/photo/status")
def photo_status(user: User = Depends(current_user)):
    return ocr.engines()


PHOTO_TYPES = ("image/jpeg", "image/png", "image/webp")


def _read_photo(data: bytes, mime: str) -> dict:
    if len(data) > 6 * 1024 * 1024:
        raise HTTPException(413, "Photo is too large (max 6 MB)")
    try:
        return ocr.read(data, mime)
    except (ocr.OcrUnavailable, llm.LLMUnavailable) as e:
        raise HTTPException(503, str(e))
    except Exception:
        raise HTTPException(502, "Couldn't read the photo. Try again with better light.")


@router.get("/figure-bank")
def list_figure_bank():
    """Curated figure questions with tagged figure data (Layer 2)."""
    return {"figures": [{k: e[k] for k in ("id", "chapter", "type", "title_bn", "title_en", "figure_bn", "figure_en")}
                         for e in figure_bank.FIGURES]}


@router.post("/{doubt_id}/report")
def report(doubt_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    d = db.get(Doubt, doubt_id)
    if d is None or d.user_id != user.id:
        raise HTTPException(404, "Not found")
    d.flagged = True
    db.commit()
    return {"flagged": True, "message": "ধন্যবাদ! একজন শিক্ষক এটা দেখবেন।" if user.language == "bn" else
            "Thanks! A teacher will look at this."}


@router.post("/diagram", dependencies=[Depends(meter.personal)])
async def ask_diagram(
    file: UploadFile = File(...),
    hint: str = Form(""),
    user: User = Depends(current_user),
):
    data = await file.read()
    if len(data) > 6 * 1024 * 1024:
        raise HTTPException(413, "Diagram image is too large (max 6 MB)")
    return diagram_cv.analyze_diagram(data, hint_text=hint, mime=file.content_type or "image/png")
