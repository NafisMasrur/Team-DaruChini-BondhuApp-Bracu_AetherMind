"""Local bilingual concept notes. Only match explicit prompts, never a stem by keyword."""
import re
import unicodedata


# chapter, lesson segment, terms, English, Bangla
NOTES = [
    (2, "ত্বরণ ও মন্দন", "acceleration|ত্বরণ",
     "Acceleration is the rate of change of velocity with time. Average acceleration is (v − u)/Δt in m/s². Changing direction also changes velocity, even at constant speed.",
     "সময়ের সঙ্গে বেগের পরিবর্তনের হারকে ত্বরণ বলে। গড় ত্বরণ (v − u)/Δt, একক m/s²। দ্রুতি স্থির থাকলেও দিক বদলালে বেগ বদলায়, তাই ত্বরণ হয়।"),
    (2, "গড় দ্রুতি ও গড় বেগ", "velocity|বেগ",
     "Velocity is the rate of change of displacement. It has direction because displacement has direction. For example, 5 m/s east and 5 m/s west are different velocities.",
     "সময়ের সঙ্গে সরণের পরিবর্তনের হারকে বেগ বলে। সরণের দিক আছে বলে বেগেরও দিক আছে। পূর্বে ৫ m/s ও পশ্চিমে ৫ m/s দুটি ভিন্ন বেগ।"),
    (2, "গড় দ্রুতি ও গড় বেগ", "speed|দ্রুতি",
     "Speed is the distance travelled per unit time. It has magnitude only. Walking 12 m in 4 s gives an average speed of 3 m/s.",
     "একক সময়ে অতিক্রান্ত দূরত্বকে দ্রুতি বলে। এর শুধু মান আছে। ৪ সেকেন্ডে ১২ মিটার হাঁটলে গড় দ্রুতি ৩ m/s।"),
    (2, "দূরত্ব ও সরণ", "displacement|সরণ",
     "Displacement is the directed change from initial to final position. Returning to the starting point gives zero displacement even when the distance travelled is positive.",
     "আদি অবস্থান থেকে শেষ অবস্থান পর্যন্ত নির্দিষ্ট দিকে সরলরৈখিক দূরত্বই সরণ। শুরুর স্থানে ফিরে এলে অতিক্রান্ত দূরত্ব শূন্য না হলেও সরণ শূন্য হয়।"),
    (3, "নিউটনের সূত্রের অঙ্ক", "force|বল",
     "A force is a push or pull that can change motion or shape. For constant mass, the net force is F = ma. Its SI unit is the newton (N).",
     "যে ধাক্কা বা টান কোনো বস্তুর গতির অবস্থা বা আকৃতি বদলাতে পারে তাকে বল বলে। ভর স্থির থাকলে লব্ধি বল F = ma। এর একক নিউটন (N)।"),
    (3, "নিউটনের সূত্রের অঙ্ক", "inertia|জড়তা|জড়তা",
     "Inertia is the tendency to retain rest or uniform straight-line motion. When a bus brakes, the feet slow with the floor while the upper body tends to keep moving forward.",
     "স্থির অবস্থা বা সরলরেখায় সমবেগে চলার অবস্থা বজায় রাখার প্রবণতাই জড়তা। বাস হঠাৎ থামলে মেঝের সঙ্গে পা থামে, কিন্তু দেহের ওপরের অংশ সামনে চলতে চায়।"),
    (3, "ভরবেগের নিত্যতা", "momentum|ভরবেগ",
     "Momentum is the product of mass and velocity, p = mv. Mass is a scalar, so momentum points in the direction of velocity. Its unit is kg·m/s.",
     "ভর ও বেগের গুণফলকে ভরবেগ বলে, p = mv। ভর স্কেলার বলে ভরবেগের দিক বেগের দিকেই হয়। একক kg·m/s।"),
    (11, "ওহমের সূত্র", "ohm['’]?s law|ওহমের সূত্র|ওমের সূত্র",
     "At constant temperature and other physical conditions, current through an ohmic conductor is proportional to the voltage across it. Thus V/I = R is constant. Doubling voltage doubles current.",
     "তাপমাত্রা ও অন্যান্য ভৌত অবস্থা অপরিবর্তিত থাকলে ওহমীয় পরিবাহীর দুই প্রান্তের বিভব পার্থক্যের সমানুপাতিক হয় তড়িৎ প্রবাহ। তাই V/I = R ধ্রুব। বিভব পার্থক্য দ্বিগুণ হলে প্রবাহও দ্বিগুণ হয়।"),
    (11, "বৈদ্যুতিক রোধ", "(?:electrical )?resistance|রোধ|বৈদ্যুতিক রোধ",
     "Resistance measures opposition to electric current. R = V/I, in ohms (Ω). At the same voltage, twice the resistance gives half the current.",
     "তড়িৎ প্রবাহে পরিবাহীর বাধার পরিমাপকে রোধ বলে। R = V/I, একক ওহম (Ω)। একই বিভব পার্থক্যে রোধ দ্বিগুণ হলে প্রবাহ অর্ধেক হয়।"),
    (11, "তড়িৎ প্রবাহ", "(?:electric )?current|তড়িৎ প্রবাহ|তড়িৎপ্রবাহ",
     "Electric current is the rate of flow of charge through a cross-section. A flow of 1 coulomb per second is 1 ampere.",
     "পরিবাহীর কোনো প্রস্থচ্ছেদ দিয়ে একক সময়ে যে পরিমাণ আধান যায় তাকে তড়িৎ প্রবাহ বলে। প্রতি সেকেন্ডে ১ কুলম্ব আধান গেলে প্রবাহ ১ অ্যাম্পিয়ার।"),
    (6, "মোলের ধারণা", "mole|মোল",
     "One mole contains exactly 6.02214076 × 10²³ specified entities. One mole of O₂ contains that many molecules and twice as many oxygen atoms.",
     "এক মোল পদার্থে ঠিক ৬.০২২১৪০৭৬ × ১০²³টি নির্দিষ্ট কণা থাকে। এক মোল O₂-তে এতগুলো অণু এবং তার দ্বিগুণ অক্সিজেন পরমাণু থাকে।"),
    (7, "জারণ-বিজারণ", "oxidation|জারণ|reduction|বিজারণ|redox(?: reaction)?|জারণ-বিজারণ",
     "Oxidation raises the oxidation number and reduction lowers it. In Zn + Cu²⁺ → Zn²⁺ + Cu, Zn loses two electrons (oxidation) and Cu²⁺ gains them (reduction). The electrons lost must be accounted for, so both changes occur together.",
     "জারণে জারণ সংখ্যা বাড়ে আর বিজারণে কমে। Zn + Cu²⁺ → Zn²⁺ + Cu বিক্রিয়ায় Zn দুটি ইলেকট্রন হারায় (জারণ) এবং Cu²⁺ সেই দুটি গ্রহণ করে (বিজারণ)। ত্যাগ করা ইলেকট্রন অন্য কণা গ্রহণ করে বলেই দুটি প্রক্রিয়া একসঙ্গে ঘটে।"),
]


def concept(text, lang):
    q = unicodedata.normalize("NFC", text.lower()).strip(" ?.।!\n")
    q = re.sub(r"^(?:what is|define|explain|describe|state|what do you mean by) (?:an? |the )?", "", q)
    q = re.sub(r"(?:টি)? (?:কী|কি|কাকে বলে|বলতে কী বোঝায়|ব্যাখ্যা করো?|বিবৃত করো?|লেখো?|লিখো?)$", "", q)
    if re.fullmatch(r"why (?:do|does) (?:a )?passengers? (?:fall|lean|move) forward when (?:a|the) bus (?:suddenly stops|stops suddenly)|বাস হঠাৎ থামলে যাত্রীরা সামনে(?:র দিকে)? (?:ঝুঁকে পড়ে কেন|কেন ঝুঁকে পড়ে)", q):
        q = "inertia"
    if re.fullmatch(r"(?:differentiate|distinguish) between speed and velocity|(?:what is the )?difference between speed and velocity|দ্রুতি ও বেগের পার্থক্য(?: লিখ| লেখ| কী)?", q):
        return dict(subject="physics", lesson_topic="গড় দ্রুতি ও গড় বেগ", lesson_chapter=2,
                    answer=("গড় দ্রুতি মোট দূরত্বকে মোট সময় দিয়ে ভাগ করলে পাওয়া যায়। গড় বেগ হলো সরণ ভাগ মোট সময়। এক চক্কর দিয়ে শুরুর স্থানে ফিরলে সরণ শূন্য, তাই গড় বেগ শূন্য হলেও গড় দ্রুতি ধনাত্মক।" if lang == "bn" else
                            "Average speed is total distance divided by elapsed time. Average velocity uses displacement instead. After one complete lap, displacement is zero, so average velocity is zero even though average speed is positive."))
    if re.fullmatch(r"why (?:do|does) oxidation and reduction (?:always )?(?:occur|take place) (?:together|simultaneously)|জারণ (?:ও|এবং) বিজারণ (?:একসাথে|একসঙ্গে|একই সাথে) (?:কেন ঘটে|ঘটে কেন)", q):
        q = "redox"
    if re.fullmatch(r"why is (?:velocity|momentum) a vector(?: quantity)?|(?:বেগ|ভরবেগ) (?:কেন ভেক্টর রাশি|ভেক্টর রাশি কেন)", q):
        q = q.removeprefix("why is ").split()[0]
    for chapter, label, terms, en, bn in NOTES:
        if re.fullmatch(terms, q):
            return dict(subject="chemistry" if chapter in (6, 7) else "physics",
                        lesson_topic=label, lesson_chapter=chapter, answer=bn if lang == "bn" else en)


def extract(passage, question):
    """Prefer complete, relevant sentences over page headers and broken OCR."""
    from .search import _terms
    terms = {w.lower() for w in _terms(question) if len(w) >= 2}
    lines = re.split(r"(?<=[।!?])\s*|(?<=\.)\s+", passage.strip())
    def score(line):
        return sum(len(w) for w in terms if w in line.lower())
    good = [i for i, line in enumerate(lines) if 16 <= len(line) <= 350 and
            line.endswith(("।", ".", "!", "?")) and not line.endswith("?") and "�" not in line]
    if good:
        i = max(good, key=lambda j: score(lines[j]))
        if score(lines[i]):
            return " ".join(lines[j] for j in (i, i+1) if j in good and
                            (j == i or score(lines[j]) or re.match(r"তাই|কারণ|অর্থাৎ|এজন্য|Thus|Hence|Therefore|For example", lines[j])))
