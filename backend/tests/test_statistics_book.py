"""NCTB General Math 9-10, chapter 17 (statistics): the book's own worked examples, exercise 17 and the sample
questions, in Bangla and English, plus the word problems and loose table formats students type.
Expected answers are the book's printed answers where it prints one."""
import pytest

from app import solvers

T1 = "14, 14, 14, 13, 12, 13, 10, 10, 11, 12, 11, 10, 9, 8, 9, 11, 10, 10, 8, 9, 7, 6, 6, 6, 6, 7, 8, 9, 9, 8, 7"
M7 = ("76, 65, 98, 79, 64, 68, 56, 73, 83, 57, 55, 92, 45, 77, 87, 46, 32, 75, 89, 48, 97, 88, 65, 73, 93, 58, 41, 69, 63, 39, "
      "84, 56, 45, 73, 93, 62, 67, 69, 65, 53, 78, 64, 85, 53, 73, 34, 75, 82, 67, 62")

BOOK = [
    # Example 1: frequency table from raw data, class interval 3 (book: 11, 13, 7)
    (f"শ্রীমঙ্গলে জানুয়ারি মাসের তাপমাত্রা: {T1.replace(', ', '°, ')}°. শ্রেণি ব্যবধান 3 নিয়ে গণসংখ্যা নিবেশন সারণি তৈরি করো",
     "statistics", "6-8: 11, 9-11: 13, 12-14: 7"),
    (f"Temperatures in January: {T1}. Make a frequency distribution table taking class interval 3", "statistics", "6-8: 11, 9-11: 13, 12-14: 7"),
    (f"Make a cumulative frequency table with class interval 3: {T1}", "statistics", "6-8: 11, 9-11: 13, 12-14: 7; cumulative 11, 24, 31"),
    # Example 5: midpoints 35.5 ... 95.5
    ("Class interval 31-40 41-50 51-60 61-70 71-80 81-90 91-100 Frequency 6 8 10 12 5 7 2 find the midpoints",
     "statistics", "midpoints 35.5, 45.5, 55.5, 65.5, 75.5, 85.5, 95.5"),
    # Example 7: mean 61.9
    ("শ্রেণি ব্যাপ্তি | 25 — 34 | 35 — 44 | 45 —54 | 55-64 | 65 _74 | 75 — 84 | 85-94 গণসংখ্যা 5 10 15 20 30 16 4 গাণিতিক গড় নির্ণয় কর",
     "statistics", "mean 61.9"),
    ("Class interval 25-34 35-44 45-54 55-64 65-74 75-84 85-94 Frequency 5 10 15 20 30 16 4. Find the arithmetic mean by the short-cut method",
     "statistics", "mean 61.9"),
    # Example 8: short-cut mean 19.21
    ("Production cost 2-6 6-10 10-14 14-18 18-22 22-26 26-30 30-34 Frequency 1 9 21 47 52 36 19 3. Find the mean by short-cut method",
     "statistics", "mean 19.21"),
    # Example 9: weighted mean 77.14
    ("পাশের হার (%) 70 80 50 90 60 85 শিক্ষার্থীর সংখ্যা 80 120 100 225 135 300 গড় পাশের হার নির্ণয় কর", "statistics", "weighted mean 77.14"),
    ("Rate of passing (%) 70 80 50 90 60 85 Number of students 80 120 100 225 135 300. Find the mean rate of passing", "statistics", "weighted mean 77.14"),
    # Examples 10 and 11: median of a discrete table (165, 75)
    ("৫১ জন শিক্ষার্থীর উচ্চতা (সে.মি.) 150 155 160 165 170 175 গণসংখ্যা 4 6 12 16 8 5 মধ্যক নির্ণয় কর", "statistics", "median 165"),
    ("Height (cm) 150 155 160 165 170 175 Frequency 4 6 12 16 8 5. Find the median", "statistics", "median 165"),
    ("প্রাপ্ত নম্বর 40 45 50 55 60 70 80 85 90 95 100 গণসংখ্যা 2 4 4 3 7 10 16 6 4 3 1 মধ্যক নির্ণয় কর", "statistics", "median 75"),
    # Example 12: grouped median 48.96
    ("সময় (সেকেন্ড) 30 — 35 | 36 — 41 | 42 — 47 | 48 — 53 | 54 — 59 | 60 — 65 গণসংখ্যা 3 10 18 25 8 6 মধ্যক নির্ণয় করো", "statistics", "median 48.96"),
    ("Time (sec.) 30-35 36-41 42-47 48-53 54-59 60-65 Frequency 3 10 18 25 8 6. Determine the median", "statistics", "median 48.96"),
    # Examples 13-15: grouped mode (66.71, 49.33, 42.67)
    ("Class interval 31-40 41-50 51-60 61-70 71-80 81-90 91-100 Frequency 4 6 8 12 9 7 4. Find the mode", "statistics", "mode 66.71"),
    ("শ্রেণি 41-50 51-60 61-70 71-80 গণসংখ্যা 25 20 15 8 প্রচুরক নির্ণয় করো", "statistics", "mode 49.33"),
    ("Class 41-50 51-60 61-70 71-80 Frequency 25 20 15 8 find mode", "statistics", "mode 49.33"),
    ("Class 11 — 20 | 21 —30 | 31 —40 | 41 —50 Frequency 4 16 20 25 find mode", "statistics", "mode 42.67"),
    # Exercise 17, question 7: table with a suitable interval, then the short-cut mean
    (f"৯ম শ্রেণির ৫০ জন শিক্ষার্থীর গণিতে প্রাপ্ত নম্বর: {M7}. উপযুক্ত শ্রেণিব্যাপ্তি নিয়ে গণসংখ্যা নিবেশন সারণি তৈরি করো এবং সংক্ষিপ্ত পদ্ধতিতে গড় নির্ণয় করো",
     "statistics", "30-39: 3, 40-49: 5, 50-59: 7, 60-69: 13, 70-79: 10, 80-89: 7, 90-99: 5; mean 67.1"),
    # Sample MCQ 3 and 4 (9.5, 9.5)
    ("তাপমাত্রা 10, 9, 8, 6, 11, 12, 7, 13, 14, 5 এর গড় কত?", "statistics", "mean 9.5"),
    ("Temperatures 10, 9, 8, 6, 11, 12, 7, 13, 14, 5. Find the median", "statistics", "median 9.5"),
    # Sample creative question 5 (a) median class, (b) mode
    ("শ্রেণিব্যাপ্তি 45-49 50-54 55-59 60-64 65-69 70-74 গণসংখ্যা 4 8 10 20 12 6 মধ্যক শ্রেণি নির্ণয় কর", "statistics", "median class 60-64"),
    ("Class interval 45-49 50-54 55-59 60-64 65-69 70-74 Frequency 4 8 10 20 12 6 find the mode", "statistics", "mode 62.78"),
    # Sample short-answer question 6 (a), (b), (c)
    ("উপাত্তের পরিসর 42 এবং সর্বোচ্চ মান 79 হলে, সর্বনিম্ন মান নির্ণয় করো", "stats_word", "lowest value 38"),
    ("If the range of a dataset is 42 and the maximum value is 79, find the minimum value", "stats_word", "lowest value 38"),
    ("কোনো শ্রেণিব্যাপ্তির নিম্নসীমা a এবং শ্রেণি মধ্যমান c হলে, এর উর্ধ্বসীমা নির্ণয় করো", "stats_word", "upper limit 2c − a"),
    ("In mode calculation, if L = 40, f1 = 3, f2 = 5 and h = 8, then calculate the mode", "stats_word", "mode 43"),
    ("প্রচুরক নির্ণয়ের ক্ষেত্রে, L = 40, f₁ = 3, f₂ = 5 এবং h = 8 হলে, প্রচুরক নির্ণয় করো", "stats_word", "mode 43"),
]

WORD = [
    ("২০ জন ছাত্রের গড় নম্বর ৫০ এবং ৩০ জন ছাত্রীর গড় নম্বর ৬০ হলে সবার গড় কত?", "stats_word", "combined mean 56"),
    ("The mean of 20 boys is 50 and the mean of 30 girls is 60. Find the combined mean", "stats_word", "combined mean 56"),
    ("The mean of 5 numbers is 20. If one number is removed the mean becomes 18. Find the removed number.", "stats_word", "removed number 28"),
    ("৫টি সংখ্যার গড় ২০। একটি সংখ্যা বাদ দিলে গড় ১৮ হয়। বাদ দেওয়া সংখ্যাটি কত?", "stats_word", "removed number 28"),
    ("The average of 10 numbers is 15. If a new number is added the average becomes 16. Find the new number", "stats_word", "added number 26"),
    ("The mean of 20 numbers is 30. Later it was found that 45 was wrongly read as 54. Find the correct mean", "stats_word", "correct mean 29.55"),
    ("২০টি সংখ্যার গড় ৩০। পরে দেখা গেল ৪৫ এর স্থলে ভুলবশত ৫৪ লেখা হয়েছিল। শুদ্ধ গড় নির্ণয় কর", "stats_word", "correct mean 29.55"),
    ("mean of 4, 7, x, 10 is 8, find x", "stats_word", "x = 11"),
    ("৪, ৭, x, ১০ এর গড় ৮ হলে x এর মান কত?", "stats_word", "x = 11"),
    ("8 টি সংখ্যার গড় 12 হলে তাদের সমষ্টি কত?", "stats_word", "sum 96"),
    # missing frequencies from the mean (and the total)
    ("Class 10-20 20-30 30-40 40-50 50-60 Frequency 5 f 10 6 4 and the mean is 33. Find f", "statistics", "f = 11.25"),
    ("শ্রেণি 0-10 10-20 20-30 30-40 40-50 গণসংখ্যা 5 x 10 y 7, মোট গণসংখ্যা 40 এবং গড় 26 হলে x ও y নির্ণয় কর", "statistics", "x = 9, y = 9"),
    # loose table formats
    ("Class 31-40 41-50 51-60 61-70 Frequency 4 10 6 2, find relative frequency", "statistics", "relative 0.18, 0.45, 0.27, 0.09"),
    ("শ্রেণী ব্যবধান 31–40, 41–50, 51–60, 61–70 গণসংখ্যা 4, 10, 6, 2 গড় নির্ণয় কর", "statistics", "mean 48.23"),
    ("31-40 | 4\n41-50 | 10\n51-60 | 6\n61-70 | 2\nfind median", "statistics", "median 48"),
    ("class 31 to 40, 41 to 50, 51 to 60, 61 to 70; f = 4, 10, 6, 2; find median and mode", "statistics", "median 48, mode 47"),
    ("Draw a pie chart: Rice 40, Wheat 25, Fish 20, Others 15", "stats_chart", "Pie chart angles: Rice 144°, Wheat 90°, Fish 72°, Others 54° (see figure)"),
]


@pytest.mark.parametrize("text,type_id,answer", BOOK + WORD)
def test_statistics_book(text, type_id, answer):
    r = solvers.solve(text)
    assert r is not None, text
    assert (r.type_id, r.answer_en) == (type_id, answer)
    d = r.to_dict("bn")
    assert d["steps"] and d["answer"] and r.hint_en


def test_steps_follow_the_book():
    r = solvers.solve("Time (sec.) 30-35 36-41 42-47 48-53 54-59 60-65 Frequency 3 10 18 25 8 6. Determine the median")
    en = " | ".join(s.en for s in r.steps)
    assert "L = 48, Fc = 31, fm = 25, h = 6" in en and "median = L + (n/2 − Fc) × h/fm" in en and "Example 12 (page 366" in en
    bn_ = " | ".join(s.bn for s in r.steps)
    assert "উদাহরণ ১২ (পৃষ্ঠা ৩৩৮)" in bn_
    r = solvers.solve("Production cost 2-6 6-10 10-14 14-18 18-22 22-26 26-30 30-34 Frequency 1 9 21 47 52 36 19 3. mean")
    en = " | ".join(s.en for s in r.steps)
    assert "Take a = 20" in en and "Σfu = -37" in en
    r = solvers.solve(f"Temperatures in January: {T1}. Make a frequency distribution table taking class interval 3")
    en = " | ".join(s.en for s in r.steps)
    assert "range = (14 − 6) + 1 = 9" in en and "tally ||||/ ||||/ |" in en


def test_polygon_and_histogram_numbers():
    r = solvers.solve("ওজন (কিলোগ্রাম) 46 — 50 | 51 — 55 | 56 — 60 | 61 — 65 | 66 — 70 গণসংখ্যা 5 10 20 15 10 আয়তলেখ ও গণসংখ্যা বহুভুজ আঁকো")
    assert r.type_id == "stats_chart"
    en = " | ".join(s.en for s in r.steps)
    assert "45.5-50.5" in en and "(48, 5)" in en and "(43, 0)" in en
