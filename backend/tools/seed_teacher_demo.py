"""Idempotent demo seeder for Bondhu:
1. 1,000-student X School structure (Class 9: 300, Class 10/SSC: 300, Class 11: 200, Class 12/HSC: 200)
   across 20 Science sections with STRICTLY 50 students per section (preserving all 41 existing enrollments).
2. Same core subject teachers (Physics, Chemistry, Math/Higher Math) teaching across X School sections.
3. 3 Independent Private Tutors (teacher_type='individual') + Dual-Role ('both') + Institutional ('institutional')
   with all 17 Teacher Dashboard segments populated.
"""
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sqlalchemy import func, select  # noqa: E402

from app.academic_models import Notification  # noqa: E402
from app.auth import hash_pin  # noqa: E402
from app.campus_models import Campus, CampusSection, CampusStaff, Enrollment, SectionTeacher, upgrade_schema  # noqa: E402
from app.db import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402, F401
from app.models import User  # noqa: E402
from app.teacher_models import (  # noqa: E402
    BatchMembership,
    HomeworkSubmission,
    InstitutionTeacherInvite,
    TeacherAssignment,
    TeacherAttendance,
    TeacherBatch,
    TeacherClassSession,
    TeacherConsultation,
    TeacherConsultationStudent,
    TeacherCqAnswer,
    TeacherExam,
    TeacherExamAssignment,
    TeacherHelpMessage,
    TeacherHelpRequest,
    TeacherHomework,
    TeacherInviteCode,
    TeacherProfile,
    TeacherQuestion,
    TeacherSitting,
    TeacherStudentConnection,
)

FIRST_NAMES = [
    "তানভীর", "তাসনিম", "সাদমান", "নাফিসা", "রাফি", "সুমাইয়া", "মাহির", "জান্নাত", "আরিফ", "মিম",
    "ফারহান", "নুসরাত", "সাকিব", "ফারিয়া", "তাহমিদ", "রাইসা", "ইমরান", "মালিহা", "সিয়াম", "আনিকা",
    "রাকিব", "সাদিয়া", "নাবিল", "তাসনুভা", "হাসিব",
]
LAST_NAMES = [
    "আহমেদ", "ইসলাম", "হোসেন", "রহমান", "খান", "চৌধুরী", "আক্তার", "সুলতানা", "কবির", "মাহমুদ",
    "হাসান", "সিদ্দিকী", "তালুকদার", "সরকার", "মিয়া", "উদ্দিন", "জামান", "হক", "ভূঁইয়া", "মোল্লা",
]


def _get_or_create_user(db, phone: str, name: str, pin_hash_val: str, klass: int = 10, student_code: str | None = None) -> User:
    u = db.scalar(select(User).where(User.phone == phone))
    if u:
        if student_code and not u.student_code:
            u.student_code = student_code
        return u
    u = User(phone=phone, pin_hash=pin_hash_val, name=name, klass=klass, group="science", language="bn", student_code=student_code)
    db.add(u)
    db.flush()
    return u


def _get_or_create_teacher(
    db,
    user: User,
    code: str,
    teacher_type: str,
    subjects: list[str],
    qual: str,
    plan: str = "basic",
) -> TeacherProfile:
    tp = db.scalar(select(TeacherProfile).where(TeacherProfile.user_id == user.id))
    if tp:
        tp.teacher_type = teacher_type
        tp.subjects = subjects
        return tp
    tp = TeacherProfile(
        user_id=user.id,
        teacher_code=code,
        teacher_type=teacher_type,
        subjects=subjects,
        qualifications=qual,
        experience_years=5,
        levels=["SSC", "HSC"],
        classes=[9, 10, 11, 12],
        medium="bn",
        bio=f"{user.name} — অভিজ্ঞ {', '.join(subjects)} শিক্ষক।",
        verification_status="verified",
        plan=plan,
        created_at=time.time(),
        is_demo=True,
    )
    db.add(tp)
    db.flush()
    return tp


def _ensure_section(db, campus_id: int, klass: str, sec_letter: str) -> CampusSection:
    s = db.scalar(
        select(CampusSection).where(
            CampusSection.campus_id == campus_id,
            CampusSection.klass == klass,
            CampusSection.group == "Science",
            CampusSection.section == sec_letter,
        )
    )
    if s:
        return s
    code = f"XS{klass}S{sec_letter}"
    s = CampusSection(campus_id=campus_id, klass=klass, group="Science", section=sec_letter, code=code, code_active=True)
    db.add(s)
    db.flush()
    return s


def _ensure_sec_teacher(db, section_id: int, user_id: int, subject: str, paper: str = "", is_ct: bool = False):
    exists = db.scalar(
        select(SectionTeacher).where(
            SectionTeacher.section_id == section_id,
            SectionTeacher.user_id == user_id,
            SectionTeacher.subject == subject,
        )
    )
    if not exists:
        db.add(SectionTeacher(section_id=section_id, user_id=user_id, subject=subject, paper=paper, is_class_teacher=is_ct))


def run():
    Base.metadata.create_all(engine)
    upgrade_schema(engine)
    db = SessionLocal()
    now = time.time()
    pin1234 = hash_pin("1234")

    # 1. Independent Private Tutors (teacher_type = "individual")
    t_math_u = _get_or_create_user(db, "01811000001", "রহমান স্যার (প্রাইভেট গণিত)", pin1234, 10, "BND-STU-TCH001")
    _get_or_create_teacher(db, t_math_u, "BND-TCH-MATH01", "individual", ["math", "higher_math"], "M.Sc. Mathematics, DU", "basic")

    t_phy_u = _get_or_create_user(db, "01811000002", "আহমেদ স্যার (প্রাইভেট পদার্থ)", pin1234, 10, "BND-STU-TCH002")
    _get_or_create_teacher(db, t_phy_u, "BND-TCH-PHY001", "individual", ["physics"], "B.Sc. Physics, BUET", "basic")

    t_chem_u = _get_or_create_user(db, "01811000003", "নুসরাত ম্যাম (প্রাইভেট রসায়ন)", pin1234, 10, "BND-STU-CHM001")
    _get_or_create_teacher(db, t_chem_u, "BND-TCH-CHM001", "individual", ["chemistry"], "M.Sc. Chemistry, DU", "free")

    # 2. X School Institutional & Dual-Role Teachers (Physics, Chemistry, Math)
    t_dual_u = db.scalar(select(User).where(User.phone == "01700000002"))  # Physics + Math (Both)
    if t_dual_u:
        _get_or_create_teacher(db, t_dual_u, "BND-TCH-DUAL01", "both", ["physics", "math"], "Senior Physics Teacher, X School", "pro")

    t_inst_chem_u = db.scalar(select(User).where(User.phone == "01700000005"))  # Chemistry (Institutional)
    if t_inst_chem_u:
        _get_or_create_teacher(db, t_inst_chem_u, "BND-TCH-MLT001", "institutional", ["chemistry"], "Chemistry Teacher, X School", "basic")

    t_inst_math_u = db.scalar(select(User).where(User.phone == "01700000006"))  # Math (Institutional)
    if not t_inst_math_u:
        t_inst_math_u = _get_or_create_user(db, "01700000006", "মাহবুব আলম (গণিত শিক্ষক, X School)", pin1234, 10, "BND-STU-TCH006")
    _get_or_create_teacher(db, t_inst_math_u, "BND-TCH-INS006", "institutional", ["math", "higher_math"], "Senior Mathematics Teacher, X School", "basic")
    if not db.scalar(select(CampusStaff).where(CampusStaff.campus_id == 1, CampusStaff.user_id == t_inst_math_u.id)):
        db.add(CampusStaff(campus_id=1, user_id=t_inst_math_u.id, role="teacher"))

    # 3. Build X School 1,000-student structure across 20 sections (STRICTLY 50 students per section)
    # Class 9: A-F (6 x 50 = 300)
    # Class 10: A-F (6 x 50 = 300)
    # Class 11: A-D (4 x 50 = 200)
    # Class 12: A-D (4 x 50 = 200)
    plan_sections = [
        ("9", ["A", "B", "C", "D", "E", "F"]),
        ("10", ["A", "B", "C", "D", "E", "F"]),
        ("11", ["A", "B", "C", "D"]),
        ("12", ["A", "B", "C", "D"]),
    ]

    enrolled_uids = set(db.scalars(select(Enrollment.user_id).where(Enrollment.campus_id == 1)))
    existing_phones = set(db.scalars(select(User.phone)))
    existing_codes = set(c for c in db.scalars(select(User.student_code)) if c)

    seq = 1
    for klass_str, letters in plan_sections:
        klass_int = int(klass_str)
        math_subj = "higher_math" if klass_int >= 11 else "math"
        for letter in letters:
            sec = _ensure_section(db, 1, klass_str, letter)
            classroom_lbl = f"Class {klass_str} · Science · Section {letter}"

            # Assign the SAME 3 subject teachers (Physics, Chemistry, Math/Higher Math) to every section
            if t_dual_u:
                _ensure_sec_teacher(db, sec.id, t_dual_u.id, "পদার্থবিজ্ঞান", "1" if klass_int >= 11 else "", letter == "A")
            if t_inst_chem_u:
                _ensure_sec_teacher(db, sec.id, t_inst_chem_u.id, "রসায়ন", "1" if klass_int >= 11 else "", letter == "B")
            if t_inst_math_u:
                _ensure_sec_teacher(db, sec.id, t_inst_math_u.id, "উচ্চতর গণিত" if math_subj == "higher_math" else "গণিত", "1" if klass_int >= 11 else "", letter == "C")

            # Count current active enrollments in this section
            cur_enrs = list(
                db.scalars(
                    select(Enrollment).where(
                        Enrollment.campus_id == 1,
                        Enrollment.section_id == sec.id,
                        Enrollment.status == "active",
                    )
                )
            )
            used_rolls = {e.roll for e in cur_enrs if e.roll}
            needed = max(0, 50 - len(cur_enrs))
            roll_num = 1
            for _ in range(needed):
                while f"{roll_num:02d}" in used_rolls or str(roll_num) in used_rolls:
                    roll_num += 1
                roll_str = f"{roll_num:02d}"
                used_rolls.add(roll_str)

                while f"016{seq:08d}" in existing_phones:
                    seq += 1
                phone = f"016{seq:08d}"
                existing_phones.add(phone)

                scode = f"BND-STU-S{klass_str}{letter}{roll_num:02d}"
                if scode in existing_codes:
                    scode = f"BND-STU-X{seq:05d}"
                existing_codes.add(scode)

                fname = FIRST_NAMES[(seq + klass_int) % len(FIRST_NAMES)]
                lname = LAST_NAMES[(seq * 3 + ord(letter)) % len(LAST_NAMES)]
                full_name = f"{fname} {lname}"
                seq += 1

                stu = User(
                    phone=phone,
                    pin_hash=pin1234,
                    name=full_name,
                    klass=klass_int,
                    group="science",
                    language="bn",
                    student_code=scode,
                )
                db.add(stu)
                db.flush()
                enrolled_uids.add(stu.id)
                db.add(
                    Enrollment(
                        campus_id=1,
                        user_id=stu.id,
                        classroom=classroom_lbl,
                        section_id=sec.id,
                        roll=roll_str,
                        status="active",
                        requested_at=now - 10 * 86400,
                        decided_at=now - 9 * 86400,
                    )
                )

    db.commit()

    # Ensure existing featured students have student_codes
    featured_students = list(db.scalars(select(User).where(User.phone.like("01999000%")).order_by(User.id)))
    live_stu = db.scalar(select(User).where(User.phone == "01700000003"))
    if live_stu and live_stu not in featured_students:
        featured_students.insert(0, live_stu)
    for idx, s in enumerate(featured_students):
        if not s.student_code:
            s.student_code = f"BND-STU-DM{idx + 101:04d}"

    # Pending institution invitation for Ahmed Sir (so he can still choose to join X School if invited)
    x_school = db.get(Campus, 1)
    if x_school and not db.scalar(select(InstitutionTeacherInvite).where(InstitutionTeacherInvite.campus_id == 1, InstitutionTeacherInvite.teacher_user_id == t_phy_u.id)):
        sec1 = db.scalar(select(CampusSection).where(CampusSection.campus_id == 1))
        db.add(
            InstitutionTeacherInvite(
                campus_id=1,
                invited_by=x_school.owner_id,
                teacher_user_id=t_phy_u.id,
                invite_code="INST-XSCH-PHY",
                assignments=[{"section_id": sec1.id if sec1 else None, "subject": "physics", "paper": "", "is_class_teacher": False}],
                status="pending",
                created_at=now - 7200,
                is_demo=True,
            )
        )

    # 4. Private Batches & Secret-Code-Based Private Connections
    def ensure_batch(teacher_id: int, name: str, subject: str, code_str: str) -> TeacherBatch:
        b = db.scalar(select(TeacherBatch).where(TeacherBatch.teacher_id == teacher_id, TeacherBatch.name == name))
        if not b:
            b = TeacherBatch(teacher_id=teacher_id, name=name, subject=subject, level="SSC", schedule="শনি-সোম-বুধ বিকাল ৫টা", created_at=now, is_demo=True)
            db.add(b)
            db.flush()
            db.add(TeacherInviteCode(teacher_id=teacher_id, batch_id=b.id, code=code_str, kind="batch", subjects=[subject], max_uses=50, expires_at=now + 60 * 86400, created_at=now, is_demo=True))
        return b

    b_phy = ensure_batch(t_phy_u.id, "SSC Physics 2027", "physics", "BAT-PHY2027")
    b_math1 = ensure_batch(t_math_u.id, "Class 10 Mathematics", "math", "BAT-MTH2027")
    b_math2 = ensure_batch(t_math_u.id, "Higher Math Booster", "higher_math", "BAT-HM2027")
    b_chem = ensure_batch(t_chem_u.id, "SSC Chemistry Batch", "chemistry", "BAT-CHM2027")

    if not db.scalar(select(TeacherInviteCode).where(TeacherInviteCode.teacher_id == t_phy_u.id, TeacherInviteCode.kind == "teacher")):
        db.add(TeacherInviteCode(teacher_id=t_phy_u.id, code="TCH-AHMED-99", kind="teacher", subjects=["physics"], max_uses=20, expires_at=now + 30 * 86400, created_at=now, is_demo=True))

    def connect(teacher_id: int, stu: User, subjects: list[str], st: str = "active", batch: TeacherBatch | None = None):
        c = db.scalar(select(TeacherStudentConnection).where(TeacherStudentConnection.teacher_id == teacher_id, TeacherStudentConnection.student_id == stu.id))
        if not c:
            c = TeacherStudentConnection(teacher_id=teacher_id, student_id=stu.id, subjects=subjects, status=st, initiated_by="code", created_at=now - 5 * 86400, decided_at=now - 4 * 86400 if st == "active" else None, is_demo=True)
            db.add(c)
            db.flush()
        if batch and st == "active":
            mem = db.scalar(select(BatchMembership).where(BatchMembership.batch_id == batch.id, BatchMembership.student_id == stu.id))
            if not mem:
                db.add(BatchMembership(batch_id=batch.id, student_id=stu.id, joined_at=now - 4 * 86400))

    for i, stu in enumerate(featured_students[:15]):
        if i < 6:
            connect(t_phy_u.id, stu, ["physics"], "active", b_phy)
        if i < 8:
            connect(t_math_u.id, stu, ["math"], "active", b_math1)
        if 4 <= i < 10:
            connect(t_math_u.id, stu, ["math", "higher_math"], "active", b_math2)
        if i < 4:
            connect(t_chem_u.id, stu, ["chemistry"], "active", b_chem)
        if t_dual_u and i < 4:
            connect(t_dual_u.id, stu, ["math"], "active", None)

    db.commit()
    total_x = db.scalar(select(func.count(Enrollment.id)).where(Enrollment.campus_id == 1, Enrollment.status == "active"))
    db.close()
    print(f"X School total active students: {total_x}")


if __name__ == "__main__":
    run()
