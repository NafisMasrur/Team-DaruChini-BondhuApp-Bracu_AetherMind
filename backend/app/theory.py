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

# Math definitions and formulas (সংজ্ঞা ও সূত্র), Class 9-10 chapters.
MATH_NOTES = [
    (2, "সেট", "set|সেট",
     "A set is a well-defined collection of distinct objects. Example: A = {1, 2, 3}. The objects are called elements; 2 ∈ A means 2 is an element of A.",
     "সুসংজ্ঞায়িত ও স্বতন্ত্র বস্তুর সংগ্রহকে সেট বলে। যেমন A = {1, 2, 3}। বস্তুগুলোকে উপাদান বলে; 2 ∈ A মানে 2 সেট A-এর উপাদান।"),
    (2, "ফাংশন", "function|ফাংশন",
     "A function is a relation where every input has exactly one output. For f(x) = 2x − 3, f(5) = 7.",
     "যে অন্বয়ে প্রতিটি ইনপুটের জন্য ঠিক একটি আউটপুট থাকে তাকে ফাংশন বলে। f(x) = 2x − 3 হলে f(5) = 7।"),
    (1, "মূলদ ও অমূলদ সংখ্যা", "rational number|মূলদ সংখ্যা",
     "A rational number can be written as p/q with integers p, q and q ≠ 0, e.g. 3/4, −2, 0.75.",
     "যে সংখ্যাকে p/q আকারে লেখা যায় (p, q পূর্ণসংখ্যা, q ≠ 0) তাকে মূলদ সংখ্যা বলে। যেমন 3/4, −2, 0.75।"),
    (1, "মূলদ ও অমূলদ সংখ্যা", "irrational number|অমূলদ সংখ্যা",
     "An irrational number cannot be written as p/q; its decimal never ends and never repeats, e.g. √2, π.",
     "যে সংখ্যাকে p/q আকারে লেখা যায় না এবং যার দশমিক রূপ শেষও হয় না, পুনরাবৃত্তিও হয় না, তাকে অমূলদ সংখ্যা বলে। যেমন √2, π।"),
    (4, "লগারিদম", "logarithm|লগারিদম|log",
     "logₐN = x means aˣ = N (a > 0, a ≠ 1). Rules: log(MN) = log M + log N, log(M/N) = log M − log N, log(Mʳ) = r·log M.",
     "logₐN = x মানে aˣ = N (a > 0, a ≠ 1)। সূত্র: log(MN) = log M + log N, log(M/N) = log M − log N, log(Mʳ) = r·log M।"),
    (13, "সমান্তর ধারা", "arithmetic series|arithmetic progression|সমান্তর ধারা",
     "In an arithmetic series consecutive terms differ by a constant d. nth term = a + (n−1)d; sum Sₙ = n/2 × {2a + (n−1)d}.",
     "যে ধারায় পরপর দুই পদের অন্তর ধ্রুব (d) তাকে সমান্তর ধারা বলে। n-তম পদ = a + (n−1)d; সমষ্টি Sₙ = n/2 × {2a + (n−1)d}।"),
    (13, "গুণোত্তর ধারা", "geometric series|geometric progression|গুণোত্তর ধারা",
     "In a geometric series consecutive terms have a constant ratio r. nth term = arⁿ⁻¹; sum Sₙ = a(rⁿ − 1)/(r − 1) for r ≠ 1.",
     "যে ধারায় পরপর দুই পদের অনুপাত ধ্রুব (r) তাকে গুণোত্তর ধারা বলে। n-তম পদ = arⁿ⁻¹; সমষ্টি Sₙ = a(rⁿ − 1)/(r − 1), r ≠ 1।"),
    (9, "ত্রিকোণমিতিক অনুপাত", "trigonometric ratio|ত্রিকোণমিতিক অনুপাত|sin|cos|tan",
     "For an acute angle θ in a right triangle: sinθ = opposite/hypotenuse, cosθ = adjacent/hypotenuse, tanθ = opposite/adjacent. Also sin²θ + cos²θ = 1.",
     "সমকোণী ত্রিভুজে সূক্ষ্মকোণ θ-এর জন্য sinθ = বিপরীত বাহু/অতিভুজ, cosθ = সন্নিহিত বাহু/অতিভুজ, tanθ = বিপরীত বাহু/সন্নিহিত বাহু। আর sin²θ + cos²θ = 1।"),
    (14, "সদৃশ ত্রিভুজ", "similar triangles?|সদৃশ ত্রিভুজ",
     "Similar triangles have equal matching angles and proportional matching sides. The ratio of their areas is the square of the ratio of matching sides.",
     "যে দুই ত্রিভুজের অনুরূপ কোণগুলো সমান ও অনুরূপ বাহুগুলো সমানুপাতিক, তারা সদৃশ। ক্ষেত্রফলের অনুপাত = অনুরূপ বাহুর অনুপাতের বর্গ।"),
    (8, "বৃত্তের জ্যা ও স্পর্শক", "chord|জ্যা",
     "A chord joins two points on a circle. The perpendicular from the centre to a chord bisects the chord.",
     "বৃত্তের পরিধির দুইটি বিন্দুর সংযোজক রেখাংশকে জ্যা বলে। কেন্দ্র থেকে জ্যার উপর অঙ্কিত লম্ব জ্যাকে সমদ্বিখণ্ডিত করে।"),
    (8, "বৃত্তের জ্যা ও স্পর্শক", "tangent|স্পর্শক",
     "A tangent touches a circle at exactly one point, and the radius to that point is perpendicular to the tangent.",
     "যে সরলরেখা বৃত্তকে ঠিক একটি বিন্দুতে স্পর্শ করে তাকে স্পর্শক বলে। স্পর্শবিন্দুগামী ব্যাসার্ধ স্পর্শকের উপর লম্ব।"),
    (17, "গড়, মধ্যক ও প্রচুরক", "mean|গড়",
     "Mean = sum of values ÷ number of values.",
     "গড় = মানগুলোর সমষ্টি ÷ মানের সংখ্যা।"),
    (17, "গড়, মধ্যক ও প্রচুরক", "median|মধ্যক",
     "The median is the middle value when data are arranged in order; for an even count it is the average of the two middle values.",
     "উপাত্ত সাজানোর পর মাঝখানের মানকে মধ্যক বলে; জোড় সংখ্যক মান থাকলে মাঝের দুইটির গড়ই মধ্যক।"),
    (17, "গড়, মধ্যক ও প্রচুরক", "mode|প্রচুরক",
     "The mode is the value that occurs most frequently.",
     "যে মানটি সবচেয়ে বেশিবার আসে তাকে প্রচুরক বলে।"),
    (17, "সম্ভাবনা", "probability|সম্ভাবনা",
     "Probability = favourable outcomes ÷ total outcomes. It always lies between 0 and 1.",
     "সম্ভাবনা = অনুকূল ফলাফলের সংখ্যা ÷ মোট ফলাফলের সংখ্যা। এর মান সবসময় 0 থেকে 1-এর মধ্যে থাকে।"),
    (16, "পরিমিতির সূত্র", "area of a triangle|ত্রিভুজের ক্ষেত্রফলে?র?",
     "Area of a triangle = ½ × base × height. With three sides a, b, c use Heron: s = (a+b+c)/2, area = √{s(s−a)(s−b)(s−c)}.",
     "ত্রিভুজের ক্ষেত্রফল = ½ × ভূমি × উচ্চতা। তিন বাহু a, b, c জানা থাকলে হেরনের সূত্র: s = (a+b+c)/2, ক্ষেত্রফল = √{s(s−a)(s−b)(s−c)}।"),
    (16, "পরিমিতির সূত্র", "area of a circle|বৃত্তের ক্ষেত্রফলে?র?",
     "Area of a circle = πr²; circumference = 2πr, where r is the radius.",
     "বৃত্তের ক্ষেত্রফল = πr²; পরিধি = 2πr, যেখানে r ব্যাসার্ধ।"),
    (16, "পরিমিতির সূত্র", "area of a rectangle|আয়তক্ষেত্রের ক্ষেত্রফলে?র?",
     "Area of a rectangle = length × width; perimeter = 2(length + width); diagonal = √(length² + width²).",
     "আয়তক্ষেত্রের ক্ষেত্রফল = দৈর্ঘ্য × প্রস্থ; পরিসীমা = 2(দৈর্ঘ্য + প্রস্থ); কর্ণ = √(দৈর্ঘ্য² + প্রস্থ²)।"),
    (16, "পরিমিতির সূত্র", "volume of a cylinder|বেলনের আয়তনে?র?",
     "Volume of a cylinder = πr²h; total surface area = 2πr(r + h).",
     "বেলনের আয়তন = πr²h; সমগ্রতলের ক্ষেত্রফল = 2πr(r + h)।"),
    (16, "পরিমিতির সূত্র", "volume of a sphere|গোলকের আয়তনে?র?",
     "Volume of a sphere = (4/3)πr³; surface area = 4πr².",
     "গোলকের আয়তন = (4/3)πr³; পৃষ্ঠের ক্ষেত্রফল = 4πr²।"),
    (6, "পিথাগোরাসের উপপাদ্য", "pythagoras|পিথাগোরাস",
     "In a right triangle, hypotenuse² = base² + perpendicular².",
     "সমকোণী ত্রিভুজে অতিভুজ² = ভূমি² + লম্ব²।"),
    (5, "দ্বিঘাত সমীকরণের সূত্র", "quadratic formula|দ্বিঘাত সমীকরণ",
     "For ax² + bx + c = 0, x = {−b ± √(b² − 4ac)} / 2a.",
     "ax² + bx + c = 0 হলে x = {−b ± √(b² − 4ac)} / 2a।"),
]


def concept(text, lang):
    q = unicodedata.normalize("NFC", text.lower()).strip(" ()[]{}?.।!\n")
    q = re.sub(r"^(?:what is|define|explain|describe|state|what do you mean by) (?:an? |the )?", "", q)
    q = re.sub(r"^(?:the )?formula (?:for|of) (?:an? |the )?", "", q)
    q = re.sub(r"(?:এর|র)?\s*সূত্র(?:টি)?\s*(?:কী|কি)?$", "", q).strip()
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
    # Bare "X কী?" goes to the book passage (with page citation); math notes answer
    # explicit definition/formula asks: কাকে বলে, সংজ্ঞা, সূত্র, define, what is.
    explicit = bool(re.search(r"কাকে বলে|সংজ্ঞা|সূত্র|define|formula|what is|what are", text.lower()))
    for chapter, label, terms, en, bn in (MATH_NOTES if explicit else []):
        if re.fullmatch(terms, q):
            return dict(subject="math", lesson_topic=label, lesson_chapter=chapter,
                        answer=bn if lang == "bn" else en)
    for chapter, label, terms, en, bn in NOTES:
        if re.fullmatch(terms, q):
            return dict(subject="chemistry" if chapter in (6, 7) else "physics",
                        lesson_topic=label, lesson_chapter=chapter, answer=bn if lang == "bn" else en)


def extract(passage, question):
    """Prefer complete, relevant sentences over page headers and broken OCR (supports cross-language terms)."""
    from .search import expand_terms_for_highlight
    terms = {w.lower() for w in expand_terms_for_highlight(question) if len(w) >= 2}
    lines = re.split(r'(?<=[।!?]["”’\'»)])\s+|(?<=[।!?])\s+|(?<=\.["”’\'»)])\s+|(?<=\.)\s+', passage.strip())
    def score(line):
        low = line.lower()
        return sum(len(w) for w in terms if w in low)
    good = [
        idx for idx, line in enumerate(lines)
        if 16 <= len(line) <= 500
        and line.rstrip('”"\'’»)]').endswith(("।", ".", "!"))
        and "\ufffd" not in line
    ]
    if good:
        idx = max(good, key=lambda j: score(lines[j]))
        if score(lines[idx]):
            picked = [idx]
            for j in (idx + 1, idx + 2):
                if j in good and not re.match(r"^\s*(?:\([কখগঘঙচa-d]\)|[কখগঘঙচ]\.|[১-৯\d]+[।.)])", lines[j]) and (
                    score(lines[j])
                    or lines[j].lstrip().startswith(("“", '"', "‘"))
                    or re.match(r"তাই|কারণ|অর্থাৎ|এজন্য|সুতরাং|একে|এটি|কোনো|এমন|অন্য কথায়|Thus|Hence|Therefore|For example", lines[j])
                ):
                    picked.append(j)
                else:
                    break
            return " ".join(lines[j] for j in picked)
