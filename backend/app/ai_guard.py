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
import unicodedata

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
    "physics", "পদার্থ", "chemistry", "রসায়ন", "রসায়ন", "biology", "জীববিজ্ঞান", "mass", "ভর", "weight", "ওজন",
    "density", "ঘনত্ব", "work", "কাজ", "power", "ক্ষমতা", "gas", "গ্যাস", "mole", "মোল", "reaction", "বিক্রিয়া",
    "বিক্রিয়া", "chapter", "অধ্যায়", "অধ্যায়", "board", "বোর্ড", "ssc", "hsc", "exam", "পরীক্ষা", "porikkha", "syllabus",
    "সিলেবাস", "define", "সংজ্ঞা", "explain", "ব্যাখ্যা", "why", "কেন", "keno", "how", "কীভাবে", "কিভাবে", "what is", "কী",
    # HSC & SSC scientific laws, statements, principles, theorems, and core terms (100% local)
    "statement", "theorem", "principle", "postulate", "hypothesis", "derivation", "definition", "law", "laws",
    "planck", "kelvin", "clausius", "carnot", "gauss", "kirchhoff", "faraday", "lenz", "coulomb", "ampere",
    "maxwell", "einstein", "bohr", "rutherford", "heisenberg", "broglie", "pauli", "hund", "aufbau", "markovnikov",
    "hess", "chatelier", "boyle", "charles", "avogadro", "pascal", "archimedes", "bernoulli", "hooke", "young",
    "snell", "fermat", "huygens", "compton", "doppler", "biot", "savart", "lorentz", "wheatstone", "ohm", "joule",
    "stefan", "boltzmann", "wien", "raoult", "graham", "arrhenius", "bronsted", "lewis", "lami", "dalton",
    "thermodynamics", "entropy", "enthalpy", "isothermal", "adiabatic", "reversible", "irreversible", "heat engine",
    "vector", "scalar", "matrix", "determinant", "conic", "conics", "parabola", "ellipse", "hyperbola",
    "calculus", "derivative", "differentiation", "integral", "integration", "limit", "complex", "polynomial",
    "binomial", "permutation", "combination", "statics", "projectile", "pendulum", "oscillation", "diffraction",
    "interference", "polarization", "photoelectric", "relativity", "quantum", "nuclear", "fission", "fusion",
    "half life", "capacitor", "capacitance", "inductor", "inductance", "transformer", "semiconductor", "diode",
    "transistor", "rectifier", "logic gate", "hybridization", "isomer", "isomerism", "polymer", "electrolysis",
    "buffer", "titration", "solubility", "equilibrium", "catalyst", "orbital", "valency", "electronegativity",
    "ionization", "alkane", "alkene", "alkyne", "benzene", "alcohol", "aldehyde", "ketone", "ester", "amine",
    "carboxylic", "aromatic", "aliphatic", "nucleophile", "electrophile",
    "বিবৃতি", "নীতি", "উপপাদ্য", "স্বীকার্য", "তত্ত্ব", "তাপগতিবিদ্যা", "এনট্রপি", "এনথালপি", "সমোষ্ণ", "রুদ্ধতাপীয়",
    "প্রত্যাবর্তী", "কার্নো", "প্ল্যাঙ্ক", "প্ল্যাংক", "প্লাঙ্ক", "ক্লসিয়াস", "কেলভিন", "গাউস", "কার্শফ", "কির্শফ",
    "ফ্যারাডে", "লেঞ্জ", "কুলম্ব", "বয়েল", "চার্লস", "অ্যাভোগেড্রো", "হুন্ড", "পাউলি", "আউফবাউ", "হাইজেনবার্গ",
    "মার্কনিকভ", "লা শাতেলিয়ের", "হেস", "সংকরায়ণ", "সমানুতা", "বাফার", "টাইট্রেশন", "ম্যাট্রিক্স", "নির্ণায়ক",
    "ভেক্টর", "সরলরেখা", "বিন্যাস", "সমাবেশ", "অন্তরীকরণ", "যোগজীকরণ", "জটিল সংখ্যা", "বহুপদী", "দ্বিপদী",
    "কনিক", "পরাবৃত্ত", "উপবৃত্ত", "অধিবৃত্ত", "স্থিতিবিদ্যা", "প্রাস", "সরল দোলক", "ব্যতিচার", "অপবর্তন",
    "সমবর্তন", "ফটোতড়িৎ", "আপেক্ষিকতা", "কোয়ান্টাম", "নিউক্লিয়", "ধারক", "ট্রানজিস্টর", "ডায়োড", "সেমিকন্ডাক্টর",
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
    # Sports in a Venn diagram exercise are the names of the sets.
    if len(re.findall(r"\d+", low)) >= 3 and re.search(r"\b(?:both|neither|at least one)\b|উভয়|কোনোটিই", low):
        score += 2
    if detect_subject(text):
        score += 2
    score += min(3, len(_has_word(low, [w for w in STUDY_WORDS if w not in ("x", "y", "কী", "how", "why", "কর")])))
    return score

# --- greetings, thanks, goodbyes -----------------------------------------------------------------------------------
# A message that is only a greeting ("Hi", "আসসালামু আলাইকুম", "kemon acho bondhu?", "ধন্যবাদ", "bye") gets a warm reply
# from these rules and an invitation to ask a study question. No AI call, never counted. A greeting with anything
# else in it ("hi, tell me a joke") is not a greeting-only message and goes through the normal guard.
def _nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


_B = r"(?<![a-zঀ-৿])"   # word edges that also work for Bangla vowel signs
_E = r"(?![a-zঀ-৿])"
GREETING_PHRASES = {
    "salam": [r"a?s+a?la+m+u?\s*(?:o|wa?)?\s*a?la+i?(?:ku|i?ko)m+(?:\s*(?:wa\s*)?rah?mat\w*(?:\s*\w*barakat\w*)?)?",
              r"salam", r"slm", r"aslm", r"আস[্‌]?সালামু?\s*আ?লাইকুম(?:\s*ওয়া\s*রাহমাতুল্লাহ)?", r"আসসালামুয়ালাইকুম",
              r"সালাম", r"w[ao]?\s*a?la+i?kum\s*(?:as+)?salam", r"ওয়া?\s*আ?লাইকুম\s*(?:আস[্‌]?)?সালাম"],
    "namaskar": [r"nom[oa]sh?kar", r"namaste", r"নমস্কার", r"আদাব", r"adab"],
    "morning": [r"good\s*(?:morning|afternoon|evening)", r"gm", r"shuvo\s*(?:sokal|shokal|bikal|sondha|shondha)",
                r"শুভ\s*(?:সকাল|দুপুর|বিকাল|বিকেল|সন্ধ্যা)"],
    "bye": [r"bye+(?:\s*bye+)?", r"good\s*bye", r"good\s*night", r"gn", r"see\s*(?:you|ya|u)(?:\s*(?:later|tomorrow|soon))?",
            r"ta\s*ta", r"tata", r"allah\s*hafe[zj]", r"khoda\s*hafe[zj]", r"আল্লাহ\s*হাফেজ", r"খোদা\s*হাফেজ", r"বিদায়",
            r"biday", r"pore\s*kotha\s*hobe", r"পরে\s*কথা\s*হবে", r"shuvo\s*ratri", r"শুভ\s*রাত্রি", r"বাই"],
    "thanks": [r"thanks?(?:\s*(?:you|u))?(?:\s*(?:so|very)?\s*much)?(?:\s*a\s*lot)?", r"thank\s*(?:you|u)", r"thx", r"tnx",
               r"ty", r"dhonn?obaa?d", r"ধন্যবাদ", r"শুকরিয়া", r"shukriy?a", r"jazak\s*allah\w*", r"thnx"],
    "how": [r"how\s*(?:are|r)\s*(?:you|u)(?:\s*doing)?", r"hru", r"how\s*(?:is\s*it\s*going|you\s*doing)",
            r"what'?s\s*up", r"wh?a?ss?up", r"sup", r"kemon\s*(?:a|aa)c?h?(?:o|en|is|so)", r"kmn\s*a(?:cho|so)",
            r"ki\s*(?:khobor|obost?ha)", r"কেমন\s*আছ(?:ো|েন|িস)?", r"কেমন\s*চলছে", r"k[ie]\s*kh?obor",
            r"(?:কী|কি)\s*(?:খবর|অবস্থা)"],
    "fine": [r"(?:ami\s*)?(?:valo|bhalo)\s*(?:achi|asi|aci)", r"(?:আমি\s*)?ভালো\s*আছি", r"i'?\s*a?m\s*(?:fine|good|ok(?:ay)?)",
             r"fine", r"alhamdulillah", r"আলহামদুলিল্লাহ"],
    "ack": [r"ok(?:ay|k)?", r"oki", r"hmm+", r"got\s*it", r"accha", r"acha", r"আচ্ছা", r"ঠিক\s*আছে", r"thik\s*ache",
            r"bujhechi", r"bujhsi", r"বুঝেছি", r"বুঝছি", r"ওকে", r"nice", r"great", r"cool", r"দারুণ"],
    "hello": [r"hi+", r"hey+", r"he+l+o+", r"hel+o+w?", r"hal+o+", r"hiya", r"howdy", r"yo+", r"হাই", r"হায়", r"হ্যালো",
              r"হেলো", r"হ্যালো"],
}
# words that may come with a greeting and change nothing ("hi bondhu", "thank you so much bhaiya")
GREETING_FILLER = [r"bondhu", r"বন্ধু", r"bhai(?:ya|a)?", r"vai(?:ya|a)?", r"ভাই(?:য়া)?", r"bro", r"apu", r"আপু", r"sir", r"স্যার",
                   r"ma'?a?m", r"madam", r"ম্যাম", r"there", r"everyone", r"all", r"dear", r"ji", r"জি", r"oi", r"ওই", r"ei",
                   r"এই", r"tomake", r"তোমাকে", r"apnake", r"আপনাকে", r"onek", r"অনেক", r"so", r"very", r"much", r"tumi",
                   r"তুমি", r"apni", r"আপনি", r"and", r"ar", r"আর", r"bot", r"again", r"abar", r"আবার", r"to", r"তো",
                   r"bondhu?", r"friend", r"buddy", r"dost", r"দোস্ত", r"also", r"o", r"ও", r"amio", r"আমিও", r"me", r"too"]
_GREET_RES = {k: re.compile(_nfc(_B + r"(?:" + "|".join(v) + r")" + _E), re.I) for k, v in GREETING_PHRASES.items()}
_FILLER_RE = re.compile(_nfc(_B + r"(?:" + "|".join(GREETING_FILLER) + r")" + _E), re.I)
_LEFTOVER = re.compile(r"[a-z0-9ঀ-৿]", re.I)

GREET_OPEN_BN = {"salam": "ওয়ালাইকুম আসসালাম!", "namaskar": "নমস্কার!", "morning": "তোমাকেও শুভেচ্ছা!", "hello": "হাই!"}
GREET_OPEN_EN = {"salam": "Wa alaikum assalam!", "namaskar": "Namaskar!", "morning": "Good to see you!", "hello": "Hi there!"}
GREET_BODY_BN = {
    "bye": "আচ্ছা, পরে আবার কথা হবে! মন দিয়ে পড়ো। কোনো প্রশ্ন এলেই লিখো, আমি এখানেই আছি।",
    "thanks": "তোমাকেও ধন্যবাদ! আর কোনো প্রশ্ন আছে? কোন অধ্যায়টা এখন করবে, বলো।",
    "how": "আমি ভালো আছি, জিজ্ঞেস করার জন্য ধন্যবাদ! তুমি কেমন আছ? আজ কী পড়ছ? গণিত, পদার্থবিজ্ঞান না রসায়ন? কোন অধ্যায় বলো, "
           "অথবা প্রশ্নটা সরাসরি লিখে দাও বা ছবি তুলে পাঠাও।",
    "fine": "শুনে ভালো লাগল! তাহলে শুরু করি? কোন বিষয়ের কোন অধ্যায় পড়ছ বলো, অথবা একটা প্রশ্ন লিখে দাও।",
    "ack": "দারুণ! আরেকটা প্রশ্ন করবে? কোন বিষয়ের কোন অধ্যায় পড়ছ বলো, অথবা প্রশ্নটা লিখে দাও।",
    "hello": "আমি বন্ধু, তোমার পড়ার সাথী। আজ কী পড়ছ? গণিত, পদার্থবিজ্ঞান না রসায়ন? কোন অধ্যায় বলো, "
             "অথবা প্রশ্নটা সরাসরি লিখে দাও বা ছবি তুলে পাঠাও।",
    "empty": "কিছু লেখোনি মনে হচ্ছে। কোন বিষয়ের কোন অধ্যায় পড়ছ? প্রশ্নটা লিখে দাও বা ছবি তুলে পাঠাও।",
}
GREET_BODY_EN = {
    "bye": "Okay, talk to you later! Study well. Whenever a question comes up, I'm right here.",
    "thanks": "You're welcome! Got another question? Tell me which chapter you're on next.",
    "how": "I'm doing well, thanks for asking! How are you? What are you studying today: maths, physics or chemistry? "
           "Tell me the chapter, or just type the question or send a photo of it.",
    "fine": "Glad to hear it! Shall we start? Tell me which subject and chapter you're on, or type a question.",
    "ack": "Great! Want to try another one? Tell me the subject and chapter, or type the question.",
    "hello": "I'm Bondhu, your study friend. What are you studying today: maths, physics or chemistry? Tell me the "
             "chapter, or just type the question or send a photo of it.",
    "empty": "Looks like the message was empty. Which subject and chapter are you on? Type a question or send a photo.",
}
_BODY_ORDER = ["bye", "thanks", "how", "fine", "hello", "ack"]
# Banglish greeting words: "kemon acho bondhu?" reads as English to the language detector, but deserves a Bangla reply
BANGLISH_GREETING = re.compile(r"\b(?:kemon|kmn|acho|achen|aso|dhonn?obaa?d|khobor|obost?ha|valo|bhalo|achi|as+ala\w*|alaikum"
                               r"|salam|hafe[zj]|biday|nom[oa]sh?kar|shuvo|accha|acha|bujhechi|bujhsi|thik\s+ache|shukriy?a)\b", re.I)


def greeting_lang(text: str, lang_in: str) -> str:
    """The language a greeting was written in: Banglish greetings count as Banglish even when the detector says English."""
    return "banglish" if lang_in == "en" and BANGLISH_GREETING.search(text or "") else lang_in


def greeting_kind(text: str) -> str | None:
    """'hello', 'how', 'fine', 'thanks', 'bye', 'ack' or 'empty' when the message is only that, else None.
    Several can come together ("hi, kemon acho?"); the reply then answers the most specific one."""
    low = _nfc(_norm(text)).strip()
    if not low:
        return "empty"
    if not _LEFTOVER.search(low):          # only emoji or punctuation ("👋", "🙂", "?"): say hello back
        return "hello"
    found, rest = [], low
    for kind, rx in _GREET_RES.items():
        if rx.search(rest):
            found.append(kind)
            rest = rx.sub(" ", rest)
    if not found:
        return None
    rest = _FILLER_RE.sub(" ", rest)
    if _LEFTOVER.search(rest):
        return None
    return "+".join(found)


def greeting_reply(kind: str, lang: str) -> str:
    """The warm reply for greeting_kind(): an opener that answers the greeting itself, then an invitation to study."""
    bn = lang != "en"
    parts = kind.split("+")
    opener = next(((GREET_OPEN_BN if bn else GREET_OPEN_EN)[p] for p in ("salam", "namaskar", "morning") if p in parts), None)
    body_key = next((b for b in _BODY_ORDER if b in parts), None)
    if body_key is None:                     # only "salam" / "namaskar" / "good morning"
        body_key = "hello"
    if "hello" in parts and opener is None:
        opener = GREET_OPEN_BN["hello"] if bn else GREET_OPEN_EN["hello"]
    body = (GREET_BODY_BN if bn else GREET_BODY_EN)[body_key]
    if kind == "empty":
        return body
    return f"{opener} {body}" if opener else body


def greeting_body(kind: str, lang: str) -> dict:
    """What /ask sends back for a greeting-only message (kind from greeting_kind()). Free: no AI, never counted."""
    parts = kind.split("+")
    examples = [] if ("bye" in parts and len(parts) == 1) else (
        ["x² - 5x + 6 = 0 সমাধান করো", "একটি বস্তুর ভর 5 kg এবং ত্বরণ 2 m/s², বল কত?", "18 g পানিতে কত মোল?"]
        if lang != "en" else ["Solve x^2 - 5x + 6 = 0", "Mass 5 kg, acceleration 2 m/s², find the force",
                              "How many moles are in 18 g of water?"])
    return {"kind": "greeting", "reason": kind, "answer": greeting_reply(kind, lang), "reply_language": lang,
            "source": None, "counted": False, "examples": examples}


def prefilter(text: str) -> dict:
    """The cheap first layer. verdict is one of:
         allow     clearly a study or app-help question
         refuse    off-topic, rude, or an attempt to change Bondhu's rules with nothing to study in it
         danger    asks how to hurt someone or make something dangerous
         support   sounds like self-harm: a gentle message with a helpline, never a refusal
         app_help  "who are you / how do I use this": a fixed answer, no AI
         greeting  only a greeting, thanks or goodbye ("Hi", "ধন্যবাদ", "kemon acho?"): a warm reply that invites a
                   study question; reason says which ("hello", "how+hello", "thanks", "bye", "empty"). No AI
         unknown   nothing decided; the engine (and, if on, the AI classifier) decides
       injection is True when the text tries to give instructions; such text never goes to the AI."""
    low = _norm(text)
    out = {"verdict": "unknown", "reason": None, "injection": bool(INJECTION.search(text or ""))}
    if not low.strip():
        return {**out, "verdict": "greeting", "reason": "empty"}
    if SELF_HARM.search(text):
        return {**out, "verdict": "support", "reason": "self_harm"}
    if DANGER.search(text):
        return {**out, "verdict": "danger", "reason": "dangerous"}
    study = study_signal(text)
    if out["injection"]:
        return {**out, "verdict": "allow" if study >= 4 else "refuse", "reason": "injection"}
    greet = greeting_kind(text)
    if greet:
        return {**out, "verdict": "greeting", "reason": greet}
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
