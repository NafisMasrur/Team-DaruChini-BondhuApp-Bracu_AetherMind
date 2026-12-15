"""Bangladeshi HSC Textbooks Catalog (Class 11-12, 1st & 2nd Papers) and DB syllabus seeder.

Built directly from the 6 Bangladeshi HSC textbooks:
- Physics 1st Paper: Dr. Shahjahan Tapan (802 pages)
- Physics 2nd Paper: Dr. Amir Hossain Khan & Prof. Md. Ishak (1048 pages)
- Chemistry 1st Paper: Prof. Hazari & Nag (262 pages)
- Chemistry 2nd Paper: Prof. Hazari & Nag (605 pages)
- Higher Math 1st Paper: Ketab Uddin & Ruponti Prakashani (864 pages, Ch 1-10 indexed)
- Higher Math 2nd Paper: Ketab Uddin & Ruponti Prakashani (768 pages, Ch 1-10 indexed)
"""
from sqlalchemy import select

from .models import NctbChunk

HSC_BOOKS = {
    ("physics", 1): {
        "book_bn": "HSC পদার্থবিজ্ঞান ১ম পত্র (ড. শাহজাহান তপন)",
        "book_en": "HSC Physics 1st Paper (Dr. Shahjahan Tapan)",
        "authors": "Dr. Shahjahan Tapan",
    },
    ("physics", 2): {
        "book_bn": "HSC পদার্থবিজ্ঞান ২য় পত্র (ড. আমির হোসেন খান ও মো. ইসহাক)",
        "book_en": "HSC Physics 2nd Paper (Dr. Amir Hossain Khan & Md. Ishak)",
        "authors": "Dr. Amir Hossain Khan, Md. Ishak (Ishak Sir)",
    },
    ("chemistry", 1): {
        "book_bn": "HSC রসায়ন ১ম পত্র (প্রফেসর হাজারী ও নাগ)",
        "book_en": "HSC Chemistry 1st Paper (Prof. Hazari & Nag)",
        "authors": "Prof. Haradhan Hazari, Prof. Saroj Kanti Singha Hazari & Nag",
    },
    ("chemistry", 2): {
        "book_bn": "HSC রসায়ন ২য় পত্র (প্রফেসর হাজারী ও নাগ)",
        "book_en": "HSC Chemistry 2nd Paper (Prof. Hazari & Nag)",
        "authors": "Prof. Haradhan Hazari, Prof. Saroj Kanti Singha Hazari & Nag",
    },
    ("higher_math", 1): {
        "book_bn": "HSC উচ্চতর গণিত ১ম পত্র (কেতাব উদ্দীন ও রূপন্তী প্রকাশনী)",
        "book_en": "HSC Higher Math 1st Paper (Ketab Uddin & Ruponti Prakashani)",
        "authors": "Md. Ketab Uddin, Ruponti Prakashani, S.U. Ahmed",
    },
    ("higher_math", 2): {
        "book_bn": "HSC উচ্চতর গণিত ২য় পত্র (কেতাব উদ্দীন ও রূপন্তী প্রকাশনী)",
        "book_en": "HSC Higher Math 2nd Paper (Ketab Uddin & Ruponti Prakashani)",
        "authors": "Md. Ketab Uddin, Ruponti Prakashani, S.U. Ahmed",
    },
}

# (subject, paper, chapter_no, ch_bn, ch_en, page, text, keywords)
HSC_CHAPTERS = [
    # Physics 1st Paper (Tapan Sir)
    ("physics", 1, 1, "ভৌতজগৎ ও পরিমাপ", "Physical World & Measurement", 1, "ভৌতজগতের প্রকৃতি, পরিমাপের মূলনীতি, মৌলিক ও লব্ধ রাশি এবং মাত্রা", "measurement error dimension"),
    ("physics", 1, 2, "ভেক্টর", "Vectors", 55, "ডট গুণন A·B = AxBx + AyBy + AzBz, ক্রস গুণন |A×B| ও মধ্যবর্তী কোণ cosθ = (A·B)/(|A||B|)", "vector dot cross angle magnitude"),
    ("physics", 1, 3, "গতিবিদ্যা", "Dynamics", 130, "প্রাসের পাল্লা R = u²sin(2θ)/g, সর্বোচ্চ উচ্চতা H = u²sin²(θ)/(2g), বিচরণকাল T = 2u sinθ/g", "projectile range height time of flight"),
    ("physics", 1, 4, "নিউটনীয় বলবিদ্যা", "Newtonian Mechanics", 240, "নিউটনের গতিসূত্র, রৈখিক ভরবেগের নিত্যতা, কৌণিক ভরবেগ ও জড়তার ভ্রামক", "newton momentum torque"),
    ("physics", 1, 5, "কাজ, শক্তি ও ক্ষমতা", "Work, Energy & Power", 351, "অভিকর্ষ বলের বিপরীতে কাজ, গতিশক্তি, বিভবশক্তি ও যান্ত্রিক শক্তির নিত্যতা", "work energy power"),
    ("physics", 1, 7, "পদার্থের গাঠনিক ধর্ম", "Structural Properties of Matter", 480, "হুকের সূত্র, ইয়ং-এর স্থিতিস্থাপক গুণাঙ্ক, সান্দ্রতা ও পৃষ্ঠটান", "young modulus elasticity viscosity"),
    ("physics", 1, 8, "পর্যাবৃত্ত গতি", "Periodic Motion", 562, "সরল দোলকের দোলনকাল T = 2π√(L/g), স্প্রিং T = 2π√(m/k), কৌণিক কম্পাঙ্ক ω = 2πf", "shm pendulum spring time period"),
    # Physics 2nd Paper (Amir & Ishak Sir)
    ("physics", 2, 1, "তাপগতিবিদ্যা", "Thermodynamics", 1, "কার্নো ইঞ্জিনের দক্ষতা η = (1 − T₂/T₁) × 100%, তাপগতিবিদ্যার প্রথম ও দ্বিতীয় সূত্র", "carnot efficiency thermodynamics kelvin"),
    ("physics", 2, 2, "স্থির তড়িৎ", "Static Electricity", 110, "কুলম্বের সূত্র, তড়িৎ ক্ষেত্র ও বিভব, ধারক ও ধারকত্ব", "coulomb capacitor potential"),
    ("physics", 2, 3, "চল তড়িৎ", "Current Electricity", 220, "ওহমের সূত্র, কার্শফের জংশন ও লুপ সূত্র, হুইটস্টোন ব্রিজ", "kirchhoff ohm wheatstone"),
    ("physics", 2, 8, "আধুনিক পদার্থবিজ্ঞানের সূচনা", "Modern Physics", 680, "ভর-শক্তি সমীকরণ E = mc², কাল দীর্ঘায়ন t = t₀ / √(1 − v²/c²), ফটোতড়িৎ ক্রিয়া", "relativity einstein time dilation energy"),
    ("physics", 2, 9, "পরমাণুর মডেল ও নিউক্লিয়ার পদার্থবিজ্ঞান", "Atomic & Nuclear Physics", 780, "তেজস্ক্রিয় ক্ষয় ও অর্ধায়ু N = N₀(1/2)^(t/T₁/₂)", "half life radioactive decay"),
    # Chemistry 1st Paper (Hazari & Nag)
    ("chemistry", 1, 1, "ল্যাবরেটরির নিরাপদ ব্যবহার", "Safe Use of Laboratory", 1, "ল্যাবরেটরির নিরাপদ ব্যবহার, গ্লাস সামগ্রী ধৌতকরণ, সেমিমাইক্রো বিশ্লেষণ", "laboratory safety glass apparatus"),
    ("chemistry", 1, 3, "মৌলের পর্যায়বৃত্ত ধর্ম ও রাসায়নিক বন্ধন", "Periodic Properties & Chemical Bonding", 110, "সংকরায়ণ (sp, sp², sp³, sp³d, sp³d²), অণুর আকৃতি ও বন্ধন কোণ", "hybridization bond angle shape vsepr"),
    ("chemistry", 1, 4, "রাসায়নিক পরিবর্তন", "Chemical Changes", 170, "pH = −log[H⁺], pOH = −log[OH⁻], Kp = Kc(RT)^Δn", "ph poh kp kc equilibrium"),
    # Chemistry 2nd Paper (Hazari & Nag)
    ("chemistry", 2, 1, "পরিবেশ রসায়ন", "Environmental Chemistry", 1, "আদর্শ গ্যাস সমীকরণ PV = (w/M)RT, বয়েল ও চার্লসের সূত্র, বায়ুমণ্ডলের স্তর", "ideal gas molar mass boyle charles"),
    ("chemistry", 2, 2, "জৈব রসায়ন", "Organic Chemistry", 120, "জৈব যৌগের নামকরণ (IUPAC), সমানুতা ও কার্যকরী মূলক", "organic iupac isomerism functional group"),
    ("chemistry", 2, 4, "তড়িৎ রসায়ন", "Electrochemistry", 420, "ফ্যারাডের প্রথম সূত্র W = MIt/(nF), F = 96500 C/mol", "faraday electrolysis electrochemistry"),
    # Higher Math 1st Paper (Ketab Uddin & Ruponti — exact PDF TOC start pages)
    ("higher_math", 1, 1, "ম্যাট্রিক্স ও নির্ণায়ক", "Matrices & Determinants", 5, "2×2 ও 3×3 নির্ণায়ক det(A) = ad − bc ও বিপরীত ম্যাট্রিক্স A⁻¹", "matrix determinant inverse"),
    ("higher_math", 1, 2, "ভেক্টর", "Vectors", 95, "ভেক্টর যোগ, ডট ও ক্রস গুণন", "vector dot cross"),
    ("higher_math", 1, 3, "সরলরেখা", "Straight Lines", 135, "দুই বিন্দুর দূরত্ব, ঢাল m = (y₂−y₁)/(x₂−x₁), লম্ব দূরত্ব |ax₀+by₀+c|/√(a²+b²)", "straight line slope distance perpendicular"),
    ("higher_math", 1, 4, "বৃত্ত", "Circles", 257, "বৃত্তের সমীকরণ (x−h)² + (y−k)² = r², স্পর্শক ও জ্যা", "circle tangent chord"),
    ("higher_math", 1, 5, "বিন্যাস ও সমাবেশ", "Permutations & Combinations", 341, "বিন্যাস nPr = n!/(n−r)! ও সমাবেশ nCr = n!/(r!(n−r)!)", "permutation combination npr ncr"),
    ("higher_math", 1, 6, "ত্রিকোণমিতিক অনুপাত", "Trigonometric Ratios", 373, "ত্রিকোণমিতিক অভেদ ও কোণের পরিমাপ", "trigonometric ratios"),
    ("higher_math", 1, 7, "সংযুক্ত কোণের ত্রিকোণমিতিক অনুপাত", "Trigonometry of Compound Angles", 411, "sin(A±B), cos(A±B), tan(A±B) সূত্রাবলি", "compound angles sin cos tan"),
    ("higher_math", 1, 8, "ফাংশন ও ফাংশনের লেখচিত্র", "Functions & Graphs", 501, "ডোমেন, রেঞ্জ, বিপরীত ফাংশন ও লেখচিত্র", "function domain range graph"),
    ("higher_math", 1, 9, "অন্তরীকরণ", "Differentiation", 575, "d/dx(xⁿ) = n·xⁿ⁻¹ ও বহুপদী ফাংশনের অন্তরক সহগ", "derivative differentiation calculus"),
    ("higher_math", 1, 10, "যোগজীকরণ", "Integration", 697, "∫xⁿ dx = xⁿ⁺¹/(n+1) + C ও নির্দিষ্ট যোগজ", "integral integration calculus"),
    # Higher Math 2nd Paper (Ketab Uddin & Ruponti — exact PDF TOC start pages)
    ("higher_math", 2, 1, "বাস্তব সংখ্যা ও অসমতা", "Real Numbers & Inequalities", 5, "পরমমান ও অসমতা সমাধান", "real numbers inequality modulus"),
    ("higher_math", 2, 2, "যোগাশ্রয়ী প্রোগ্রাম", "Linear Programming", 43, "অভীষ্ট ফাংশন Z = ax + by এবং সম্ভাব্য ক্ষেত্র (Feasible Region)", "linear programming feasible region"),
    ("higher_math", 2, 3, "জটিল সংখ্যা", "Complex Numbers", 97, "জটিল সংখ্যা z = a + bi-এর মডুলাস |z| = √(a²+b²) ও আর্গুমেন্ট θ = tan⁻¹(b/a)", "complex number modulus argument"),
    ("higher_math", 2, 4, "বহুপদী ও বহুপদী সমীকরণ", "Polynomials & Polynomial Equations", 159, "দ্বিঘাত সমীকরণের মূল ও সহগের সম্পর্ক", "polynomial quadratic roots"),
    ("higher_math", 2, 5, "দ্বিপদী বিস্তৃতি", "Binomial Expansion", 245, "(a + x)ⁿ এর বিস্তৃতি ও সাধারণ পদ", "binomial expansion"),
    ("higher_math", 2, 6, "কনিক", "Conics", 301, "পরাবৃত্ত, উপবৃত্ত ও অধিবৃত্তের প্রমিত সমীকরণ", "conics parabola ellipse hyperbola"),
    ("higher_math", 2, 7, "বিপরীত ত্রিকোণমিতিক ফাংশন ও ত্রিকোণমিতিক সমীকরণ", "Inverse Trig & Trig Equations", 423, "sin⁻¹x, cos⁻¹x, tan⁻¹x ও সাধারণ সমাধান", "inverse trigonometry equation"),
    ("higher_math", 2, 8, "স্থিতিবিদ্যা", "Statics", 511, "বলের সামন্তরিক সূত্র, লব্ধি ও লামির উপপাদ্য", "statics resultant lami"),
    ("higher_math", 2, 9, "সমতলে বস্তুকণার গতি", "Motion in a Plane", 605, "প্রাস, অভিকর্ষের অধীনে গতি ও আপেক্ষিক বেগ", "motion plane projectile"),
    ("higher_math", 2, 10, "বিস্তার পরিমাপ ও সম্ভাবনা", "Measures of Dispersion & Probability", 687, "পরিমিত ব্যবধান, ভেদাঙ্ক ও সম্ভাবনা", "probability variance standard deviation"),
]


def source_info(subject: str, paper: int, chapter_no: int, ch_bn: str, ch_en: str) -> dict:
    b = HSC_BOOKS[(subject, paper)]
    page = next((c[5] for c in HSC_CHAPTERS if c[0] == subject and c[1] == paper and c[2] == chapter_no), None)
    return {
        "id": None,
        "class": "11-12",
        "paper": paper,
        "authors": b["authors"],
        "book": b["book_bn"],
        "book_en": b["book_en"],
        "chapter": f"পত্র {paper} · অধ্যায় {chapter_no}: {ch_bn}",
        "chapter_en": f"Paper {paper} · Chapter {chapter_no}: {ch_en}",
        "chapter_no": chapter_no,
        "page": page,
        "verified": True,
        "excerpt": None,
        "note": f"উৎস: {b['book_bn']} ({b['authors']})",
        "note_en": f"Source: {b['book_en']} ({b['authors']})",
    }


def seed_hsc_chunks(db) -> int:
    """Idempotently add/update HSC syllabus reference chunks into nctb_chunks."""
    added = 0
    for subj, paper, ch_no, ch_bn, ch_en, page, text, kw in HSC_CHAPTERS:
        b = HSC_BOOKS[(subj, paper)]
        db_subj = "math" if subj == "higher_math" else subj
        for lang, book_name, ch_name in [
            ("bn", b["book_bn"], f"পত্র {paper} · {ch_bn}"),
            ("en", b["book_en"], f"Paper {paper} · {ch_en}"),
        ]:
            existing = db.scalar(
                select(NctbChunk).where(
                    NctbChunk.klass == "11-12",
                    NctbChunk.subject == db_subj,
                    NctbChunk.chapter_no == ch_no,
                    NctbChunk.chapter == ch_name,
                    NctbChunk.language == lang,
                )
            )
            if existing:
                existing.book = book_name
                existing.page = page
                continue
            db.add(
                NctbChunk(
                    subject=db_subj,
                    language=lang,
                    book=book_name,
                    klass="11-12",
                    chapter_no=ch_no,
                    chapter=ch_name,
                    chapter_en=f"Paper {paper} · {ch_en}",
                    page=page,
                    text=text,
                    keywords=kw,
                    verified=True,
                    source_type="written",
                )
            )
            added += 1
    db.commit()
    return added
