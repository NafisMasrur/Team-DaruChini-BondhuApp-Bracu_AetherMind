"""Public practice material is a labelled reference, never a fuzzy answer key."""
import json

from app import practice_answers as practice


DATA = json.loads(practice.DATA.read_text(encoding="utf8"))


def mcq(row, choices=None):
    labels = "কখগঘ"
    return row["stem"]["bn"] + " " + " ".join(f"({c}) {opt}" for c, opt in zip(labels, choices or row["opts"]))


def creative(row):
    return row["stem"] + " " + " ".join(f"({part['label']}) {part['q']}" for part in row["parts"])


def test_each_public_mcq_with_its_choices():
    for row in DATA["mcq"]:
        answer = practice.lookup(mcq(row), "bn")
        assert answer and answer["answer"] == row["correct"], row["id"]
        assert answer["source"]["verified"] == row["verified"], row["id"]


def test_each_public_four_part_question():
    for row in DATA["cq"]:
        answer = practice.lookup(creative(row), "bn")
        assert answer and answer["kind"] == "creative", row["id"]
        assert [part["answer"] for part in answer["parts"]] == [part["a"][-1] for part in row["parts"]]
        assert [part["source"]["verified"] for part in answer["parts"]] == [
            part["src"] == "computed" for part in row["parts"]]


def test_no_stale_solution_for_other_numbers_or_choices():
    row = next(r for r in DATA["mcq"] if r["id"] == "math-1-m1a-1")
    assert practice.lookup(mcq(row, list(reversed(row["opts"]))), "bn")["answer"] == "14/33"
    assert not practice.lookup(mcq(row).replace("0.42", "0.37"), "bn")
    assert not practice.lookup(mcq(row, ["~", *row["opts"][1:]]), "bn")
    assert practice.key("5m") != practice.key("5M")
    assert practice.key("−৫") != practice.key("5")
    assert practice.key("x²") != practice.key("x")


def test_options_required_for_ambiguous_stem(client, auth):
    row = next(r for r in DATA["mcq"] if r["id"] == "math-1-m1b-1")
    r = client.post("/ask", headers=auth, json={"text": row["stem"]["bn"], "language": "bn"}).json()
    assert r["kind"] == "fallback" and "বিকল্প" in r["answer"]
    r = client.post("/ask", headers=auth, json={"text": mcq(row)}).json()
    assert r["kind"] == "passage" and r["source"]["source_type"] == "practice_set"


def test_history_distractor_is_only_ignored_for_exact_public_question(client, auth):
    row = next(r for r in DATA["mcq"] if r["id"] == "chemistry-1-w31")
    text = mcq(row)
    r = client.post("/ask", headers=auth, json={"text": text}).json()
    assert r["kind"] == "passage" and r["answer"] == row["correct"] and not r["source"]["verified"]
    changed = client.post("/ask", headers=auth, json={"text": text + " আরও তথ্য দাও"}).json()
    assert changed["kind"] == "refused"


def test_algebra_symbols_do_not_split_bangla_parts(client, auth):
    row = next(r for r in DATA["cq"] if r["id"] == "math-3-cq2")
    r = client.post("/ask", headers=auth, json={"text": creative(row)}).json()
    assert r["kind"] == "creative" and [p["part"] for p in r["parts"]] == list("কখগঘ")
    assert all(p["source"]["item_id"] == row["id"] for p in r["parts"])
    assert not practice.lookup(creative(row).replace("= 3", "= 81", 1), "bn")
