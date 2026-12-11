"""Creative questions (stem + ক/খ/গ/ঘ in one input) and drawn output (graphs and statistics charts). Problems are not from the books."""
from app.solvers import solve

CQ_PHY = """একটি গাড়ি স্থির অবস্থা থেকে যাত্রা শুরু করে ২ মি/সে² সুষম ত্বরণে ১০ সেকেন্ড চলল। গাড়িটির ভর ১০০০ কেজি।
ক. ত্বরণ কাকে বলে?
খ. সুষম বেগে চলমান বস্তুর ত্বরণ শূন্য কেন? ব্যাখ্যা কর।
গ. ১০ সেকেন্ড পর গাড়িটির বেগ কত?
ঘ. গাড়িটির উপর প্রযুক্ত বল কত?"""

CQ_MATH = """P = x^2 - 7x + 12 এবং Q = x^3 - 8
ক. P কে উৎপাদকে বিশ্লেষণ কর।
খ. Q কে উৎপাদকে বিশ্লেষণ কর।
গ. P = 0 হলে x এর মান নির্ণয় কর।"""

CQ_CHEM = """2Mg + O2 → 2MgO বিক্রিয়ায় ১২ গ্রাম Mg অংশ নেয়।
ক. মোল কাকে বলে?
খ. Mg একটি ধাতু কেন? ব্যাখ্যা কর।
গ. উৎপন্ন MgO এর ভর কত গ্রাম?
ঘ. বিক্রিয়ায় কত লিটার O2 প্রয়োজন হবে?"""

CQ_EN = """A stone of mass 2 kg is dropped from the roof of a building 45 m high.
(a) What is free fall?
(b) Why does a feather fall slower than a stone in air? Explain.
(c) How long will the stone take to reach the ground?
(d) Find the kinetic energy of the stone when it hits the ground if its speed is 29.7 m/s."""


def _parts(client, auth, text):
    r = client.post("/ask", headers=auth, json={"text": text}).json()
    assert r["kind"] == "creative", r
    return {p["part"]: p for p in r["parts"]}


def _val(p):
    return str(p.get("answer"))


def test_creative_physics(client, auth):
    p = _parts(client, auth, CQ_PHY)
    assert set(p) == {"ক", "খ", "গ", "ঘ"}
    assert "২০" in _val(p["গ"]) or "20" in _val(p["গ"])
    assert "২০০০" in _val(p["ঘ"]) or "2000" in _val(p["ঘ"])
    for k in "গঘ":
        assert p[k].get("steps") and p[k].get("hint")


def test_creative_math_carries_stem(client, auth):
    p = _parts(client, auth, CQ_MATH)
    a = _val(p["গ"])
    assert ("3" in a or "৩" in a) and ("4" in a or "৪" in a)


def test_creative_chemistry(client, auth):
    p = _parts(client, auth, CQ_CHEM)
    assert "20" in _val(p["গ"]) or "২০" in _val(p["গ"])
    assert "5.6" in _val(p["ঘ"]) or "৫.৬" in _val(p["ঘ"])


def test_creative_english_markers(client, auth):
    p = _parts(client, auth, CQ_EN)
    assert len(p) == 4
    c, d = list(p.values())[2:]
    assert "3.03" in _val(c) or "৩.০৩" in _val(c)
    assert "882" in _val(d) or "৮৮২" in _val(d)


def test_creative_endpoint(client, auth):
    r = client.post("/ask/creative", headers=auth, json={"text": CQ_CHEM}).json()
    assert r["kind"] == "creative" and len(r["parts"]) == 4


def test_single_part_still_works(client, auth):
    r = client.post("/ask", headers=auth, json={"text": "A car starts from rest with an acceleration of 3 m/s². How far does it go in 6 s?"}).json()
    assert r["kind"] != "creative"
    assert "54" in str(r)


# ---------------------------------------------------------------- graphs and charts

def test_graph_two_lines_intersection():
    r = solve("Draw the graph of y = 2x + 1 and x + y = 4 and find the solution.")
    assert r.type_id == "graph_equation"
    assert "(1, 3)" in r.answer_en
    fig = r.extra["figure"]
    assert fig["type"] == "svg" and fig["svg"].startswith("<svg")
    assert ["0", "1"] in fig["tables"][0]["points"] and ["0", "4"] in fig["tables"][1]["points"]


def test_graph_parabola():
    r = solve("y = x^2 - 4 এর লেখচিত্র আঁক")
    assert r.type_id == "graph_equation" and "<svg" in r.extra["figure"]["svg"]


def test_histogram():
    r = solve("Draw a histogram: class 31-40, 41-50, 51-60, 61-70; frequency 5, 12, 8, 3")
    assert r.type_id == "stats_chart"
    assert r.extra["figure"]["tables"][0]["points"][1] == ["41-50", "12"]
    assert "<rect" in r.extra["figure"]["svg"]


def test_ogive_cumulative():
    r = solve("নিচের উপাত্তের অজিভ আঁক: শ্রেণি ১০-২০, ২০-৩০, ৩০-৪০; গণসংখ্যা ৪, ৯, ৭")
    assert r.type_id == "stats_chart"
    pts = r.extra["figure"]["tables"][0]["points"]
    assert [p[1] for p in pts] == ["0", "4", "13", "20"]


def test_frequency_polygon_and_pie():
    r = solve("Draw a frequency polygon: 10-20: 5, 20-30: 8, 30-40: 12, 40-50: 6")
    assert r.type_id == "stats_chart" and "<svg" in r.extra["figure"]["svg"]
    r = solve("Draw a pie chart: Rice 40, Wheat 25, Fish 20, Others 15")
    assert r.type_id == "stats_chart" and "<svg" in r.extra["figure"]["svg"]


def test_figure_reaches_api(client, auth):
    r = client.post("/ask", headers=auth, json={"text": "Draw a histogram: 10-20: 5, 20-30: 8, 30-40: 12, 40-50: 6"}).json()
    assert "<svg" in str(r.get("figure"))
