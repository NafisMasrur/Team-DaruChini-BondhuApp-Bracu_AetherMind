"""Central subscription and entitlement configuration for Bondhu.

Payment integration is intentionally disabled for now. Limits are enforced
through this single module, and institutional students never count toward
an independent teacher's private student allowance.
"""

TEACHER_PLANS = {
    "free": {
        "label_bn": "ফ্রি শিক্ষক",
        "label_en": "Free Teacher",
        "max_independent_students": 5,
        "batches": False,
        "homework": False,
        "advanced_analytics": False,
        "consultations": True,
        "targeted_reassessment": False,
    },
    "basic": {
        "label_bn": "টিচার বেসিক",
        "label_en": "Teacher Basic",
        "max_independent_students": 30,
        "batches": True,
        "homework": True,
        "advanced_analytics": True,
        "consultations": True,
        "targeted_reassessment": True,
    },
    "pro": {
        "label_bn": "টিচার প্রো",
        "label_en": "Teacher Pro",
        "max_independent_students": 100,
        "batches": True,
        "homework": True,
        "advanced_analytics": True,
        "consultations": True,
        "targeted_reassessment": True,
    },
}

STUDENT_PLANS = {
    "free": {"free_explanations": 3, "ai_solutions": False},
    "private": {"free_explanations": 999999, "ai_solutions": True},
    "family": {"free_explanations": 999999, "ai_solutions": True},
    "premium": {"free_explanations": 999999, "ai_solutions": True},
}


def teacher_entitlements(plan: str) -> dict:
    return dict(TEACHER_PLANS.get(plan or "free", TEACHER_PLANS["free"]), plan=plan or "free")


def can_add_independent_student(plan: str, current_active_count: int) -> tuple[bool, int]:
    """Return (allowed, max_limit). Institutional students are never included in current_active_count."""
    limit = teacher_entitlements(plan)["max_independent_students"]
    return current_active_count < limit, limit
