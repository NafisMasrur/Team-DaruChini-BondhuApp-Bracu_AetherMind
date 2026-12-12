"""Copy the hand-checked candidates (by index in data/book_questions_candidates.json) into data/book_questions.json.
Checked 2026-12-10: each kept question's solver answer was worked out by hand. Run from backend/."""
import json
c = json.load(open("data/book_questions_candidates.json", encoding="utf-8"))
keep = [8, 15, 17, 24, 132, 136, 37, 38, 62, 63, 64, 73, 78, 80, 89, 91, 93, 95, 96, 99, 104, 107, 108, 111, 113, 116, 118,
        140, 142, 148, 149, 168, 169]
out = []
for i in keep:
    q = dict(c[i])
    if q["text"].startswith("Problem: "):
        q["text"] = q["text"][len("Problem: "):]
    out.append(q)
json.dump(out, open("data/book_questions.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out))

