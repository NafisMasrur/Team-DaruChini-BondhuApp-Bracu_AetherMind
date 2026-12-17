"""Graph and statistics fixes from the 17 Dec graph test.

1. A head count ("২০ জন শিক্ষার্থীর", "20 students") is not a data value.
2. Bar charts exist and are not refused as off-topic.
3. A trip told in stages (rest -> 20 m/s in 4 s -> uniform 6 s -> stop in 4 s) gives 200 m, not 0 m.
4. A distance-time graph gives the speed (slope) and draws the graph.
"""
import pytest

from app.ai_guard import prefilter
from app.solvers import solve

MARKS = "41, 43, 45, 46, 48, 50, 47, 49, 51, 52, 55, 53, 54, 56, 58, 60, 57, 61, 63, 65"
TABLE = "41-45: 3; 46-50: 5; 51-55: 5; 56-60: 4; 61-65: 3"


@pytest.mark.parametrize("q", [
    f"২০ জন শিক্ষার্থীর নম্বর: {MARKS}। শ্রেণি ব্যবধান 5 নিয়ে গণসংখ্যা সারণি তৈরি কর ও আয়তলেখ আঁক।",
    f"Marks of 20 students: {MARKS}. Taking class interval 5, make a frequency table and draw a histogram.",
])
def test_head_count_is_not_data(q):
    r = solve(q)
    assert r and r.type_id == "stats_chart"
    text = " ".join(s.en for s in r.steps)
    assert TABLE in text, text
    assert "20-24" not in text
    assert r.extra["figure"]["svg"].startswith("<svg")


def test_head_count_mean():
    r = solve(f"২০ জন শিক্ষার্থীর নম্বর: {MARKS}। গড় নির্ণয় কর।")
    assert r and "52.7" in r.answer_en


@pytest.mark.parametrize("q,top,low,total", [
    ("Draw a bar chart of favourite subjects: Maths 12, Science 8, English 6, Bangla 10", "Maths", "English", "36"),
    ("স্তম্ভলেখ আঁক: সোমবার 5, মঙ্গলবার 8, বুধবার 3, বৃহস্পতিবার 6", "মঙ্গলবার", "বুধবার", "22"),
    ("Draw a bar graph of rainfall: January 20, February 35, March 50", "March", "January", "105"),
])
def test_bar_chart(q, top, low, total):
    r = solve(q)
    assert r and r.type_id == "stats_chart", q
    assert f"highest {top}" in r.answer_en and f"lowest {low}" in r.answer_en and f"total {total}" in r.answer_en
    svg = r.extra["figure"]["svg"]
    assert svg.startswith("<svg") and svg.count("<rect") >= 4
    assert prefilter(q)["verdict"] == "allow"


def test_bar_chart_not_refused_by_guard():
    # "favourite" is an off-topic word, but a chart with numbers is study work
    assert prefilter("Draw a bar chart of favourite subjects: Maths 12, Science 8")["verdict"] == "allow"
    assert prefilter("what is your favourite movie")["verdict"] == "refuse"


@pytest.mark.parametrize("q,dist", [
    ("A car starts from rest, reaches 20 m/s in 4 s, moves uniformly for 6 s, then stops in 4 s. "
     "Find the total distance travelled.", "200 m"),
    ("gari stir obostha theke 4 s e 20 m/s beg e pouchay, tarpor 6 s sushom bege chole, tarpor 4 s e theme jay. "
     "mot durotto koto?", "200 m"),
    ("একটি গাড়ি স্থির অবস্থা থেকে যাত্রা শুরু করে 5 সেকেন্ডে 10 মি/সে বেগ প্রাপ্ত হয়, তারপর 10 সেকেন্ড সুষম বেগে চলে, "
     "তারপর 5 সেকেন্ডে থেমে যায়। মোট দূরত্ব কত?", "150 m"),
])
def test_motion_in_stages(q, dist):
    r = solve(q)
    assert r and r.type_id == "phy_motion_stages", (q, r and r.type_id)
    assert r.answer_en.startswith(f"distance = {dist}"), r.answer_en
    assert r.extra["figure"]["svg"].startswith("<svg")


def test_single_stage_stays_with_equations_of_motion():
    r = solve("A car starts from rest and reaches 20 m/s in 4 s. Find the distance travelled.")
    assert r and r.type_id == "phy_motion" and "40 m" in r.answer_en


@pytest.mark.parametrize("q", [
    "A distance-time graph is a straight line from (0, 0) to (5, 50). Find the speed.",
    "Distance-time data: t = 0, 1, 2, 3 and s = 0, 10, 20, 30. Find the speed and draw the graph.",
])
def test_distance_time_graph(q):
    r = solve(q)
    assert r and r.type_id == "phy_dt_graph", (q, r and r.type_id)
    assert "speed = 10 m/s" in r.answer_en
    assert r.extra["figure"]["svg"].startswith("<svg")


def test_distance_time_changing_speed():
    r = solve("A distance-time graph passes through (0, 0), (2, 10) and (4, 30). Find the speeds.")
    assert r and r.type_id == "phy_dt_graph"
    assert "0–2 s: 5 m/s" in r.answer_en and "2–4 s: 10 m/s" in r.answer_en and "average speed = 7.5 m/s" in r.answer_en
