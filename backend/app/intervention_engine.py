"""Deterministic non-LLM academic intervention, personalized explanation,
BKT recommendation, and whole-class analysis engine for Bondhu.

Zero external or pre-trained LLMs: every output is computed deterministically
from question metadata, distractor tags, Bayesian Knowledge Tracing (BKT),
and stored student/class evidence.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

from . import teacher_weakness, topic_bank, weakness

MISTAKE_GUIDANCE = {
    "concept": {
        "headline_bn": "ধারণাগত ভুল (Concept Mistake)",
        "headline_en": "Conceptual Misunderstanding",
        "tip_bn": "মূল সূত্র বা নীতিটি আরেকবার দেখে নাও—উত্তর করার আগে কোন রাশি কীভাবে পরিবর্তিত হয় তা যাচাই করো।",
        "tip_en": "Review the core principle or formula first and check how each quantity behaves before computing.",
        "next_bn": "এই বিষয়ের মূল ধারণা ও ১টি সহজ উদাহরণ দেখে তারপর আবার অনুশীলন করো।",
        "next_en": "Review the core concept and one worked example, then try a similar problem.",
    },
    "calculation": {
        "headline_bn": "হিসাবের ভুল (Calculation Error)",
        "headline_en": "Calculation / Arithmetic Slip",
        "tip_bn": "তোমার ধারণা ঠিক আছে, কিন্তু সংখ্যা বসানো, ভগ্নাংশ উল্টানো বা গুণ-ভাগের ধাপে ভুল হয়েছে।",
        "tip_en": "Your concept is on track, but a slip happened during substitution, reciprocal, or arithmetic.",
        "next_bn": "প্রতিটি ধাপ আলাদা লাইনে লিখে শেষ উত্তর এককসহ মিলিয়ে নাও।",
        "next_en": "Write each intermediate step on its own line and double-check the final arithmetic.",
    },
    "unit": {
        "headline_bn": "এককের ভুল (Unit Conversion Error)",
        "headline_en": "Unit Conversion Mistake",
        "tip_bn": "সূত্রে মান বসানোর আগে সব রাশিকে একই পদ্ধতিতে (যেমন SI একক: m, kg, s, A, V, Ω) আনতে হবে।",
        "tip_en": "Convert all given quantities into consistent units (such as SI: m, kg, s, A, V, Ω) before substituting.",
        "next_bn": "প্রশ্নের প্রতিটি সংখ্যার পাশের একক গোল দাগ দিয়ে চিহ্নিত করে তারপর রূপান্তর করো।",
        "next_en": "Underline every unit in the question and convert to SI before plugging into the formula.",
    },
    "reading": {
        "headline_bn": "প্রশ্ন পড়ায় ভুল (Misread Stem)",
        "headline_en": "Question Reading Slip",
        "tip_bn": "প্রশ্নে কী চাওয়া হয়েছে এবং কোন শর্ত ('নয়', 'সর্বোচ্চ', 'মোট', 'শুধু') দেওয়া আছে তা বাদ পড়ে গেছে।",
        "tip_en": "A key condition in the question stem (such as 'not', 'total', 'only', or 'maximum') was missed.",
        "next_bn": "উত্তর বাছাইয়ের আগে প্রশ্নটি দ্বিতীয়বার পড়ে মূল শর্তটি দাগিয়ে নাও।",
        "next_en": "Re-read the question once and highlight what is actually asked before picking an option.",
    },
    "unanswered": {
        "headline_bn": "উত্তর দেওয়া হয়নি (Unanswered)",
        "headline_en": "Unanswered Question",
        "tip_bn": "প্রশ্নটি খালি রাখা হয়েছে। প্রদত্ত মানগুলো লিখে কোন সূত্র লাগে তা চিহ্নিত করে শুরু করো।",
        "tip_en": "This question was left blank. Start by listing the given quantities and matching them to a formula.",
        "next_bn": "নিচের ধাপে ধাপে সমাধানটি দেখে একই ধরনের একটি প্রশ্ন নিজে চেষ্টা করো।",
        "next_en": "Read the step-by-step solution below and try one similar practice question.",
    },
    "correct": {
        "headline_bn": "সঠিক উত্তর!",
        "headline_en": "Correct Answer!",
        "tip_bn": "দারুণ! তুমি সঠিক ধারণা ও হিসাব ব্যবহার করে উত্তর দিয়েছ।",
        "tip_en": "Well done! You applied the right concept and calculation.",
        "next_bn": "আরও চ্যালেঞ্জিং বা সৃজনশীল প্রশ্নে এগোতে পারো।",
        "next_en": "You are ready for a harder or creative question on this topic.",
    },
    "unknown": {
        "headline_bn": "ভুল উত্তর",
        "headline_en": "Incorrect Answer",
        "tip_bn": "নির্বাচিত উত্তরটি সঠিক নয়। নিচের ধারণা ও সমাধানের সাথে তোমার ধাপগুলো মিলিয়ে দেখো।",
        "tip_en": "The selected option is incorrect. Compare your steps with the concept and solution below.",
        "next_bn": "সমাধানের প্রতিটি ধাপ মিলিয়ে নিয়ে আরেকটি প্রশ্ন অনুশীলন করো।",
        "next_en": "Compare each step with the worked solution and practice one more question.",
    },
}


def _infer_mistake_kind(question: dict, chosen_index: int | None) -> str:
    correct = question.get("correct")
    if chosen_index is None:
        return "unanswered"
    if correct is not None and int(chosen_index) == int(correct):
        return "correct"
    distractors = question.get("distractors") or {}
    tag = distractors.get(str(chosen_index)) or distractors.get(chosen_index)
    if tag in MISTAKE_GUIDANCE:
        return tag
    # Fallback heuristic from qform
    if question.get("qform") == "theory":
        return "concept"
    return "unknown"


def personalized_explanation(
    question: dict,
    chosen_index: int | None,
    student_history: dict | None = None,
    lang: str = "bn",
) -> dict[str, Any]:
    """Generate a deterministic, mistake-type-aware explanation tailored to the student's
    selected option and prior topic history (zero LLM)."""
    options = question.get("options") or []
    correct_idx = question.get("correct")
    kind = _infer_mistake_kind(question, chosen_index)
    guide = MISTAKE_GUIDANCE.get(kind, MISTAKE_GUIDANCE["unknown"])

    chosen_opt = (
        options[chosen_index]
        if chosen_index is not None and 0 <= int(chosen_index) < len(options)
        else None
    )
    correct_opt = (
        options[correct_idx]
        if correct_idx is not None and 0 <= int(correct_idx) < len(options)
        else None
    )

    concept = (question.get("concept") or "").strip()
    solution = (question.get("solution") or "").strip()
    topic = (question.get("topic") or "").strip()
    book_ref = (question.get("book_ref") or "").strip()

    hist = student_history or {}
    prior_mastery = hist.get("mastery")
    repeated = int(hist.get("repeated") or 0)
    dom_mistake = hist.get("dominant_mistake")

    bn_parts = [guide["tip_bn"]]
    en_parts = [guide["tip_en"]]

    if chosen_opt is not None and correct_opt is not None and kind != "correct":
        bn_parts.append(f"তুমি বেছে নিয়েছ: \"{chosen_opt}\", কিন্তু সঠিক উত্তর: \"{correct_opt}\"।")
        en_parts.append(f"You selected \"{chosen_opt}\", whereas the correct answer is \"{correct_opt}\".")
    elif correct_opt is not None and kind == "unanswered":
        bn_parts.append(f"সঠিক উত্তর হলো: \"{correct_opt}\"।")
        en_parts.append(f"The correct answer is \"{correct_opt}\".")

    if concept:
        bn_parts.append(f"মূল ধারণা: {concept}")
        en_parts.append(f"Key concept: {concept}")
    if solution:
        bn_parts.append(f"ধাপে ধাপে সমাধান:\n{solution}")
        en_parts.append(f"Step-by-step solution:\n{solution}")

    if repeated >= 2 and kind != "correct":
        t_label = topic or "এই টপিক"
        bn_parts.append(
            f"লক্ষ্য করো: সাম্প্রতিক পরীক্ষায় \"{t_label}\" বিষয়ে একই ধরনের ভুল {repeated} বার হয়েছে।"
        )
        en_parts.append(
            f"Note: This same pattern appeared {repeated} times recently in \"{topic or 'this topic'}\"."
        )
    elif prior_mastery is not None and prior_mastery < 50 and kind != "correct":
        bn_parts.append(f"এই টপিকে তোমার বর্তমান দক্ষতা {round(float(prior_mastery))}%—এখন নিয়মিত অনুশীলন দরকার।")
        en_parts.append(f"Your current mastery on this topic is {round(float(prior_mastery))}%—targeted practice is recommended.")
    elif dom_mistake and dom_mistake == kind and kind not in ("correct", "unknown", "unanswered"):
        bn_parts.append("আগের পরীক্ষাগুলোতেও তোমার মূলত এই ধরনের ভুলই বেশি হয়েছে, তাই এই ধাপটিতে বাড়তি মনোযোগ দাও।")
        en_parts.append("Your previous attempts show this same mistake pattern, so slow down on this specific step.")

    return {
        "mistake_kind": kind,
        "is_correct": kind == "correct",
        "chosen_index": chosen_index,
        "chosen_option": chosen_opt,
        "correct_index": correct_idx,
        "correct_option": correct_opt,
        "headline_bn": guide["headline_bn"],
        "headline_en": guide["headline_en"],
        "explanation_bn": "\n\n".join(bn_parts),
        "explanation_en": "\n\n".join(en_parts),
        "next_step_bn": guide["next_bn"],
        "next_step_en": guide["next_en"],
        "concept": concept,
        "solution": solution,
        "book_ref": book_ref,
        "lang": lang,
    }


def bkt_update(attempts: list[dict], p_init: float = 0.35, p_transit: float = 0.18, p_slip: float = 0.10, p_guess: float = 0.20) -> float:
    """Standard 4-parameter Bayesian Knowledge Tracing (BKT) posterior mastery estimate in [0, 1]."""
    p_know = p_init
    for item in attempts:
        if item.get("pending") or item.get("unanswered"):
            continue
        max_m = float(item.get("max_marks") or 1.0)
        marks = float(item.get("marks") or 0.0)
        correct = (marks / max_m) >= 0.7 if max_m > 0 else False
        if correct:
            num = p_know * (1.0 - p_slip)
            den = num + (1.0 - p_know) * p_guess
        else:
            num = p_know * p_slip
            den = num + (1.0 - p_know) * (1.0 - p_guess)
        p_given = num / den if den > 1e-9 else p_know
        p_know = p_given + (1.0 - p_given) * p_transit
        p_know = max(0.01, min(0.99, p_know))
    return round(p_know, 4)


def teacher_recommendations(
    db,
    teacher_id: int,
    batch_id: int | None = None,
    subject: str | None = None,
) -> list[dict[str, Any]]:
    """Deterministic BKT + mistake-kind recommendation engine for a teacher."""
    from . import importance
    items = teacher_weakness.collect_teacher(db, teacher_id, batch_id=batch_id, subject=subject)
    by_student_topic: dict[tuple[int, str, str], list[dict]] = defaultdict(list)
    for it in items:
        by_student_topic[(it["user_id"], it["subject"], it["topic"])].append(it)

    names = weakness.user_names(db, {it["user_id"] for it in items})
    recs: list[dict[str, Any]] = []

    for (sid, subj, topic), lst in by_student_topic.items():
        summary = weakness.summarize(lst)
        bkt_p = bkt_update(lst)
        mastery = summary["mastery"]
        evidence = summary["evidence"]
        repeated = len(summary["repeated"])
        mkinds = summary["mistake_kinds"]
        dominant = max(mkinds.items(), key=lambda x: x[1])[0] if mkinds else None

        if evidence < weakness.MIN_EVIDENCE and repeated == 0:
            continue
        if summary["status"] == "strong" and bkt_p >= 0.75:
            continue

        subtopics = [x.get("subtopic") for x in lst if x.get("subtopic")]
        prefer_sub = Counter(subtopics).most_common(1)[0][0] if subtopics else ""

        if summary["status"] == "needs_intervention" or bkt_p < 0.40 or repeated >= 3:
            action = "individual_consultation"
            priority = 1
            action_bn = "একক পরামর্শ ও ধাপে ধাপে অনুশীলন"
            action_en = "Schedule 1-on-1 Consultation + Guided Practice"
        elif dominant == "concept":
            action = "concept_review"
            priority = 2
            action_bn = "মূল ধারণা পুনরালোচনা ও কনসেপ্ট ভিডিও"
            action_en = "Assign Concept Review & Video Lesson"
        elif dominant in ("calculation", "unit"):
            action = "targeted_practice"
            priority = 2
            action_bn = "লক্ষ্যভিত্তিক অঙ্ক ও একক অনুশীলন"
            action_en = "Assign Targeted Calculation/Unit Drill"
        else:
            action = "targeted_practice"
            priority = 3
            action_bn = "টপিকভিত্তিক অনুশীলন সেট"
            action_en = "Assign Topic Practice Set"

        reason_bn = (
            f"{topic} টপিকে দক্ষতা {mastery}% (BKT: {round(bkt_p * 100)}%), "
            f"মোট {evidence}টি প্রচেষ্টা"
            + (f", পুনরাবৃত্তি {repeated} বার" if repeated else "")
            + (f", প্রধান ভুল: {weakness.MISTAKE_LABEL.get(dominant, dominant)}" if dominant else "")
        )
        reason_en = (
            f"Mastery in {topic} is {mastery}% (BKT: {round(bkt_p * 100)}%) across {evidence} attempts"
            + (f", {repeated} repeated mistakes" if repeated else "")
            + (f", dominant mistake: {dominant}" if dominant else "")
        )

        board = importance.board_evidence(subj, lst)
        suggested_qs = topic_bank.for_topic(topic, count=3, prefer=prefer_sub)
        recs.append(
            {
                "student_id": sid,
                "student_name": names.get(sid, f"Student #{sid}"),
                "subject": subj,
                "topic": topic,
                "subtopic": prefer_sub,
                "mastery": mastery,
                "bkt_mastery_pct": round(bkt_p * 100, 1),
                "evidence": evidence,
                "repeated": repeated,
                "status": summary["status"],
                "dominant_mistake": dominant,
                "action": action,
                "priority": priority,
                "board": board,
                "board_priority": importance.priority_score([100 - bkt_p * 100], board),
                "action_bn": action_bn,
                "action_en": action_en,
                "reason_bn": reason_bn,
                "reason_en": reason_en,
                "suggested_questions": [
                    {
                        "text": q["text"],
                        "subtopic": q.get("subtopic", ""),
                        "difficulty": q.get("difficulty", "medium"),
                        "book_ref": q.get("book_ref", ""),
                    }
                    for q in suggested_qs
                ],
            }
        )

    recs.sort(key=lambda r: (r["priority"], -r["board_priority"], r["bkt_mastery_pct"], -r["repeated"]))
    return recs


def _teaching_adjustment(dominant: str | None, pct: float, topic: str) -> tuple[str, str]:
    if dominant == "concept":
        return (
            f"ক্লাসের {pct}% শিক্ষার্থী \"{topic}\" টপিকে ধারণাগত ভুল করছে—পরবর্তী ক্লাসের শুরুতে ১৫ মিনিট মূল সূত্র ও কারণ ব্যাখ্যা করে ১টি উদাহরণ দেখান।",
            f"{pct}% of students show conceptual errors in \"{topic}\"—spend 15 minutes at the start of next class reviewing the core principle with a worked example.",
        )
    if dominant == "calculation":
        return (
            f"ক্লাসের {pct}% শিক্ষার্থী \"{topic}\" টপিকে হিসাবের ধাপে আটকাচ্ছে—বোর্ডে ধাপে ধাপে মান বসানো ও ভগ্নাংশ/চিহ্ন যাচাই অনুশীলন করান।",
            f"{pct}% struggle with calculation steps in \"{topic}\"—run a step-by-step board drill focusing on substitution and sign/fraction checks.",
        )
    if dominant == "unit":
        return (
            f"ক্লাসের {pct}% শিক্ষার্থী \"{topic}\" টপিকে একক রূপান্তরে ভুল করছে—ক্লাসে ৫ মিনিটের SI একক রূপান্তর ওয়ার্ম-আপ দিন।",
            f"{pct}% make unit conversion errors in \"{topic}\"—add a 5-minute SI unit conversion warm-up before problem solving.",
        )
    if dominant == "reading":
        return (
            f"ক্লাসের {pct}% শিক্ষার্থী \"{topic}\" টপিকের প্রশ্নের শর্ত ধরতে পারছে না—প্রশ্নের মূল শর্ত আন্ডারলাইন করে পড়ার অভ্যাস করান।",
            f"{pct}% miss key stem conditions in \"{topic}\"—practice underlining constraints and target quantities before solving.",
        )
    return (
        f"ক্লাসের {pct}% শিক্ষার্থী \"{topic}\" টপিকে দুর্বল—৫ প্রশ্নের একটি ছোট রিভিশন কুইজ দিয়ে প্রচেষ্টা যাচাই করুন।",
        f"{pct}% need practice in \"{topic}\"—assign a short 5-question revision quiz to pinpoint specific gaps.",
    )


def class_analysis(
    db,
    teacher_id: int,
    batch_id: int | None = None,
    subject: str | None = None,
) -> dict[str, Any]:
    """Aggregate student performance across a teacher's class/batch by topic
    to surface whole-class bottlenecks and actionable teaching adjustments."""
    items = teacher_weakness.collect_teacher(db, teacher_id, batch_id=batch_id, subject=subject)
    student_ids = {it["user_id"] for it in items}
    by_topic_student: dict[tuple[str, str], dict[int, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for it in items:
        by_topic_student[(it["subject"], it["topic"])][it["user_id"]].append(it)

    topics_out: list[dict[str, Any]] = []
    for (subj, topic), stu_map in by_topic_student.items():
        stu_summaries = []
        mk_total: Counter = Counter()
        total_attempts = 0
        for sid, lst in stu_map.items():
            s = weakness.summarize(lst)
            total_attempts += s["evidence"]
            if s["evidence"] > 0:
                stu_summaries.append(s)
            for k, v in s["mistake_kinds"].items():
                mk_total[k] += v

        if not stu_summaries:
            continue
        n_stu = len(stu_summaries)
        avg_mastery = round(sum(s["mastery"] for s in stu_summaries if s["mastery"] is not None) / max(1, sum(1 for s in stu_summaries if s["mastery"] is not None)), 1)
        struggling = sum(
            1 for s in stu_summaries
            if s["status"] in ("needs_intervention", "needs_practice")
            or (s["mastery"] is not None and s["mastery"] < 75)
        )
        struggling_pct = round((struggling / n_stu) * 100.0, 1)
        dominant = mk_total.most_common(1)[0][0] if mk_total else None
        adj_bn, adj_en = _teaching_adjustment(dominant, struggling_pct, topic)

        topics_out.append(
            {
                "subject": subj,
                "topic": topic,
                "students_assessed": n_stu,
                "struggling_students": struggling,
                "struggling_pct": struggling_pct,
                "avg_mastery": avg_mastery,
                "total_attempts": total_attempts,
                "dominant_mistake": dominant,
                "mistake_breakdown": dict(mk_total),
                "teaching_adjustment_bn": adj_bn,
                "teaching_adjustment_en": adj_en,
            }
        )

    topics_out.sort(key=lambda t: (-t["struggling_pct"], t["avg_mastery"]))

    if topics_out:
        top = topics_out[0]
        summary_bn = (
            f"মোট {len(student_ids)} জন শিক্ষার্থীর ডেটায় সবচেয়ে বেশি সমস্যা \"{top['topic']}\" টপিকে "
            f"({top['struggling_pct']}% শিক্ষার্থী দুর্বল, গড় দক্ষতা {top['avg_mastery']}%)।"
        )
        summary_en = (
            f"Across {len(student_ids)} students, the biggest class bottleneck is \"{top['topic']}\" "
            f"({top['struggling_pct']}% struggling, avg mastery {top['avg_mastery']}%)."
        )
    else:
        summary_bn = "এখনও পর্যাপ্ত শ্রেণি-ভিত্তিক পরীক্ষার ডেটা জমা হয়নি।"
        summary_en = "Not enough class assessment data collected yet."

    return {
        "total_students": len(student_ids),
        "total_attempts": sum(1 for it in items if not it.get("pending")),
        "topics": topics_out,
        "overall_summary_bn": summary_bn,
        "overall_summary_en": summary_en,
    }
