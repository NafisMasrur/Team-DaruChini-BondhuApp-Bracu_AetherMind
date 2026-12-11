"""Turn OCR pages of the NCTB Physics and Chemistry books (Bangla and English versions) into citable passages.
Chapters come from each book's contents page (printed start pages); printed page = PDF page - 5 in all four books."""
import json, re, sys
from pathlib import Path

OFFSET = 5
BOOKS = {
    "phy_bn": dict(subject="physics", language="bn", book="NCTB পদার্থবিজ্ঞান (৯ম-১০ম), ২০২৬",
                   starts=[1, 32, 62, 98, 127, 159, 186, 210, 241, 270, 298, 329, 346], last=361),
    "phy_en": dict(subject="physics", language="en", book="NCTB Physics Classes IX-X (English version), 2026",
                   starts=[1, 31, 61, 98, 127, 160, 187, 211, 242, 270, 299, 330, 347], last=361),
    "chem_bn": dict(subject="chemistry", language="bn", book="NCTB রসায়ন (৯ম-১০ম), ২০২৬",
                    starts=[1, 17, 35, 59, 82, 109, 142, 168, 206, 233, 261, 287], last=305),
    "chem_en": dict(subject="chemistry", language="en", book="NCTB Chemistry Classes IX-X (English version), 2026",
                    starts=[1, 17, 35, 59, 82, 109, 142, 168, 206, 233, 261, 287], last=305),
}
PHY = [("ভৌত রাশি এবং তাদের পরিমাপ", "Physical Quantities and Their Measurements"), ("গতি", "Motion"), ("বল", "Force"),
       ("কাজ, ক্ষমতা ও শক্তি", "Work, Power and Energy"), ("পদার্থের অবস্থা ও চাপ", "State of Matter and Pressure"),
       ("বস্তুর ওপর তাপের প্রভাব", "Effect of Heat on Matter"), ("তরঙ্গ ও শব্দ", "Waves and Sound"), ("আলোর প্রতিফলন", "Reflection of Light"),
       ("আলোর প্রতিসরণ", "Refraction of Light"), ("স্থির বিদ্যুৎ", "Static Electricity"), ("চল বিদ্যুৎ", "Current Electricity"),
       ("বিদ্যুতের চৌম্বক ক্রিয়া", "Magnetic Effects of Current"), ("তেজস্ক্রিয়তা ও ইলেকট্রনিকস", "Radioactivity and Electronics")]
CHEM = [("রসায়নের ধারণা", "Concepts of Chemistry"), ("পদার্থের অবস্থা", "States of Matter"), ("পদার্থের গঠন", "Structure of Matter"),
        ("পর্যায় সারণি", "Periodic Table"), ("রাসায়নিক বন্ধন", "Chemical Bond"), ("মোলের ধারণা ও রাসায়নিক গণনা", "Concept of Mole and Chemical Counting"),
        ("রাসায়নিক বিক্রিয়া", "Chemical Reactions"), ("রসায়ন ও শক্তি", "Chemistry and Energy"), ("এসিড-ক্ষারক সমতা", "Acid-Base Balance"),
        ("খনিজ সম্পদ: ধাতু-অধাতু", "Mineral Resources: Metal-Nonmetal"), ("খনিজ সম্পদ: জীবাশ্ম", "Mineral Resources: Fossils"),
        ("আমাদের জীবনে রসায়ন", "Chemistry in Our Lives")]


def chapter_of(printed, starts):
    ch = None
    for i, s in enumerate(starts, 1):
        if printed >= s:
            ch = i
    return ch


def build(key, folder):
    cfg = BOOKS[key]
    names = PHY if cfg["subject"] == "physics" else CHEM
    out = []
    for f in sorted(Path(folder).glob("p*.txt")):
        printed = int(f.stem[1:]) - OFFSET
        if printed < 1 or printed > cfg["last"]:
            continue
        ch = chapter_of(printed, cfg["starts"])
        text = f.read_text("utf-8")
        keep = []
        for ln in text.splitlines():
            s = ln.strip()
            if re.fullmatch(r"[২2][০0][২2][৬6]", s) or s.startswith(("ফর্মা", "Forma", "ফর্মা")):
                keep.append("")
                continue
            if re.match(r"^[০-৯\d]+\s*(পদার্থবিজ্ঞান|রসায়ন|রসায়ন|Physics|Chemistry)\s*$", s) or re.match(r"^.{0,60}\s[০-৯\d]{1,3}$", s) and len(s) < 60 and any(n[1] in s or n[0] in s for n in names):
                keep.append("")
                continue
            keep.append(s)
        paras, cur = [], []
        for block in re.split(r"\n\s*\n", "\n".join(keep)):
            b = " ".join(x for x in block.splitlines() if x)
            if b:
                cur.append(b)
                if sum(len(c) for c in cur) >= 350:
                    paras.append(" ".join(cur)); cur = []
        if cur:
            if paras and sum(len(c) for c in cur) < 150:
                paras[-1] += " " + " ".join(cur)
            else:
                paras.append(" ".join(cur))
        for p in paras:
            letters = len(re.findall(r"[ঀ-৿A-Za-z]", p))
            if letters < 40 or letters / max(len(p), 1) < 0.45:
                continue
            out.append({"subject": cfg["subject"], "language": cfg["language"], "book": cfg["book"], "klass": "9-10",
                        "chapter_no": ch, "chapter": names[ch - 1][0], "chapter_en": names[ch - 1][1], "page": printed,
                        "text": p[:1500], "keywords": "", "verified": False, "source_type": "ocr"})
    return out


if __name__ == "__main__":
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    for key in BOOKS:
        rows = build(key, src / key)
        name = {"phy_bn": "nctb_physics_bn.json", "phy_en": "nctb_physics_en.json", "chem_bn": "nctb_chemistry_bn.json", "chem_en": "nctb_chemistry_en.json"}[key]
        (dst / name).write_text(json.dumps(rows, ensure_ascii=False, indent=0), "utf-8")
        print(key, len(rows))
