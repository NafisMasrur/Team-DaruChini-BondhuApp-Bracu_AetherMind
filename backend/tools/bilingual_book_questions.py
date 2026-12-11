"""Give every checked book question a Bangla and an English text (`text_bn`, `text_en`), checked by hand on 2026-12-10.

Where the other language's NCTB book has the same question, its own wording is used (`page_xx`/`book_xx` say
where). Where it doesn't (or OCR lost it), a careful translation is written here and marked `translated_xx`,
and the app says so. Bondhu always solves the original checked `text`; these are only what the student reads.
Run from backend/:  python -m tools.bilingual_book_questions
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BN_BOOK = {"math": "nctb_math_bn", "physics": "nctb_physics_bn", "chemistry": "nctb_chemistry_bn"}
BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")

# index in data/book_questions.json -> ("book" | "translated", Bangla text, distinctive words to find the page)
BANGLA = {
    6: ("translated", "13 এর বর্গমূল নির্ণয় করো এবং তিন দশমিক স্থান পর্যন্ত এর আসন্ন মান লেখো।", None),
    7: ("translated", "100 জন শিক্ষার্থীর মধ্যে 88 জন বাংলায়, 80 জন গণিতে এবং 70 জন উভয় বিষয়ে পাস করেছে। তথ্যগুলো ভেনচিত্রে প্রকাশ করো এবং কতজন শিক্ষার্থী উভয় বিষয়ে ফেল করেছে তা নির্ণয় করো।", None),
    8: ("book", "একটি টাওয়ারের পাদদেশ থেকে 75 মিটার দূরে ভূতলস্থ কোনো বিন্দুতে টাওয়ারের শীর্ষের উন্নতি 30° হলে, টাওয়ারের উচ্চতা নির্ণয় করো।", "টাওয়ারের পাদদেশ থেকে 75 মিটার"),
    9: ("book", "একটি গাছের উচ্চতা 105 মিটার। গাছটির শীর্ষ থেকে ভূমির কোনো বিন্দুতে উন্নতি কোণ 60° তৈরি করলে, গাছটির গোড়া থেকে ভূতলস্থ বিন্দুটির দূরত্ব নির্ণয় করো।", "একটি গাছের উচ্চতা 105 মিটার"),
    10: ("book", "18 মিটার লম্বা একটি মই একটি দেওয়ালের ছাদ বরাবর ঠেস দিয়ে ভূমির সঙ্গে 45° কোণ উৎপন্ন করে। দেওয়ালটির উচ্চতা নির্ণয় করো।", "18 মিটার লম্বা একটি মই"),
    11: ("book", "কোনো স্থান থেকে একটি মিনারের দিকে 60 মিটার এগিয়ে আসলে মিনারের শীর্ষ বিন্দুর উন্নতি 45° থেকে 60° হয়। মিনারটির উচ্চতা নির্ণয় করো।", "মিনারের দিকে 60 মিটার"),
    12: ("translated", "3 মিটার লম্বা একটি মই ভূমির সাথে 60° কোণ তৈরি করে একটি দেওয়ালের শীর্ষ স্পর্শ করে। দেওয়ালটির উচ্চতা নির্ণয় করো।", None),
    # The Bangla book asks selling : buying here, the English one buying : selling, so this one is translated.
    13: ("translated", "একটি দ্রব্য ক্রয় করে 28% ক্ষতিতে বিক্রয় করা হলো। ক্রয়মূল্য ও বিক্রয়মূল্যের অনুপাত নির্ণয় করো।", None),
    14: ("book", "প্রথম 50টি স্বাভাবিক সংখ্যার যোগফল নির্ণয় করো।", "প্রথম 50টি স্বাভাবিক সংখ্যার যোগফল নির্ণয়"),
    15: ("book", "13 + 20 + 27 + 34 + ··· + 111 ধারাটির পদ সংখ্যা কত?", "ধারাটির পদ সংখ্যা কত"),
    16: ("book", "কোনো সমান্তর ধারার 12 তম পদ 77 হলে, এর প্রথম 23টি পদের সমষ্টি কত?", "প্রথম 23টি পদের সমষ্টি"),
    17: ("book", "12 + 24 + 48 + ··· + 768 ধারাটির সমষ্টি কত?", "768 ধারাটির সমষ্টি"),
    18: ("translated", "প্রথম 20টি স্বাভাবিক সংখ্যার যোগফল নির্ণয় করো।", None),
    19: ("book", "কোনো সমান্তর ধারার 17 তম পদ 43 হলে, এর প্রথম 33টি পদের সমষ্টি নির্ণয় করো।", "17 তম পদ 43"),
    20: ("translated", "ABC ও DEF ত্রিভুজ দুইটি সদৃশ এবং এদের অনুরূপ বাহু AB ও DE এর অনুপাত 3 : 4 হলে, ত্রিভুজ দুইটির ক্ষেত্রফলের অনুপাত নির্ণয় করো।", None),
    21: ("book", "কোনো ত্রিভুজের দুই বাহুর দৈর্ঘ্য যথাক্রমে 9 সে.মি. ও 10 সে.মি. এবং এদের অন্তর্ভুক্ত কোণ 60°। ত্রিভুজটির ক্ষেত্রফল নির্ণয় করো।", "এদের অন্তর্ভূক্ত কোণ 60°"),
    22: ("book", "একটি ত্রিভুজের তিনটি বাহুর দৈর্ঘ্য যথাক্রমে 7 সে.মি., 8 সে.মি. ও 9 সে.মি.। এর ক্ষেত্রফল নির্ণয় করো।", "একটি ত্রিভুজের তিনটি বাহুর দৈর্ঘ্য যথাক্রমে 7"),
    24: ("translated", "একটি সুষম ষড়ভুজের প্রতিটি বাহুর দৈর্ঘ্য 5 সে.মি. হলে, এর ক্ষেত্রফল নির্ণয় করো।", None),
    25: ("book", "একটি বৃত্তের ব্যাসার্ধ 8 সে.মি. এবং একটি বৃত্তচাপ কেন্দ্রে 56° কোণ উৎপন্ন করলে, বৃত্তচাপের দৈর্ঘ্য এবং বৃত্তকলার ক্ষেত্রফল নির্ণয় করো।", "56° কোণ উৎপন্ন করলে"),
    26: ("book", "একটি বৃত্তের ব্যাসার্ধ 14 সে.মি. এবং বৃত্তচাপ কেন্দ্রে 75° কোণ উৎপন্ন করে। বৃত্তাংশের ক্ষেত্রফল নির্ণয় করো।", "ব্যাসার্ধ 14 সে.মি"),
    27: ("translated", "10 kg ভরের একটি বস্তুতে বল প্রয়োগ করে গতি সৃষ্টি করা হলো। এর গতিশক্তি 80 J হলে, বস্তুটির বেগ কত?", None),
    29: ("translated", "একটি 10 μF ধারককে 12 V বিভব পার্থক্যে যুক্ত করা হলো। ধারকটিতে কী পরিমাণ শক্তি সঞ্চিত থাকবে?", None),
    31: ("book", "5 মোল CO₂ গ্যাসের প্রমাণ অবস্থায় আয়তন কত?", "গ্যাসের প্রমাণ অবস্থায় আয়তন কত"),
    32: ("book", "প্রমাণ অবস্থায় 10 গ্রাম হাইড্রোজেন গ্যাসের আয়তন কত?", "10 গ্রাম হাইড্রোজেন"),
}
# Bangla-book questions that also appear in the English list: use the English book's own text.
SAME_AS = {3: 23, 4: 28, 5: 30}
ENGLISH = {
    0: ("book", "If the lengths of two sides of a triangle are respectively 4 cm and 9 cm, what can the length of the third side be?"),
    1: ("translated", "From a point on the ground 20 metres away from the foot of a tree, the angle of elevation of the top of the tree is 60°. Find the height of the tree."),
    2: ("book", "If the ratio of two numbers is 3 : 4 and their L.C.M. is 180, find the two numbers."),
    31: ("book", "What is the volume of 5 mole CO₂ gas at standard temperature and pressure?"),  # OCR read CO₂ as "CO,"
}


def find_page(subject: str, words: str):
    words = words.translate(BN_DIGITS)
    for ch in json.loads((ROOT / "data" / f"{BN_BOOK[subject]}.json").read_text(encoding="utf-8")):
        if words in ch["text"].translate(BN_DIGITS):
            return ch["page"], ch["book"]
    raise SystemExit(f"Not in the Bangla book: {words}")


def main():
    path = ROOT / "data" / "book_questions.json"
    bank = json.loads(path.read_text(encoding="utf-8"))
    for q in bank:
        for k in [k for k in q if re.match(r"(text|page|book|translated)_(bn|en)$", k)]:
            del q[k]
        q[f"text_{q['language']}"], q[f"page_{q['language']}"], q[f"book_{q['language']}"] = q["text"], q["page"], q["book"]
    for i, (kind, text, words) in BANGLA.items():
        q = bank[i]
        q["text_bn"] = text
        if kind == "book":
            q["page_bn"], q["book_bn"] = find_page(q["subject"], words)
        else:
            q["translated_bn"] = True
    for bn_i, en_i in SAME_AS.items():
        bank[bn_i]["text_en"], bank[bn_i]["page_en"], bank[bn_i]["book_en"] = bank[en_i]["text"], bank[en_i]["page"], bank[en_i]["book"]
        bank[en_i]["text_bn"], bank[en_i]["page_bn"], bank[en_i]["book_bn"] = bank[bn_i]["text"], bank[bn_i]["page"], bank[bn_i]["book"]
    for i, (kind, text) in ENGLISH.items():
        bank[i]["text_en"] = text
        if kind == "translated":
            bank[i]["translated_en"] = True
        else:
            bank[i]["book_en"] = bank[i]["book"].replace("NCTB গণিত (৯ম-১০ম), ২০২৬", "NCTB Mathematics Classes IX-X (English version), 2026")
    missing = [i for i, q in enumerate(bank) if not (q.get("text_bn") and q.get("text_en"))]
    assert not missing, missing
    path.write_text(json.dumps(bank, ensure_ascii=False, indent=1), encoding="utf-8")
    print("bilingual:", len(bank), "| Bangla from the book:", sum("page_bn" in q for q in bank),
          "| translated to Bangla:", sum(bool(q.get("translated_bn")) for q in bank))


if __name__ == "__main__":
    main()
