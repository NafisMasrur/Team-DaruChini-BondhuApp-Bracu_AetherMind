"""NCTB Physics (class 9-10, 2026) numerical problem types, by chapter. Each is a small formula topic."""
import sympy as sp

from .science import Formula, Topic, Var, register_topic

S = sp.Symbol
E = sp.Eq
G = 9.8
PHY = "physics"

CHAPTERS_PHY = {1: ("ভৌত রাশি এবং তাদের পরিমাপ", "Physical Quantities and Their Measurements"), 2: ("গতি", "Motion"), 3: ("বল", "Force"),
                4: ("কাজ, ক্ষমতা ও শক্তি", "Work, Power and Energy"), 5: ("পদার্থের অবস্থা ও চাপ", "State of Matter and Pressure"),
                6: ("বস্তুর ওপর তাপের প্রভাব", "Effect of Heat on Matter"), 7: ("তরঙ্গ ও শব্দ", "Waves and Sound"),
                8: ("আলোর প্রতিফলন", "Reflection of Light"), 9: ("আলোর প্রতিসরণ", "Refraction of Light"), 10: ("স্থির বিদ্যুৎ", "Static Electricity"),
                11: ("চল বিদ্যুৎ", "Current Electricity"), 12: ("বিদ্যুতের চৌম্বক ক্রিয়া", "Magnetic Effects of Current"),
                13: ("তেজস্ক্রিয়তা ও ইলেকট্রনিকস", "Radioactivity and Electronics")}


def V(name, dim, words, bn="", en="", default=None):
    return Var(name, dim, words, bn, en, default)


MASS = ["mass", "ভর", "vor", "bhor", "weighing", "কেজির", "of mass"]
REST = ["from rest", "starts from rest", "at rest", "স্থির অবস্থা থেকে", "স্থিরাবস্থা থেকে", "স্থির অবস্থান থেকে", "thamano obostha", "স্থিতিশীল অবস্থা থেকে", "starting from rest", "is dropped", "ছেড়ে দেওয়া", "ছেড়ে দেয়া", "ছেড়ে দিলে", "released", "falls freely", "freely falling", "মুক্তভাবে পড়"]
STOP = ["stopped", "brought to a stop", "comes to rest", "comes to a stop", "stops", "come to rest", "থেমে যায়", "থেমে যায়", "থামে", "থেমে", "থামতে", "brought to rest", "to stop"]

# ---------------------------------------------------------------- Chapter 1
register_topic(Topic("phy_density", 1, PHY, "ঘনত্ব, ভর ও আয়তন", "Density, mass and volume",
    ["density", "ঘনত্ব", "ghonotto", "volume", "আয়তন", "আয়তন"],
    [V("ρ", "den", ["density", "ঘনত্ব", "ghonotto"], "ঘনত্ব", "density"), V("m", "mass", MASS, "ভর", "mass"), V("V", "vol", ["volume", "আয়তন", "আয়তন"], "আয়তন", "volume")],
    [Formula("ρ = m / V", E(S("ρ"), S("m") / S("V")))],
    ["A stone of mass 600 g has a volume of 200 cm³. Find its density."], "ঘনত্ব = ভর ÷ আয়তন। আগে একক SI তে নাও।", "Density = mass ÷ volume. Convert to SI units first.", needs=2))

register_topic(Topic("phy_vernier", 1, PHY, "স্লাইড ক্যালিপার্স ও স্ক্রু গজের পাঠ", "Slide callipers and screw gauge readings",
    ["vernier", "ভার্নিয়ার", "slide calipers", "slide callipers", "স্লাইড ক্যালিপার্স", "screw gauge", "স্ক্রু গজ"],
    [V("L", "len", ["length", "দৈর্ঘ্য", "diameter", "ব্যাস", "total reading", "মোট পাঠ"], "মোট পাঠ", "total reading"),
     V("M", "len", ["main scale", "প্রধান স্কেল", "linear scale", "রৈখিক স্কেল"], "প্রধান স্কেল পাঠ", "main scale reading"),
     V("C", "len", ["vernier constant", "ভার্নিয়ার ধ্রুবক", "least count", "লঘিষ্ঠ গণন", "constant"], "ভার্নিয়ার ধ্রুবক", "vernier constant"),
     V("n", "num", ["coincidence", "সমপাতন", "superimpos", "division", "দাগ", "ভাগ"], "ভার্নিয়ার সমপাতন", "vernier coincidence")],
    [Formula("L = M + n × C", E(S("L"), S("M") + S("n") * S("C")))],
    ["Main scale reading 4 cm, vernier coincidence 7, vernier constant 0.1 mm. Find the length."],
    "মোট পাঠ = প্রধান স্কেল পাঠ + ভার্নিয়ার সমপাতন × ভার্নিয়ার ধ্রুবক", "Reading = main scale + coincidence × vernier constant", needs=2,
    ask_words={"L": ["reading", "পাঠ"]}))

register_topic(Topic("phy_error", 1, PHY, "পরিমাপের ত্রুটি", "Errors in measurement",
    ["error", "ত্রুটি", "truti"],
    [V("r", "pct", ["relative error", "আপেক্ষিক ত্রুটি", "percentage", "শতকরা"], "শতকরা আপেক্ষিক ত্রুটি", "percentage relative error"),
     V("e", "len", ["absolute error", "পরম ত্রুটি", "error", "ত্রুটি"], "পরম ত্রুটি", "absolute error"),
     V("x", "len", ["length", "দৈর্ঘ্য", "measured", "মাপা"], "পরিমাপ", "measured value")],
    [Formula("r = (e / x) × 100%", E(S("r"), S("e") / S("x") * 100))],
    ["Length measured 15 cm with absolute error 0.5 cm. Find the percentage relative error."], "আপেক্ষিক ত্রুটি = পরম ত্রুটি ÷ মাপা মান × 100%", "Relative error = absolute error ÷ measured value × 100%", needs=2))

# ---------------------------------------------------------------- Chapter 2
MOTION_VARS = [
    V("u", "vel", ["initial velocity", "initial speed", "আদিবেগ", "আদি বেগ", "adibeg", "starts with", "started with", "with a velocity of", "with velocity", "at a speed", "moving with", "moving at", "travelling at", "traveling at", "running at", "going at", "বেগে চলমান", "বেগে চলছিল", "speed of", "velocity of", "initially"], "আদিবেগ", "initial velocity"),
    V("v", "vel", ["final velocity", "final speed", "শেষবেগ", "শেষ বেগ", "sheshbeg", "reaches", "becomes", "attains", "acquires", "বেগ হবে", "বেগ কত", "বেগ হয়", "velocity after", "velocity will", "the velocity", "বেগ"], "শেষবেগ", "final velocity"),
    V("a", "acc", ["acceleration", "ত্বরণ", "tworon", "toron", "retardation", "মন্দন", "deceleration"], "ত্বরণ", "acceleration"),
    V("t", "time", ["time", "সময়", "সময়", "somoy", "how long", "seconds", "কতক্ষণ"], "সময়", "time"),
    V("s", "len", ["distance", "দূরত্ব", "দূরত্ব", "durotto", "displacement", "সরণ", "travels", "অতিক্রম", "how far"], "দূরত্ব", "distance"),
]
register_topic(Topic("phy_motion", 2, PHY, "সমত্বরণ গতির সমীকরণ", "Equations of uniformly accelerated motion",
    ["accelerat", "ত্বরণ", "velocity", "বেগ", "speed", "from rest", "স্থির অবস্থা", "retardation", "মন্দন", "tworon", "beg"],
    MOTION_VARS,
    [Formula("v = u + at", E(S("v"), S("u") + S("a") * S("t"))),
     Formula("s = ut + ½at²", E(S("s"), S("u") * S("t") + S("a") * S("t") ** 2 / 2)),
     Formula("v² = u² + 2as", E(S("v") ** 2, S("u") ** 2 + 2 * S("a") * S("s"))),
     Formula("s = (u + v)t / 2", E(S("s"), (S("u") + S("v")) * S("t") / 2))],
    ["A car starts from rest and reaches 20 m/s in 5 s. Find its acceleration and the distance travelled.",
     "একটি গাড়ি স্থির অবস্থা থেকে ২ মি/সে² ত্বরণে চলে ১০ সেকেন্ডে কত দূরত্ব অতিক্রম করবে?"],
    "কোনটা জানা, কোনটা চাই লেখো; তারপর যে সমীকরণে শুধু একটাই অজানা আছে সেটা নাও।", "List what is known and what is asked, then pick the equation with only one unknown.",
    presets=[(REST, {"u": 0.0}), (STOP, {"v": 0.0})], needs=2))

register_topic(Topic("phy_speed", 2, PHY, "দ্রুতি, দূরত্ব ও সময়", "Speed, distance and time",
    ["average speed", "গড় দ্রুতি", "uniform speed", "uniform velocity", "সুষম দ্রুতি", "সুষম বেগ", "দ্রুতি", "speed", "how far", "how long"],
    [V("v", "vel", ["speed", "velocity", "দ্রুতি", "বেগ", "druti"], "দ্রুতি", "speed"), V("s", "len", ["distance", "দূরত্ব", "দূরত্ব", "how far"], "দূরত্ব", "distance"),
     V("t", "time", ["time", "সময়", "সময়", "how long"], "সময়", "time")],
    [Formula("v = s / t", E(S("v"), S("s") / S("t")))],
    ["A bus covers 120 km in 2 hours. Find its average speed."], "দ্রুতি = দূরত্ব ÷ সময়", "Speed = distance ÷ time", needs=2))

register_topic(Topic("phy_free_fall", 2, PHY, "মুক্তভাবে পড়ন্ত বস্তু", "Free fall",
    ["falls freely", "freely falling", "free fall", "dropped", "মুক্তভাবে", "অবাধে", "ছেড়ে দেওয়া", "ছেড়ে দেয়া", "ছেড়ে দিলে", "thrown up", "উপরের দিকে নিক্ষেপ", "খাড়া উপরে", "vertically upward", "from the top of", "চূড়া থেকে", "ছাদ থেকে"],
    [V("u", "vel", ["thrown", "নিক্ষেপ", "initial", "আদিবেগ", "projected", "with a velocity of", "with velocity", "velocity of", "speed of", "বেগে"], "আদিবেগ", "initial velocity"),
     V("v", "vel", ["velocity", "বেগ", "speed", "hits the ground", "ভূমিতে আঘাত"], "শেষবেগ", "final velocity"),
     V("h", "len", ["height", "উচ্চতা", "উঁচু", "high", "tall", "উচ্চ", "top of", "how high", "rises", "ওঠে", "উঠবে"], "উচ্চতা", "height"),
     V("t", "time", ["time", "সময়", "সময়", "how long", "কতক্ষণ"], "সময়", "time"),
     V("g", "acc", ["gravity", "অভিকর্ষজ"], "অভিকর্ষজ ত্বরণ", "acceleration due to gravity", default=G)],
    [Formula("v = u + gt", E(S("v"), S("u") + S("g") * S("t"))), Formula("h = ut + ½gt²", E(S("h"), S("u") * S("t") + S("g") * S("t") ** 2 / 2)),
     Formula("v² = u² + 2gh", E(S("v") ** 2, S("u") ** 2 + 2 * S("g") * S("h")))],
    ["A stone is dropped from a height of 19.6 m. How long will it take to reach the ground?"],
    "পড়ন্ত বস্তুর জন্য a = g = 9.8 মি/সে²; ছেড়ে দিলে u = 0।", "For a falling body a = g = 9.8 m/s²; if dropped, u = 0.",
    presets=[(["dropped", "ছেড়ে দেওয়া", "ছেড়ে দেয়া", "ছেড়ে দিলে", "falls freely", "মুক্তভাবে", "অবাধে পড়"], {"u": 0.0}), (["maximum height", "সর্বোচ্চ উচ্চতা", "highest point"], {"v": 0.0}), (["thrown up", "vertically upward", "upward", "উপরের দিকে", "খাড়া উপরে", "উপরে নিক্ষেপ", "projected up"], {"g": -G})], needs=1))

# ---------------------------------------------------------------- Chapter 3
register_topic(Topic("phy_force", 3, PHY, "বল, ভর ও ত্বরণ (ঘর্ষণসহ)", "Force, mass and acceleration (with friction)",
    ["force", "বল", "newton", "নিউটন", "friction", "ঘর্ষণ"],
    [V("F", "force", ["applied force", "প্রযুক্ত বল", "force", "বল", "pulls", "pushes", "টানে", "ধাক্কা"], "প্রযুক্ত বল", "applied force"),
     V("f", "force", ["friction", "ঘর্ষণ", "gharshan"], "ঘর্ষণ বল (উল্লেখ না থাকলে ০)", "friction (0 if not given)", default=0.0),
     V("m", "mass", MASS, "ভর", "mass"), V("a", "acc", ["acceleration", "ত্বরণ", "tworon"], "ত্বরণ", "acceleration")],
    [Formula("F − f = ma", E(S("F") - S("f"), S("m") * S("a")))],
    ["A 4 kg box is pulled with a force of 20 N. Friction is 4 N. Find the acceleration."],
    "লব্ধি বল = প্রযুক্ত বল − ঘর্ষণ বল = ma", "Net force = applied force − friction = ma",
    presets=[(["frictionless", "ঘর্ষণহীন", "no friction", "ignore friction"], {"f": 0.0})], needs=2))
for t in [None]:
    pass

register_topic(Topic("phy_momentum", 3, PHY, "ভরবেগ, বলের ঘাত ও ভরবেগের পরিবর্তন", "Momentum, impulse and change of momentum",
    ["momentum", "ভরবেগ", "impulse", "ঘাত", "vorbeg", "bhorbeg", "force", "বল"],
    [V("p", "num", ["momentum", "ভরবেগ"], "ভরবেগ", "momentum"), V("m", "mass", MASS, "ভর", "mass"),
     V("u", "vel", ["initial", "আদি", "moving at", "with a velocity"], "আদিবেগ", "initial velocity"), V("v", "vel", ["final", "শেষ", "becomes", "হয়"], "শেষবেগ", "final velocity"),
     V("F", "force", ["force", "বল"], "বল", "force"), V("t", "time", ["time", "সময়", "সময়"], "সময়", "time")],
    [Formula("p = mu", E(S("p"), S("m") * S("u"))), Formula("Ft = m(v − u)", E(S("F") * S("t"), S("m") * (S("v") - S("u"))))],
    ["A 0.5 kg ball moving at 10 m/s is stopped in 0.02 s. Find the force."], "বলের ঘাত Ft = ভরবেগের পরিবর্তন m(v − u)", "Impulse Ft = change in momentum m(v − u)",
    presets=[(STOP, {"v": 0.0}), (REST, {"u": 0.0})], needs=2))

register_topic(Topic("phy_collision", 3, PHY, "ভরবেগের সংরক্ষণ (সংঘর্ষ)", "Conservation of momentum (collisions)",
    ["collide", "collision", "together", "hits", "strikes", "সংঘর্ষ", "ধাক্কা খায়", "stick together", "একসাথে চলে", "একসাথে চলতে", "গুলি", "bullet", "recoil", "পশ্চাৎ বেগ"],
    [V("m1", "mass", ["first", "প্রথম", "bullet", "গুলি", "car", "গাড়ি", "ball", "বল"], "প্রথম বস্তুর ভর", "mass 1"),
     V("m2", "mass", ["second", "দ্বিতীয়", "gun", "বন্দুক", "truck", "ট্রাক", "block", "ব্লক"], "দ্বিতীয় বস্তুর ভর", "mass 2"),
     V("u1", "vel", ["first", "প্রথম", "bullet", "গুলি", "car", "গাড়ি"], "প্রথমটির আদিবেগ", "velocity 1"),
     V("u2", "vel", ["second", "দ্বিতীয়", "truck", "ট্রাক", "opposite", "বিপরীত"], "দ্বিতীয়টির আদিবেগ", "velocity 2"),
     V("v", "vel", ["together", "একসাথে", "common", "সাধারণ", "recoil", "পশ্চাৎ"], "মিলিত বেগ", "common velocity")],
    [Formula("m₁u₁ + m₂u₂ = (m₁ + m₂)v", E(S("m1") * S("u1") + S("m2") * S("u2"), (S("m1") + S("m2")) * S("v")))],
    ["A 2 kg ball moving at 6 m/s hits a 4 kg ball at rest and they move together. Find their common velocity."],
    "সংঘর্ষের আগে মোট ভরবেগ = পরে মোট ভরবেগ। বিপরীত দিকের বেগ ঋণাত্মক ধরো।", "Total momentum before = after. Take opposite velocities as negative.",
    presets=[(["at rest", "স্থির", "stationary"], {"u2": 0.0})], needs=3))

register_topic(Topic("phy_weight", 3, PHY, "ওজন ও অভিকর্ষজ ত্বরণ", "Weight and gravity",
    ["weight", "ওজন", "ojon"],
    [V("W", "force", ["weight", "ওজন"], "ওজন", "weight"), V("m", "mass", MASS, "ভর", "mass"), V("g", "acc", ["gravity", "অভিকর্ষজ", "moon", "চাঁদ"], "অভিকর্ষজ ত্বরণ", "g", default=G)],
    [Formula("W = mg", E(S("W"), S("m") * S("g")))],
    ["Find the weight of a 50 kg person on the earth."], "ওজন = ভর × g", "Weight = mass × g", needs=1))

# ---------------------------------------------------------------- Chapter 4
register_topic(Topic("phy_work", 4, PHY, "কাজ", "Work",
    ["work", "কাজ", "kaj"],
    [V("W", "energy", ["work", "কাজ"], "কাজ", "work"), V("F", "force", ["force", "বল"], "বল", "force"), V("s", "len", ["distance", "দূরত্ব", "দূরত্ব", "displacement", "সরণ", "moves", "সরে"], "সরণ", "displacement")],
    [Formula("W = Fs", E(S("W"), S("F") * S("s")))],
    ["A force of 50 N moves a box 4 m. Find the work done."], "কাজ = বল × বলের দিকে সরণ", "Work = force × displacement along the force", needs=2))

register_topic(Topic("phy_energy", 4, PHY, "গতিশক্তি ও বিভবশক্তি", "Kinetic and potential energy",
    ["kinetic", "গতিশক্তি", "potential energy", "বিভবশক্তি", "বিভব শক্তি", "gotishokti"],
    [V("K", "energy", ["kinetic", "গতিশক্তি", "gotishokti"], "গতিশক্তি", "kinetic energy"), V("U", "energy", ["potential", "বিভব"], "বিভবশক্তি", "potential energy"),
     V("m", "mass", MASS, "ভর", "mass"), V("v", "vel", ["velocity", "speed", "বেগ", "দ্রুতি"], "বেগ", "velocity"),
     V("h", "len", ["height", "উচ্চতা", "উঁচু", "high", "উপরে", "above"], "উচ্চতা", "height"), V("g", "acc", ["gravity"], "অভিকর্ষজ ত্বরণ", "g", default=G)],
    [Formula("K = ½mv²", E(S("K"), S("m") * S("v") ** 2 / 2)), Formula("U = mgh", E(S("U"), S("m") * S("g") * S("h")))],
    ["Find the kinetic energy of a 2 kg ball moving at 5 m/s.", "১০ কেজি ভরের একটি বস্তুকে ৫ মিটার উচ্চতায় তুললে বিভবশক্তি কত?"],
    "গতিশক্তি = ½mv², বিভবশক্তি = mgh", "KE = ½mv², PE = mgh", needs=1))

register_topic(Topic("phy_power", 4, PHY, "ক্ষমতা ও কর্মদক্ষতা", "Power and efficiency",
    ["power", "ক্ষমতা", "khomota", "efficiency", "কর্মদক্ষতা", "horsepower", "অশ্বক্ষমতা"],
    [V("P", "power", ["power", "ক্ষমতা", "khomota"], "ক্ষমতা", "power"), V("W", "energy", ["work", "কাজ", "energy", "শক্তি"], "কাজ", "work"),
     V("t", "time", ["time", "সময়", "সময়"], "সময়", "time"), V("m", "mass", MASS + ["lifts", "তোলে", "water"], "ভর", "mass"),
     V("h", "len", ["height", "উচ্চতা", "উঁচু", "high", "উপরে", "above", "lifts"], "উচ্চতা", "height"), V("g", "acc", ["gravity"], "g", "g", default=G),
     V("η", "pct", ["efficiency", "কর্মদক্ষতা"], "কর্মদক্ষতা", "efficiency"), V("Pin", "power", ["input", "প্রদত্ত", "rated", "motor"], "প্রদত্ত ক্ষমতা", "input power")],
    [Formula("W = mgh", E(S("W"), S("m") * S("g") * S("h"))), Formula("P = W / t", E(S("P"), S("W") / S("t"))),
     Formula("η = (P / Pin) × 100%", E(S("η"), S("P") / S("Pin") * 100))],
    ["A motor lifts 500 kg of water to a height of 10 m in 50 s. Find its power."], "ক্ষমতা = কাজ ÷ সময়", "Power = work ÷ time", needs=2))

# ---------------------------------------------------------------- Chapter 5
register_topic(Topic("phy_pressure", 5, PHY, "চাপ ও তরলের চাপ", "Pressure and liquid pressure",
    ["pressure", "চাপ", "chap", "depth", "গভীর"],
    [V("p", "pres", ["pressure", "চাপ"], "চাপ", "pressure"), V("F", "force", ["force", "বল", "weight", "ওজন"], "বল", "force"),
     V("A", "area", ["area", "ক্ষেত্রফল"], "ক্ষেত্রফল", "area"), V("h", "len", ["depth", "গভীরতা", "গভীরে", "height", "উচ্চতা", "column", "স্তম্ভ"], "গভীরতা", "depth"),
     V("ρ", "den", ["density", "ঘনত্ব"], "ঘনত্ব", "density", default=1000.0), V("g", "acc", ["gravity"], "g", "g", default=G)],
    [Formula("p = hρg", E(S("p"), S("h") * S("ρ") * S("g"))), Formula("p = F / A", E(S("p"), S("F") / S("A")))],
    ["Find the pressure at a depth of 50 cm in kerosene of density 800 kg/m³.", "একটি বাক্সের ওজন ২০০ নিউটন এবং তলের ক্ষেত্রফল ০.৫ বর্গমিটার হলে চাপ কত?"],
    "তরলের চাপ = গভীরতা × ঘনত্ব × g; কঠিনের চাপ = বল ÷ ক্ষেত্রফল।", "Liquid pressure = depth × density × g; pressure = force ÷ area.", needs=1))

register_topic(Topic("phy_buoyancy", 5, PHY, "প্লবতা ও আর্কিমিডিসের নীতি", "Buoyancy and Archimedes' principle",
    ["buoyan", "upthrust", "উর্ধ্বমুখী বল", "ঊর্ধ্বমুখী বল", "প্লবতা", "archimedes", "আর্কিমিডিস", "immersed", "নিমজ্জিত", "ডুবানো", "in water", "পানিতে"],
    [V("B", "force", ["buoyan", "upthrust", "উর্ধ্বমুখী", "ঊর্ধ্বমুখী", "প্লবতা", "loss of weight", "ওজন হ্রাস"], "প্লবতা", "buoyant force"),
     V("Vb", "vol", ["volume", "আয়তন", "আয়তন"], "নিমজ্জিত আয়তন", "immersed volume"), V("ρ", "den", ["density", "ঘনত্ব"], "তরলের ঘনত্ব", "liquid density", default=1000.0),
     V("g", "acc", ["gravity"], "g", "g", default=G), V("Wa", "force", ["in air", "বাতাসে"], "বাতাসে ওজন", "weight in air"), V("Ww", "force", ["in water", "পানিতে"], "পানিতে ওজন", "weight in water")],
    [Formula("B = Vρg", E(S("B"), S("Vb") * S("ρ") * S("g"))), Formula("B = W(air) − W(water)", E(S("B"), S("Wa") - S("Ww")))],
    ["A body of volume 200 cm³ is fully immersed in water. Find the buoyant force."], "প্লবতা = অপসারিত তরলের ওজন = Vρg", "Buoyant force = weight of liquid displaced = Vρg", needs=1))

# ---------------------------------------------------------------- Chapter 6
register_topic(Topic("phy_heat", 6, PHY, "তাপ, আপেক্ষিক তাপ ও সুপ্ত তাপ", "Heat, specific heat and latent heat",
    ["heat", "তাপ", "tap", "specific heat", "আপেক্ষিক তাপ", "latent", "সুপ্ত", "melt", "গলাতে", "গলে", "boil", "বাষ্প"],
    [V("Q", "energy", ["heat", "তাপ", "energy", "শক্তি"], "তাপ", "heat"), V("m", "mass", MASS + ["water", "পানি", "ice", "বরফ"], "ভর", "mass"),
     V("c", "shc", ["specific heat", "আপেক্ষিক তাপ"], "আপেক্ষিক তাপ", "specific heat", default=4200.0),
     V("Δθ", "temp", ["rise", "change", "বৃদ্ধি", "পরিবর্তন", "difference"], "তাপমাত্রার পরিবর্তন", "temperature change"),
     V("θ1", "temp", ["initial", "আদি", "from", "থেকে"], "আদি তাপমাত্রা", "initial temperature"), V("θ2", "temp", ["final", "শেষ", "to", "পর্যন্ত"], "শেষ তাপমাত্রা", "final temperature"),
     V("L", "lat", ["latent", "সুপ্ত"], "সুপ্ত তাপ", "latent heat")],
    [Formula("Δθ = θ₂ − θ₁", E(S("Δθ"), S("θ2") - S("θ1"))), Formula("Q = mcΔθ", E(S("Q"), S("m") * S("c") * S("Δθ"))), Formula("Q = mL", E(S("Q"), S("m") * S("L")))],
    ["How much heat is needed to raise 2 kg of water from 20 °C to 70 °C?", "০.৫ কেজি বরফ গলাতে কত তাপ লাগবে? (বরফ গলনের সুপ্ত তাপ ৩৩৬০০০ জুল/কেজি)"],
    "তাপমাত্রা বদলালে Q = mcΔθ, অবস্থা বদলালে Q = mL।", "If temperature changes, Q = mcΔθ; if the state changes, Q = mL.", needs=1))

register_topic(Topic("phy_expansion", 6, PHY, "কঠিনের প্রসারণ", "Expansion of solids",
    ["expansion", "α", "প্রসারণ", "prosaron", "expand", "প্রসারিত", "coefficient", "সহগ"],
    [V("α", "alpha", ["α", "linear", "দৈর্ঘ্য প্রসারণ", "coefficient", "সহগ"], "দৈর্ঘ্য প্রসারণ সহগ", "linear expansion coefficient"),
     V("L1", "len", ["initial length", "আদি দৈর্ঘ্য", "length", "দৈর্ঘ্য", "long", "লম্বা"], "আদি দৈর্ঘ্য", "initial length"),
     V("L2", "len", ["final length", "শেষ দৈর্ঘ্য", "becomes", "হয়"], "শেষ দৈর্ঘ্য", "final length"),
     V("θ1", "temp", ["initial", "আদি", "from", "থেকে", "at"], "আদি তাপমাত্রা", "initial temperature"), V("θ2", "temp", ["final", "শেষ", "to", "পর্যন্ত", "heated to"], "শেষ তাপমাত্রা", "final temperature")],
    [Formula("α = (L₂ − L₁) / (L₁(θ₂ − θ₁))", E(S("α") * S("L1") * (S("θ2") - S("θ1")), S("L2") - S("L1")))],
    ["A steel rod is 10 m long at 20 °C and 10.0012 m at 30 °C. Find α."], "α = দৈর্ঘ্যের বৃদ্ধি ÷ (আদি দৈর্ঘ্য × তাপমাত্রার বৃদ্ধি)", "α = increase in length ÷ (original length × temperature rise)", needs=3))

# ---------------------------------------------------------------- Chapter 7
register_topic(Topic("phy_wave", 7, PHY, "তরঙ্গের বেগ, কম্পাঙ্ক ও তরঙ্গদৈর্ঘ্য", "Wave speed, frequency and wavelength",
    ["frequency", "কম্পাঙ্ক", "wavelength", "তরঙ্গদৈর্ঘ্য", "তরঙ্গ দৈর্ঘ্য", "wave", "তরঙ্গ", "time period", "পর্যায়কাল"],
    [V("v", "vel", ["speed", "velocity", "বেগ", "দ্রুতি"], "তরঙ্গবেগ", "wave speed"), V("f", "freq", ["frequency", "কম্পাঙ্ক"], "কম্পাঙ্ক", "frequency"),
     V("λ", "len", ["wavelength", "তরঙ্গদৈর্ঘ্য", "তরঙ্গ দৈর্ঘ্য"], "তরঙ্গদৈর্ঘ্য", "wavelength"), V("T", "time", ["period", "পর্যায়কাল", "পর্যায়কাল"], "পর্যায়কাল", "time period")],
    [Formula("v = fλ", E(S("v"), S("f") * S("λ"))), Formula("T = 1 / f", E(S("T"), 1 / S("f")))],
    ["A sound of frequency 512 Hz has a wavelength of 0.65 m. Find its speed."], "বেগ = কম্পাঙ্ক × তরঙ্গদৈর্ঘ্য", "Speed = frequency × wavelength", needs=1))

register_topic(Topic("phy_echo", 7, PHY, "প্রতিধ্বনি", "Echo",
    ["echo", "প্রতিধ্বনি", "protidhoni", "reflected sound", "প্রতিফলিত শব্দ"],
    [V("d", "len", ["distance", "দূরত্ব", "দূরত্ব", "far", "দূরে", "depth", "গভীরতা"], "দূরত্ব", "distance"), V("v", "vel", ["speed", "velocity", "বেগ"], "শব্দের বেগ", "speed of sound", default=332.0),
     V("t", "time", ["time", "সময়", "সময়", "after", "পরে"], "সময়", "time")],
    [Formula("2d = vt", E(2 * S("d"), S("v") * S("t")))],
    ["A man hears an echo from a cliff 1.5 s after shouting. If sound travels at 340 m/s, how far is the cliff?"],
    "শব্দ যায় আর ফিরে আসে, তাই মোট পথ 2d।", "The sound goes and comes back, so the path is 2d.", needs=1))

# ---------------------------------------------------------------- Chapter 8 and 9: mirrors and lenses
for tid, ch, nb, ne, trig, fwords in (
        ("phy_mirror", 8, "দর্পণের সূত্র", "Mirror formula", ["mirror", "দর্পণ", "dorpon"], ["focal", "ফোকাস দূরত্ব", "ফোকাস"]),
        ("phy_lens", 9, "লেন্সের সূত্র", "Lens formula", ["lens", "লেন্স"], ["focal", "ফোকাস দূরত্ব", "ফোকাস"])):
    register_topic(Topic(tid, ch, PHY, nb, ne, trig,
        [V("u", "len", ["object", "লক্ষ্যবস্তু", "বস্তু", "lokkhobostu"], "বস্তু দূরত্ব", "object distance"),
         V("v", "len", ["image", "প্রতিবিম্ব", "বিম্ব", "protibimbo", "bimbo"], "প্রতিবিম্ব দূরত্ব", "image distance"),
         V("f", "len", fwords, "ফোকাস দূরত্ব", "focal length"), V("r", "len", ["radius", "বক্রতার ব্যাসার্ধ", "ব্যাসার্ধ"], "বক্রতার ব্যাসার্ধ", "radius of curvature"),
         V("m", "num", ["magnification", "বিবর্ধন"], "বিবর্ধন", "magnification")],
        [Formula("1/u + 1/v = 1/f", E(1 / S("u") + 1 / S("v"), 1 / S("f"))), Formula("f = r / 2", E(S("f"), S("r") / 2)), Formula("m = v / u", E(S("m"), S("v") / S("u")))],
        ["An object is placed 30 cm from a concave mirror of focal length 10 cm. Find the image distance."] if ch == 8 else
        ["An object is placed 20 cm from a convex lens of focal length 15 cm. Where is the image formed?"],
        "সূত্র 1/u + 1/v = 1/f। বাস্তব দূরত্ব ধনাত্মক, অবাস্তব ঋণাত্মক; অবতলের f ধনাত্মক, উত্তলের ঋণাত্মক।" if ch == 8 else "সূত্র 1/u + 1/v = 1/f। উত্তল লেন্সের f ধনাত্মক, অবতলের ঋণাত্মক; অবাস্তব প্রতিবিম্বের v ঋণাত্মক।",
        "Use 1/u + 1/v = 1/f. Real distances positive, virtual negative; concave mirror f positive, convex negative." if ch == 8 else "Use 1/u + 1/v = 1/f. Convex lens f positive, concave negative; a virtual image has negative v.",
        needs=1))

register_topic(Topic("phy_lens_power", 9, PHY, "লেন্সের ক্ষমতা", "Power of a lens",
    ["power of a lens", "power of the lens", "lens", "লেন্স", "focal", "ফোকাস", "dioptre", "diopter", "ডায়অপ্টার",
     "চশমা", "glasses", "spectacles"],
    [V("P", "powerlens", ["power", "ক্ষমতা"], "লেন্সের ক্ষমতা", "power"), V("f", "len", ["focal", "ফোকাস"], "ফোকাস দূরত্ব", "focal length")],
    [Formula("P = 1 / f (f মিটারে)", E(S("P"), 1 / S("f")))],
    ["Find the power of a convex lens of focal length 25 cm."], "ক্ষমতা = 1 ÷ ফোকাস দূরত্ব (মিটারে)", "Power = 1 ÷ focal length in metres", needs=1))

register_topic(Topic("phy_refraction", 9, PHY, "প্রতিসরণাঙ্ক ও সংকট কোণ", "Refractive index and critical angle",
    ["refractive index", "প্রতিসরণাঙ্ক", "critical angle", "সংকট কোণ", "speed of light in", "আলোর বেগ"],
    [V("n", "num", ["refractive index", "প্রতিসরণাঙ্ক"], "প্রতিসরণাঙ্ক", "refractive index"),
     V("c", "vel", ["in vacuum", "শূন্যস্থানে", "in air", "বায়ুতে"], "শূন্যস্থানে আলোর বেগ", "speed of light in vacuum", default=3e8),
     V("v", "vel", ["in glass", "কাচে", "in water", "পানিতে", "in the medium", "মাধ্যমে", "speed", "বেগ"], "মাধ্যমে আলোর বেগ", "speed in the medium"),
     V("θc", "angle", ["critical", "সংকট"], "সংকট কোণ", "critical angle")],
    [Formula("n = c / v", E(S("n"), S("c") / S("v"))), Formula("sin θc = 1 / n", E(sp.sin(S("θc") * sp.pi / 180), 1 / S("n")))],
    ["The speed of light in glass is 2 × 10^8 m/s. Find the refractive index of glass."], "n = শূন্যস্থানে আলোর বেগ ÷ মাধ্যমে আলোর বেগ", "n = speed in vacuum ÷ speed in the medium", needs=1))

# ---------------------------------------------------------------- Chapter 10
register_topic(Topic("phy_coulomb", 10, PHY, "কুলম্বের সূত্র ও তড়িৎ ক্ষেত্র", "Coulomb's law and electric field",
    ["coulomb", "কুলম্ব", "charge", "আধান", "charges", "electric field", "তড়িৎক্ষেত্র", "তড়িৎ ক্ষেত্র", "প্রাবল্য", "intensity"],
    [V("F", "force", ["force", "বল"], "বল", "force"), V("q1", "charge", ["first", "প্রথম", "charges of", "আধান"], "প্রথম আধান", "charge 1"),
     V("q2", "charge", ["second", "দ্বিতীয়", "and"], "দ্বিতীয় আধান", "charge 2"), V("r", "len", ["distance", "দূরত্ব", "দূরত্ব", "apart", "দূরে", "separated"], "দূরত্ব", "distance"),
     V("k", "num", [], "কুলম্ব ধ্রুবক", "Coulomb constant", default=9e9), V("E", "num", ["field", "প্রাবল্য", "ক্ষেত্র", "intensity"], "তড়িৎক্ষেত্রের প্রাবল্য", "electric field")],
    [Formula("F = k q₁q₂ / r²", E(S("F"), S("k") * S("q1") * S("q2") / S("r") ** 2)), Formula("E = F / q₂", E(S("E"), S("F") / S("q2")))],
    ["Two charges of 2 μC and 3 μC are 0.3 m apart. Find the force between them."], "F = 9 × 10⁹ × q₁q₂ / r²; দূরত্ব মিটারে, আধান কুলম্বে।", "F = 9 × 10⁹ × q₁q₂ / r²; distance in metres, charge in coulombs.", needs=2))

register_topic(Topic("phy_capacitor", 10, PHY, "ধারকের আধান ও শক্তি", "Capacitor charge and energy",
    ["capacitor", "ধারক", "capacitance", "ধারকত্ব"],
    [V("Q", "charge", ["charge", "আধান"], "আধান", "charge"), V("C", "cap", ["capacit", "ধারকত্ব", "ধারক"], "ধারকত্ব", "capacitance"),
     V("V", "volt", ["potential", "বিভব", "voltage", "connected to"], "বিভব পার্থক্য", "potential difference"), V("W", "energy", ["energy", "শক্তি"], "সঞ্চিত শক্তি", "stored energy")],
    [Formula("Q = CV", E(S("Q"), S("C") * S("V"))), Formula("W = ½CV²", E(S("W"), S("C") * S("V") ** 2 / 2))],
    ["A 10 μF capacitor is connected to 12 V. How much energy is stored?"], "Q = CV এবং শক্তি = ½CV²", "Q = CV and energy = ½CV²", needs=2))

# ---------------------------------------------------------------- Chapter 11
register_topic(Topic("phy_ohm", 11, PHY, "ওহমের সূত্র ও বৈদ্যুতিক ক্ষমতা", "Ohm's law and electric power",
    ["current", "তড়িৎ প্রবাহ", "প্রবাহ", "resistance", "রোধ", "voltage", "বিভব", "volt", "ভোল্ট", "bulb", "বাল্ব", "watt", "ওয়াট"],
    [V("V", "volt", ["voltage", "potential", "বিভব", "supply", "সরবরাহ", "line", "লাইন"], "বিভব পার্থক্য", "voltage"),
     V("I", "current", ["current", "প্রবাহ", "tarit probaho"], "তড়িৎ প্রবাহ", "current"), V("R", "res", ["resistance", "রোধ"], "রোধ", "resistance"),
     V("P", "power", ["power", "ক্ষমতা", "watt", "ওয়াট", "rated", "bulb", "বাল্ব"], "ক্ষমতা", "power")],
    [Formula("V = IR", E(S("V"), S("I") * S("R"))), Formula("P = VI", E(S("P"), S("V") * S("I")))],
    ["What is the resistance of the filament of a 100 W, 220 V bulb?", "২২০ ভোল্ট লাইনে ১১০ ওহম রোধ যুক্ত করলে কত প্রবাহ চলবে?"],
    "V = IR, আর ক্ষমতা P = VI = I²R = V²/R।", "V = IR, and power P = VI = I²R = V²/R.", needs=2))

register_topic(Topic("phy_electric_bill", 11, PHY, "বিদ্যুৎ খরচ ও বিল", "Electrical energy and bill",
    ["bill", "বিল", "kwh", "কিলোওয়াট-ঘণ্টা", "ইউনিট", "unit", "cost", "খরচ", "per day", "প্রতিদিন"],
    [V("E", "kwh", ["energy", "শক্তি", "consumed", "ব্যয়িত", "unit", "ইউনিট"], "ব্যয়িত শক্তি", "energy used"), V("P", "power", ["power", "watt", "ওয়াট", "bulb", "বাল্ব", "fan", "পাখা"], "ক্ষমতা", "power"),
     V("t", "time", ["hours", "ঘণ্টা", "per day", "daily", "প্রতিদিন"], "মোট সময়", "total time"), V("n", "num", ["days", "দিন", "month", "মাস"], "দিন", "days", default=1.0),
     V("r", "money", ["per unit", "প্রতি ইউনিট", "rate", "দাম", "price"], "প্রতি ইউনিটের দাম", "price per unit"), V("B", "money", ["bill", "বিল", "cost", "খরচ"], "মোট বিল", "bill")],
    [Formula("E = P(kW) × t(h) × দিন", E(S("E"), S("P") / 1000 * S("t") / 3600 * S("n"))), Formula("বিল = E × দাম", E(S("B"), S("E") * S("r")))],
    ["A 100 W bulb runs 5 hours a day for 30 days. Find the energy used in kWh."], "kWh = kW × ঘণ্টা", "kWh = kW × hours", needs=2))

register_topic(Topic("phy_charge_current", 11, PHY, "আধান, প্রবাহ ও সময়", "Charge, current and time",
    ["charge", "আধান", "coulomb", "কুলম্ব"],
    [V("Q", "charge", ["charge", "আধান"], "আধান", "charge"), V("I", "current", ["current", "প্রবাহ"], "প্রবাহ", "current"), V("t", "time", ["time", "সময়", "সময়"], "সময়", "time")],
    [Formula("Q = It", E(S("Q"), S("I") * S("t")))],
    ["A current of 2 A flows for 5 minutes. How much charge passes?"], "আধান = প্রবাহ × সময়", "Charge = current × time", needs=2))

register_topic(Topic("phy_resistivity", 11, PHY, "আপেক্ষিক রোধ", "Resistivity",
    ["resistivity", "আপেক্ষিক রোধ", "cross-section", "প্রস্থচ্ছেদ"],
    [V("R", "res", ["resistance", "রোধ"], "রোধ", "resistance"), V("ρ", "resistivity", ["resistivity", "আপেক্ষিক রোধ"], "আপেক্ষিক রোধ", "resistivity"),
     V("L", "len", ["length", "দৈর্ঘ্য", "long", "লম্বা"], "দৈর্ঘ্য", "length"), V("A", "area", ["area", "প্রস্থচ্ছেদ", "cross"], "প্রস্থচ্ছেদের ক্ষেত্রফল", "cross-section area")],
    [Formula("R = ρL / A", E(S("R"), S("ρ") * S("L") / S("A")))],
    ["A wire 2 m long with cross-section 1 mm² has resistivity 1.7 × 10^-8 Ωm. Find its resistance."], "R = ρL/A", "R = ρL/A", needs=3))

# ---------------------------------------------------------------- Chapter 12
register_topic(Topic("phy_transformer", 12, PHY, "ট্রান্সফরমার", "Transformer",
    ["transformer", "ট্রান্সফরমার", "ট্রান্সফর্মার", "primary", "মুখ্য", "secondary", "গৌণ"],
    [V("Vp", "volt", ["primary", "মুখ্য", "input", "প্রদত্ত"], "মুখ্য কুণ্ডলীর বিভব", "primary voltage"), V("Vs", "volt", ["secondary", "গৌণ", "output", "প্রাপ্ত"], "গৌণ কুণ্ডলীর বিভব", "secondary voltage"),
     V("Np", "count", ["primary", "মুখ্য"], "মুখ্য কুণ্ডলীর পাক", "primary turns"), V("Ns", "count", ["secondary", "গৌণ"], "গৌণ কুণ্ডলীর পাক", "secondary turns"),
     V("Ip", "current", ["primary", "মুখ্য"], "মুখ্য প্রবাহ", "primary current"), V("Is", "current", ["secondary", "গৌণ"], "গৌণ প্রবাহ", "secondary current")],
    [Formula("Vs / Vp = Ns / Np", E(S("Vs") * S("Np"), S("Vp") * S("Ns"))), Formula("Vp Ip = Vs Is", E(S("Vp") * S("Ip"), S("Vs") * S("Is")))],
    ["A transformer has 200 primary turns and 1000 secondary turns. If the primary voltage is 220 V, find the secondary voltage."],
    "Vs/Vp = Ns/Np; আদর্শ ট্রান্সফরমারে VpIp = VsIs।", "Vs/Vp = Ns/Np; for an ideal transformer VpIp = VsIs.", needs=3))
