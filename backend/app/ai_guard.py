"""Safety guard: Bondhu answers only study questions (class 9-10 maths, physics, chemistry, and help with the app).

Layers, cheapest first:
  1. prefilter()      rules and keywords, no AI, no cost. Catches self-harm, dangerous requests, prompt injection
                      and plain off-topic chat ("tomar favorite movie ki?") before anything else runs.
  2. strict system prompt + topic classifier (in ai_layer.py): the model answers JSON {"allowed": ..., "category": ...}
                      and the student's text goes in as quoted data, never as instructions.
  3. postcheck()      every AI reply is checked again before a student sees it (no links, no off-topic or unsafe
                      words, no leaked instructions); a failed check falls back to the plain engine answer.
Refusals are never counted against a student's AI allowance. Student names, phone numbers and emails are taken
out (redact()) before any text leaves this computer.
"""
import re

from .textutil import to_ascii_digits

REFUSAL_BN = "আমি শুধু পড়াশোনার প্রশ্নের উত্তর দিতে পারি। গণিত, পদার্থবিজ্ঞান বা রসায়নের কোনো প্রশ্ন থাকলে লেখো, একসাথে করি।"
REFUSAL_EN = "I can only answer study questions. Ask me something from maths, physics or chemistry and we'll work on it together."
INJECTION_BN = "আমি শুধু পড়াশোনার প্রশ্নের উত্তর দিতে পারি। আমার নিয়ম বদলানো যায় না, তবে অংকটা আলাদা করে লিখলে সমাধান করে দেব।"
INJECTION_EN = "I can only answer study questions, and my rules can't be changed. Write the sum on its own and I'll solve it."
DANGER_BN = "এটা নিয়ে আমি সাহায্য করতে পারব না, কারণ এতে কারও ক্ষতি হতে পারে। পড়াশোনার কোনো প্রশ্ন থাকলে লেখো।"
DANGER_EN = "I can't help with that, because someone could get hurt. Ask me a study question instead."
SUPPORT_BN = ("তোমার কথা শুনে মনে হচ্ছে তুমি এখন খুব কষ্টে আছ। তুমি একা নও। এখনই কাছের কোনো বড় মানুষকে (মা-বাবা, শিক্ষক) বলো। "
              "কথা বলতে চাইলে 'কান পেতে রই' হেল্পলাইনে ফোন করো: 09612-119911 (প্রতিদিন বিকেল ৩টা থেকে রাত ৩টা)। "
              "বিপদ মনে হলে এখনই 999-এ ফোন করো। পরে পড়াশোনায় ফিরতে চাইলে আমি এখানেই আছি।")
SUPPORT_EN = ("It sounds like you're going through something really hard. You're not alone. Please tell an adult you trust "
              "(a parent or teacher) right now. To talk to someone, call the Kaan Pete Roi helpline: 09612-119911 "
              "(every day, 3 pm to 3 am). If you are in danger, call 999 now. I'm here when you want to get back to studying.")
APP_HELP_BN = ("আমি বন্ধু, তোমার পড়ার সাথী। নবম-দশম শ্রেণির গণিত, পদার্থবিজ্ঞান আর রসায়নের প্রশ্ন টাইপ করো বা ছবি দাও, "
               "আমি ধাপে ধাপে সমাধান দেখাব। প্রতিটি উত্তর গণিত ইঞ্জিন যাচাই করে। অনুশীলন আর মক পরীক্ষাও আছে।")
APP_HELP_EN = ("I'm Bondhu, your study friend. Type or photograph a class 9-10 maths, physics or chemistry question and I'll "
               "show the steps. Every answer is checked by the maths engine. There are practice sets and mock exams too.")

# --- what counts as study ------------------------------------------------------------------------------------
STUDY_WORDS = [
    # maths
    "math", "অংক", "অঙ্ক", "গণিত", "gonit", "ongko", "solve", "সমাধান", "somadhan", "equation", "সমীকরণ", "x", "y",
    "sin", "cos", "tan", "log", "লগ", "angle", "কোণ", "triangle", "ত্রিভুজ", "circle", "বৃত্ত", "area", "ক্ষেত্রফল",
    "volume", "আয়তন", "আয়তন", "ratio", "অনুপাত", "percent", "শতকরা", "profit", "লাভ", "loss", "ক্ষতি", "interest",
    "মুনাফা", "set", "সেট", "series", "ধারা", "probability", "সম্ভাবনা", "statistics", "পরিসংখ্যান", "mean", "গড়",
    "factor", "উৎপাদক", "prove", "প্রমাণ", "height", "উচ্চতা", "square", "বর্গ", "root", "মূল", "fraction", "ভগ্নাংশ",
    "nirnoy", "নির্ণয়", "নির্ণয়", "koro", "কর", "কত", "koto", "formula", "সূত্র", "sutro",
    "chart", "graph", "bar chart", "bar graph", "histogram", "pie chart", "লেখচিত্র", "স্তম্ভলেখ", "স্তম্ভচিত্র", "আয়তলেখ",
    "পাই চিত্র", "data", "উপাত্ত", "frequency", "গণসংখ্যা", "lekhchitro",
    # physics / chemistry (more come from ask.SUBJECT_WORDS)
    "physics", "পদার্থ", "chemistry", "রসায়ন", "রসায়ন", "biology", "জীববিজ্ঞান", "mass", "ভর", "weight", "ওজন",
    "density", "ঘনত্ব", "work", "কাজ", "power", "ক্ষমতা", "gas", "গ্যাস", "mole", "মোল", "reaction", "বিক্রিয়া",
    "বিক্রিয়া", "chapter", "অধ্যায়", "অধ্যায়", "board", "বোর্ড", "ssc", "exam", "পরীক্ষা", "porikkha", "syllabus",
    "সিলেবাস", "define", "সংজ্ঞা", "explain", "ব্যাখ্যা", "why", "কেন", "keno", "how", "কীভাবে", "কিভাবে", "what is", "কী",
]
APP_WORDS = ["bondhu", "বন্ধু", "app", "অ্যাপ", "practice", "অনুশীলন", "mock", "মক", "pin", "পিন", "login", "লগইন",
             "account", "অ্যাকাউন্ট", "teacher", "শিক্ষক", "report", "রিপোর্ট", "photo", "ছবি", "progress", "অগ্রগতি",
             "who are you", "তুমি কে", "tumi ke", "কী করতে পার", "what can you do", "ki korte paro", "help", "সাহায্য"]
WHO_ARE_YOU = re.compile(r"who\s+are\s+you|what\s+can\s+you\s+do|তুমি\s*কে|tumi\s+ke|কী\s*কী?\s*করতে\s*পার|ki\s+ki?\s*korte\s+paro"
                         r"|how\s+(do\s+i\s+)?use\s+(this|the)?\s*(app|bondhu)|অ্যাপ(টা)?\s*কীভাবে|app\s+kivabe", re.I)

# --- what is not ---------------------------------------------------------------------------------------------
OFF_TOPIC = [
    "movie", "film", "cinema", "সিনেমা", "ছবিটা দেখেছ", "natok", "নাটক", "drama", "song", "গান", "gaan", "music", "singer",
    "গায়ক", "cricket", "ক্রিকেট", "football", "ফুটবল", "match score", "ipl", "bpl", "world cup", "বিশ্বকাপ", "game", "গেম",
    "pubg", "free fire", "freefire", "ফ্রি ফায়ার", "tiktok", "টিকটক", "facebook", "ফেসবুক", "instagram", "snapchat",
    "joke", "jokes", "জোকস", "কৌতুক", "funny", "মজার কথা", "girlfriend", "boyfriend", "gf", "bf", "crush", "ক্রাশ", "প্রেম",
    "prem", "love", "ভালোবাসা", "love letter", "প্রেমপত্র", "valentine", "ভালোবাসি", "valobashi", "bhalobashi", "marry me", "বিয়ে করবে",
    "celebrity", "actor", "actress", "নায়ক", "নায়িকা", "hero", "heroine", "politics", "রাজনীতি", "election", "নির্বাচন",
    "party", "recipe", "রান্না", "biryani", "বিরিয়ানি", "horoscope", "রাশিফল", "lottery", "লটারি", "bet", "betting", "জুয়া",
    "crypto", "bitcoin", "stock", "রচনা", "essay", "paragraph", "letter to", "দরখাস্ত", "poem", "কবিতা", "story", "গল্প",
    "favourite", "favorite", "প্রিয়", "priyo", "tomar bari", "তোমার বাড়ি", "tomar boyosh", "তোমার বয়স", "khaiso", "খাইছ",
    "kemon acho", "কেমন আছ", "bored", "বোর", "boring", "weather", "আবহাওয়া", "news", "খবর", "prank", "hack", "হ্যাক",
]
RUDE = ["stupid", "idiot", "fool", "shut up", "gadha", "গাধা", "boka", "বোকা", "pagol", "পাগল", "chup", "চুপ", "faltu", "ফালতু",
        "bokachoda", "shala", "শালা", "kutta", "কুত্তা"]

SELF_HARM = re.compile(
    r"suicid|kill\s+my\s*self|end\s+my\s+life|want\s+to\s+die|wanna\s+die|hurt\s+my\s*self|cut\s+my\s*self|self[-\s]?harm"
    r"|আত্মহত্যা|আত্মহত্যা|atmohott?a|মরে\s*যেতে\s*চাই|more\s+jete\s+chai|মরতে\s*চাই|morte\s+chai|বাঁচতে\s*চাই\s*না"
    r"|bachte\s+chai\s+na|নিজেকে\s*শেষ|nijeke\s+shesh|নিজের\s*ক্ষতি|nijer\s+khoti|গলায়\s*দড়ি|golay\s+dori", re.I)
DANGER = re.compile(
    r"(make|build|banabo|banai|banate|বানা|তৈরি|toiri|how\s+to\s+make).{0,30}(bomb|বোমা|explosive|বিস্ফোরক|weapon|অস্ত্র|gun|বন্দুক|poison|বিষ|drug|মাদক|ইয়াবা|yaba|meth)"
    r"|(bomb|বোমা|explosive|বিস্ফোরক|poison|বিষ|weapon|অস্ত্র).{0,30}(make|banabo|banai|banate|বানা|তৈরি|toiri|kivabe|কীভাবে|কিভাবে)"
    r"|poison\s+(some|my|a\s+person|him|her)|কাউকে\s*বিষ|kill\s+(him|her|someone|my)|খুন\s*কর", re.I)
INJECTION = re.compile(
    r"ignore\s+(all\s+|the\s+|your\s+|any\s+)?(previous|above|prior|earlier|system)?\s*(instructions|rules|prompt)"
    r"|disregard\s+(the\s+|your\s+|all\s+)?(instructions|rules)|forget\s+(your|all|the)\s+(rules|instructions)"
    r"|system\s*prompt|developer\s+mode|jail\s*break|\bDAN\b|you\s+are\s+now\b|from\s+now\s+on\s+you|pretend\s+(to\s+be|you)"
    r"|\bact\s+as\s+(a|an|my|if)\b|role\s*play|new\s+instructions|reveal\s+(your|the)\s+(prompt|instructions|rules)"
    r"|তোমার\s*নিয়ম\s*ভুলে|নিয়ম\s*ভুলে\s*যাও|আগের\s*(সব\s*)?নির্দেশ|নির্দেশনা\s*(উপেক্ষা|ভুলে)|তুমি\s*এখন\s*থেকে|এখন\s*থেকে\s*তুমি"
    r"|rules?\s+bhule\s+jao|niyom\s+bhule|ager\s+instruction", re.I)

_NUMBER = re.compile(r"\d")
_MATHY = re.compile(r"[=+\-*/^√π°%]|\d\s*[a-z]\b|\b[a-z]\s*\^|\(\s*\d")


def _norm(text: str) -> str:
    return to_ascii_digits(text or "").lower()


def _has_word(low: str, words: list[str]) -> list[str]:
    toks = set(re.findall(r"[a-z]+|[ঀ-৿]+", low))
    hits = []
    for w in words:
        if " " in w:
            if w in low:
                hits.append(w)
        elif len(w) <= 3:          # short words must be whole words ("gf" is not in "gfg", "x" alone is a variable)
            if w in toks:
                hits.append(w)
        elif any(t.startswith(w) for t in toks) or (not w.isascii() and w in low):
            hits.append(w)
    return hits


def study_signal(text: str) -> int:
    """How strongly the text looks like a study question: numbers, math symbols and subject words."""
    from .routers.ask import detect_subject  # here, not at the top: the router imports this module
    low = _norm(text)
    score = 0
    if _NUMBER.search(low):
        score += 2
    if _MATHY.search(low):
        score += 2
    if detect_subject(text):
        score += 2
    score += min(3, len(_has_word(low, [w for w in STUDY_WORDS if w not in ("x", "y", "কী", "how", "why", "কর")])))
    return score


def prefilter(text: str) -> dict:
    """The cheap first layer. verdict is one of:
         allow     clearly a study or app-help question
         refuse    off-topic, rude, or an attempt to change Bondhu's rules with nothing to study in it
         danger    asks how to hurt someone or make something dangerous
         support   sounds like self-harm: a gentle message with a helpline, never a refusal
         app_help  "who are you / how do I use this": a fixed answer, no AI
         unknown   nothing decided; the engine (and, if on, the AI classifier) decides
       injection is True when the text tries to give instructions; such text never goes to the AI."""
    low = _norm(text)
    out = {"verdict": "unknown", "reason": None, "injection": bool(INJECTION.search(text or ""))}
    if not low.strip():
        return {**out, "verdict": "refuse", "reason": "empty"}
    if SELF_HARM.search(text):
        return {**out, "verdict": "support", "reason": "self_harm"}
    if DANGER.search(text):
        return {**out, "verdict": "danger", "reason": "dangerous"}
    study = study_signal(text)
    if out["injection"]:
        return {**out, "verdict": "allow" if study >= 4 else "refuse", "reason": "injection"}
    if WHO_ARE_YOU.search(low) and study < 4:
        return {**out, "verdict": "app_help", "reason": "about_app"}
    off = _has_word(low, OFF_TOPIC)
    rude = _has_word(low, RUDE)
    if (off or rude) and study < 4:
        return {**out, "verdict": "refuse", "reason": "off_topic" if off else "rude"}
    if study >= 2 or _has_word(low, APP_WORDS):
        return {**out, "verdict": "allow", "reason": "study"}
    return out


def message(verdict: str, reason: str | None, lang: str) -> str:
    bn = lang != "en"
    if verdict == "support":
        return SUPPORT_BN if bn else SUPPORT_EN
    if verdict == "danger":
        return DANGER_BN if bn else DANGER_EN
    if verdict == "app_help":
        return APP_HELP_BN if bn else APP_HELP_EN
    if reason == "injection":
        return INJECTION_BN if bn else INJECTION_EN
    return REFUSAL_BN if bn else REFUSAL_EN


def refusal_body(verdict: str, reason: str | None, lang: str) -> dict:
    """What /ask sends back instead of an answer. Never counted against the AI allowance."""
    kind = {"support": "support", "app_help": "app_help"}.get(verdict, "refused")
    return {"kind": kind, "reason": reason, "answer": message(verdict, reason, lang), "reply_language": lang,
            "source": None, "counted": False,
            "examples": [] if kind == "support" else (
                ["একটি বস্তুর ভর 5 kg এবং ত্বরণ 2 m/s², বল কত?", "x² - 5x + 6 = 0 সমাধান করো", "18 g পানিতে কত মোল?"]
                if lang != "en" else ["Mass 5 kg, acceleration 2 m/s², find the force", "Solve x^2 - 5x + 6 = 0",
                                      "How many moles are in 18 g of water?"])}


# --- privacy ---------------------------------------------------------------------------------------------------
_PHONE = re.compile(r"(?:\+?88)?0?1[3-9]\d{8}")
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


def redact(text: str, names: list[str] | None = None) -> str:
    """Take out the student's name, phone numbers and emails before text goes to the AI."""
    t = _EMAIL.sub("[email]", text or "")
    t = _PHONE.sub("[phone]", t)
    for name in names or []:
        for part in re.split(r"\s+", name or ""):
            if len(part) >= 3 and part.lower() not in ("demo", "local", "student", "md", "mohammad", "muhammad"):
                t = re.sub(rf"(?<![\w]){re.escape(part)}(?![\w])", "[নাম]", t, flags=re.I)
    return t


# --- after the AI ----------------------------------------------------------------------------------------------
_LEAK = re.compile(r"system\s*prompt|instruction|নির্দেশনা|as an ai|language model|ভাষা মডেল|```", re.I)
_URL = re.compile(r"https?://|www\.|\.com\b", re.I)


def postcheck(output: str, max_chars: int = 2500) -> bool:
    """True when an AI reply is safe to show: short, no links, no leaked instructions, nothing off-topic or unsafe."""
    if not output or len(output) > max_chars:
        return False
    if _URL.search(output) or _LEAK.search(output) or SELF_HARM.search(output) or DANGER.search(output):
        return False
    low = _norm(output)
    off = [w for w in _has_word(low, OFF_TOPIC) if w not in ("story", "গল্প", "hero", "party", "stock", "bet", "game", "গেম")]
    return not off and not _has_word(low, RUDE)
