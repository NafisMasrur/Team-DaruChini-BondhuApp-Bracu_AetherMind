// Bondhu hybridization lab: a molecule in 3D that you can turn, and the centre atom's s, p (and d) orbitals mixing
// into hybrid orbitals (sp, sp², sp³, sp³d, sp³d²) that then bond. Plain JS + inline SVG, works offline, no AI.
// The facts (hybridization, shape, bond angle) and the 3D positions are a copy of backend/data/hybridization.json;
// backend/tests/test_hybrid.py checks that this copy matches it.
//
// Registers the sim 'hybrid' in BondhuSims (sims.js must load first). A chat answer about hybridization carries
// sim: {id: 'hybrid', values: {mol: 'CH4'}}, so it opens on the molecule that was asked about.
(function () {
  'use strict';
  if (!window.BondhuSims || !window.BondhuSims.register) return;
  const DATA = /*HYBRID-DATA*/{"book":{"ssc_note_bn":"সংকরণ (hybridization) NCTB ৯ম-১০ম শ্রেণির রসায়ন বইয়ে নেই; এটি HSC রসায়ন প্রথম পত্রের অধ্যায় ৩ (মৌলের পর্যায়বৃত্ত ধর্ম ও রাসায়নিক বন্ধন) এর বিষয়। SSC বইয়ে এর ভিত্তি: অধ্যায় ৩ (s ও p অরবিটাল) ও অধ্যায় ৫ (সমযোজী বন্ধন)।","ssc_note_en":"Hybridization is not in the NCTB class 9-10 Chemistry book; it is in HSC Chemistry 1st paper, chapter 3 (Periodic Properties of Elements and Chemical Bonding). Its base in the SSC book: chapter 3 (s and p orbitals) and chapter 5 (covalent bonds).","hsc_book_bn":"NCTB রসায়ন প্রথম পত্র (একাদশ-দ্বাদশ)","hsc_book_en":"NCTB Chemistry 1st Paper (class 11-12)","hsc_chapter_no":3,"hsc_chapter_bn":"মৌলের পর্যায়বৃত্ত ধর্ম ও রাসায়নিক বন্ধন","hsc_chapter_en":"Periodic Properties of Elements and Chemical Bonding"},"hybrids":{"sp":{"s":1,"p":1,"d":0,"n":2,"pct_s":50,"shape_bn":"সরলরৈখিক","shape_en":"linear","angle":"180°"},"sp2":{"s":1,"p":2,"d":0,"n":3,"pct_s":33.3,"shape_bn":"ত্রিকোণীয় সমতলীয়","shape_en":"trigonal planar","angle":"120°"},"sp3":{"s":1,"p":3,"d":0,"n":4,"pct_s":25,"shape_bn":"চতুস্তলকীয়","shape_en":"tetrahedral","angle":"109.5°"},"sp3d":{"s":1,"p":3,"d":1,"n":5,"pct_s":20,"shape_bn":"ত্রিকোণীয় দ্বি-পিরামিডীয়","shape_en":"trigonal bipyramidal","angle":"120° ও 90°"},"sp3d2":{"s":1,"p":3,"d":2,"n":6,"pct_s":16.7,"shape_bn":"অষ্টতলকীয়","shape_en":"octahedral","angle":"90°"}},"molecules":[{"id":"BeCl2","formula":"BeCl₂","name_bn":"বেরিলিয়াম ক্লোরাইড","name_en":"beryllium chloride","names":["beryllium chloride","বেরিলিয়াম ক্লোরাইড"],"center":"Be","hybrid":"sp","shape_bn":"সরলরৈখিক","shape_en":"linear","angle":180,"angle_label":"Cl–Be–Cl","angle_text":"180°","sigma":2,"pi":0,"lone_pairs":0,"boxes":{"ground":[["2s",2],["2p",0],["2p",0],["2p",0]],"excited":[["2s",1],["2p",1],["2p",0],["2p",0]],"hybrid":[["sp",1],["sp",1],["p",0],["p",0]]},"mix_bn":"Be এর 1টি 2s ও 1টি 2p অরবিটাল মিশে 2টি সমান sp সংকর অরবিটাল হয়।","mix_en":"One 2s and one 2p orbital of Be mix into two equal sp hybrid orbitals.","why_bn":"দুটি sp অরবিটাল একে অপরের থেকে সবচেয়ে দূরে, বিপরীত দিকে থাকে, তাই অণুটি সরলরৈখিক।","why_en":"The two sp orbitals point in opposite directions, as far apart as possible, so the molecule is linear.","atoms":[["Be",0,0,0],["Cl",-1.15,0.0,0.0],["Cl",1.15,0.0,0.0]],"bonds":[[0,1,1],[0,2,1]],"lone":[],"centers":[0],"angle_at":[1,0,2]},{"id":"CO2","formula":"CO₂","name_bn":"কার্বন ডাইঅক্সাইড","name_en":"carbon dioxide","names":["carbon dioxide","কার্বন ডাইঅক্সাইড","কার্বন ডাই-অক্সাইড","কার্বন ডাই অক্সাইড"],"center":"C","hybrid":"sp","shape_bn":"সরলরৈখিক","shape_en":"linear","angle":180,"angle_label":"O=C=O","angle_text":"180°","sigma":2,"pi":2,"lone_pairs":0,"boxes":{"ground":[["2s",2],["2p",1],["2p",1],["2p",0]],"excited":[["2s",1],["2p",1],["2p",1],["2p",1]],"hybrid":[["sp",1],["sp",1],["p",1],["p",1]]},"in_ssc":true,"mix_bn":"C এর 1টি 2s ও 1টি 2p মিশে 2টি sp অরবিটাল হয়; বাকি 2টি p অরবিটাল দুই O এর সাথে 2টি π বন্ধন গড়ে।","mix_en":"One 2s and one 2p of C give two sp orbitals; the two p orbitals left over make two π bonds with the O atoms.","why_bn":"দুটি sp অরবিটাল বিপরীত দিকে থাকে, তাই O=C=O সরলরৈখিক, কোণ 180°।","why_en":"The two sp orbitals point opposite ways, so O=C=O is linear at 180°.","atoms":[["C",0,0,0],["O",-1.15,0.0,0.0],["O",1.15,0.0,0.0]],"bonds":[[0,1,2],[0,2,2]],"lone":[],"centers":[0],"angle_at":[1,0,2]},{"id":"C2H2","formula":"C₂H₂","name_bn":"ইথাইন (অ্যাসিটিলিন)","name_en":"ethyne (acetylene)","names":["ethyne","acetylene","ইথাইন","অ্যাসিটিলিন","এসিটিলিন"],"center":"C","hybrid":"sp","shape_bn":"সরলরৈখিক","shape_en":"linear","angle":180,"angle_label":"H–C≡C","angle_text":"180°","sigma":3,"pi":2,"lone_pairs":0,"boxes":{"ground":[["2s",2],["2p",1],["2p",1],["2p",0]],"excited":[["2s",1],["2p",1],["2p",1],["2p",1]],"hybrid":[["sp",1],["sp",1],["p",1],["p",1]]},"mix_bn":"প্রতিটি C এর 1টি 2s ও 1টি 2p মিশে 2টি sp অরবিটাল হয়; বাকি 2টি p অরবিটাল দুই C এর মধ্যে 2টি π বন্ধন গড়ে (C≡C = 1σ + 2π)।","mix_en":"Each C mixes one 2s and one 2p into two sp orbitals; the two p orbitals left make two π bonds between the carbons (C≡C = 1σ + 2π).","why_bn":"প্রতিটি C এর দুটি sp অরবিটাল বিপরীত দিকে, তাই H–C≡C–H এক সরলরেখায়, কোণ 180°।","why_en":"Each C has two sp orbitals pointing opposite ways, so H–C≡C–H lies on one line at 180°.","atoms":[["C",-0.6,0,0],["C",0.6,0,0],["H",-1.6,0,0],["H",1.6,0,0]],"bonds":[[0,1,3],[0,2,1],[1,3,1]],"lone":[],"centers":[0,1],"angle_at":[2,0,1]},{"id":"HCN","formula":"HCN","name_bn":"হাইড্রোজেন সায়ানাইড","name_en":"hydrogen cyanide","names":["hydrogen cyanide","হাইড্রোজেন সায়ানাইড"],"center":"C","hybrid":"sp","shape_bn":"সরলরৈখিক","shape_en":"linear","angle":180,"angle_label":"H–C≡N","angle_text":"180°","sigma":2,"pi":2,"lone_pairs":0,"boxes":{"ground":[["2s",2],["2p",1],["2p",1],["2p",0]],"excited":[["2s",1],["2p",1],["2p",1],["2p",1]],"hybrid":[["sp",1],["sp",1],["p",1],["p",1]]},"in_ssc":true,"mix_bn":"C এর 1টি 2s ও 1টি 2p মিশে 2টি sp অরবিটাল হয়; বাকি 2টি p অরবিটাল N এর সাথে 2টি π বন্ধন গড়ে (C≡N)।","mix_en":"C mixes one 2s and one 2p into two sp orbitals; the two p orbitals left make two π bonds with N (C≡N).","why_bn":"C এর দুটি sp অরবিটাল বিপরীত দিকে, তাই H–C≡N সরলরৈখিক, কোণ 180°।","why_en":"The two sp orbitals of C point opposite ways, so H–C≡N is linear at 180°.","atoms":[["C",0,0,0],["H",-1.0,0.0,0.0],["N",1.15,0.0,0.0]],"bonds":[[0,1,1],[0,2,3]],"lone":[],"centers":[0],"angle_at":[1,0,2]},{"id":"BF3","formula":"BF₃","name_bn":"বোরন ট্রাইফ্লোরাইড","name_en":"boron trifluoride","names":["boron trifluoride","বোরন ট্রাইফ্লোরাইড"],"center":"B","hybrid":"sp2","shape_bn":"ত্রিকোণীয় সমতলীয়","shape_en":"trigonal planar","angle":120,"angle_label":"F–B–F","angle_text":"120°","sigma":3,"pi":0,"lone_pairs":0,"boxes":{"ground":[["2s",2],["2p",1],["2p",0],["2p",0]],"excited":[["2s",1],["2p",1],["2p",1],["2p",0]],"hybrid":[["sp²",1],["sp²",1],["sp²",1],["p",0]]},"mix_bn":"B এর 1টি 2s ও 2টি 2p মিশে 3টি সমান sp² অরবিটাল হয়; একটি p অরবিটাল খালি থাকে।","mix_en":"One 2s and two 2p orbitals of B mix into three equal sp² orbitals; one p orbital stays empty.","why_bn":"তিনটি sp² অরবিটাল একই সমতলে সবচেয়ে দূরে থাকে, তাই অণুটি সমতলীয় ত্রিভুজ, কোণ 120°।","why_en":"Three sp² orbitals spread out in one plane as far apart as possible: a flat triangle with 120° angles.","atoms":[["B",0,0,0],["F",0.0,1.1,0.0],["F",-0.953,-0.55,0.0],["F",0.953,-0.55,0.0]],"bonds":[[0,1,1],[0,2,1],[0,3,1]],"lone":[],"centers":[0],"angle_at":[1,0,2]},{"id":"C2H4","formula":"C₂H₄","name_bn":"ইথিন (ইথিলিন)","name_en":"ethene (ethylene)","names":["ethene","ethylene","ইথিন","ইথিলিন"],"center":"C","hybrid":"sp2","shape_bn":"ত্রিকোণীয় সমতলীয় (প্রতিটি C এর চারপাশে; পুরো অণু সমতলীয়)","shape_en":"trigonal planar around each C (the whole molecule is flat)","angle":120,"angle_label":"H–C=C","angle_text":"প্রায় 120° / about 120°","sigma":5,"pi":1,"lone_pairs":0,"boxes":{"ground":[["2s",2],["2p",1],["2p",1],["2p",0]],"excited":[["2s",1],["2p",1],["2p",1],["2p",1]],"hybrid":[["sp²",1],["sp²",1],["sp²",1],["p",1]]},"mix_bn":"প্রতিটি C এর 1টি 2s ও 2টি 2p মিশে 3টি sp² অরবিটাল হয়; বাকি 1টি p অরবিটাল দুই C এর মধ্যে 1টি π বন্ধন গড়ে (C=C = 1σ + 1π)।","mix_en":"Each C mixes one 2s and two 2p into three sp² orbitals; the p orbital left makes one π bond between the carbons (C=C = 1σ + 1π).","why_bn":"প্রতিটি C এর তিনটি sp² অরবিটাল একই সমতলে 120° কোণে থাকে, আর π বন্ধন অণুকে ঘুরতে দেয় না, তাই পুরো অণু সমতলীয়।","why_en":"Each C has three sp² orbitals in one plane at 120°, and the π bond stops twisting, so the whole molecule is flat.","atoms":[["C",-0.65,0,0],["C",0.65,0,0],["H",-1.15,0.866,0],["H",-1.15,-0.866,0],["H",1.15,0.866,0],["H",1.15,-0.866,0]],"bonds":[[0,1,2],[0,2,1],[0,3,1],[1,4,1],[1,5,1]],"lone":[],"centers":[0,1],"angle_at":[2,0,1]},{"id":"CH4","formula":"CH₄","name_bn":"মিথেন","name_en":"methane","names":["methane","মিথেন"],"center":"C","hybrid":"sp3","shape_bn":"চতুস্তলকীয়","shape_en":"tetrahedral","angle":109.5,"angle_label":"H–C–H","angle_text":"109.5° (109°28′)","sigma":4,"pi":0,"lone_pairs":0,"boxes":{"ground":[["2s",2],["2p",1],["2p",1],["2p",0]],"excited":[["2s",1],["2p",1],["2p",1],["2p",1]],"hybrid":[["sp³",1],["sp³",1],["sp³",1],["sp³",1]]},"in_ssc":true,"mix_bn":"C এর 1টি 2s ও 3টি 2p মিশে 4টি সমান sp³ অরবিটাল হয়; প্রতিটি একটি H এর 1s এর সাথে σ বন্ধন গড়ে।","mix_en":"One 2s and three 2p orbitals of C mix into four equal sp³ orbitals; each makes a σ bond with an H 1s.","why_bn":"চারটি বন্ধন জোড় একে অপরকে সমানভাবে বিকর্ষণ করে সবচেয়ে দূরে সরে যায়: চতুস্তলকের চার কোণে, কোণ 109.5°।","why_en":"Four bond pairs repel equally and spread to the four corners of a tetrahedron, 109.5° apart.","atoms":[["C",0,0,0],["H",0.0,1.0,0.0],["H",0.943,-0.333,0.0],["H",-0.471,-0.333,0.817],["H",-0.471,-0.333,-0.817]],"bonds":[[0,1,1],[0,2,1],[0,3,1],[0,4,1]],"lone":[],"centers":[0],"angle_at":[1,0,2]},{"id":"CCl4","formula":"CCl₄","name_bn":"কার্বন টেট্রাক্লোরাইড","name_en":"carbon tetrachloride","names":["carbon tetrachloride","কার্বন টেট্রাক্লোরাইড"],"center":"C","hybrid":"sp3","shape_bn":"চতুস্তলকীয়","shape_en":"tetrahedral","angle":109.5,"angle_label":"Cl–C–Cl","angle_text":"109.5° (109°28′)","sigma":4,"pi":0,"lone_pairs":0,"boxes":{"ground":[["2s",2],["2p",1],["2p",1],["2p",0]],"excited":[["2s",1],["2p",1],["2p",1],["2p",1]],"hybrid":[["sp³",1],["sp³",1],["sp³",1],["sp³",1]]},"in_ssc":true,"mix_bn":"C এর 1টি 2s ও 3টি 2p মিশে 4টি sp³ অরবিটাল হয়; প্রতিটি একটি Cl এর সাথে σ বন্ধন গড়ে।","mix_en":"C mixes one 2s and three 2p into four sp³ orbitals; each makes a σ bond with a Cl.","why_bn":"চারটি সমান বন্ধন জোড় চতুস্তলকের চার কোণে থাকে, কোণ 109.5°।","why_en":"Four equal bond pairs sit at the corners of a tetrahedron, 109.5° apart.","atoms":[["C",0,0,0],["Cl",0.0,1.25,0.0],["Cl",1.179,-0.417,0.0],["Cl",-0.589,-0.417,1.021],["Cl",-0.589,-0.417,-1.021]],"bonds":[[0,1,1],[0,2,1],[0,3,1],[0,4,1]],"lone":[],"centers":[0],"angle_at":[1,0,2]},{"id":"C2H6","formula":"C₂H₆","name_bn":"ইথেন","name_en":"ethane","names":["ethane","ইথেন"],"center":"C","hybrid":"sp3","shape_bn":"চতুস্তলকীয় (প্রতিটি C এর চারপাশে)","shape_en":"tetrahedral around each C","angle":109.5,"angle_label":"H–C–C","angle_text":"প্রায় 109.5° / about 109.5°","sigma":7,"pi":0,"lone_pairs":0,"boxes":{"ground":[["2s",2],["2p",1],["2p",1],["2p",0]],"excited":[["2s",1],["2p",1],["2p",1],["2p",1]],"hybrid":[["sp³",1],["sp³",1],["sp³",1],["sp³",1]]},"mix_bn":"প্রতিটি C এর 1টি 2s ও 3টি 2p মিশে 4টি sp³ অরবিটাল হয়: 3টি H এর সাথে, 1টি অন্য C এর সাথে σ বন্ধন।","mix_en":"Each C mixes one 2s and three 2p into four sp³ orbitals: three bond to H, one to the other C (all σ).","why_bn":"প্রতিটি C এর চারটি বন্ধন চতুস্তলকের দিকে থাকে, কোণ প্রায় 109.5°।","why_en":"Each C's four bonds point to the corners of a tetrahedron, about 109.5° apart.","atoms":[["C",0,0.77,0],["C",0,-0.77,0],["H",0.943,1.103,0.0],["H",-0.471,1.103,0.816],["H",-0.471,1.103,-0.816],["H",0.471,-1.103,0.816],["H",-0.943,-1.103,0.0],["H",0.471,-1.103,-0.816]],"bonds":[[0,1,1],[0,2,1],[0,3,1],[0,4,1],[1,5,1],[1,6,1],[1,7,1]],"lone":[],"centers":[0,1],"angle_at":[2,0,1]},{"id":"NH3","formula":"NH₃","name_bn":"অ্যামোনিয়া","name_en":"ammonia","names":["ammonia","অ্যামোনিয়া","অ্যামোনিয়া","এমোনিয়া"],"center":"N","hybrid":"sp3","shape_bn":"ত্রিকোণীয় পিরামিডীয়","shape_en":"trigonal pyramidal","angle":107,"angle_label":"H–N–H","angle_text":"প্রায় 107° / about 107°","sigma":3,"pi":0,"lone_pairs":1,"in_ssc":true,"boxes":{"ground":[["2s",2],["2p",1],["2p",1],["2p",1]],"excited":null,"hybrid":[["sp³",2],["sp³",1],["sp³",1],["sp³",1]]},"mix_bn":"N এর 1টি 2s ও 3টি 2p মিশে 4টি sp³ অরবিটাল হয়; একটিতে মুক্তজোড় (2টি ইলেকট্রন), বাকি 3টি H এর সাথে σ বন্ধন গড়ে।","mix_en":"One 2s and three 2p of N give four sp³ orbitals; one holds a lone pair, three make σ bonds with H.","why_bn":"মুক্তজোড় বন্ধন জোড়ের চেয়ে বেশি বিকর্ষণ করে, তাই H গুলো একটু নিচে চেপে যায়: কোণ 109.5° থেকে কমে প্রায় 107°, আকৃতি পিরামিড।","why_en":"The lone pair repels more than a bond pair and pushes the H atoms closer: the angle drops from 109.5° to about 107°, a pyramid.","atoms":[["N",0,0,0],["H",0.928,-0.372,0.0],["H",-0.464,-0.372,0.804],["H",-0.464,-0.372,-0.804]],"bonds":[[0,1,1],[0,2,1],[0,3,1]],"lone":[[0,0.0,1.0,0.0]],"centers":[0],"angle_at":[1,0,2]},{"id":"NH4+","formula":"NH₄⁺","name_bn":"অ্যামোনিয়াম আয়ন","name_en":"ammonium ion","names":["ammonium","অ্যামোনিয়াম","অ্যামোনিয়াম"],"center":"N","hybrid":"sp3","shape_bn":"চতুস্তলকীয়","shape_en":"tetrahedral","angle":109.5,"angle_label":"H–N–H","angle_text":"109.5°","sigma":4,"pi":0,"lone_pairs":0,"boxes":{"ground":[["2s",2],["2p",1],["2p",1],["2p",1]],"excited":null,"hybrid":[["sp³",2],["sp³",1],["sp³",1],["sp³",1]]},"mix_bn":"N এর 4টি sp³ অরবিটালের মধ্যে মুক্তজোড়টি H⁺ কে দিয়ে দেয় (সন্নিবেশ বন্ধন); তখন চারটিই বন্ধন জোড়।","mix_en":"N's lone-pair sp³ orbital is given to H⁺ (a coordinate bond), so all four are bond pairs.","why_bn":"চারটিই বন্ধন জোড়, কোনো মুক্তজোড় নেই, তাই নিখুঁত চতুস্তলক, কোণ 109.5°।","why_en":"All four are bond pairs and there is no lone pair, so it is a perfect tetrahedron at 109.5°.","atoms":[["N",0,0,0],["H",0.0,1.0,0.0],["H",0.943,-0.333,0.0],["H",-0.471,-0.333,0.817],["H",-0.471,-0.333,-0.817]],"bonds":[[0,1,1],[0,2,1],[0,3,1],[0,4,1]],"lone":[],"centers":[0],"angle_at":[1,0,2]},{"id":"H2O","formula":"H₂O","name_bn":"পানি","name_en":"water","names":["water","পানি"],"center":"O","hybrid":"sp3","shape_bn":"কৌণিক (V-আকৃতি)","shape_en":"bent (V-shaped)","angle":104.5,"angle_label":"H–O–H","angle_text":"104.5°","sigma":2,"pi":0,"lone_pairs":2,"in_ssc":true,"boxes":{"ground":[["2s",2],["2p",2],["2p",1],["2p",1]],"excited":null,"hybrid":[["sp³",2],["sp³",2],["sp³",1],["sp³",1]]},"mix_bn":"O এর 1টি 2s ও 3টি 2p মিশে 4টি sp³ অরবিটাল হয়; 2টিতে মুক্তজোড়, বাকি 2টি H এর সাথে σ বন্ধন গড়ে।","mix_en":"One 2s and three 2p of O give four sp³ orbitals; two hold lone pairs, two make σ bonds with H.","why_bn":"দুটি মুক্তজোড় বেশি বিকর্ষণ করে, তাই দুই H আরও কাছে আসে: কোণ কমে 104.5°, আকৃতি V বা কৌণিক।","why_en":"Two lone pairs repel strongly and push the two H atoms together: the angle drops to 104.5°, a bent (V) shape.","atoms":[["O",0,0,0],["H",-0.791,-0.612,0],["H",0.791,-0.612,0]],"bonds":[[0,1,1],[0,2,1]],"lone":[[0,0.0,0.582,0.813],[0,0.0,0.582,-0.813]],"centers":[0],"angle_at":[1,0,2]},{"id":"PCl5","formula":"PCl₅","name_bn":"ফসফরাস পেন্টাক্লোরাইড","name_en":"phosphorus pentachloride","names":["phosphorus pentachloride","ফসফরাস পেন্টাক্লোরাইড"],"center":"P","hybrid":"sp3d","shape_bn":"ত্রিকোণীয় দ্বি-পিরামিডীয়","shape_en":"trigonal bipyramidal","angle":120,"angle_label":"Cl–P–Cl","angle_text":"120° (বিষুবীয়) ও 90° (অক্ষীয়) / 120° (equatorial) and 90° (axial)","sigma":5,"pi":0,"lone_pairs":0,"boxes":{"ground":[["3s",2],["3p",1],["3p",1],["3p",1],["3d",0]],"excited":[["3s",1],["3p",1],["3p",1],["3p",1],["3d",1]],"hybrid":[["sp³d",1],["sp³d",1],["sp³d",1],["sp³d",1],["sp³d",1]]},"mix_bn":"P এর 1টি 3s, 3টি 3p ও 1টি 3d মিশে 5টি sp³d অরবিটাল হয়; প্রতিটি একটি Cl এর সাথে σ বন্ধন গড়ে।","mix_en":"One 3s, three 3p and one 3d of P mix into five sp³d orbitals; each makes a σ bond with a Cl.","why_bn":"পাঁচটি বন্ধন জোড়: তিনটি মাঝের সমতলে 120° কোণে, দুটি ওপরে-নিচে সেই সমতলের সাথে 90° কোণে।","why_en":"Five bond pairs: three in the middle plane at 120°, two above and below at 90° to that plane.","atoms":[["P",0,0,0],["Cl",0.0,1.2,0.0],["Cl",0.0,-1.2,0.0],["Cl",1.2,0.0,0.0],["Cl",-0.6,0.0,1.039],["Cl",-0.6,0.0,-1.039]],"bonds":[[0,1,1],[0,2,1],[0,3,1],[0,4,1],[0,5,1]],"lone":[],"centers":[0],"angle_at":[3,0,4],"angle2":90,"angle2_at":[1,0,3]},{"id":"SF6","formula":"SF₆","name_bn":"সালফার হেক্সাফ্লোরাইড","name_en":"sulphur hexafluoride","names":["sulphur hexafluoride","sulfur hexafluoride","সালফার হেক্সাফ্লোরাইড"],"center":"S","hybrid":"sp3d2","shape_bn":"অষ্টতলকীয়","shape_en":"octahedral","angle":90,"angle_label":"F–S–F","angle_text":"90°","sigma":6,"pi":0,"lone_pairs":0,"boxes":{"ground":[["3s",2],["3p",2],["3p",1],["3p",1],["3d",0],["3d",0]],"excited":[["3s",1],["3p",1],["3p",1],["3p",1],["3d",1],["3d",1]],"hybrid":[["sp³d²",1],["sp³d²",1],["sp³d²",1],["sp³d²",1],["sp³d²",1],["sp³d²",1]]},"mix_bn":"S এর 1টি 3s, 3টি 3p ও 2টি 3d মিশে 6টি sp³d² অরবিটাল হয়; প্রতিটি একটি F এর সাথে σ বন্ধন গড়ে।","mix_en":"One 3s, three 3p and two 3d of S mix into six sp³d² orbitals; each makes a σ bond with an F.","why_bn":"ছয়টি বন্ধন জোড় ওপর-নিচ, ডান-বাম, সামনে-পেছনে থাকে: অষ্টতলক, পাশাপাশি দুটির মধ্যে কোণ 90°।","why_en":"Six bond pairs point up-down, left-right and front-back: an octahedron with 90° between neighbours.","atoms":[["S",0,0,0],["F",0.0,1.1,0.0],["F",0.0,-1.1,0.0],["F",1.1,0.0,0.0],["F",-1.1,0.0,0.0],["F",0.0,0.0,1.1],["F",0.0,0.0,-1.1]],"bonds":[[0,1,1],[0,2,1],[0,3,1],[0,4,1],[0,5,1],[0,6,1]],"lone":[],"centers":[0],"angle_at":[1,0,3]}]}/*END-HYBRID-DATA*/;
  const MOLS = {};
  DATA.molecules.forEach((m) => { MOLS[m.id] = m; });
  const SUPH = { sp: 'sp', sp2: 'sp²', sp3: 'sp³', sp3d: 'sp³d', sp3d2: 'sp³d²' };
  const COLORS = { H: '#f8fafc', C: '#3f3f46', N: '#2563eb', O: '#dc2626', F: '#65a30d', Cl: '#16a34a', B: '#db2777', Be: '#ca8a04', P: '#ea580c', S: '#eab308',
    Mg: '#84cc16', Al: '#f9a8d4', Si: '#d6b48a', As: '#bd80e3', Se: '#ffa100', Br: '#a62929', Sn: '#668080', Sb: '#9e63b5', Te: '#d47a00', I: '#940094', Xe: '#429eb0', Kr: '#5cb8d1' };
  const BN = '০১২৩৪৫৬৭৮৯';
  const digits = (s, bn) => (bn ? String(s).replace(/[0-9]/g, (c) => BN[c]) : String(s));
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const rad = (d) => d * Math.PI / 180;

  // ---------- small vector helpers
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const addv = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
  const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const norm = (a) => { const n = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / n, a[1] / n, a[2] / n]; };
  const pos = (m, i) => m.atoms[i].slice(1);

  // hybrid orbital directions of one centre atom: towards its bonded atoms and its lone pairs
  function hybridDirs(m, c) {
    const out = [];
    m.bonds.forEach(([i, j]) => { if (i === c) out.push({ d: norm(sub(pos(m, j), pos(m, c))), to: j }); else if (j === c) out.push({ d: norm(sub(pos(m, i), pos(m, c))), to: i }); });
    m.lone.forEach(([a, x, y, z]) => { if (a === c) out.push({ d: norm([x, y, z]), lone: true }); });
    return out;
  }
  // the p orbitals left out of the mixing (they make the π bonds in C=C, C≡C, C=O)
  function leftoverP(m, c, dirs) {
    const n = { sp: 2, sp2: 1 }[m.hybrid] || 0;
    if (!n) return [];
    if (n === 1) return [norm(cross(dirs[0].d, dirs[1].d))];
    const ax = dirs[0].d, t = Math.abs(ax[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
    const p1 = norm(cross(ax, t));
    return [p1, norm(cross(ax, p1))];
  }

  function makeView(s, m) {
    const cy = Math.cos(rad(s.yaw)), sy = Math.sin(rad(s.yaw)), cp = Math.cos(rad(s.pitch)), sp = Math.sin(rad(s.pitch));
    const centre = m.atoms.reduce((acc, a) => addv(acc, a.slice(1)), [0, 0, 0]).map((v) => v / m.atoms.length);
    const R = Math.max(...m.atoms.map((a) => Math.hypot(...sub(a.slice(1), centre))), 0.9);
    const S = 112 / R;
    return (p) => {
      const [x, y, z] = sub(p, centre);
      const x1 = x * cy + z * sy, z1 = -x * sy + z * cy;
      const y2 = y * cp - z1 * sp, z2 = y * sp + z1 * cp;
      const k = 4.5 / (4.5 - z2 / R * 1.2);
      return { x: 180 + x1 * S * k, y: 150 - y2 * S * k, z: z2, k, S };
    };
  }

  // an orbital lobe from o along unit d, len units long and w px wide, drawn as an ellipse in perspective
  function lobe(P, o, d, len, w, fill, stroke, op, extra = '') {
    const a = P(o), b = P(addv(o, mul(d, len))), mid = P(addv(o, mul(d, len * 0.55)));
    const vx = b.x - a.x, vy = b.y - a.y, L = Math.hypot(vx, vy);
    const rx = Math.max(L * 0.55, w * 0.42 * mid.k), ry = w * 0.5 * mid.k;
    const ang = Math.atan2(vy, vx) * 180 / Math.PI;
    const cx = a.x + vx * 0.55, cy = a.y + vy * 0.55;
    return { z: mid.z, svg: `<g opacity="${op.toFixed(2)}" transform="translate(${cx.toFixed(1)} ${cy.toFixed(1)}) rotate(${ang.toFixed(1)})"><ellipse rx="${rx.toFixed(1)}" ry="${ry.toFixed(1)}" fill="${fill}" fill-opacity=".55" stroke="${stroke}" stroke-width="1.2"/>${extra}</g>` };
  }

  function boxesHtml(m, bn) {
    const row = (lab, boxes) => boxes ? `<div class="hyb-row"><span class="hyb-lab">${esc(lab)}</span>${boxes.map(([n, e]) =>
      `<span class="hyb-box${n.startsWith('sp') ? ' h' : ''}"><b>${e === 2 ? '↑↓' : e === 1 ? '↑' : '&nbsp;'}</b><i>${esc(n)}</i></span>`).join('')}</div>` : '';
    return `<div class="hyb-boxes"><div class="hyb-cap">${esc(m.center)} ${bn ? 'এর যোজ্যতা অরবিটাল' : 'valence orbitals'}</div>
      ${row(bn ? 'মূল' : 'ground', m.boxes.ground)}${row(bn ? 'উত্তেজিত' : 'excited', m.boxes.excited)}${row(bn ? 'সংকরিত' : 'hybrid', m.boxes.hybrid)}</div>`;
  }


  // ---------- any single-centre molecule a student types (VSEPR steric-number method) ----------
  const EL = { H: [1, 1, 2.20], Be: [2, 2, 1.57], B: [3, 2, 2.04], C: [4, 2, 2.55], N: [5, 2, 3.04], O: [6, 2, 3.44],
    F: [7, 2, 3.98], Mg: [2, 3, 1.31], Al: [3, 3, 1.61], Si: [4, 3, 1.90], P: [5, 3, 2.19], S: [6, 3, 2.58],
    Cl: [7, 3, 3.16], As: [5, 4, 2.18], Se: [6, 4, 2.55], Br: [7, 4, 2.96], Sn: [4, 5, 1.96], Sb: [5, 5, 2.05],
    Te: [6, 5, 2.10], I: [7, 5, 2.66], Xe: [8, 5, 2.60], Kr: [8, 4, 3.00] };
  const MONO = new Set(['H', 'F', 'Cl', 'Br', 'I']);
  const HYB_BY_STERIC = { 2: 'sp', 3: 'sp2', 4: 'sp3', 5: 'sp3d', 6: 'sp3d2' };
  const SHAPES = { '2,0': ['সরলরৈখিক', 'linear', 180], '3,0': ['ত্রিকোণীয় সমতলীয়', 'trigonal planar', 120],
    '3,1': ['কৌণিক (V-আকৃতি)', 'bent (V-shaped)', 119], '4,0': ['চতুস্তলকীয়', 'tetrahedral', 109.5],
    '4,1': ['ত্রিকোণীয় পিরামিডীয়', 'trigonal pyramidal', 107], '4,2': ['কৌণিক (V-আকৃতি)', 'bent (V-shaped)', 104.5],
    '5,0': ['ত্রিকোণীয় দ্বি-পিরামিডীয়', 'trigonal bipyramidal', 120], '5,1': ['ঢেঁকি-আকৃতি (seesaw)', 'seesaw', 120],
    '5,2': ['T-আকৃতি', 'T-shaped', 90], '5,3': ['সরলরৈখিক', 'linear', 180],
    '6,0': ['অষ্টতলকীয়', 'octahedral', 90], '6,1': ['বর্গ পিরামিডীয়', 'square pyramidal', 90],
    '6,2': ['বর্গ সমতলীয়', 'square planar', 90] };
  function genDirs(steric, lone) {
    const tet = [[0, 1, 0], [0.943, -0.333, 0], [-0.471, -0.333, 0.817], [-0.471, -0.333, -0.817]];
    if (steric === 2) return { bond: [[-1, 0, 0], [1, 0, 0]], lone: [] };
    if (steric === 3) {
      if (lone === 1) return { bond: [[-0.866, -0.5, 0], [0.866, -0.5, 0]], lone: [[0, 1, 0]] };
      return { bond: [[0, 1, 0], [-0.866, -0.5, 0], [0.866, -0.5, 0]], lone: [] };
    }
    if (steric === 4) {
      if (lone === 1) return { bond: tet.slice(1), lone: [tet[0]] };
      if (lone === 2) return { bond: [[-0.791, -0.612, 0], [0.791, -0.612, 0]], lone: [[0, 0.582, 0.813], [0, 0.582, -0.813]] };
      return { bond: tet, lone: [] };
    }
    if (steric === 5) {
      const axial = [[0, 1.15, 0], [0, -1.15, 0]];
      const equat = [[1.1, 0, 0], [-0.55, 0, 0.953], [-0.55, 0, -0.953]];
      return { bond: axial.concat(equat.slice(lone)), lone: equat.slice(0, lone) };
    }
    const slots = [[0, 1.1, 0], [0, -1.1, 0], [1.1, 0, 0], [-1.1, 0, 0], [0, 0, 1.1], [0, 0, -1.1]];
    if (lone === 1) return { bond: [slots[0]].concat(slots.slice(2)), lone: [slots[1]] };
    if (lone === 2) return { bond: slots.slice(2), lone: slots.slice(0, 2) };
    return { bond: slots, lone: [] };
  }
  function generateMolecule(formula) {
    let f = String(formula || '').trim().replace(/\s+/g, '');
    if (!f) return null;
    if (MOLS[f]) return MOLS[f];
    let charge = 0;
    const cm = f.match(/(\d?)([+-])$/);
    if (cm) {
      if (cm[1] && /\d/.test(f[f.length - 3] || '')) { charge = parseInt(cm[1], 10) * (cm[2] === '+' ? 1 : -1); f = f.slice(0, -2); }
      else { charge = cm[2] === '+' ? 1 : -1; f = f.slice(0, -1); }
    }
    const parts = [...f.matchAll(/([A-Z][a-z]?)(\d*)/g)];
    if (!parts.length || parts.map((p) => p[0]).join('') !== f) return null;
    const counts = {};
    for (const p of parts) { if (!EL[p[1]]) return null; counts[p[1]] = (counts[p[1]] || 0) + parseInt(p[2] || '1', 10); }
    const centres = Object.keys(counts).filter((e) => e !== 'H');
    if (!centres.length) return null;
    const centre = centres.reduce((a, b) => (EL[a][2] <= EL[b][2] ? a : b));
    if (counts[centre] !== 1) return null;
    const terminals = [];
    Object.entries(counts).forEach(([e, n]) => { for (let i = 0; i < (e === centre ? n - 1 : n); i++) terminals.push(e); });
    const attached = terminals.length;
    if (attached < 2 || attached > 6) return null;
    const [valence, period] = EL[centre];
    const mono = terminals.filter((e) => MONO.has(e)).length;
    const stericNum = valence + mono - charge;
    if (stericNum % 2 || !HYB_BY_STERIC[stericNum / 2]) return null;
    const steric = stericNum / 2, lonePairs = steric - attached;
    const shape = SHAPES[steric + ',' + lonePairs];
    if (!shape || lonePairs < 0) return null;
    const hybrid = HYB_BY_STERIC[steric];
    const dirs = genDirs(steric, lonePairs);
    if (dirs.bond.length !== attached) return null;
    const atoms = [[centre, 0, 0, 0]], bonds = [];
    terminals.forEach((e, i) => {
      const len = e === 'H' ? 1.0 : ['Cl', 'Br', 'I'].includes(e) ? 1.25 : 1.12;
      const d = norm(dirs.bond[i]);
      atoms.push([e, d[0] * len, d[1] * len, d[2] * len]);
      bonds.push([0, i + 1, 1]);
    });
    const sE = Math.min(2, valence), pE = valence - sE;
    const ground = [[period + 's', sE]];
    for (let i = 0; i < 3; i++) ground.push([period + 'p', pE > 3 ? Math.min(2, Math.max(0, pE - i)) : (i < pE ? 1 : 0)]);
    for (let i = 4; i < steric; i++) ground.push([period + 'd', 0]);
    const hybridBoxes = [];
    for (let i = 0; i < lonePairs; i++) hybridBoxes.push([SUPH[hybrid], 2]);
    for (let i = 0; i < attached; i++) hybridBoxes.push([SUPH[hybrid], 1]);
    const leftover = { 2: 2, 3: 1 }[steric] || 0;
    for (let i = 0; i < leftover; i++) hybridBoxes.push(['p', i === 0 ? 1 : 0]);
    const SUBD = { 0: '₀', 1: '₁', 2: '₂', 3: '₃', 4: '₄', 5: '₅', 6: '₆' };
    const pretty = Object.entries(counts).map(([e, n]) => e + (n > 1 ? String(n).split('').map((c) => SUBD[c]).join('') : '')).join('')
      + (charge ? (Math.abs(charge) > 1 ? Math.abs(charge) : '') + (charge > 0 ? '⁺' : '⁻') : '');
    return { id: f, formula: pretty, name_bn: pretty, name_en: pretty, names: [], center: centre, hybrid,
      shape_bn: shape[0], shape_en: shape[1], angle: shape[2],
      angle_label: terminals[0] + '–' + centre + '–' + terminals[1],
      angle_text: 'প্রায় ' + shape[2] + '° / about ' + shape[2] + '°',
      sigma: attached, pi: 0, lone_pairs: lonePairs,
      boxes: { ground, excited: null, hybrid: hybridBoxes },
      mix_bn: centre + ' এর σ বন্ধন ' + attached + 'টি + মুক্তজোড় ' + lonePairs + 'টি = ' + steric + 'টি ইলেকট্রন জোড়ের অঞ্চল, তাই সংকরণ ' + SUPH[hybrid] + '।',
      mix_en: centre + ' has ' + attached + ' σ bond(s) + ' + lonePairs + ' lone pair(s) = ' + steric + ' electron-pair regions, so the hybridization is ' + SUPH[hybrid] + '.',
      why_bn: steric + 'টি অঞ্চল সবচেয়ে দূরে সরে থাকে; মুক্তজোড় থাকলে বন্ধন কোণ একটু কমে। আকৃতি ' + shape[0] + ', কোণ প্রায় ' + shape[2] + '°।',
      why_en: 'The ' + steric + ' regions spread as far apart as possible; lone pairs squeeze the bond angle a little. Shape: ' + shape[1] + ', angle about ' + shape[2] + '°.',
      atoms, bonds, lone: dirs.lone.map((d) => [0].concat(norm(d))), centers: [0], angle_at: [1, 0, 2], generated: true };
  }
  window.BondhuHybridGenerate = generateMolecule;

  window.BondhuSims.register('hybrid', {
    icon: '🧪',
    title: { bn: 'সংকরণ: অরবিটাল মেশা ও অণুর আকৃতি (৩D)', en: 'Hybridization: orbitals mixing and molecular shape (3D)' },
    controls: [
      { key: 'custom', type: 'text', label: { bn: 'নিজের অণু লেখো (যেমন SO2, SF4, XeF4, NO3-)', en: 'Type any molecule (e.g. SO2, SF4, XeF4, NO3-)' }, placeholder: 'SO2' },
      { key: 'mol', type: 'choice', label: { bn: 'অণু', en: 'Molecule' }, options: DATA.molecules.map((m) => ({ v: m.id, bn: `${m.formula} (${SUPH[m.hybrid]})`, en: `${m.formula} (${SUPH[m.hybrid]})` })) },
      { key: 'mix', label: { bn: 'সংকরণ ধাপ (০ = আলাদা অরবিটাল, ১০০ = অণু)', en: 'Mixing (0 = separate orbitals, 100 = molecule)' }, min: 0, max: 100, step: 1, unit: { bn: '%', en: '%' } },
      { key: 'yaw', label: { bn: 'ঘোরাও (ছবি টেনেও ঘোরানো যায়)', en: 'Turn (or drag the picture)' }, min: 0, max: 360, step: 1, unit: { bn: '°', en: '°' } },
      { key: 'pitch', label: { bn: 'ওপর-নিচ কাত', en: 'Tilt up-down' }, min: -80, max: 80, step: 1, unit: { bn: '°', en: '°' } },
    ],
    defaults: { mol: 'CH4', custom: '', mix: 100, yaw: 35, pitch: 18 },
    fromSolver: (v) => (MOLS[v.mol] ? { mol: v.mol, custom: '', mix: 0 } : { mol: 'CH4', custom: v.mol || '', mix: 0 }),
    calc: (s) => { const g = s.custom ? generateMolecule(s.custom) : null;
      return { m: g || MOLS[s.mol] || MOLS.CH4, error: s.custom && !g ? s.custom : '' }; },
    duration: () => 8,   // Play: 3 s of mixing, then one full turn
    render(s, c, T, bn) {
      const m = c.m, H = DATA.hybrids[m.hybrid];
      const playing = T < 8 - 1e-6;
      const mix = clamp(s.mix / 100 * (playing ? clamp(T / 3, 0, 1) : 1), 0, 1);
      const yaw = s.yaw + (playing ? Math.max(0, T - 3) / 5 * 360 : 0);
      const P = makeView({ ...s, yaw }, m);
      const items = [];
      const a = clamp(mix / 0.5, 0, 1), b = clamp((mix - 0.5) / 0.5, 0, 1);
      m.centers.forEach((ci) => {
        const o = pos(m, ci), dirs = hybridDirs(m, ci), left = leftoverP(m, ci, dirs);
        // before mixing: the pure s, p (and d) orbitals of the centre atom
        if (a < 1) {
          const so = P(o);
          items.push({ z: so.z - 0.02, svg: `<circle cx="${so.x.toFixed(1)}" cy="${so.y.toFixed(1)}" r="${(30 * so.k).toFixed(1)}" fill="#60a5fa" fill-opacity=".35" stroke="#2563eb" stroke-width="1.2" opacity="${(1 - a).toFixed(2)}"/>` });
          [[1, 0, 0], [0, 1, 0], [0, 0, 1]].slice(0, H.p).forEach((ax) => {
            items.push(lobe(P, o, ax, 0.7, 30, '#2dd4bf', '#0f766e', 1 - a));
            items.push(lobe(P, o, mul(ax, -1), 0.7, 30, '#2dd4bf', '#0f766e', 1 - a));
          });
          [[0.707, 0, 0.707], [0.707, 0, -0.707]].slice(0, H.d).forEach((ax) => {
            items.push(lobe(P, o, ax, 0.55, 22, '#f472b6', '#be185d', 1 - a));
            items.push(lobe(P, o, mul(ax, -1), 0.55, 22, '#f472b6', '#be185d', 1 - a));
          });
        }
        // the hybrid orbitals: they grow while the pure ones fade, then the partner atoms come in
        dirs.forEach((h) => {
          const dots = h.lone ? `<circle cx="6" cy="-4" r="2.6" fill="#5b21b6"/><circle cx="6" cy="4" r="2.6" fill="#5b21b6"/>` : '';
          const op = h.lone ? a : a * (1 - 0.65 * b);
          if (op > 0.02) items.push(lobe(P, o, h.d, 0.42 + 0.4 * a, 30, h.lone ? '#c4b5fd' : '#fbbf24', h.lone ? '#7c3aed' : '#b45309', op, dots));
        });
        left.forEach((ax) => {     // p orbitals left over: the π bond
          items.push(lobe(P, o, ax, 0.6, 24, '#a78bfa', '#6d28d9', 0.25 + 0.6 * a));
          items.push(lobe(P, o, mul(ax, -1), 0.6, 24, '#a78bfa', '#6d28d9', 0.25 + 0.6 * a));
        });
      });
      // atoms fly in from outside and bond
      const far = 1 + 1.4 * (1 - b);
      const at = m.atoms.map((x, i) => {
        if (m.centers.includes(i)) return pos(m, i);
        const c0 = m.centers.find((ci) => m.bonds.some(([p, q]) => (p === ci && q === i) || (q === ci && p === i)));
        const o = c0 === undefined ? [0, 0, 0] : pos(m, c0);
        return addv(o, mul(sub(pos(m, i), o), far));
      });
      if (b > 0) {
        m.bonds.forEach(([i, j, order]) => {
          const p = P(at[i]), q = P(at[j]), L = Math.hypot(q.x - p.x, q.y - p.y) || 1, nx = -(q.y - p.y) / L, ny = (q.x - p.x) / L;
          let g = '';
          for (let k = 0; k < order; k++) {
            const off = (k - (order - 1) / 2) * 6;
            g += `<line x1="${(p.x + nx * off).toFixed(1)}" y1="${(p.y + ny * off).toFixed(1)}" x2="${(q.x + nx * off).toFixed(1)}" y2="${(q.y + ny * off).toFixed(1)}" stroke="#64748b" stroke-width="${order === 1 ? 4 : 3}" stroke-linecap="round"/>`;
          }
          items.push({ z: (p.z + q.z) / 2 - 0.01, svg: `<g opacity="${b.toFixed(2)}">${g}</g>` });
        });
      }
      m.atoms.forEach((x, i) => {
        const centre = m.centers.includes(i);
        if (!centre && b <= 0) return;
        const p = P(at[i]), el = x[0], r = (el === 'H' ? 10 : centre ? 15 : 16) * p.k;
        const fg = ['H', 'S', 'Be', 'F'].includes(el) ? '#111827' : '#fff';
        items.push({ z: p.z, svg: `<g opacity="${centre ? 1 : b.toFixed(2)}"><circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="${r.toFixed(1)}" fill="url(#hy-${el})" stroke="#1f2937" stroke-opacity=".35"/><text x="${p.x.toFixed(1)}" y="${(p.y + 4).toFixed(1)}" font-size="${el.length > 1 ? 10 : 11.5}" font-weight="700" text-anchor="middle" fill="${fg}">${esc(el)}</text></g>` });
      });
      items.sort((p, q) => p.z - q.z);
      let arcs = '';
      if (b >= 1) {
        const arc = (trip, label, color) => {
          const [i, cI, j] = trip, o = pos(m, cI), u = norm(sub(pos(m, i), o)), v = norm(sub(pos(m, j), o));
          const straight = dot(u, v) < -0.999;
          const perp = straight ? norm(cross(u, Math.abs(u[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0])) : null;
          let d = '';
          for (let k = 0; k <= 20; k++) {
            const t = k / 20;
            const w = straight ? addv(mul(u, Math.cos(Math.PI * t)), mul(perp, Math.sin(Math.PI * t))) : norm(addv(mul(u, 1 - t), mul(v, t)));
            const p = P(addv(o, mul(w, 0.42)));
            d += `${k ? 'L' : 'M'}${p.x.toFixed(1)} ${p.y.toFixed(1)} `;
          }
          const mw = straight ? perp : norm(addv(u, v)), lp = P(addv(o, mul(mw, 0.85)));
          return `<path d="${d}" fill="none" stroke="${color}" stroke-width="2.2" stroke-dasharray="4 3"/><text x="${lp.x.toFixed(1)}" y="${(lp.y + 4).toFixed(1)}" font-size="13" font-weight="700" text-anchor="middle" fill="${color}" paint-order="stroke" stroke="#fff" stroke-width="4">${digits(label, bn)}</text>`;
        };
        arcs = arc(m.angle_at, `${m.angle}°`, '#b45309') + (m.angle2 ? arc(m.angle2_at, `${m.angle2}°`, '#0f766e') : '');
      }
      const defs = Object.entries(COLORS).map(([el, col]) => `<radialGradient id="hy-${el}" cx="35%" cy="30%" r="70%"><stop offset="0" stop-color="#fff" stop-opacity=".85"/><stop offset=".35" stop-color="${col}"/><stop offset="1" stop-color="${col}"/></radialGradient>`).join('');
      const stage = mix < 0.04 ? (bn ? 'সংকরণের আগে: আলাদা s (নীল) ও p (সবুজ) অরবিটাল' : 'Before mixing: separate s (blue) and p (green) orbitals')
        : mix < 0.5 ? (bn ? 'অরবিটালগুলো মিশে সমান সংকর অরবিটাল (সোনালি) হচ্ছে' : 'The orbitals mix into equal hybrid orbitals (gold)')
          : mix < 1 ? (bn ? 'সংকর অরবিটাল অন্য পরমাণুর সাথে σ বন্ধন গড়ছে' : 'Hybrid orbitals form σ bonds with the other atoms')
            : (bn ? 'অণু তৈরি: টেনে ঘুরিয়ে বন্ধন কোণ দেখো' : 'Molecule made: drag to turn it and see the bond angle');
      const svg = `<svg viewBox="0 0 360 300" role="img" aria-label="${esc(m.formula)} ${esc(m.shape_en)} ${m.angle}°"><defs>${defs}</defs><rect width="360" height="300" fill="#fff"/>
        ${items.map((x) => x.svg).join('')}${arcs}
        <text x="10" y="20" font-size="13" font-weight="700" fill="#0f3a3b">${esc(m.formula)} · ${SUPH[m.hybrid]}</text>
        <text x="10" y="292" font-size="11" fill="#475569">${esc(stage)}</text></svg>`;
      const pick = (t) => String(t).split(' / ')[bn ? 0 : 1] || String(t).split(' / ')[0];
      const mixBn = `${H.s}টি s + ${H.p}টি p${H.d ? ` + ${H.d}টি d` : ''} → ${H.n}টি ${SUPH[m.hybrid]}`;
      const mixEn = `${H.s} s + ${H.p} p${H.d ? ` + ${H.d} d` : ''} → ${H.n} ${SUPH[m.hybrid]}`;
      const book = DATA.book;
      return {
        svg,
        reads: [
          { k: bn ? 'আকৃতি' : 'Shape', v: (bn ? m.shape_bn : m.shape_en).split(' (')[0].replace(' around each C', ''), big: true },
          { k: bn ? 'সংকরণ' : 'Hybridization', v: SUPH[m.hybrid] },
          { k: bn ? `বন্ধন কোণ (${m.angle_label})` : `Bond angle (${m.angle_label})`, v: pick(m.angle_text) },
          { k: bn ? 'σ ও π বন্ধন' : 'σ and π bonds', v: `${m.sigma}σ${m.pi ? ' + ' + m.pi + 'π' : ''}` },
          { k: bn ? 'মুক্তজোড়' : 'Lone pairs', v: String(m.lone_pairs) },
        ],
        formula: bn ? mixBn : mixEn,
        note: `${c.error ? `<b>${esc(c.error)}</b> ${bn ? '— এই অণুটি আমি এখনো বানাতে পারি না (একটি কেন্দ্রীয় পরমাণু আছে এমন অণু লেখো, যেমন SO2, PCl3, XeF4)। নিচে আগের অণুটাই দেখাচ্ছি।' : '— I cannot build this one yet (type a molecule with one central atom, e.g. SO2, PCl3, XeF4). Showing the previous molecule below.'}<br>` : ''}<b>${esc(bn ? m.mix_bn : m.mix_en)}</b> ${esc(bn ? m.why_bn : m.why_en)}${boxesHtml(m, bn)}
          <div class="hyb-book">📖 ${esc(bn ? `${book.hsc_book_bn}, অধ্যায় ${digits(book.hsc_chapter_no, true)}: ${book.hsc_chapter_bn}। SSC (৯ম-১০ম) বইয়ের বাইরে; ভিত্তি SSC রসায়ন অধ্যায় ৩ (অরবিটাল) ও ৫ (সমযোজী বন্ধন)।`
            : `${book.hsc_book_en}, chapter ${book.hsc_chapter_no}: ${book.hsc_chapter_en}. Beyond the SSC (class 9-10) book; it builds on SSC Chemistry ch 3 (orbitals) and ch 5 (covalent bonds).`)}</div>`,
      };
    },
  });

  const css = document.createElement('style');
  css.textContent = `.hyb-boxes{margin-top:8px;background:#fff;border:1px solid #e3ecea;border-radius:10px;padding:6px 8px}
    .hyb-cap{font-size:.875rem;font-weight:700;color:#0f3a3b;margin-bottom:3px}
    .hyb-row{display:flex;align-items:center;gap:3px;margin:3px 0;flex-wrap:wrap}
    .hyb-lab{width:58px;font-size:.875rem;color:#475569}
    .hyb-box{display:inline-flex;flex-direction:column;align-items:center;width:34px;border:1px solid #64748b;border-radius:3px;background:#fff;line-height:1.05;padding:1px 0}
    .hyb-box.h{background:#fef3c7;border-color:#b45309}
    .hyb-box b{font-size:.875rem;color:#1d4ed8;min-height:14px}
    .hyb-box i{font-style:normal;font-size:.875rem;color:#475569}
    .hyb-book{margin-top:7px;font-size:.875rem;color:#0f3a3b;background:#e6f2f1;border-radius:8px;padding:5px 8px}
    .bsim[data-sim="hybrid"] .bsim-stage{cursor:grab}`;
  document.head.appendChild(css);

  // drag the picture to turn the molecule (left-right on any screen; up-down with a mouse, since a finger scrolls the page)
  let drag = null;
  document.addEventListener('pointerdown', (e) => {
    const stage = e.target.closest && e.target.closest('.bsim[data-sim="hybrid"] .bsim-stage');
    if (!stage) return;
    drag = { stage, x: e.clientX, y: e.clientY, root: stage.closest('.bsim'), mouse: e.pointerType === 'mouse' };
    if (drag.mouse) e.preventDefault();
  });
  document.addEventListener('pointermove', (e) => {
    if (!drag) return;
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (Math.abs(dx) < 2 && Math.abs(dy) < 2) return;
    drag.x = e.clientX; drag.y = e.clientY;
    const set = (key, f) => {
      const inp = drag.root.querySelector(`input[data-key="${key}"]`);
      if (!inp) return;
      inp.value = f(parseFloat(inp.value));
      inp.dispatchEvent(new Event('input', { bubbles: true }));
    };
    set('yaw', (v) => ((v + dx * 0.9) % 360 + 360) % 360);
    if (drag.mouse) set('pitch', (v) => clamp(v - dy * 0.6, -80, 80));
  });
  ['pointerup', 'pointercancel'].forEach((t) => document.addEventListener(t, () => { drag = null; }));
})();
