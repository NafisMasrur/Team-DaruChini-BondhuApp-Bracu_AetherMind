"""Today's plan: weakest, highest-marks topics first, weighted by how close the exam is."""
from datetime import date


def urgency(days_left: int | None) -> float:
    if days_left is None:
        return 1.0
    days_left = max(days_left, 0)
    return 1.0 + 14.0 / (days_left + 14.0)  # 2.0 on exam day, ~1.3 a month out


def score(p_known: float, marks_weight: float, days_left: int | None) -> float:
    return (1.0 - p_known) * marks_weight * urgency(days_left)


def days_until(exam_date: str | None, today: date) -> int | None:
    if not exam_date:
        return None
    try:
        return (date.fromisoformat(exam_date) - today).days
    except ValueError:
        return None


def build(topics: list[dict], review_question_ids: list[str], total_minutes: int, days_left: int | None,
          max_topics: int = 3) -> list[dict]:
    """topics: [{id, name_bn, name_en, p_known, marks_weight}] -> plan items."""
    ranked = sorted(topics, key=lambda t: score(t["p_known"], t["marks_weight"], days_left), reverse=True)
    chosen = [t for t in ranked if t["p_known"] < 0.95][:max_topics]
    items: list[dict] = []
    review_minutes = 5 if review_question_ids else 0
    pool = total_minutes - review_minutes
    scores = [score(t["p_known"], t["marks_weight"], days_left) for t in chosen]
    total_score = sum(scores) or 1.0
    minutes = [max(5, round(pool * sc / total_score)) for sc in scores]
    while sum(minutes) > pool and max(minutes) > 5:  # rounding and the 5-minute floor can overshoot
        minutes[minutes.index(max(minutes))] -= 1
    for t, m in zip(chosen, minutes):
        items.append({
            "kind": "practice", "topic_id": t["id"], "name_bn": t["name_bn"], "name_en": t["name_en"],
            "minutes": m, "questions": max(2, m // 3), "p_known": t["p_known"], "done": False,
        })
    if review_question_ids:
        items.append({"kind": "review", "topic_id": None, "name_bn": "আগের ভুলগুলো আবার দেখো",
                      "name_en": "Review your recent mistakes", "minutes": review_minutes,
                      "question_ids": review_question_ids[:5], "done": False})
    return items
