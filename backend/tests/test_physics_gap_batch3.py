"""Physics batch 3: remaining taxonomy partials, custom variants BN/EN/Banglish."""
import pytest
from app.solvers import solve

CASES = [
    # friction work (was: friction ignored)
    ("100 N বল দিয়ে 10 m সরানো হলো, ঘর্ষণ বল 10 N হলে নিট কৃতকাজ কত?", "900"),
    ("A 50 N force moves a box 4 m against 10 N friction. Net work koto?", "160"),
    # rebound momentum (was: p instead of Δp)
    ("100 g ভরের বল 10 m/s বেগে দেয়ালে আঘাত করে একই বেগে ফিরে এলো, ভরবেগের পরিবর্তন কত?", "2"),
    ("A 0.5 kg ball hits a wall at 8 m/s and rebounds at 6 m/s. Change in momentum koto?", "7"),
    # displacement
    ("একটি বস্তু 3 m পূর্বে ও 4 m উত্তরে গেল, সরণ কত?", "5"),
    ("A man walks 60 m east then 80 m north. Displacement koto?", "100"),
    # reflection angle
    ("আপতন কোণ 30 ডিগ্রি হলে প্রতিফলন কোণ কত?", "30"),
    ("দুটি দর্পণ পরস্পর 90 ডিগ্রিতে আছে, প্রথম দর্পণে আপতন কোণ 30 ডিগ্রি হলে দ্বিতীয় দর্পণ থেকে প্রতিফলন কোণ কত?", "30"),
    # throw height
    ("10 kg ভরের বস্তু 100 m/s বেগে উপরে ছোড়া হলো, সর্বোচ্চ উচ্চতা কত?", "510.2"),
    ("A ball thrown up at 20 m/s, maximum height koto?", "20.41"),
    # motor efficiency (was stolen by lens power)
    ("মোটর 1000 W ক্ষমতায় 15 s এ 100 kg ভর 10 m তুলল, কর্মদক্ষতা কত?", "65.33"),
    ("A 500 W motor lifts 50 kg by 6 m in 10 s. Efficiency koto?", "58.8"),
    # pendulum ratio
    ("দোলকের দৈর্ঘ্য 4 গুণ করলে পর্যায়কাল কত গুণ হবে?", "2"),
    ("Pendulum length 9 times korle period koto gun?", "3"),
    # wavelength two media
    ("টিউনিং ফর্কের কম্পাঙ্ক 1000 Hz, বাতাসে শব্দের বেগ 340 m/s ও পানিতে 1480 m/s হলে তরঙ্গদৈর্ঘ্য দুই মাধ্যমে কত?", "1.48"),
    # batch1/2 wording fixes
    ("2টি 1.5 V কোষ শ্রেণিতে যুক্ত করলে মোট বিভব কত?", "3"),
    ("98.4 ডিগ্রি ফারেনহাইট সেলসিয়াসে কত?", "36.89"),
    ("শব্দের বেগ 10 ডিগ্রি তাপমাত্রায় 338 m/s হলে 30 ডিগ্রিতে কত?", "350"),
    ("ইউরেনিয়াম-238 আলফা ক্ষয়ে কন্যা মৌলের পারমাণবিক সংখ্যা ও ভর সংখ্যা কত? Z=92", "90"),
    ("দুটি সমতল দর্পণ 50 ডিগ্রি কোণে রাখলে কয়টি প্রতিবিম্ব গঠিত হবে?", "6"),
]

@pytest.mark.parametrize("q,expected", CASES)
def test_batch3(q, expected):
    r = solve(q)
    assert r is not None, q
    assert expected in r.answer_en, (q, r.type_id, r.answer_en)

def test_no_steal():
    # plain work without friction stays phy_work; staged efficiency stays staged
    assert solve("100 N বল দিয়ে 10 m সরালে কৃতকাজ কত?").type_id == "phy_work"
    assert solve("4 ধাপে প্রতিবার 10% শক্তি অপচয় হলে মোট কর্মদক্ষতা কত?").type_id == "phy_efficiency_stages"
