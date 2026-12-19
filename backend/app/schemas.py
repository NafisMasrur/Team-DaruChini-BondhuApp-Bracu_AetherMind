from pydantic import BaseModel, Field


class RegisterIn(BaseModel):
    phone: str
    pin: str
    name: str = ""
    handle: str = Field(default="", max_length=48)
    klass: int = Field(10, ge=9, le=12)
    group: str = "science"
    language: str = "bn"
    exam_date: str | None = None
    parent_phone: str | None = None


class LoginIn(BaseModel):
    phone: str
    pin: str


class AnswerIn(BaseModel):
    question_id: str
    answer: str = ""
    dont_know: bool = False
    seconds: int = 0


class PracticeAnswerIn(AnswerIn):
    attempt_no: int = 1  # 1 = first try (get a hint if wrong), 2 = second try (get the answer)
    steps: list[str] = []
    variation_params: dict | None = None


class AskIn(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000)
    language: str | None = None  # force "bn" or "en"; default: reply in the student's language


class RecomputeIn(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000)   # the question with the student's changed values
    language: str | None = None
    problem_type: str | None = None   # the answer's solver type: a change that leads elsewhere is refused


class ExplainIn(BaseModel):
    doubt_id: int   # one of the student's own solved answers


class StepsIn(BaseModel):
    problem: str
    steps: list[str]
