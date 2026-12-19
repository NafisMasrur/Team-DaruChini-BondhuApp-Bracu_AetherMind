"""Chapter 17: statistics. Raw data, discrete frequency tables and grouped (class interval) tables.

Book rules (NCTB General Math 9-10, chapter 17, examples 8-15):
  * grouped median = L + (n/2 − Fc) × h / fm, L = the median class's lower LIMIT as printed (48 for 48-53), Fc = the
    cumulative frequency before it, fm = its frequency, h = class width. The median class is the one that holds the
    (n/2)-th term, i.e. the first class whose cumulative frequency reaches n/2 (example 12).
  * grouped mode = L + f1/(f1 + f2) × h with f1 = fm − f(before), f2 = fm − f(after); a missing neighbour counts 0
    (examples 14, 15).
  * grouped mean: the short-cut method, assumed mean a and step deviation u = (x − a)/h; mean = a + Σfu/n × h.
Range, mean deviation, variance, standard deviation and quartiles are beyond the SSC General Math book; they are worked
with the usual definitions (variance and SD divide by n), and the steps say so.
"""
import math
import re
from statistics import multimode

from .base import Result, Solver, Step, bn, has, register
from ..textutil import to_ascii_digits

KEYS = {
    "mean": ("mean", "গড়", "গড়", "average", "avg", "gor", "gaanitik", "গাণিতিক গড়"),
    "median": ("median", "মধ্যক", "moddhok", "modhok", "moddhoko", "medium"),
    "mode": ("mode", "প্রচুরক", "prochurok", "prachurak", "procurok"),
    "range": ("range", "পরিসর", "porisor"),
    "mean_deviation": ("mean deviation", "গড় ব্যবধান", "গড় ব্যবধান", "গড় বিচ্যুতি", "গড় বিচ্যুতি"),
    "variance": ("variance", "ভেদাঙ্ক", "vedanko", "bhedanko"),
    "sd": ("standard deviation", "std dev", "s.d", "পরিমিত ব্যবধান", "আদর্শ বিচ্যুতি", "পরিমিত বিচ্যুতি", "porimito"),
    "quartile": ("quartile", "চতুর্থক", "choturthok", "q1", "q3"),
    "cumulative": ("cumulative", "ক্রমযোজিত", "cf "),
    "median_class": ("median class", "median-class", "মধ্যক শ্রেণি"),
    "modal_class": ("modal class", "mode class", "mode-class", "প্রচুরক শ্রেণি"),
    "midpoint": ("midpoint", "mid-point", "mid point", "mid-value", "class mark", "মধ্যমান", "মধ্যবিন্দু"),
    "relative": ("relative frequency", "আপেক্ষিক গণসংখ্যা", "আপেক্ষিক"),
    "boundaries": ("continuous class", "indiscrete", "class boundar", "অবিচ্ছিন্ন শ্রেণি", "প্রকৃত সীমা", "প্রকৃত উচ্চসীমা"),
}
TABLE_WORDS = ("frequency table", "frequency distribution", "গণসংখ্যা নিবেশন", "গণসংখ্যা সারণি", "সারণি তৈরি", "সারণি প্রস্তুত", "tally", "ট্যালি",
               "class interval", "class width", "শ্রেণি ব্যবধান", "শ্রেণিব্যবধান", "শ্রেণিব্যাপ্তি", "শ্রেণি ব্যাপ্তি", "relative frequency",
               "আপেক্ষিক গণসংখ্যা", "make a table", "tabulate")
WIDTH = r"(?:class\s*interval|class\s*width|শ্রেণি\s*ব্যবধান|শ্রেণিব্যবধান|শ্রেণি\s*ব্যাপ্তি|শ্রেণিব্যাপ্তি|width)\D{0,14}?(\d+(?:\.\d+)?)"
DATA_WORDS = ("data", "উপাত্ত", "উপান্ত", "statistics", "পরিসংখ্যান", "frequency", "গণসংখ্যা", "gonosonkha")
ORDER = ["mean", "median", "mode", "range", "mean_deviation", "variance", "sd", "quartile", "cumulative",
         "median_class", "modal_class", "midpoint", "relative", "boundaries"]
FREQ = (r"(?:গণসংখ্যা|ঘটন\s*সংখ্যা|frequency|frequencies|freq\b|(?<![a-z])f(?![a-z0-9₁₂])\s*[:=]?|শিক্ষার্থীর\s*সংখ্যা|শিক্ষার্থী\s*সংখ্যা|"
        r"ছাত্রছাত্রীর\s*সংখ্যা|number\s+of\s+students|no\.?\s*of\s+students|ভার|গুরুত্ব)")
WEIGHTED = ("weighted", "weight of", "weights", "ভার", "গুরুত্ব", "শিক্ষার্থীর সংখ্যা", "number of students", "পাশের হার", "rate of passing")

# Where each method is worked in the book (Bangla edition page, English edition page).
REF = {
    "table": ("উদাহরণ ১", "৩২৬-৩২৭", "Example 1", "354"),
    "cumulative": ("উদাহরণ ১-২", "৩২৭-৩২৮", "Examples 1-2", "354-355"),
    "polygon": ("উদাহরণ ৩-৫", "৩২৯-৩৩১", "Examples 3-5", "357-359"),
    "ogive": ("উদাহরণ ৬", "৩৩২", "Example 6", "360"),
    "mean": ("উদাহরণ ৭-৮", "৩৩৩-৩৩৫", "Examples 7-8", "361-363"),
    "weighted": ("উদাহরণ ৯", "৩৩৫-৩৩৬", "Example 9", "364"),
    "median_discrete": ("উদাহরণ ১০-১১", "৩৩৬-৩৩৭", "Examples 10-11", "365-366"),
    "median": ("উদাহরণ ১২", "৩৩৮", "Example 12", "366-367"),
    "mode": ("উদাহরণ ১৩-১৫", "৩৩৯-৩৪১", "Examples 13-15", "368-371"),
}


def _ref(key: str) -> Step:
    b1, b2, e1, e2 = REF[key]
    return Step(f"বইয়ে দেখো: সাধারণ গণিত, অধ্যায় ১৭, {b1} (পৃষ্ঠা {b2})", f"In the book: General Math, Chapter 17, {e1} (page {e2}, English version)")


def _wants(text: str) -> list[str]:
    low = text.lower().replace("শ্রেণী", "শ্রেণি")
    out = []
    for w in ORDER:
        hay = low
        if w == "mean":  # 'mean deviation' / 'গড় ব্যবধান' alone is not a request for the mean
            for k in KEYS["mean_deviation"]:
                hay = hay.replace(k, " ")
        if w == "median":
            for k in KEYS["median_class"]:
                hay = hay.replace(k, " ")
        if w == "mode":
            for k in KEYS["modal_class"]:
                hay = hay.replace(k, " ")
            hit = re.search(r"\bmode\b", hay) or any(k in hay for k in KEYS["mode"][1:])
        elif w == "sd":
            hit = re.search(r"\bsd\b", hay) or any(k in hay for k in KEYS["sd"])
        else:
            hit = any(k in hay for k in KEYS[w])
        if hit:
            out.append(w)
    if "mean_deviation" in out and re.search(r"মধ্যমা\s*(?:হতে|থেকে)|মধ্যক\s*(?:হতে|থেকে)|(?:from|about)\s*(?:the\s*)?median", low):
        out = [("mean_deviation_median" if x == "mean_deviation" else x) for x in out]
        out = [x for x in out if x != "median"]
    return out


def _norm(text: str) -> str:
    t = to_ascii_digits(text).replace("শ্রেণী", "শ্রেণি").replace("°", " ")
    for a in ("—", "–", "−", "_", "~"):
        t = t.replace(a, "-")
    for a in ("|", "]", "[", "}", "{", "/", ";", "\t"):
        t = t.replace(a, " ")
    t = re.sub(r"(\d)\s*(?:to|থেকে|hote|হতে)\s*(\d)", r"\1-\2", t)
    return t


def _clean_labels(t: str) -> str:
    """Drop numbers that only label the question: 'of 10 students', 'class 9', '৫০ জন শিক্ষার্থীর', 'Example 7'."""
    t = re.sub(r"\d+\s*(?:ম|তম|th|st|nd|rd)\s*(?:শ্রেণি|class|grade)", " ", t, flags=re.I)  # '৯ম শ্রেণির', '9th class'
    body = re.sub(r"(?:class|শ্রেণির?|শ্রেণি)\s*\d+(?:\s*(?:-|ম|তম|th)\s*\d*)?(?![\d.]*\s*-\s*\d)", " ", t, flags=re.I)
    body = re.sub(r"\b(?:q|Q)[13]\b", " ", body)
    body = re.sub(r"\b(?:of|for|among|by)\s+\d+\s+[a-z]+", " ", body, flags=re.I)
    body = re.sub(r"\d+\s*(?:জন|টি|টা|days?|দিনের|দিন)\s*[ঀ-৿]*", " ", body)
    body = re.sub(r"(?:example|উদাহরণ|exercise|অনুশীলনী)\s*\d+", " ", body, flags=re.I)
    return body


def _num_run_before(s: str) -> list[float]:
    """The run of numbers at the end of s: 'উচ্চতা (সে.মি.) 150 155 160' -> [150, 155, 160]."""
    out = []
    for tok in reversed(re.findall(r"-?\d+(?:\.\d+)?|[^\d\s,(%)-]+", s)):  # walk back until the first word
        if not re.fullmatch(r"-?\d+(?:\.\d+)?", tok):
            break
        out.append(float(tok))
    if "mean_deviation" in out and re.search(r"মধ্যমা\s*(?:হতে|থেকে)|মধ্যক\s*(?:হতে|থেকে)|(?:from|about)\s*(?:the\s*)?median", low):
        out = [("mean_deviation_median" if x == "mean_deviation" else x) for x in out]
        out = [x for x in out if x != "median"]
    return out[::-1]


TOKEN = r"\d+(?:\.\d+)?|(?<![a-zঀ-৿])[a-z](?![a-zঀ-৿])|(?<![ঀ-৿])[কখগঘ](?![ঀ-৿])"


def _given_mean(t: str):
    m = re.search(r"(?:mean|average|গড়|গড়)[^\d\n]{0,14}?(\d+(?:\.\d+)?)", t, re.I)
    return float(m.group(1)) if m else None


def _given_total(t: str):
    m = re.search(r"(?:n\s*=|total\s+frequency\D{0,6}|মোট\s*গণসংখ্যা\D{0,6}|sum\s+of\s+frequencies\D{0,6})\s*(\d+)", t, re.I)
    return int(m.group(1)) if m else None


def _rec_stats(text: str):
    if re.search(r"average\s+(?:acceleration|velocity|speed|force|power)|গড়\s*(?:ত্বরণ|বেগ|দ্রুতি)", text, re.I):
        return None
    want = _wants(text)
    tablewant = has(text.replace("শ্রেণী", "শ্রেণি"), *TABLE_WORDS)
    if not want and not tablewant and not has(text, *DATA_WORDS):
        return None
    t = _norm(text)
    weighted = has(text, *WEIGHTED)
    classes = re.findall(r"(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)", t)
    classes = [c for c in classes if float(c[1]) > float(c[0])]
    if len(classes) >= 2:
        C = [[float(a), float(b)] for a, b in classes]
        toks = re.findall(r"\d+(?:\.\d+)?\s*-\s*\d+(?:\.\d+)?|" + TOKEN, t)
        freqs = None
        pairs = [(a, b) for a, b in zip(toks[::2], toks[1::2])]
        if len(toks) >= 2 * len(C) and all("-" in a and "-" not in b for a, b in pairs[: len(C)]) and toks[0] == pairs[0][0]:
            freqs = [b for _, b in pairs[: len(C)]]  # class, frequency, class, frequency ...
        else:
            last = None
            for last in re.finditer(re.escape(classes[-1][0]) + r"\s*-\s*" + re.escape(classes[-1][1]), t):
                pass
            after = t[last.end():] if last else ""
            fm = re.search(FREQ, after, re.I)
            seg = after[fm.end():] if fm and fm.start() < 40 else after
            got = re.findall(TOKEN, seg)
            if len(got) >= len(C):
                freqs = got[: len(C)]
        if freqs and len(C) >= 3 or freqs and any(not re.match(r"\d", f) for f in freqs):
            unknown = [f for f in freqs if not re.match(r"\d", f)]
            if unknown:
                return {"classes": C, "frequencies": freqs, "want": want or ["mean"], "missing": True,
                        "mean": _given_mean(re.sub(r"\d+(?:\.\d+)?\s*-\s*\d+(?:\.\d+)?", " ", t)), "total": _given_total(t)}
            return {"classes": C, "frequencies": [int(float(f)) for f in freqs], "want": want, "table_words": tablewant}
    # discrete table: values, then the word for frequency (or weight), then the frequencies
    for fm in re.finditer(FREQ, t, re.I):
        xs = _num_run_before(_clean_labels(t[: fm.start()]))
        rest = re.findall(TOKEN, t[fm.end():])
        if len(xs) >= 2 and len(rest) >= len(xs):
            fs = rest[: len(xs)]
            if any(not re.match(r"\d", f) for f in fs):
                return {"values": xs, "frequencies": fs, "want": want or ["mean"], "missing": True,
                        "mean": _given_mean(t[fm.end():] + " " + t[: max(0, fm.start() - 1)]), "total": _given_total(t)}
            return {"values": xs, "frequencies": [float(f) for f in fs], "want": want or ["mean"] if weighted else want,
                    "weighted": weighted and not re.match(r"গণসংখ্যা|frequenc|freq|f\b", fm.group(0), re.I)}
    body = _clean_labels(t)
    width = re.search(WIDTH, body, re.I) if tablewant else None
    if width:
        body = body[: width.start()] + " " + body[width.end():]
    data = [float(n) for n in re.findall(r"(?<![\d.])-?\d+(?:\.\d+)?", body)]
    if tablewant and len(data) >= 6:
        return {"raw_table": data, "width": float(width.group(1)) if width else None, "want": want}
    if len(data) >= 3:
        return {"data": data, "want": want}
    return None


def _fmt(v: float) -> str:
    return f"{v:.2f}".rstrip("0").rstrip(".")


def _median_sorted(s: list[float]) -> float:
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def _spread(values: list[float], weights: list[int], want: list[str], steps: list[Step], out_en: list, out_bn: list, vals: dict,
            mids_note: bool = False) -> None:
    """Range, mean deviation, variance, SD for raw data (weights 1) or a frequency table (x = value or midpoint)."""
    n = sum(weights)
    mean = sum(x * f for x, f in zip(values, weights)) / n
    if any(w in want for w in ("mean_deviation", "mean_deviation_median", "variance", "sd")):
        steps.append(Step("(ভেদাঙ্ক, পরিমিত ব্যবধান ও গড় ব্যবধান SSC সাধারণ গণিতের বইয়ের বাইরে; প্রচলিত সংজ্ঞায় করা হলো, n দিয়ে ভাগ।)",
                          "(Variance, standard deviation and mean deviation are beyond the SSC General Math book; usual definitions, dividing by n.)"))
    if "range" in want and not mids_note:
        r_diff = max(values) - min(values)
        r = r_diff + 1
        steps.append(Step(bn(f"বইয়ের সংজ্ঞা (SSC): পরিসর = (সর্বোচ্চ − সর্বনিম্ন) + 1 = ({_fmt(max(values))} − {_fmt(min(values))}) + 1 = {_fmt(r)} (HSC/সাধারণ পরিসর = সর্বোচ্চ − সর্বনিম্ন = {_fmt(r_diff)})"),
                          f"SSC book definition: range = (highest − lowest) + 1 = ({_fmt(max(values))} − {_fmt(min(values))}) + 1 = {_fmt(r)} (HSC/standard range = highest − lowest = {_fmt(r_diff)})"))
        out_en.append(f"range {_fmt(r)}"); out_bn.append(f"পরিসর {_fmt(r)}"); vals["range"] = r
    if "mean_deviation_median" in want:
        expanded = sorted(v for v, f in zip(values, weights) for _ in range(int(f)))
        med = _median_sorted(expanded)
        md_med = sum(f * abs(x - med) for x, f in zip(values, weights)) / n
        steps.append(Step(bn(f"মধ্যমা Me = {_fmt(med)}; মধ্যমা হতে গড় ব্যবধান = Σf|x − Me| ÷ n = {_fmt(md_med * n)} ÷ {n} = {_fmt(md_med)}"),
                          f"Median Me = {_fmt(med)}; Mean deviation from median = Σf|x − Me| ÷ n = {_fmt(md_med * n)} ÷ {n} = {_fmt(md_med)}"))
        out_en.append(f"mean deviation from median {_fmt(md_med)}"); out_bn.append(f"মধ্যমা হতে গড় ব্যবধান {_fmt(md_med)}"); vals["mean_deviation"] = md_med
    if "mean_deviation" in want:
        md = sum(f * abs(x - mean) for x, f in zip(values, weights)) / n
        steps.append(Step(bn(f"গড় ব্যবধান = Σf|x − x̄| ÷ n = {_fmt(md * n)} ÷ {n} = {_fmt(md)} (x̄ = {_fmt(mean)})"),
                          f"Mean deviation = Σf|x − x̄| ÷ n = {_fmt(md * n)} ÷ {n} = {_fmt(md)} (x̄ = {_fmt(mean)})"))
        out_en.append(f"mean deviation {_fmt(md)}"); out_bn.append(f"গড় ব্যবধান {_fmt(md)}"); vals["mean_deviation"] = md
    if "variance" in want or "sd" in want:
        ss = sum(f * (x - mean) ** 2 for x, f in zip(values, weights))
        var = ss / n
        steps.append(Step(bn(f"x̄ = {_fmt(mean)}; Σf(x − x̄)² = {_fmt(ss)}; ভেদাঙ্ক σ² = {_fmt(ss)} ÷ {n} = {_fmt(var)}"),
                          f"x̄ = {_fmt(mean)}; Σf(x − x̄)² = {_fmt(ss)}; variance σ² = {_fmt(ss)} ÷ {n} = {_fmt(var)}"))
        if "variance" in want:
            out_en.append(f"variance {_fmt(var)}"); out_bn.append(f"ভেদাঙ্ক {_fmt(var)}"); vals["variance"] = var
        if "sd" in want:
            sd = math.sqrt(var)
            steps.append(Step(bn(f"পরিমিত ব্যবধান σ = √{_fmt(var)} = {_fmt(sd)}"), f"Standard deviation σ = √{_fmt(var)} = {_fmt(sd)}"))
            out_en.append(f"SD {_fmt(sd)}"); out_bn.append(f"পরিমিত ব্যবধান {_fmt(sd)}"); vals["sd"] = sd


def _solve_raw(d: list[float], want: list[str]):
    steps: list[Step] = []
    out_en, out_bn, vals = [], [], {}
    s = sorted(d)
    n = len(d)
    steps.append(Step(bn(f"মোট উপাত্ত n = {n}; ছোট থেকে বড় সাজিয়ে: {', '.join(_fmt(v) for v in s)}"),
                      f"n = {n}; in order: {', '.join(_fmt(v) for v in s)}"))
    if "mean" in want:
        m = sum(d) / n
        steps.append(Step(bn(f"গড় = সমষ্টি ÷ n = {_fmt(sum(d))} ÷ {n} = {_fmt(m)}"), f"Mean = sum ÷ n = {_fmt(sum(d))} ÷ {n} = {_fmt(m)}"))
        out_en.append(f"mean {_fmt(m)}"); out_bn.append(f"গড় {_fmt(m)}"); vals["mean"] = m
    if "median" in want:
        med = _median_sorted(s)
        how = (f"{(n + 1) // 2}-তম পদ" if n % 2 else f"{n // 2}-তম ও {n // 2 + 1}-তম পদের গড়",
               f"term {(n + 1) // 2}" if n % 2 else f"average of terms {n // 2} and {n // 2 + 1}")
        steps.append(Step(bn(f"n {'বিজোড়' if n % 2 else 'জোড়'}, তাই মধ্যক = {how[0]} = {_fmt(med)}"),
                          f"n is {'odd' if n % 2 else 'even'}, so median = {how[1]} = {_fmt(med)}"))
        out_en.append(f"median {_fmt(med)}"); out_bn.append(f"মধ্যক {_fmt(med)}"); vals["median"] = med
    if "mode" in want:
        modes = multimode(d)
        if len(modes) == len(set(d)):
            steps.append(Step("কোনো মান একাধিকবার নেই, তাই প্রচুরক নেই।", "No value repeats, so there is no mode."))
            out_en.append("no mode"); out_bn.append("প্রচুরক নেই")
        else:
            ms = ", ".join(_fmt(v) for v in modes)
            k = d.count(modes[0])
            steps.append(Step(bn(f"সবচেয়ে বেশিবার ({k} বার) আছে: {ms}, তাই প্রচুরক = {ms}"), f"Appears most often ({k} times): {ms}, so mode = {ms}"))
            out_en.append(f"mode {ms}"); out_bn.append(f"প্রচুরক {ms}"); vals["mode"] = modes
    _spread(d, [1] * n, want, steps, out_en, out_bn, vals)
    if "quartile" in want:
        lower, upper = s[: n // 2], s[(n + 1) // 2:]
        q1, q2, q3 = _median_sorted(lower), _median_sorted(s), _median_sorted(upper)
        steps.append(Step("(চতুর্থক SSC সাধারণ গণিতের বইয়ের বাইরে; এখানে অর্ধেকের মধ্যক পদ্ধতি।)",
                          "(Quartiles are beyond the SSC General Math book; this uses the median-of-halves method.)"))
        steps.append(Step(bn(f"নিচের অর্ধেক {', '.join(_fmt(v) for v in lower)} এর মধ্যক Q₁ = {_fmt(q1)}; Q₂ = মধ্যক = {_fmt(q2)}; "
                             f"উপরের অর্ধেক {', '.join(_fmt(v) for v in upper)} এর মধ্যক Q₃ = {_fmt(q3)}"),
                          f"Lower half {', '.join(_fmt(v) for v in lower)}: Q1 = {_fmt(q1)}; Q2 = median = {_fmt(q2)}; "
                          f"upper half {', '.join(_fmt(v) for v in upper)}: Q3 = {_fmt(q3)}"))
        steps.append(Step(bn(f"আন্তঃচতুর্থক পরিসর = Q₃ − Q₁ = {_fmt(q3 - q1)}"), f"Interquartile range = Q3 − Q1 = {_fmt(q3 - q1)}"))
        out_en.append(f"Q1 {_fmt(q1)}, Q2 {_fmt(q2)}, Q3 {_fmt(q3)}"); out_bn.append(f"Q₁ {_fmt(q1)}, Q₂ {_fmt(q2)}, Q₃ {_fmt(q3)}")
        vals["quartiles"] = (q1, q2, q3)
    return steps, out_en, out_bn, vals


def _solve_discrete(xs: list[float], fs: list, want: list[str], weighted: bool = False):
    steps: list[Step] = []
    out_en, out_bn, vals = [], [], {}
    fs = [int(f) if float(f).is_integer() else f for f in fs]
    n = sum(fs)
    cum, c = [], 0
    for f in fs:
        c += f
        cum.append(c)
    steps.append(Step(bn(f"মোট গণসংখ্যা n = {n}; ক্রমযোজিত গণসংখ্যা: {', '.join(str(v) for v in cum)}"),
                      f"Total frequency n = {n}; cumulative frequencies: {', '.join(str(v) for v in cum)}"))
    if "mean" in want and weighted:
        rows = "; ".join(f"{_fmt(x)} × {_fmt(w)} = {_fmt(x * w)}" for x, w in zip(xs, fs))
        sw, sxw = sum(fs), sum(x * w for x, w in zip(xs, fs))
        m = sxw / sw
        steps.append(Step("সূত্র: গুরুত্ব প্রদত্ত গড় x̄w = Σxᵢwᵢ ÷ Σwᵢ", "Formula: weighted mean x̄w = Σxᵢwᵢ ÷ Σwᵢ"))
        steps.append(Step(bn(f"xw: {rows}"), f"xw: {rows}"))
        steps.append(Step(bn(f"Σw = {_fmt(sw)}, Σxw = {_fmt(sxw)}; গড় = {_fmt(sxw)} ÷ {_fmt(sw)} = {_fmt(m)}"),
                          f"Σw = {_fmt(sw)}, Σxw = {_fmt(sxw)}; mean = {_fmt(sxw)} ÷ {_fmt(sw)} = {_fmt(m)}"))
        steps.append(_ref("weighted"))
        out_en.append(f"weighted mean {_fmt(m)}"); out_bn.append(f"গুরুত্ব প্রদত্ত গড় {_fmt(m)}"); vals["mean"] = m
        return steps, out_en, out_bn, vals
    if "mean" in want:
        fx = sum(x * f for x, f in zip(xs, fs))
        steps.append(Step(bn(f"Σfx = {_fmt(fx)}; গড় = Σfx ÷ n = {_fmt(fx)} ÷ {n} = {_fmt(fx / n)}"), f"Σfx = {_fmt(fx)}; mean = Σfx ÷ n = {_fmt(fx / n)}"))
        out_en.append(f"mean {_fmt(fx / n)}"); out_bn.append(f"গড় {_fmt(fx / n)}"); vals["mean"] = fx / n
    if "median" in want:
        def term(k):  # value of the k-th term (1-based)
            return next(x for x, c_ in zip(xs, cum) if c_ >= k)
        if n % 2:
            med = term((n + 1) // 2)
            how = (f"{(n + 1) // 2}-তম পদ", f"term {(n + 1) // 2}")
        else:
            med = (term(n // 2) + term(n // 2 + 1)) / 2
            how = (f"{n // 2}-তম ও {n // 2 + 1}-তম পদের গড়", f"average of terms {n // 2} and {n // 2 + 1}")
        steps.append(Step(bn(f"n = {n} {'বিজোড়' if n % 2 else 'জোড়'}; ক্রমযোজিত গণসংখ্যা থেকে মধ্যক = {how[0]} = {_fmt(med)}"),
                          f"n = {n} is {'odd' if n % 2 else 'even'}; from the cumulative frequencies, median = {how[1]} = {_fmt(med)}"))
        steps.append(_ref("median_discrete"))
        out_en.append(f"median {_fmt(med)}"); out_bn.append(f"মধ্যক {_fmt(med)}"); vals["median"] = med
    if "mode" in want:
        top = max(fs)
        modes = [x for x, f in zip(xs, fs) if f == top]
        ms = ", ".join(_fmt(v) for v in modes)
        steps.append(Step(bn(f"সর্বোচ্চ গণসংখ্যা {top}, সেই মান {ms}; তাই প্রচুরক = {ms}"), f"Highest frequency {top}, for {ms}; so mode = {ms}"))
        out_en.append(f"mode {ms}"); out_bn.append(f"প্রচুরক {ms}"); vals["mode"] = modes
    _spread(xs, fs, want, steps, out_en, out_bn, vals)
    return steps, out_en, out_bn, vals


def _cum(f: list) -> list:
    out, c = [], 0
    for fi in f:
        c += fi
        out.append(c)
    if "mean_deviation" in out and re.search(r"মধ্যমা\s*(?:হতে|থেকে)|মধ্যক\s*(?:হতে|থেকে)|(?:from|about)\s*(?:the\s*)?median", low):
        out = [("mean_deviation_median" if x == "mean_deviation" else x) for x in out]
        out = [x for x in out if x != "median"]
    return out


def _solve_grouped(C: list[list[float]], f: list[int], want: list[str], built: bool = False):
    steps: list[Step] = []
    out_en, out_bn, vals = [], [], {}
    n = sum(f)
    h = C[1][0] - C[0][0]  # width = gap between lower limits: 31-40, 41-50 -> 10; 2-6, 6-10 -> 4; 30-35, 36-41 -> 6
    mids = [(a + b) / 2 for a, b in C]
    cum = _cum(f)
    gap = C[1][0] - C[0][1]  # 1 for 31-40, 41-50 (limits); 0 for 30-40, 40-50 (boundaries already)
    lab = lambda k: f"{_fmt(C[k][0])}-{_fmt(C[k][1])}"
    if not built:
        steps.append(Step(bn(f"মোট গণসংখ্যা n = {n}, শ্রেণিব্যাপ্তি h = {_fmt(h)}"), f"Total frequency n = {n}, class width h = {_fmt(h)}"))
    if "midpoint" in want:
        steps.append(Step("শ্রেণি মধ্যমান = (শ্রেণির উচ্চসীমা + শ্রেণির নিম্নসীমা) ÷ ২", "Class midpoint = (upper limit + lower limit) ÷ 2"))
        rows = "; ".join(f"{lab(k)}: {_fmt(mids[k])}" for k in range(len(C)))
        steps.append(Step(bn(f"মধ্যমান: {rows}"), f"Midpoints: {rows}"))
        out_en.append("midpoints " + ", ".join(_fmt(m) for m in mids)); out_bn.append("মধ্যমান " + ", ".join(_fmt(m) for m in mids))
        vals["midpoints"] = mids
    if "boundaries" in want or (("polygon" in want or "ogive" in want) and gap > 0):
        bnd = [(a - gap / 2, b + gap / 2) for a, b in C]
        rows = "; ".join(f"{lab(k)} → {_fmt(x)}-{_fmt(y)}" for k, (x, y) in enumerate(bnd))
        steps.append(Step(bn(f"অবিচ্ছিন্ন শ্রেণিসীমা (এক শ্রেণির উচ্চসীমা ও পরের শ্রেণির নিম্নসীমার মধ্যবিন্দু): {rows}"),
                          f"Continuous class boundaries (halfway between one class's upper limit and the next lower limit): {rows}"))
        if "boundaries" in want:
            out_en.append("boundaries " + ", ".join(f"{_fmt(x)}-{_fmt(y)}" for x, y in bnd))
            out_bn.append("অবিচ্ছিন্ন সীমা " + ", ".join(f"{_fmt(x)}-{_fmt(y)}" for x, y in bnd))
    if "relative" in want:
        rel = [fi / n for fi in f]
        rows = "; ".join(f"{lab(k)}: {f[k]}/{n} = {_fmt(r)}" for k, r in enumerate(rel))
        steps.append(Step(bn(f"আপেক্ষিক গণসংখ্যা = গণসংখ্যা ÷ মোট: {rows}"), f"Relative frequency = frequency ÷ total: {rows}"))
        out_en.append("relative " + ", ".join(_fmt(r) for r in rel)); out_bn.append("আপেক্ষিক " + ", ".join(_fmt(r) for r in rel))
        vals["relative"] = rel
    if any(w in want for w in ("median", "cumulative", "median_class")):
        table = "; ".join(f"{lab(k)}: {f[k]} → {cum[k]}" for k in range(len(C)))
        steps.append(Step(bn(f"ক্রমযোজিত গণসংখ্যা (শ্রেণি: গণসংখ্যা → ক্রমযোজিত): {table}"), f"Cumulative frequency (class: frequency → cumulative): {table}"))
        if "cumulative" in want:
            out_en.append("cumulative " + ", ".join(str(v) for v in cum)); out_bn.append("ক্রমযোজিত " + ", ".join(str(v) for v in cum))
            vals["cumulative"] = cum
            if not built:
                steps.append(_ref("cumulative"))
    if "mean" in want:
        k0 = max(range(len(f)), key=lambda i: f[i])
        a = mids[k0]
        u = [round((m - a) / h) for m in mids]
        fu = sum(fi * ui for fi, ui in zip(f, u))
        mean = a + fu / n * h
        steps.append(Step("সংক্ষিপ্ত পদ্ধতির সূত্র: x̄ = a + (Σfᵢuᵢ ÷ n) × h, যেখানে a = আনুমানিক গড়, uᵢ = (xᵢ − a)/h ধাপ বিচ্যুতি",
                          "Short-cut method: x̄ = a + (Σfᵢuᵢ ÷ n) × h, where a = assumed mean, uᵢ = (xᵢ − a)/h is the step deviation"))
        rows = "; ".join(f"{lab(k)}: x = {_fmt(mids[k])}, f = {f[k]}, u = {u[k]}, fu = {f[k] * u[k]}" for k in range(len(C)))
        steps.append(Step(bn(f"সবচেয়ে বেশি গণসংখ্যার শ্রেণির মধ্যমান a = {_fmt(a)} ধরি। সারণি: {rows}"),
                          f"Take a = {_fmt(a)}, the midpoint of the class with the highest frequency. Table: {rows}"))
        steps.append(Step(bn(f"Σfu = {fu}; x̄ = {_fmt(a)} + ({fu} ÷ {n}) × {_fmt(h)} = {_fmt(mean)}"),
                          f"Σfu = {fu}; x̄ = {_fmt(a)} + ({fu} ÷ {n}) × {_fmt(h)} = {_fmt(mean)}"))
        steps.append(_ref("mean"))
        out_en.append(f"mean {_fmt(mean)}"); out_bn.append(f"গড় {_fmt(mean)}"); vals["mean"] = mean
    if "median" in want or "median_class" in want:
        k = next(i for i, c_ in enumerate(cum) if c_ >= n / 2)  # the class holding the (n/2)-th term
        Fc = cum[k - 1] if k else 0
        L = C[k][0]
        med = L + (n / 2 - Fc) / f[k] * h
        edge = cum[k] == n / 2
        steps.append(Step(bn(f"n/2 = {_fmt(n / 2)}; {_fmt(n / 2)}-তম পদ {lab(k)} শ্রেণিতে, তাই মধ্যক শ্রেণি {lab(k)}।"),
                          f"n/2 = {_fmt(n / 2)}; term {_fmt(n / 2)} is in class {lab(k)}, so that is the median class."))
        if "median_class" in want:
            out_en.append(f"median class {lab(k)}"); out_bn.append(f"মধ্যক শ্রেণি {lab(k)}"); vals["median_class"] = C[k]
        if edge:
            steps.append(Step(bn(f"লক্ষ করো: এই শ্রেণিতেই ক্রমযোজিত গণসংখ্যা ঠিক {_fmt(n / 2)}, তাই {_fmt(n / 2)}-তম পদ এই শ্রেণির শেষ পদ।"),
                              f"Note: the cumulative frequency reaches exactly {_fmt(n / 2)} in this class, so term {_fmt(n / 2)} is its last term."))
        if "median" in want:
            steps.append(Step("সূত্র: মধ্যক = L + (n/2 − Fc) × h/fm; L = মধ্যক শ্রেণির নিম্নসীমা, Fc = আগের শ্রেণির ক্রমযোজিত গণসংখ্যা, fm = মধ্যক শ্রেণির গণসংখ্যা",
                              "Formula: median = L + (n/2 − Fc) × h/fm; L = lower limit of the median class, Fc = cumulative frequency before it, fm = its frequency"))
            steps.append(Step(bn(f"L = {_fmt(L)}, Fc = {Fc}, fm = {f[k]}, h = {_fmt(h)}; মধ্যক = {_fmt(L)} + ({_fmt(n / 2)} − {Fc}) × {_fmt(h)}/{f[k]} = {_fmt(med)}"),
                              f"L = {_fmt(L)}, Fc = {Fc}, fm = {f[k]}, h = {_fmt(h)}; median = {_fmt(L)} + ({_fmt(n / 2)} − {Fc}) × {_fmt(h)}/{f[k]} = {_fmt(med)}"))
            steps.append(_ref("median"))
            out_en.append(f"median {_fmt(med)}"); out_bn.append(f"মধ্যক {_fmt(med)}"); vals["median"] = med
    if "mode" in want or "modal_class" in want:
        k = max(range(len(f)), key=lambda i: f[i])
        if "modal_class" in want:
            steps.append(Step(bn(f"সর্বোচ্চ গণসংখ্যা {f[k]}, তাই প্রচুরক শ্রেণি {lab(k)}"), f"Highest frequency {f[k]}, so the modal class is {lab(k)}"))
            out_en.append(f"modal class {lab(k)}"); out_bn.append(f"প্রচুরক শ্রেণি {lab(k)}"); vals["modal_class"] = C[k]
    if "mode" in want:
        before, after = (f[k - 1] if k > 0 else 0), (f[k + 1] if k + 1 < len(f) else 0)
        f1, f2 = f[k] - before, f[k] - after
        L = C[k][0]
        mode = L + f1 / (f1 + f2) * h if f1 + f2 else L
        steps.append(Step("সূত্র: প্রচুরক = L + f₁/(f₁ + f₂) × h; f₁ = প্রচুরক শ্রেণির গণসংখ্যা − আগের শ্রেণির গণসংখ্যা, f₂ = প্রচুরক শ্রেণির গণসংখ্যা − পরের শ্রেণির গণসংখ্যা",
                          "Formula: mode = L + f1/(f1 + f2) × h; f1 = modal frequency − the one before, f2 = modal frequency − the one after"))
        edge = (" (প্রথম শ্রেণি, তাই আগের গণসংখ্যা ০ ধরা হলো)" if k == 0 else " (শেষ শ্রেণি, তাই পরের গণসংখ্যা ০ ধরা হলো)" if k == len(f) - 1 else "",
                " (first class, so the one before counts as 0)" if k == 0 else " (last class, so the one after counts as 0)" if k == len(f) - 1 else "")
        steps.append(Step(bn(f"প্রচুরক শ্রেণি {lab(k)}{edge[0]}: L = {_fmt(L)}, f₁ = {f[k]} − {before} = {f1}, f₂ = {f[k]} − {after} = {f2}, h = {_fmt(h)}"),
                          f"Modal class {lab(k)}{edge[1]}: L = {_fmt(L)}, f1 = {f[k]} − {before} = {f1}, f2 = {f[k]} − {after} = {f2}, h = {_fmt(h)}"))
        steps.append(Step(bn(f"প্রচুরক = {_fmt(L)} + {f1}/({f1} + {f2}) × {_fmt(h)} = {_fmt(mode)}"),
                          f"Mode = {_fmt(L)} + {f1}/({f1} + {f2}) × {_fmt(h)} = {_fmt(mode)}"))
        steps.append(_ref("mode"))
        out_en.append(f"mode {_fmt(mode)}"); out_bn.append(f"প্রচুরক {_fmt(mode)}"); vals["mode"] = mode
    if any(w in want for w in ("mean_deviation", "variance", "sd")):
        steps.append(Step("শ্রেণিমধ্যমানকে x ধরে হিসাব করি।", "Use the class midpoints as x."))
        _spread(mids, f, want, steps, out_en, out_bn, vals, mids_note=True)
    if "range" in want:
        r = C[-1][1] - C[0][0] + 1
        steps.append(Step(bn(f"পরিসর ≈ (শেষ শ্রেণির উচ্চসীমা − প্রথম শ্রেণির নিম্নসীমা) + 1 = ({_fmt(C[-1][1])} − {_fmt(C[0][0])}) + 1 = {_fmt(r)}"),
                          f"Range ≈ (upper limit of the last class − lower limit of the first) + 1 = {_fmt(r)}"))
        out_en.append(f"range {_fmt(r)}"); out_bn.append(f"পরিসর {_fmt(r)}"); vals["range"] = r
    if "quartile" in want:
        qs = []
        for j in (1, 2, 3):
            pos = j * n / 4
            k = next(i for i, c_ in enumerate(cum) if c_ >= pos)
            Fc = cum[k - 1] if k else 0
            qs.append(C[k][0] + (pos - Fc) / f[k] * h)
        steps.append(Step("(চতুর্থক SSC সাধারণ গণিতের বইয়ের বাইরে; মধ্যকের মতো সূত্র: Qⱼ = L + (jn/4 − Fc) × h/f)",
                          "(Quartiles are beyond the SSC General Math book; same formula as the median: Qj = L + (jn/4 − Fc) × h/f)"))
        steps.append(Step(bn(f"Q₁ = {_fmt(qs[0])}, Q₂ = {_fmt(qs[1])}, Q₃ = {_fmt(qs[2])}"), f"Q1 = {_fmt(qs[0])}, Q2 = {_fmt(qs[1])}, Q3 = {_fmt(qs[2])}"))
        out_en.append(f"Q1 {_fmt(qs[0])}, Q2 {_fmt(qs[1])}, Q3 {_fmt(qs[2])}"); out_bn.append(f"Q₁ {_fmt(qs[0])}, Q₂ {_fmt(qs[1])}, Q₃ {_fmt(qs[2])}")
        vals["quartiles"] = tuple(qs)
    return steps, out_en, out_bn, vals


def _tally(k: int) -> str:
    return " ".join(["||||/"] * (k // 5) + (["|" * (k % 5)] if k % 5 else [])) or "-"


def _build_table(data: list[float], width: float | None):
    """The book's Example 1: range = (max − min) + 1, number of classes = range ÷ interval, then tally and count."""
    lo, hi = min(data), max(data)
    whole = all(float(v).is_integer() for v in data)
    rng = hi - lo + 1 if whole else hi - lo
    chosen = width is None
    if chosen:  # 'take a suitable interval': about 5 to 8 classes, a round width
        width = next((w for w in (1, 2, 3, 5, 10, 20, 25, 50, 100) if math.ceil(rng / w) <= 8), 100)
    w = width
    start = lo if not chosen or w < 5 else lo - lo % w
    k = math.ceil((hi - start + (1 if whole else 0)) / w)
    step_hi = w - 1 if whole else w
    C = [[start + i * w, start + i * w + step_hi] for i in range(k)]
    f = [sum(a <= v <= b if whole else a <= v < b + (1e-9 if i == k - 1 else 0) for v in data) for i, (a, b) in enumerate(C)]
    steps = [Step(bn(f"সর্বনিম্ন মান {_fmt(lo)}, সর্বোচ্চ মান {_fmt(hi)}; পরিসর = ({_fmt(hi)} − {_fmt(lo)}) + 1 = {_fmt(rng)}"),
                  f"Lowest {_fmt(lo)}, highest {_fmt(hi)}; range = ({_fmt(hi)} − {_fmt(lo)}) + 1 = {_fmt(rng)}"),
             Step(bn(f"শ্রেণি ব্যবধান {_fmt(w)}{' (উপযুক্ত হিসেবে বেছে নেওয়া)' if chosen else ''} নিলে শ্রেণিসংখ্যা = {_fmt(rng)} ÷ {_fmt(w)} ≈ {k}"),
                  f"With class interval {_fmt(w)}{' (a suitable choice)' if chosen else ''}, number of classes = {_fmt(rng)} ÷ {_fmt(w)} ≈ {k}")]
    cum = _cum(f)
    rows_bn = "; ".join(f"{_fmt(a)}-{_fmt(b)}: ট্যালি {_tally(fi)}, গণসংখ্যা {fi}, ক্রমযোজিত {c}" for (a, b), fi, c in zip(C, f, cum))
    rows_en = "; ".join(f"{_fmt(a)}-{_fmt(b)}: tally {_tally(fi)}, frequency {fi}, cumulative {c}" for (a, b), fi, c in zip(C, f, cum))
    steps.append(Step(bn(f"গণসংখ্যা নিবেশন সারণি: {rows_bn}; মোট {len(data)}"), f"Frequency distribution table: {rows_en}; total {len(data)}"))
    steps.append(_ref("table"))
    return C, f, steps


def _solve_missing(p: dict):
    """A frequency is unknown; the mean (or the total) is given. Book-style: Σfx = x̄ · Σf."""
    import sympy as sp
    syms = {}
    fs = []
    for v in p["frequencies"]:
        if re.match(r"\d", v):
            fs.append(sp.nsimplify(v))
        else:
            syms.setdefault(v, sp.Symbol(v))
            fs.append(syms[v])
    xs = [sp.nsimplify((a + b) / 2) for a, b in p["classes"]] if "classes" in p else [sp.nsimplify(x) for x in p["values"]]
    eqs, steps = [], []
    if "classes" in p:
        steps.append(Step(bn("শ্রেণি মধ্যমান x: " + ", ".join(_fmt(float(x)) for x in xs)), "Class midpoints x: " + ", ".join(_fmt(float(x)) for x in xs)))
    sf, sfx = sum(fs), sp.expand(sum(f * x for f, x in zip(fs, xs)))
    names = ", ".join(syms)
    if p.get("total") is not None:
        eqs.append(sp.Eq(sf, p["total"]))
        steps.append(Step(bn(f"মোট গণসংখ্যা: {sp.sstr(sf)} = {p['total']}"), f"Total frequency: {sp.sstr(sf)} = {p['total']}"))
    if p.get("mean") is not None:
        m = sp.nsimplify(p["mean"])
        eqs.append(sp.Eq(sfx, m * sf))
        steps.append(Step(bn(f"গড় = Σfx ÷ Σf, তাই Σfx = গড় × Σf: {sp.sstr(sfx)} = {p['mean']:g} × ({sp.sstr(sf)})"),
                          f"Mean = Σfx ÷ Σf, so Σfx = mean × Σf: {sp.sstr(sfx)} = {p['mean']:g} × ({sp.sstr(sf)})"))
    if len(eqs) < len(syms):
        raise ValueError("not enough given values for the unknown frequencies")
    sol = sp.solve(eqs, list(syms.values()), dict=True)
    if not sol:
        raise ValueError("no solution")
    sol = sol[0]
    ans = ", ".join(f"{k} = {_fmt(float(sol[v]))}" for k, v in syms.items())
    steps.append(Step(bn(f"সমাধান করে: {ans}"), f"Solving: {ans}"))
    steps.append(_ref("mean"))
    return steps, [ans], [ans], {k: float(sol[v]) for k, v in syms.items()}, names


def _solve_stats(p: dict) -> Result:
    want = p.get("want") or ["mean", "median", "mode"]
    if p.get("missing"):
        steps, out_en, out_bn, vals, names = _solve_missing(p)
        return Result("statistics", out_en[0], bn(out_bn[0]), steps, f"অজানা গণসংখ্যা {names} রেখেই Σf আর Σfx লেখো, তারপর গড়ের সূত্রে বসাও।",
                      f"Write Σf and Σfx with the unknown {names} in them, then use the mean formula.", vals)
    if "data" in p:
        steps, out_en, out_bn, vals = _solve_raw(p["data"], want)
        hint = ("আগে উপাত্তগুলো ছোট থেকে বড় সাজাও।", "Put the data in order first.")
    elif "values" in p:
        steps, out_en, out_bn, vals = _solve_discrete(p["values"], p["frequencies"], want, p.get("weighted", False))
        hint = ("আগে ক্রমযোজিত গণসংখ্যার কলাম বানাও।", "Make the cumulative frequency column first.")
    elif "raw_table" in p:
        C, f, steps = _build_table(p["raw_table"], p.get("width"))
        more = [w for w in p.get("want", []) if w not in ("range",)]
        s2, out_en, out_bn, vals = _solve_grouped(C, f, more, built=True) if more else ([], [], [], {})
        steps += s2
        table = ", ".join(f"{_fmt(a)}-{_fmt(b)}: {fi}" for (a, b), fi in zip(C, f))
        out_en.insert(0, table); out_bn.insert(0, table)
        vals["table"] = list(zip([tuple(c) for c in C], f))
        hint = ("আগে পরিসর বের করো, তারপর শ্রেণি ব্যবধান দিয়ে ভাগ করে শ্রেণিসংখ্যা ঠিক করো।",
                "Find the range first, then divide by the class interval to get the number of classes.")
        return Result("statistics", "; ".join(out_en), bn("; ".join(out_bn)), steps, hint[0], hint[1], vals)
    else:
        if p.get("table_words") and not p.get("want"):
            want = ["cumulative", "midpoint"]
        steps, out_en, out_bn, vals = _solve_grouped(p["classes"], p["frequencies"], want)
        hint = ("আগে শ্রেণিমধ্যমান আর ক্রমযোজিত গণসংখ্যার কলাম বানাও।", "Make the midpoint and cumulative frequency columns first.")
    if not out_en:
        raise ValueError("nothing to compute")
    return Result("statistics", ", ".join(out_en), bn(", ".join(out_bn)), steps, hint[0], hint[1], vals)


register(Solver("statistics", 17, "পরিসংখ্যান", "Statistics", {"data": "list of numbers (raw data)", "values": "discrete table values",
                "classes": "for grouped data: list of [low, high]", "frequencies": "for grouped data or a discrete table",
                "want": "list of mean/median/mode/range/mean_deviation/variance/sd/quartile/cumulative"}, _rec_stats, _solve_stats,
                ["Find the mean, median and mode of 5, 8, 3, 8, 10, 7", "শ্রেণি 31-40, 41-50, 51-60, 61-70 গণসংখ্যা 4, 10, 6, 2 হলে গড় নির্ণয় কর",
                 "Find the variance and standard deviation of 2, 4, 4, 4, 5, 5, 7, 9"]))


# ================================================================ statistics word problems and short answers

N = r"(\d+(?:\.\d+)?)"
MEANW = r"(?:mean|average|avg|গড়|গড়|gor)"
ITEM = r"(?:জনের|টির|টি|টা|জন|students?|numbers?|boys?|girls?|items?|values?|observations?|people|persons?|players?|workers?|children|men|women|chhatro|jon|ti)"
CHANGE_OUT = ("removed", "excluded", "taken out", "dropped", "leaves", "left", "বাদ", "সরিয়ে", "চলে গেল", "chole gelo", "bad dile")
CHANGE_IN = ("added", "included", "joins", "joined", "comes", "new", "যোগ করলে", "যোগ দিলে", "যুক্ত", "নতুন", "আরও", "যোগ হলে", "jog korle")
COMBINED = ("combined", "together", "all the", "total", "whole class", "overall", "সম্মিলিত", "সবার", "মোট", "একত্রে", "সকলের", "সব ")


def _pairs(t: str) -> list[tuple[int, float, int]]:
    """(count, mean, position) for each 'n things ... mean m' / 'mean of n things is m' in the text."""
    out = []
    for m in re.finditer(rf"{N}\s*{ITEM}(?![a-z])[^\d।.?]{{0,40}}?{MEANW}[^\d]{{0,18}}?{N}", t, re.I):
        out.append((int(float(m.group(1))), float(m.group(2)), m.start()))
    for m in re.finditer(rf"{MEANW}\s+(?:\w+\s+){{0,3}}?of\s+(?:the\s+)?{N}\s+\w+[^\d.?]{{0,20}}?(?:is|was|are|were|=)\s*{N}", t, re.I):
        if not any(abs(m.start() - p) < 8 for _, _, p in out):
            out.append((int(float(m.group(1))), float(m.group(2)), m.start()))
    return sorted(out, key=lambda x: x[2])


def _rec_stats_word(text: str):
    t = _norm(text).replace("গড়", "গড়")
    low = t.lower()
    # formula values given: L = 40, f1 = 3, f2 = 5, h = 8 (mode) / L, n, Fc, fm, h (median)
    vals = {k.lower(): float(v) for k, v in re.findall(r"\b(L|h|n|fc|fm|f1|f2|f₁|f₂)\s*=\s*(\d+(?:\.\d+)?)", t.replace("F", "f").replace("fₘ", "fm").replace("Fc", "fc"))}
    vals = {k.replace("₁", "1").replace("₂", "2"): v for k, v in vals.items()}
    if {"l", "f1", "f2", "h"} <= set(vals):
        return {"kind": "mode_formula", **vals}
    if {"l", "n", "fc", "fm", "h"} <= set(vals):
        return {"kind": "median_formula", **vals}
    # range given with the highest or lowest value
    r = re.search(rf"(?:range|পরিসর)\D{{0,25}}?{N}", low)
    if r:
        hi = re.search(rf"(?:maximum|highest|largest|greatest|সর্বোচ্চ|বৃহত্তম|সবচেয়ে বড়)\D{{0,12}}?{N}", low)
        lo = re.search(rf"(?:minimum|lowest|smallest|least|সর্বনিম্ন|ক্ষুদ্রতম|সবচেয়ে ছোট)\D{{0,12}}?{N}", low)
        if hi and not lo:
            return {"kind": "range_min", "range": float(r.group(1)), "max": float(hi.group(1))}
        if lo and not hi:
            return {"kind": "range_max", "range": float(r.group(1)), "min": float(lo.group(1))}
    # lower limit and class midpoint -> upper limit (numbers or letters)
    ll = re.search(r"(?:lower\s*limit|নিম্নসীমা|নিম্ন\s*সীমা)\D{0,10}?(\d+(?:\.\d+)?|\b[a-z]\b)", low)
    mp = re.search(r"(?:mid\s*-?\s*point|class\s*mark|mid\s*-?\s*value|মধ্যমান|মধ্যবিন্দু)\D{0,10}?(\d+(?:\.\d+)?|\b[a-z]\b)", low)
    if ll and mp and has(text, "upper", "উচ্চসীমা", "উর্ধ্বসীমা", "উধ্বসীমা", "ঊর্ধ্বসীমা"):
        return {"kind": "upper_limit", "lower": ll.group(1), "mid": mp.group(1)}
    # mean of a list with one unknown: 'mean of 4, 7, x, 10 is 8'
    m = re.search(rf"((?:(?:\d+(?:\.\d+)?|\b[a-z]\b)\s*,\s*){{2,}}(?:\d+(?:\.\d+)?|\b[a-z]\b))[^\d]{{0,30}}?{MEANW}[^\d]{{0,12}}?{N}", low) or \
        re.search(rf"{MEANW}\s+of\s+((?:(?:\d+(?:\.\d+)?|\b[a-z]\b)\s*,\s*){{2,}}(?:\d+(?:\.\d+)?|\b[a-z]\b))\s*(?:is|=|was)\s*{N}", low)
    if m:
        items = [v.strip() for v in m.group(1).split(",")]
        letters = [v for v in items if re.fullmatch(r"[a-z]", v)]
        if len(letters) == 1:
            return {"kind": "unknown_in_list", "items": items, "mean": float(m.group(2))}
    pairs = _pairs(t)
    if not pairs:
        return None
    # one value entered wrongly
    w = (re.search(rf"{N}\s*(?:was|is)?\s*(?:wrongly|mistakenly|incorrectly|by mistake)?\s*(?:read|taken|written|copied|recorded|entered)\s*as\s*{N}", low),
         re.search(rf"{N}\s*(?:এর|-এর)?\s*(?:স্থলে|পরিবর্তে|জায়গায়|জায়গায়|bodole|sthole)\s*(?:ভুলবশত|ভুল করে|ভুলে)?\s*{N}", low),
         re.search(rf"{N}\s*(?:was|is)?\s*(?:taken|read|written)\s*instead\s*of\s*{N}", low))
    if w[0] or w[1]:
        g = w[0] or w[1]
        return {"kind": "wrong_entry", "n": pairs[0][0], "mean": pairs[0][1], "correct": float(g.group(1)), "wrong": float(g.group(2))}
    if w[2]:
        return {"kind": "wrong_entry", "n": pairs[0][0], "mean": pairs[0][1], "correct": float(w[2].group(2)), "wrong": float(w[2].group(1))}
    after = t[pairs[0][2]:]
    out_w = has(after, *CHANGE_OUT)
    in_w = has(after, *CHANGE_IN) and not out_w
    if (out_w or in_w) and len(pairs) == 1:
        later = [float(v) for v in re.findall(rf"{MEANW}[^\d]{{0,25}}?{N}", after[12:], re.I)]
        k = re.search(rf"(\d+)\s*(?:টি|টা|জন|numbers?|students?|values?|boys?|girls?)\s*[^\d]{{0,25}}?(?:{'|'.join(CHANGE_OUT + CHANGE_IN)})", after[12:], re.I)
        if later:
            return {"kind": "remove" if out_w else "add", "n": pairs[0][0], "mean": pairs[0][1], "mean2": later[-1],
                    "k": int(k.group(1)) if k else 1}
    if len(pairs) >= 2:
        return {"kind": "combined", "groups": [[n_, m_] for n_, m_, _ in pairs]}
    if has(text, "sum", "total", "সমষ্টি", "যোগফল", "মোট"):
        return {"kind": "sum", "n": pairs[0][0], "mean": pairs[0][1]}
    return None


def _solve_stats_word(p: dict) -> Result:
    k = p["kind"]
    S = lambda b, e: Step(bn(b), e)
    if k == "mode_formula":
        L, f1, f2, h = p["l"], p["f1"], p["f2"], p["h"]
        v = L + f1 / (f1 + f2) * h
        steps = [Step("সূত্র: প্রচুরক = L + f₁/(f₁ + f₂) × h", "Formula: mode = L + f1/(f1 + f2) × h"),
                 S(f"= {_fmt(L)} + {_fmt(f1)}/({_fmt(f1)} + {_fmt(f2)}) × {_fmt(h)} = {_fmt(v)}", f"= {_fmt(L)} + {_fmt(f1)}/({_fmt(f1)} + {_fmt(f2)}) × {_fmt(h)} = {_fmt(v)}"),
                 _ref("mode")]
        return Result("stats_word", f"mode {_fmt(v)}", bn(f"প্রচুরক {_fmt(v)}"), steps, "মানগুলো সূত্রে বসাও।", "Put the values into the formula.", v)
    if k == "median_formula":
        L, n, Fc, fm, h = p["l"], p["n"], p["fc"], p["fm"], p["h"]
        v = L + (n / 2 - Fc) / fm * h
        steps = [Step("সূত্র: মধ্যক = L + (n/2 − Fc) × h/fm", "Formula: median = L + (n/2 − Fc) × h/fm"),
                 S(f"= {_fmt(L)} + ({_fmt(n / 2)} − {_fmt(Fc)}) × {_fmt(h)}/{_fmt(fm)} = {_fmt(v)}", f"= {_fmt(L)} + ({_fmt(n / 2)} − {_fmt(Fc)}) × {_fmt(h)}/{_fmt(fm)} = {_fmt(v)}"),
                 _ref("median")]
        return Result("stats_word", f"median {_fmt(v)}", bn(f"মধ্যক {_fmt(v)}"), steps, "মানগুলো সূত্রে বসাও।", "Put the values into the formula.", v)
    if k in ("range_min", "range_max"):
        R = p["range"]
        steps = [Step("বইয়ের সংজ্ঞা: পরিসর = (সর্বোচ্চ মান − সর্বনিম্ন মান) + 1", "The book's definition: range = (highest − lowest) + 1")]
        if k == "range_min":
            v = p["max"] - R + 1
            steps.append(S(f"সর্বনিম্ন = সর্বোচ্চ − পরিসর + 1 = {_fmt(p['max'])} − {_fmt(R)} + 1 = {_fmt(v)}", f"Lowest = highest − range + 1 = {_fmt(p['max'])} − {_fmt(R)} + 1 = {_fmt(v)}"))
            ans = (f"lowest value {_fmt(v)}", f"সর্বনিম্ন মান {_fmt(v)}")
        else:
            v = p["min"] + R - 1
            steps.append(S(f"সর্বোচ্চ = সর্বনিম্ন + পরিসর − 1 = {_fmt(p['min'])} + {_fmt(R)} − 1 = {_fmt(v)}", f"Highest = lowest + range − 1 = {_fmt(p['min'])} + {_fmt(R)} − 1 = {_fmt(v)}"))
            ans = (f"highest value {_fmt(v)}", f"সর্বোচ্চ মান {_fmt(v)}")
        steps.append(_ref("table"))
        return Result("stats_word", ans[0], bn(ans[1]), steps, "পরিসরের সংজ্ঞায় +1 আছে, ভুলো না।", "The book's range has a +1; don't forget it.", v)
    if k == "upper_limit":
        a, c = p["lower"], p["mid"]
        steps = [Step("মধ্যমান = (নিম্নসীমা + উচ্চসীমা) ÷ ২, তাই উচ্চসীমা = ২ × মধ্যমান − নিম্নসীমা", "Midpoint = (lower + upper) ÷ 2, so upper = 2 × midpoint − lower")]
        if re.fullmatch(r"[a-z]", a) or re.fullmatch(r"[a-z]", c):
            v = f"2{c} − {a}"
        else:
            v = _fmt(2 * float(c) - float(a))
        steps.append(S(f"উচ্চসীমা = {v}", f"Upper limit = {v}"))
        return Result("stats_word", f"upper limit {v}", bn(f"উচ্চসীমা {v}"), steps, "মধ্যমানের সূত্র উল্টে লেখো।", "Turn the midpoint formula around.", v)
    if k == "unknown_in_list":
        items, m = p["items"], p["mean"]
        n = len(items)
        known = sum(float(v) for v in items if not re.fullmatch(r"[a-z]", v))
        letter = next(v for v in items if re.fullmatch(r"[a-z]", v))
        v = m * n - known
        steps = [S(f"{n}টি মানের গড় {_fmt(m)}, তাই সমষ্টি = {n} × {_fmt(m)} = {_fmt(m * n)}", f"The mean of {n} values is {_fmt(m)}, so their sum = {n} × {_fmt(m)} = {_fmt(m * n)}"),
                 S(f"জানা মানগুলোর সমষ্টি = {_fmt(known)}, তাই {letter} = {_fmt(m * n)} − {_fmt(known)} = {_fmt(v)}", f"The known values add to {_fmt(known)}, so {letter} = {_fmt(m * n)} − {_fmt(known)} = {_fmt(v)}")]
        return Result("stats_word", f"{letter} = {_fmt(v)}", bn(f"{letter} = {_fmt(v)}"), steps, "গড় × সংখ্যা = সমষ্টি।", "Mean × count = sum.", v)
    if k == "wrong_entry":
        n, m, good, bad = p["n"], p["mean"], p["correct"], p["wrong"]
        tot = n * m
        fixed = tot - bad + good
        v = fixed / n
        steps = [S(f"ভুল সমষ্টি = {n} × {_fmt(m)} = {_fmt(tot)}", f"Wrong sum = {n} × {_fmt(m)} = {_fmt(tot)}"),
                 S(f"শুদ্ধ সমষ্টি = {_fmt(tot)} − {_fmt(bad)} + {_fmt(good)} = {_fmt(fixed)}", f"Correct sum = {_fmt(tot)} − {_fmt(bad)} + {_fmt(good)} = {_fmt(fixed)}"),
                 S(f"শুদ্ধ গড় = {_fmt(fixed)} ÷ {n} = {_fmt(v)}", f"Correct mean = {_fmt(fixed)} ÷ {n} = {_fmt(v)}")]
        return Result("stats_word", f"correct mean {_fmt(v)}", bn(f"শুদ্ধ গড় {_fmt(v)}"), steps, "আগে মোট বের করো, ভুল মান বাদ দিয়ে ঠিক মান যোগ করো।",
                      "Find the total first, take out the wrong value and put in the right one.", v)
    if k in ("remove", "add"):
        n, m, m2, c = p["n"], p["mean"], p["mean2"], p["k"]
        tot = n * m
        n2 = n - c if k == "remove" else n + c
        tot2 = n2 * m2
        v = tot - tot2 if k == "remove" else tot2 - tot
        word = ("বাদ দেওয়া", "removed") if k == "remove" else ("যোগ করা", "added")
        steps = [S(f"আগের সমষ্টি = {n} × {_fmt(m)} = {_fmt(tot)}", f"Sum before = {n} × {_fmt(m)} = {_fmt(tot)}"),
                 S(f"পরের সমষ্টি = {n2} × {_fmt(m2)} = {_fmt(tot2)}", f"Sum after = {n2} × {_fmt(m2)} = {_fmt(tot2)}"),
                 S(f"{word[0]} {'সংখ্যাটি' if c == 1 else f'{c}টি সংখ্যার সমষ্টি'} = {_fmt(abs(v))}", f"The {word[1]} {'number' if c == 1 else f'{c} numbers add to'} = {_fmt(abs(v))}")]
        ans_en = f"{word[1]} {'number' if c == 1 else 'total'} {_fmt(v)}"
        ans_bn = f"{word[0]} {'সংখ্যা' if c == 1 else 'সংখ্যাগুলোর সমষ্টি'} {_fmt(v)}"
        return Result("stats_word", ans_en, bn(ans_bn), steps, "গড় × সংখ্যা = সমষ্টি; আগে-পরের সমষ্টির পার্থক্য দেখো।",
                      "Mean × count = sum; compare the sums before and after.", v)
    if k == "combined":
        G = p["groups"]
        n = sum(g[0] for g in G)
        tot = sum(g[0] * g[1] for g in G)
        v = tot / n
        parts = " + ".join(f"{g[0]} × {_fmt(g[1])}" for g in G)
        steps = [Step("সূত্র: সম্মিলিত গড় = (n₁x̄₁ + n₂x̄₂ + …) ÷ (n₁ + n₂ + …)", "Formula: combined mean = (n1·x̄1 + n2·x̄2 + …) ÷ (n1 + n2 + …)"),
                 S(f"= ({parts}) ÷ {n} = {_fmt(tot)} ÷ {n} = {_fmt(v)}", f"= ({parts}) ÷ {n} = {_fmt(tot)} ÷ {n} = {_fmt(v)}"),
                 _ref("weighted")]
        return Result("stats_word", f"combined mean {_fmt(v)}", bn(f"সম্মিলিত গড় {_fmt(v)}"), steps, "প্রতিটি দলের মোট বের করে যোগ করো, তারপর মোট সংখ্যা দিয়ে ভাগ।",
                      "Find each group's total, add them, then divide by everyone.", v)
    if k == "sum":
        v = p["n"] * p["mean"]
        steps = [S(f"সমষ্টি = গড় × সংখ্যা = {_fmt(p['mean'])} × {p['n']} = {_fmt(v)}", f"Sum = mean × count = {_fmt(p['mean'])} × {p['n']} = {_fmt(v)}")]
        return Result("stats_word", f"sum {_fmt(v)}", bn(f"সমষ্টি {_fmt(v)}"), steps, "গড় × সংখ্যা = সমষ্টি।", "Mean × count = sum.", v)
    raise ValueError(k)


register(Solver("stats_word", 17, "পরিসংখ্যানের কথায় লেখা সমস্যা", "Statistics word problems and short answers",
                {"kind": "combined|remove|add|wrong_entry|unknown_in_list|sum|range_min|range_max|upper_limit|mode_formula|median_formula"},
                _rec_stats_word, _solve_stats_word,
                ["২০ জন ছাত্রের গড় নম্বর ৫০ এবং ৩০ জন ছাত্রীর গড় নম্বর ৬০ হলে সবার গড় কত?", "The mean of 5 numbers is 20. If one number is removed the mean becomes 18. Find the removed number.",
                 "L = 40, f1 = 3, f2 = 5, h = 8 হলে প্রচুরক নির্ণয় করো"]))
