"""Turn OCR pages of the two NCTB math books into citable passages (book, chapter, printed page)."""
import json, re, sys
from pathlib import Path

BN_DIG = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
EN_CH = {1: "Real Numbers", 2: "Sets and Functions", 3: "Algebraic Expressions", 4: "Exponents and Logarithms",
         5: "Equations in One Variable", 6: "Lines, Angles and Triangles", 7: "Practical Geometry", 8: "Circle",
         9: "Trigonometric Ratio", 10: "Distance and Elevation", 11: "Algebraic Ratio and Proportion",
         12: "Simple Simultaneous Equations in Two Variables", 13: "Finite Series", 14: "Ratio, Similarity and Symmetry",
         15: "Area Related Theorems and Constructions", 16: "Mensuration", 17: "Statistics"}
BN_CH = {1: "বাস্তব সংখ্যা", 2: "সেট ও ফাংশন", 3: "বীজগাণিতিক রাশি", 4: "সূচক ও লগারিদম", 5: "এক চলকবিশিষ্ট সমীকরণ",
         6: "রেখা, কোণ ও ত্রিভুজ", 7: "ব্যবহারিক জ্যামিতি", 8: "বৃত্ত", 9: "ত্রিকোণমিতিক অনুপাত", 10: "দূরত্ব ও উচ্চতা",
         11: "বীজগাণিতিক অনুপাত ও সমানুপাত", 12: "দুই চলকবিশিষ্ট সরল সহসমীকরণ", 13: "সসীম ধারা",
         14: "অনুপাত, সদৃশতা ও প্রতিসমতা", 15: "ক্ষেত্রফল সম্পর্কিত উপপাদ্য ও সম্পাদ্য", 16: "পরিমিতি", 17: "পরিসংখ্যান"}
OFFSET = 5  # printed page = PDF page - 5 in both books (checked against running headers)

ANSWERS_START = {"bn": 350, "en": 380}  # answer key pages are left out


def build(folder, lang):
    out, chap = [], None
    for f in sorted(Path(folder).glob("p*.txt")):
        pdf = int(f.stem[1:])
        if pdf >= ANSWERS_START[lang]:
            break
        text = f.read_text("utf-8")
        flat = text.translate(BN_DIG)
        m = re.search(r"(?:Chapter|অধ্যায়|অধ্যায়)\s*(\d{1,2})\b", flat)
        if m and 1 <= int(m.group(1)) <= 17:
            found = int(m.group(1))
            # OCR often reads Bangla ৪ as 8: accept only the same chapter or the next one.
            if chap is None and found == 1 or chap is not None and found in (chap, chap + 1):
                chap = found
            elif chap is not None and found == 8 and chap + 1 == 4:
                chap = 4
        printed = pdf - OFFSET
        if chap is None or printed < 1:
            continue
        lines = []
        for ln in text.splitlines():
            s = ln.strip()
            if not s or re.fullmatch(r"[২2][০0][২2][৬6]", s) or s.startswith("ফর্মা") or s.startswith("Forma"):
                continue
            if re.match(r"^((অধ্যায়|অধ্যায়)\s*[০-৯\d]+\.|Chapter\s*\d+\.)", s) or re.match(r"^[০-৯\d]+\s*(গণিত|Mathematics)", s) or s in ("গণিত",):
                continue
            lines.append(s)
        # paragraphs: join lines, break on blank lines in the original
        paras, cur = [], []
        for block in re.split(r"\n\s*\n", "\n".join(l for l in text.splitlines())):
            b = " ".join(x.strip() for x in block.splitlines() if x.strip() in lines)
            if b:
                cur.append(b)
                if sum(len(c) for c in cur) >= 350:
                    paras.append(" ".join(cur)); cur = []
        if cur:
            if paras and sum(len(c) for c in cur) < 150:
                paras[-1] += " " + " ".join(cur)
            else:
                paras.append(" ".join(cur))
        for i, p in enumerate(paras):
            letters = len(re.findall(r"[ঀ-৿A-Za-z]", p))
            if letters < 40 or letters / max(len(p), 1) < 0.45:  # skip formula-only OCR noise
                continue
            out.append({
                "subject": "math", "language": lang,
                "book": "NCTB গণিত (৯ম-১০ম), ২০২৬" if lang == "bn" else "NCTB Mathematics Classes IX-X (English version), 2026",
                "klass": "9-10", "chapter_no": chap, "chapter": BN_CH[chap], "chapter_en": EN_CH[chap],
                "page": printed, "text": p[:1500], "keywords": "", "verified": False, "source_type": "ocr",
            })
    return out

bn = build("/tmp/ocr/out/bn", "bn")
en = build("/tmp/ocr/out/en", "en")
dst = Path(sys.argv[1])
(dst / "nctb_math_bn.json").write_text(json.dumps(bn, ensure_ascii=False, indent=0), "utf-8")
(dst / "nctb_math_en.json").write_text(json.dumps(en, ensure_ascii=False, indent=0), "utf-8")
print(len(bn), len(en))
