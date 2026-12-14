"""Writes backend/data/hybridization.json: fixed facts (hybridization, shape, bond angle) and a 3D drawing geometry
for each molecule. Usage: python backend/tools/gen_hybridization.py backend/data/hybridization.json
The JSON is the source of truth; hybrid-lab.js keeps a copy that tests/test_hybrid.py checks against it."""
import json
import math
import sys
from pathlib import Path

R = lambda v: [round(x, 3) for x in v]


def unit(v):
    n = math.sqrt(sum(x * x for x in v))
    return [x / n for x in v]


def scale(v, k):
    return [x * k for x in v]


def add(a, b):
    return [x + y for x, y in zip(a, b)]


TET = [[0, 1, 0], [0.9428, -0.3333, 0], [-0.4714, -0.3333, 0.8165], [-0.4714, -0.3333, -0.8165]]


def pyramid(theta_deg):
    """three bonds pointing down, pairwise angle theta"""
    c = math.cos(math.radians(theta_deg))
    ca = math.sqrt((2 * c + 1) / 3)
    sa = math.sqrt(1 - ca * ca)
    return [[sa * math.cos(math.radians(p)), -ca, sa * math.sin(math.radians(p))] for p in (0, 120, 240)]


def bent(theta_deg):
    h = math.radians(theta_deg / 2)
    return [[-math.sin(h), -math.cos(h), 0], [math.sin(h), -math.cos(h), 0]]


def mol(center_el, ligands, lengths, orders, lone_dirs=()):
    atoms = [[center_el, 0, 0, 0]]
    bonds = []
    for i, (el, d) in enumerate(ligands):
        p = scale(unit(d), lengths[i] if isinstance(lengths, list) else lengths)
        atoms.append([el] + R(p))
        bonds.append([0, i + 1, orders[i] if isinstance(orders, list) else orders])
    lone = [[0] + R(unit(d)) for d in lone_dirs]
    return atoms, bonds, lone


def box(*pairs):
    return [[lab, n] for lab, n in pairs]


SP3_C = {"ground": box(("2s", 2), ("2p", 1), ("2p", 1), ("2p", 0)), "excited": box(("2s", 1), ("2p", 1), ("2p", 1), ("2p", 1)),
         "hybrid": box(("sp³", 1), ("sp³", 1), ("sp³", 1), ("sp³", 1))}
SP2_C = {"ground": SP3_C["ground"], "excited": SP3_C["excited"], "hybrid": box(("sp²", 1), ("sp²", 1), ("sp²", 1), ("p", 1))}
SP_C = {"ground": SP3_C["ground"], "excited": SP3_C["excited"], "hybrid": box(("sp", 1), ("sp", 1), ("p", 1), ("p", 1))}

M = []


def add_mol(**k):
    M.append(k)


HSC = "hsc"
# ---------------------------------------------------------------- sp
atoms, bonds, lone = mol("Be", [("Cl", [-1, 0, 0]), ("Cl", [1, 0, 0])], 1.15, 1)
add_mol(id="BeCl2", formula="BeCl₂", name_bn="বেরিলিয়াম ক্লোরাইড", name_en="beryllium chloride", names=["beryllium chloride", "বেরিলিয়াম ক্লোরাইড"],
        center="Be", hybrid="sp", shape_bn="সরলরৈখিক", shape_en="linear", angle=180, angle_label="Cl–Be–Cl", angle_text="180°",
        sigma=2, pi=0, lone_pairs=0,
        boxes={"ground": box(("2s", 2), ("2p", 0), ("2p", 0), ("2p", 0)), "excited": box(("2s", 1), ("2p", 1), ("2p", 0), ("2p", 0)),
               "hybrid": box(("sp", 1), ("sp", 1), ("p", 0), ("p", 0))},
        mix_bn="Be এর 1টি 2s ও 1টি 2p অরবিটাল মিশে 2টি সমান sp সংকর অরবিটাল হয়।", mix_en="One 2s and one 2p orbital of Be mix into two equal sp hybrid orbitals.",
        why_bn="দুটি sp অরবিটাল একে অপরের থেকে সবচেয়ে দূরে, বিপরীত দিকে থাকে, তাই অণুটি সরলরৈখিক।",
        why_en="The two sp orbitals point in opposite directions, as far apart as possible, so the molecule is linear.",
        atoms=atoms, bonds=bonds, lone=lone, centers=[0], angle_at=[1, 0, 2])

atoms, bonds, lone = mol("C", [("O", [-1, 0, 0]), ("O", [1, 0, 0])], 1.15, 2)
add_mol(id="CO2", formula="CO₂", name_bn="কার্বন ডাইঅক্সাইড", name_en="carbon dioxide", names=["carbon dioxide", "কার্বন ডাইঅক্সাইড", "কার্বন ডাই-অক্সাইড", "কার্বন ডাই অক্সাইড"],
        center="C", hybrid="sp", shape_bn="সরলরৈখিক", shape_en="linear", angle=180, angle_label="O=C=O", angle_text="180°",
        sigma=2, pi=2, lone_pairs=0, boxes=SP_C, in_ssc=True,
        mix_bn="C এর 1টি 2s ও 1টি 2p মিশে 2টি sp অরবিটাল হয়; বাকি 2টি p অরবিটাল দুই O এর সাথে 2টি π বন্ধন গড়ে।",
        mix_en="One 2s and one 2p of C give two sp orbitals; the two p orbitals left over make two π bonds with the O atoms.",
        why_bn="দুটি sp অরবিটাল বিপরীত দিকে থাকে, তাই O=C=O সরলরৈখিক, কোণ 180°।", why_en="The two sp orbitals point opposite ways, so O=C=O is linear at 180°.",
        atoms=atoms, bonds=bonds, lone=lone, centers=[0], angle_at=[1, 0, 2])

add_mol(id="C2H2", formula="C₂H₂", name_bn="ইথাইন (অ্যাসিটিলিন)", name_en="ethyne (acetylene)", names=["ethyne", "acetylene", "ইথাইন", "অ্যাসিটিলিন", "এসিটিলিন"],
        center="C", hybrid="sp", shape_bn="সরলরৈখিক", shape_en="linear", angle=180, angle_label="H–C≡C", angle_text="180°",
        sigma=3, pi=2, lone_pairs=0, boxes=SP_C,
        mix_bn="প্রতিটি C এর 1টি 2s ও 1টি 2p মিশে 2টি sp অরবিটাল হয়; বাকি 2টি p অরবিটাল দুই C এর মধ্যে 2টি π বন্ধন গড়ে (C≡C = 1σ + 2π)।",
        mix_en="Each C mixes one 2s and one 2p into two sp orbitals; the two p orbitals left make two π bonds between the carbons (C≡C = 1σ + 2π).",
        why_bn="প্রতিটি C এর দুটি sp অরবিটাল বিপরীত দিকে, তাই H–C≡C–H এক সরলরেখায়, কোণ 180°।",
        why_en="Each C has two sp orbitals pointing opposite ways, so H–C≡C–H lies on one line at 180°.",
        atoms=[["C", -0.6, 0, 0], ["C", 0.6, 0, 0], ["H", -1.6, 0, 0], ["H", 1.6, 0, 0]], bonds=[[0, 1, 3], [0, 2, 1], [1, 3, 1]], lone=[],
        centers=[0, 1], angle_at=[2, 0, 1])

atoms, bonds, lone = mol("C", [("H", [-1, 0, 0]), ("N", [1, 0, 0])], [1.0, 1.15], [1, 3])
add_mol(id="HCN", formula="HCN", name_bn="হাইড্রোজেন সায়ানাইড", name_en="hydrogen cyanide", names=["hydrogen cyanide", "হাইড্রোজেন সায়ানাইড"],
        center="C", hybrid="sp", shape_bn="সরলরৈখিক", shape_en="linear", angle=180, angle_label="H–C≡N", angle_text="180°",
        sigma=2, pi=2, lone_pairs=0, boxes=SP_C, in_ssc=True,
        mix_bn="C এর 1টি 2s ও 1টি 2p মিশে 2টি sp অরবিটাল হয়; বাকি 2টি p অরবিটাল N এর সাথে 2টি π বন্ধন গড়ে (C≡N)।",
        mix_en="C mixes one 2s and one 2p into two sp orbitals; the two p orbitals left make two π bonds with N (C≡N).",
        why_bn="C এর দুটি sp অরবিটাল বিপরীত দিকে, তাই H–C≡N সরলরৈখিক, কোণ 180°।", why_en="The two sp orbitals of C point opposite ways, so H–C≡N is linear at 180°.",
        atoms=atoms, bonds=bonds, lone=lone, centers=[0], angle_at=[1, 0, 2])

# ---------------------------------------------------------------- sp2
tri = [[0, 1, 0], [-0.866, -0.5, 0], [0.866, -0.5, 0]]
atoms, bonds, lone = mol("B", [("F", d) for d in tri], 1.1, 1)
add_mol(id="BF3", formula="BF₃", name_bn="বোরন ট্রাইফ্লোরাইড", name_en="boron trifluoride", names=["boron trifluoride", "বোরন ট্রাইফ্লোরাইড"],
        center="B", hybrid="sp2", shape_bn="ত্রিকোণীয় সমতলীয়", shape_en="trigonal planar", angle=120, angle_label="F–B–F", angle_text="120°",
        sigma=3, pi=0, lone_pairs=0,
        boxes={"ground": box(("2s", 2), ("2p", 1), ("2p", 0), ("2p", 0)), "excited": box(("2s", 1), ("2p", 1), ("2p", 1), ("2p", 0)),
               "hybrid": box(("sp²", 1), ("sp²", 1), ("sp²", 1), ("p", 0))},
        mix_bn="B এর 1টি 2s ও 2টি 2p মিশে 3টি সমান sp² অরবিটাল হয়; একটি p অরবিটাল খালি থাকে।",
        mix_en="One 2s and two 2p orbitals of B mix into three equal sp² orbitals; one p orbital stays empty.",
        why_bn="তিনটি sp² অরবিটাল একই সমতলে সবচেয়ে দূরে থাকে, তাই অণুটি সমতলীয় ত্রিভুজ, কোণ 120°।",
        why_en="Three sp² orbitals spread out in one plane as far apart as possible: a flat triangle with 120° angles.",
        atoms=atoms, bonds=bonds, lone=lone, centers=[0], angle_at=[1, 0, 2])

h = [-0.5, 0.866, 0]
add_mol(id="C2H4", formula="C₂H₄", name_bn="ইথিন (ইথিলিন)", name_en="ethene (ethylene)", names=["ethene", "ethylene", "ইথিন", "ইথিলিন"],
        center="C", hybrid="sp2", shape_bn="ত্রিকোণীয় সমতলীয় (প্রতিটি C এর চারপাশে; পুরো অণু সমতলীয়)", shape_en="trigonal planar around each C (the whole molecule is flat)",
        angle=120, angle_label="H–C=C", angle_text="প্রায় 120° / about 120°",
        sigma=5, pi=1, lone_pairs=0, boxes=SP2_C,
        mix_bn="প্রতিটি C এর 1টি 2s ও 2টি 2p মিশে 3টি sp² অরবিটাল হয়; বাকি 1টি p অরবিটাল দুই C এর মধ্যে 1টি π বন্ধন গড়ে (C=C = 1σ + 1π)।",
        mix_en="Each C mixes one 2s and two 2p into three sp² orbitals; the p orbital left makes one π bond between the carbons (C=C = 1σ + 1π).",
        why_bn="প্রতিটি C এর তিনটি sp² অরবিটাল একই সমতলে 120° কোণে থাকে, আর π বন্ধন অণুকে ঘুরতে দেয় না, তাই পুরো অণু সমতলীয়।",
        why_en="Each C has three sp² orbitals in one plane at 120°, and the π bond stops twisting, so the whole molecule is flat.",
        atoms=[["C", -0.65, 0, 0], ["C", 0.65, 0, 0], ["H", -1.15, 0.866, 0], ["H", -1.15, -0.866, 0], ["H", 1.15, 0.866, 0], ["H", 1.15, -0.866, 0]],
        bonds=[[0, 1, 2], [0, 2, 1], [0, 3, 1], [1, 4, 1], [1, 5, 1]], lone=[], centers=[0, 1], angle_at=[2, 0, 1])

# ---------------------------------------------------------------- sp3
atoms, bonds, lone = mol("C", [("H", d) for d in TET], 1.0, 1)
add_mol(id="CH4", formula="CH₄", name_bn="মিথেন", name_en="methane", names=["methane", "মিথেন"],
        center="C", hybrid="sp3", shape_bn="চতুস্তলকীয়", shape_en="tetrahedral", angle=109.5, angle_label="H–C–H", angle_text="109.5° (109°28′)",
        sigma=4, pi=0, lone_pairs=0, boxes=SP3_C, in_ssc=True,
        mix_bn="C এর 1টি 2s ও 3টি 2p মিশে 4টি সমান sp³ অরবিটাল হয়; প্রতিটি একটি H এর 1s এর সাথে σ বন্ধন গড়ে।",
        mix_en="One 2s and three 2p orbitals of C mix into four equal sp³ orbitals; each makes a σ bond with an H 1s.",
        why_bn="চারটি বন্ধন জোড় একে অপরকে সমানভাবে বিকর্ষণ করে সবচেয়ে দূরে সরে যায়: চতুস্তলকের চার কোণে, কোণ 109.5°।",
        why_en="Four bond pairs repel equally and spread to the four corners of a tetrahedron, 109.5° apart.",
        atoms=atoms, bonds=bonds, lone=lone, centers=[0], angle_at=[1, 0, 2])

atoms, bonds, lone = mol("C", [("Cl", d) for d in TET], 1.25, 1)
add_mol(id="CCl4", formula="CCl₄", name_bn="কার্বন টেট্রাক্লোরাইড", name_en="carbon tetrachloride", names=["carbon tetrachloride", "কার্বন টেট্রাক্লোরাইড"],
        center="C", hybrid="sp3", shape_bn="চতুস্তলকীয়", shape_en="tetrahedral", angle=109.5, angle_label="Cl–C–Cl", angle_text="109.5° (109°28′)",
        sigma=4, pi=0, lone_pairs=0, boxes=SP3_C, in_ssc=True,
        mix_bn="C এর 1টি 2s ও 3টি 2p মিশে 4টি sp³ অরবিটাল হয়; প্রতিটি একটি Cl এর সাথে σ বন্ধন গড়ে।",
        mix_en="C mixes one 2s and three 2p into four sp³ orbitals; each makes a σ bond with a Cl.",
        why_bn="চারটি সমান বন্ধন জোড় চতুস্তলকের চার কোণে থাকে, কোণ 109.5°।", why_en="Four equal bond pairs sit at the corners of a tetrahedron, 109.5° apart.",
        atoms=atoms, bonds=bonds, lone=lone, centers=[0], angle_at=[1, 0, 2])

# ethane: C–C along y, staggered H's
up = [[0.9428 * math.cos(math.radians(a)), 0.3333, 0.9428 * math.sin(math.radians(a))] for a in (0, 120, 240)]
dn = [[0.9428 * math.cos(math.radians(a)), -0.3333, 0.9428 * math.sin(math.radians(a))] for a in (60, 180, 300)]
c1, c2 = [0, 0.77, 0], [0, -0.77, 0]
at = [["C"] + c1, ["C"] + c2] + [["H"] + R(add(c1, d)) for d in up] + [["H"] + R(add(c2, d)) for d in dn]
add_mol(id="C2H6", formula="C₂H₆", name_bn="ইথেন", name_en="ethane", names=["ethane", "ইথেন"],
        center="C", hybrid="sp3", shape_bn="চতুস্তলকীয় (প্রতিটি C এর চারপাশে)", shape_en="tetrahedral around each C", angle=109.5, angle_label="H–C–C",
        angle_text="প্রায় 109.5° / about 109.5°", sigma=7, pi=0, lone_pairs=0, boxes=SP3_C,
        mix_bn="প্রতিটি C এর 1টি 2s ও 3টি 2p মিশে 4টি sp³ অরবিটাল হয়: 3টি H এর সাথে, 1টি অন্য C এর সাথে σ বন্ধন।",
        mix_en="Each C mixes one 2s and three 2p into four sp³ orbitals: three bond to H, one to the other C (all σ).",
        why_bn="প্রতিটি C এর চারটি বন্ধন চতুস্তলকের দিকে থাকে, কোণ প্রায় 109.5°।", why_en="Each C's four bonds point to the corners of a tetrahedron, about 109.5° apart.",
        atoms=at, bonds=[[0, 1, 1], [0, 2, 1], [0, 3, 1], [0, 4, 1], [1, 5, 1], [1, 6, 1], [1, 7, 1]], lone=[], centers=[0, 1], angle_at=[2, 0, 1])

atoms, bonds, lone = mol("N", [("H", d) for d in pyramid(107)], 1.0, 1, lone_dirs=[[0, 1, 0]])
add_mol(id="NH3", formula="NH₃", name_bn="অ্যামোনিয়া", name_en="ammonia", names=["ammonia", "অ্যামোনিয়া", "অ্যামোনিয়া", "এমোনিয়া"],
        center="N", hybrid="sp3", shape_bn="ত্রিকোণীয় পিরামিডীয়", shape_en="trigonal pyramidal", angle=107, angle_label="H–N–H", angle_text="প্রায় 107° / about 107°",
        sigma=3, pi=0, lone_pairs=1, in_ssc=True,
        boxes={"ground": box(("2s", 2), ("2p", 1), ("2p", 1), ("2p", 1)), "excited": None,
               "hybrid": box(("sp³", 2), ("sp³", 1), ("sp³", 1), ("sp³", 1))},
        mix_bn="N এর 1টি 2s ও 3টি 2p মিশে 4টি sp³ অরবিটাল হয়; একটিতে মুক্তজোড় (2টি ইলেকট্রন), বাকি 3টি H এর সাথে σ বন্ধন গড়ে।",
        mix_en="One 2s and three 2p of N give four sp³ orbitals; one holds a lone pair, three make σ bonds with H.",
        why_bn="মুক্তজোড় বন্ধন জোড়ের চেয়ে বেশি বিকর্ষণ করে, তাই H গুলো একটু নিচে চেপে যায়: কোণ 109.5° থেকে কমে প্রায় 107°, আকৃতি পিরামিড।",
        why_en="The lone pair repels more than a bond pair and pushes the H atoms closer: the angle drops from 109.5° to about 107°, a pyramid.",
        atoms=atoms, bonds=bonds, lone=lone, centers=[0], angle_at=[1, 0, 2])

atoms, bonds, lone = mol("N", [("H", d) for d in TET], 1.0, 1)
add_mol(id="NH4+", formula="NH₄⁺", name_bn="অ্যামোনিয়াম আয়ন", name_en="ammonium ion", names=["ammonium", "অ্যামোনিয়াম", "অ্যামোনিয়াম"],
        center="N", hybrid="sp3", shape_bn="চতুস্তলকীয়", shape_en="tetrahedral", angle=109.5, angle_label="H–N–H", angle_text="109.5°",
        sigma=4, pi=0, lone_pairs=0,
        boxes={"ground": box(("2s", 2), ("2p", 1), ("2p", 1), ("2p", 1)), "excited": None,
               "hybrid": box(("sp³", 2), ("sp³", 1), ("sp³", 1), ("sp³", 1))},
        mix_bn="N এর 4টি sp³ অরবিটালের মধ্যে মুক্তজোড়টি H⁺ কে দিয়ে দেয় (সন্নিবেশ বন্ধন); তখন চারটিই বন্ধন জোড়।",
        mix_en="N's lone-pair sp³ orbital is given to H⁺ (a coordinate bond), so all four are bond pairs.",
        why_bn="চারটিই বন্ধন জোড়, কোনো মুক্তজোড় নেই, তাই নিখুঁত চতুস্তলক, কোণ 109.5°।", why_en="All four are bond pairs and there is no lone pair, so it is a perfect tetrahedron at 109.5°.",
        atoms=atoms, bonds=bonds, lone=lone, centers=[0], angle_at=[1, 0, 2])

# water: lone pairs in the yz-plane, up and back/front
add_mol(id="H2O", formula="H₂O", name_bn="পানি", name_en="water", names=["water", "পানি"],
        center="O", hybrid="sp3", shape_bn="কৌণিক (V-আকৃতি)", shape_en="bent (V-shaped)", angle=104.5, angle_label="H–O–H", angle_text="104.5°",
        sigma=2, pi=0, lone_pairs=2, in_ssc=True,
        boxes={"ground": box(("2s", 2), ("2p", 2), ("2p", 1), ("2p", 1)), "excited": None,
               "hybrid": box(("sp³", 2), ("sp³", 2), ("sp³", 1), ("sp³", 1))},
        mix_bn="O এর 1টি 2s ও 3টি 2p মিশে 4টি sp³ অরবিটাল হয়; 2টিতে মুক্তজোড়, বাকি 2টি H এর সাথে σ বন্ধন গড়ে।",
        mix_en="One 2s and three 2p of O give four sp³ orbitals; two hold lone pairs, two make σ bonds with H.",
        why_bn="দুটি মুক্তজোড় বেশি বিকর্ষণ করে, তাই দুই H আরও কাছে আসে: কোণ কমে 104.5°, আকৃতি V বা কৌণিক।",
        why_en="Two lone pairs repel strongly and push the two H atoms together: the angle drops to 104.5°, a bent (V) shape.",
        atoms=[["O", 0, 0, 0]] + [["H"] + R(d) for d in bent(104.5)], bonds=[[0, 1, 1], [0, 2, 1]],
        lone=[[0] + R(unit([0, 0.58, 0.81])), [0] + R(unit([0, 0.58, -0.81]))], centers=[0], angle_at=[1, 0, 2])

# ---------------------------------------------------------------- d orbitals
tbp = [[0, 1, 0], [0, -1, 0], [1, 0, 0], [-0.5, 0, 0.866], [-0.5, 0, -0.866]]
atoms, bonds, lone = mol("P", [("Cl", d) for d in tbp], 1.2, 1)
add_mol(id="PCl5", formula="PCl₅", name_bn="ফসফরাস পেন্টাক্লোরাইড", name_en="phosphorus pentachloride", names=["phosphorus pentachloride", "ফসফরাস পেন্টাক্লোরাইড"],
        center="P", hybrid="sp3d", shape_bn="ত্রিকোণীয় দ্বি-পিরামিডীয়", shape_en="trigonal bipyramidal", angle=120, angle_label="Cl–P–Cl",
        angle_text="120° (বিষুবীয়) ও 90° (অক্ষীয়) / 120° (equatorial) and 90° (axial)", sigma=5, pi=0, lone_pairs=0,
        boxes={"ground": box(("3s", 2), ("3p", 1), ("3p", 1), ("3p", 1), ("3d", 0)), "excited": box(("3s", 1), ("3p", 1), ("3p", 1), ("3p", 1), ("3d", 1)),
               "hybrid": box(("sp³d", 1), ("sp³d", 1), ("sp³d", 1), ("sp³d", 1), ("sp³d", 1))},
        mix_bn="P এর 1টি 3s, 3টি 3p ও 1টি 3d মিশে 5টি sp³d অরবিটাল হয়; প্রতিটি একটি Cl এর সাথে σ বন্ধন গড়ে।",
        mix_en="One 3s, three 3p and one 3d of P mix into five sp³d orbitals; each makes a σ bond with a Cl.",
        why_bn="পাঁচটি বন্ধন জোড়: তিনটি মাঝের সমতলে 120° কোণে, দুটি ওপরে-নিচে সেই সমতলের সাথে 90° কোণে।",
        why_en="Five bond pairs: three in the middle plane at 120°, two above and below at 90° to that plane.",
        atoms=atoms, bonds=bonds, lone=lone, centers=[0], angle_at=[3, 0, 4], angle2=90, angle2_at=[1, 0, 3])

octa = [[0, 1, 0], [0, -1, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1]]
atoms, bonds, lone = mol("S", [("F", d) for d in octa], 1.1, 1)
add_mol(id="SF6", formula="SF₆", name_bn="সালফার হেক্সাফ্লোরাইড", name_en="sulphur hexafluoride", names=["sulphur hexafluoride", "sulfur hexafluoride", "সালফার হেক্সাফ্লোরাইড"],
        center="S", hybrid="sp3d2", shape_bn="অষ্টতলকীয়", shape_en="octahedral", angle=90, angle_label="F–S–F", angle_text="90°",
        sigma=6, pi=0, lone_pairs=0,
        boxes={"ground": box(("3s", 2), ("3p", 2), ("3p", 1), ("3p", 1), ("3d", 0), ("3d", 0)),
               "excited": box(("3s", 1), ("3p", 1), ("3p", 1), ("3p", 1), ("3d", 1), ("3d", 1)),
               "hybrid": box(("sp³d²", 1), ("sp³d²", 1), ("sp³d²", 1), ("sp³d²", 1), ("sp³d²", 1), ("sp³d²", 1))},
        mix_bn="S এর 1টি 3s, 3টি 3p ও 2টি 3d মিশে 6টি sp³d² অরবিটাল হয়; প্রতিটি একটি F এর সাথে σ বন্ধন গড়ে।",
        mix_en="One 3s, three 3p and two 3d of S mix into six sp³d² orbitals; each makes a σ bond with an F.",
        why_bn="ছয়টি বন্ধন জোড় ওপর-নিচ, ডান-বাম, সামনে-পেছনে থাকে: অষ্টতলক, পাশাপাশি দুটির মধ্যে কোণ 90°।",
        why_en="Six bond pairs point up-down, left-right and front-back: an octahedron with 90° between neighbours.",
        atoms=atoms, bonds=bonds, lone=lone, centers=[0], angle_at=[1, 0, 3])

HYB = {
    "sp": {"s": 1, "p": 1, "d": 0, "n": 2, "pct_s": 50, "shape_bn": "সরলরৈখিক", "shape_en": "linear", "angle": "180°"},
    "sp2": {"s": 1, "p": 2, "d": 0, "n": 3, "pct_s": 33.3, "shape_bn": "ত্রিকোণীয় সমতলীয়", "shape_en": "trigonal planar", "angle": "120°"},
    "sp3": {"s": 1, "p": 3, "d": 0, "n": 4, "pct_s": 25, "shape_bn": "চতুস্তলকীয়", "shape_en": "tetrahedral", "angle": "109.5°"},
    "sp3d": {"s": 1, "p": 3, "d": 1, "n": 5, "pct_s": 20, "shape_bn": "ত্রিকোণীয় দ্বি-পিরামিডীয়", "shape_en": "trigonal bipyramidal", "angle": "120° ও 90°"},
    "sp3d2": {"s": 1, "p": 3, "d": 2, "n": 6, "pct_s": 16.7, "shape_bn": "অষ্টতলকীয়", "shape_en": "octahedral", "angle": "90°"},
}
BOOK = {"ssc_note_bn": "সংকরণ (hybridization) NCTB ৯ম-১০ম শ্রেণির রসায়ন বইয়ে নেই; এটি HSC রসায়ন প্রথম পত্রের অধ্যায় ৩ (মৌলের পর্যায়বৃত্ত ধর্ম ও রাসায়নিক বন্ধন) এর বিষয়। SSC বইয়ে এর ভিত্তি: অধ্যায় ৩ (s ও p অরবিটাল) ও অধ্যায় ৫ (সমযোজী বন্ধন)।",
        "ssc_note_en": "Hybridization is not in the NCTB class 9-10 Chemistry book; it is in HSC Chemistry 1st paper, chapter 3 (Periodic Properties of Elements and Chemical Bonding). Its base in the SSC book: chapter 3 (s and p orbitals) and chapter 5 (covalent bonds).",
        "hsc_book_bn": "NCTB রসায়ন প্রথম পত্র (একাদশ-দ্বাদশ)", "hsc_book_en": "NCTB Chemistry 1st Paper (class 11-12)",
        "hsc_chapter_no": 3, "hsc_chapter_bn": "মৌলের পর্যায়বৃত্ত ধর্ম ও রাসায়নিক বন্ধন", "hsc_chapter_en": "Periodic Properties of Elements and Chemical Bonding"}

out = {"book": BOOK, "hybrids": HYB, "molecules": M}
path = sys.argv[1]
with open(path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
# the frontend copy (hybrid-lab.js, between its data markers)
js = Path(path).resolve().parents[2] / "hybrid-lab.js"
if js.exists():
    src = js.read_text(encoding="utf-8")
    a, b = "/*HYBRID-DATA*/", "/*END-HYBRID-DATA*/"
    i, j = src.index(a) + len(a), src.index(b)
    js.write_text(src[:i] + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + src[j:], encoding="utf-8")
print(len(M), "molecules")
