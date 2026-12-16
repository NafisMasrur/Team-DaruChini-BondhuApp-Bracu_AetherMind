// Bondhu reaction-types lab: every kind of reaction in the NCTB class 9-10 Chemistry book, one place.
// The equations are balanced, and their oxidation numbers and ΔH found, by reaction-lab.js (the same checked
// engine as the reaction lab), never by AI. The list of types and the examples follow the NCTB book:
// chapter 7 (7.2 classification, 7.3 special types, 7.5 equilibrium), chapter 8 (electrolysis, galvanic cell),
// chapter 9 (neutralisation), chapter 10 (metal extraction), chapter 11 (addition and polymerisation).
// classify() works out the types of any equation from the balanced equation itself;
// verify-reaction-types.cjs checks that every example here really has the type it is listed under.
// Registers the sim 'rxtypes' in BondhuSims (sims.js and reaction-lab.js must load first).
(function(){
'use strict';
const RL=window.ReactionLab;
// relative atomic masses as used in the NCTB book (the same table as backend/app/solvers/chemistry.py)
const MASS={H:1,He:4,Li:7,Be:9,B:11,C:12,N:14,O:16,F:19,Ne:20,Na:23,Mg:24,Al:27,Si:28,P:31,S:32,Cl:35.5,Ar:40,K:39,Ca:40,
 Cr:52,Mn:55,Fe:56,Co:59,Ni:59,Cu:63.5,Zn:65,Br:80,Ag:108,Sn:119,I:127,Ba:137,Pt:195,Au:197,Hg:200.5,Pb:207};
const T=(bn,en)=>[bn,en];
// e = an example: [equation, caption bn, caption en, tags it must have, extra]
// Tags are worked out by classify(); the check script fails if an example lacks one it is listed with.
const GROUPS=[
 {id:'dir',name:T('দিক অনুযায়ী','By direction'),ch:T('৭.২.১','7.2.1'),types:['irrev','rev']},
 {id:'heat',name:T('তাপ অনুযায়ী','By heat'),ch:T('৭.২.২','7.2.2'),types:['exo','endo']},
 {id:'redox',name:T('জারণ-বিজারণ (রেডক্স)','Redox'),ch:T('৭.২.৩','7.2.3'),types:['comb','decomp','displ','combust']},
 {id:'non',name:T('নন-রেডক্স','Non-redox'),ch:T('৭.২.৩','7.2.3'),types:['neutral','ppt']},
 {id:'special',name:T('বিশেষ ধরনের','Special types'),ch:T('৭.৩','7.3'),types:['hydrolysis','hydration','isomer','poly']},
 {id:'more',name:T('অন্য অধ্যায়ে','Other chapters'),ch:T('৮, ১০, ১১','8, 10, 11'),types:['electro','cell','extract','organic']}
];
const TYPES={
 irrev:{name:T('একমুখী বিক্রিয়া','Irreversible reaction'),ch:T('অধ্যায় ৭.২.১','Chapter 7.2.1'),tag:'irrev',
  def:T('বিক্রিয়ক উৎপাদে পরিণত হয়, কিন্তু উৎপাদ আর ফিরে বিক্রিয়ক হয় না। সমীকরণে একটি তীর (→)।','Reactants turn into products, but the products do not turn back. One arrow (→).'),
  sign:T('খোলা পাত্রে গ্যাস বেরিয়ে গেলে বা অধঃক্ষেপ পড়লে বিক্রিয়া আর ফেরে না।','When a gas escapes from an open vessel, or a solid settles out, the reaction cannot go back.'),
  ex:[['CaCO3(s) -> CaO(s) + CO2(g)','খোলা পাত্রে চুনাপাথর উত্তপ্ত করা (বইয়ের উদাহরণ)','Heating limestone in an open vessel (book example)',['irrev','decomp']],
   ['Mg(s) + O2(g) -> MgO(s)','ম্যাগনেসিয়ামের দহন','Burning magnesium',['irrev','combust']],
   ['NaCl(aq) + AgNO3(aq) -> AgCl(s) + NaNO3(aq)','অধঃক্ষেপ পড়ে, বিক্রিয়া ফেরে না','A precipitate forms, so it does not go back',['irrev','ppt']]]},
 rev:{name:T('উভমুখী বিক্রিয়া ও সাম্যাবস্থা','Reversible reaction and equilibrium'),ch:T('অধ্যায় ৭.২.১ ও ৭.৫','Chapters 7.2.1 and 7.5'),tag:'rev',extra:'eqm',
  def:T('বিক্রিয়ক থেকে উৎপাদ হয়, আবার উৎপাদ থেকে বিক্রিয়ক ফিরে আসে। সমীকরণে দুই দিকের অর্ধ-তীর (⇌)। দুই দিকের হার সমান হলে সাম্যাবস্থা।','Reactants make products and products make reactants again. Two half-arrows (⇌). When both rates are equal, the reaction is at equilibrium.'),
  sign:T('তাপ, চাপ বা ঘনমাত্রা বদলালে সাম্যাবস্থা সেই পরিবর্তনের বিপরীতে সরে (লা-শাতেলিয়ার নীতি)। নিচে মান বদলে দেখো।','Change the temperature, pressure or amount and the equilibrium moves to oppose it (Le Chatelier). Try it below.'),
  ex:[['N2(g) + H2(g) ⇌ NH3(g)','হেবার প্রণালি: অ্যামোনিয়া (বইয়ের উদাহরণ)','Haber process: ammonia (book example)',['rev','exo','redox'],{dh:-92,base:{t:500,p:225},tn:T('বইয়ে: 450–550 °C, 200–250 atm, Fe চূর্ণ প্রভাবক','Book: 450–550 °C, 200–250 atm, powdered Fe catalyst')}],
   ['H2(g) + I2(g) ⇌ HI(g)','হাইড্রোজেন আয়োডাইড (বইয়ের উদাহরণ)','Hydrogen iodide (book example)',['rev','redox'],{dh:-9.4,dhNote:T('ΔH ≈ −9.4 kJ (I₂ গ্যাস ধরে, NIST গঠন-এনথালপি থেকে); বইয়ে মান দেওয়া নেই, তাই তাপের প্রভাব খুব কম ও অনিশ্চিত ধরো।','ΔH ≈ −9.4 kJ (with I₂ as a gas, from NIST formation enthalpies); the book gives no value, so treat the heat effect as small and uncertain.'),base:{t:450,p:1}}],
   ['C2H5OH(l) + CH3COOH(l) ⇌ CH3COOC2H5(l) + H2O(l)','ইথানল ও ইথানয়িক এসিড থেকে এস্টার (বইয়ের উদাহরণ)','Ethanol and ethanoic acid give an ester (book example)',['rev'],{base:{t:25,p:1}}]]},
 exo:{name:T('তাপোৎপাদী বিক্রিয়া','Exothermic reaction'),ch:T('অধ্যায় ৭.২.২','Chapter 7.2.2'),tag:'exo',
  def:T('বিক্রিয়ায় তাপ উৎপন্ন হয়, তাই ΔH ঋণাত্মক (−)। পাত্র গরম হয়।','Heat is given out, so ΔH is negative (−). The vessel gets warm.'),
  sign:T('দহন, প্রশমন আর হেবার প্রণালি তাপোৎপাদী।','Combustion, neutralisation and the Haber process give out heat.'),
  ex:[['N2(g) + H2(g) ⇌ NH3(g)','অ্যামোনিয়া: ΔH = −92 kJ (বই)','Ammonia: ΔH = −92 kJ (book)',['exo'],{dh:-92}],
   ['CH4(g) + O2(g) -> CO2(g) + H2O(l)','মিথেনের দহন','Burning methane',['exo','combust']],
   ['HCl(aq) + NaOH(aq) -> NaCl(aq) + H2O(l)','প্রশমন: প্রতি মোল পানিতে −57.34 kJ (বই)','Neutralisation: −57.34 kJ per mol of water (book)',['exo','neutral'],{dh:-57.34}]]},
 endo:{name:T('তাপহারী বিক্রিয়া','Endothermic reaction'),ch:T('অধ্যায় ৭.২.২','Chapter 7.2.2'),tag:'endo',
  def:T('বিক্রিয়ায় তাপ শোষিত হয়, তাই ΔH ধনাত্মক (+)। তাপ না দিলে চলে না।','Heat is taken in, so ΔH is positive (+). It needs heat to keep going.'),
  sign:T('বেশিরভাগ তাপীয় বিয়োজন আর তড়িৎ বিশ্লেষণ তাপহারী।','Most thermal decompositions and electrolysis take in energy.'),
  ex:[['N2(g) + O2(g) -> NO(g)','নাইট্রিক অক্সাইড: ΔH = +180 kJ (বই)','Nitric oxide: ΔH = +180 kJ (book)',['endo','comb'],{dh:180}],
   ['CaCO3(s) -> CaO(s) + CO2(g)','চুনাপাথরের তাপীয় বিয়োজন','Thermal decomposition of limestone',['endo','decomp']],
   ['H2O(l) -> H2(g) + O2(g)','পানির তড়িৎ বিশ্লেষণ','Electrolysis of water',['endo','decomp']]]},
 comb:{name:T('সংযোজন বিক্রিয়া','Combination (addition) reaction'),ch:T('অধ্যায় ৭.২.৩','Chapter 7.2.3'),tag:'comb',
  def:T('দুই বা ততোধিক পদার্থ যুক্ত হয়ে একটিমাত্র উৎপাদ হয়। শুধু মৌল যুক্ত হলে একে সংশ্লেষণও বলে।','Two or more substances join to give a single product. When only elements join, it is also called synthesis.'),
  sign:T('ডান পাশে একটিমাত্র পদার্থ। বইয়ের অধ্যায় ৭ এ সংযোজনকে রেডক্স বিক্রিয়ার মধ্যে ধরা হয়েছে; তবে ইথিনে পানি যোগের (অধ্যায় ১১) মতো কিছু সংযোজনে জারণ সংখ্যা বদলায় না, তাই Bondhu দুটি আলাদা ট্যাগ দেখায়।','One substance on the right. Chapter 7 of the book lists combination under redox; but in some additions, like water adding to ethene (chapter 11), no oxidation number changes, so Bondhu shows the two tags separately.'),
  ex:[['FeCl2(aq) + Cl2(g) -> FeCl3(aq)','ফেরাস থেকে ফেরিক ক্লোরাইড (বইয়ের উদাহরণ)','Ferrous to ferric chloride (book example)',['comb','redox']],
   ['Na(s) + Cl2(g) -> NaCl(s)','সোডিয়াম ও ক্লোরিন: সংশ্লেষণ (বই)','Sodium and chlorine: synthesis (book)',['comb','redox']],
   ['N2(g) + H2(g) ⇌ NH3(g)','নাইট্রোজেন ও হাইড্রোজেন: সংশ্লেষণ (বই)','Nitrogen and hydrogen: synthesis (book)',['comb','redox']],
   ['Fe(s) + O2(g) + H2O(l) -> Fe(OH)3(s)','লোহায় মরিচা পড়ার প্রথম ধাপ (অধ্যায় ৭.৪)','First step of rusting (chapter 7.4)',['comb','redox']]]},
 decomp:{name:T('বিয়োজন বিক্রিয়া','Decomposition reaction'),ch:T('অধ্যায় ৭.২.৩','Chapter 7.2.3'),tag:'decomp',
  def:T('একটি যৌগ ভেঙে দুই বা ততোধিক যৌগ বা মৌল হয়। তাপ, বিদ্যুৎ বা আলো লাগে।','One compound breaks into two or more substances. It needs heat, electricity or light.'),
  sign:T('বাম পাশে একটিমাত্র পদার্থ। খেয়াল করো: সব বিয়োজন রেডক্স নয়; CaCO₃ ভাঙলে কোনো জারণ সংখ্যা বদলায় না।','One substance on the left. Note: not every decomposition is redox; when CaCO₃ breaks up no oxidation number changes.'),
  ex:[['PCl5(s) -> PCl3(l) + Cl2(g)','ফসফরাস পেন্টাক্লোরাইড উত্তপ্ত করা (বই)','Heating phosphorus pentachloride (book)',['decomp','redox']],
   ['H2O(l) -> H2(g) + O2(g)','পানির তড়িৎ বিশ্লেষণ (বই)','Electrolysis of water (book)',['decomp','redox']],
   ['CaCO3(s) -> CaO(s) + CO2(g)','চুনাপাথর: বিয়োজন কিন্তু নন-রেডক্স','Limestone: decomposition but not redox',['decomp','nonredox']],
   ['C6H12O6(aq) -> C2H5OH(aq) + CO2(g)','গাঁজনে ইথানল (অধ্যায় ১১)','Fermentation to ethanol (chapter 11)',['decomp','redox']]]},
 displ:{name:T('প্রতিস্থাপন বিক্রিয়া','Displacement reaction'),ch:T('অধ্যায় ৭.২.৩','Chapter 7.2.3'),tag:'displ',
  def:T('বেশি সক্রিয় মৌল কম সক্রিয় মৌলকে তার যৌগ থেকে সরিয়ে নিজে সেই জায়গা নেয়।','A more reactive element pushes a less reactive one out of its compound and takes its place.'),
  sign:T('দুই পাশে একটি করে মুক্ত মৌল, কিন্তু আলাদা মৌল। সক্রিয়তা সিরিজে উপরের মৌলই নিচেরটিকে সরায়।','A free element on each side, but a different one. Only an element higher in the reactivity series can push out a lower one.'),
  ex:[['Zn(s) + H2SO4(aq) -> ZnSO4(aq) + H2(g)','জিংক সালফিউরিক এসিডের H সরায় (বই)','Zinc displaces hydrogen from sulfuric acid (book)',['displ','redox']],
   ['Zn(s) + CuSO4(aq) -> ZnSO4(aq) + Cu(s)','জিংক কপারকে সরায়: নীল রং ফিকে হয়','Zinc displaces copper: the blue fades',['displ','redox']],
   ['Cu(s) + AgNO3(aq) -> Cu(NO3)2(aq) + Ag(s)','কপার সিলভারকে সরায় (অধ্যায় ৮)','Copper displaces silver (chapter 8)',['displ','redox']],
   ['Cl2(g) + KBr(aq) -> KCl(aq) + Br2(aq)','ক্লোরিন ব্রোমিনকে সরায়','Chlorine displaces bromine',['displ','redox']]]},
 combust:{name:T('দহন বিক্রিয়া','Combustion reaction'),ch:T('অধ্যায় ৭.২.৩','Chapter 7.2.3'),tag:'combust',
  def:T('কোনো মৌল বা যৌগ বাতাসের অক্সিজেনে পুড়ে তার মৌলগুলোর অক্সাইড হয়, সাথে তাপ (ও আলো)।','An element or compound burns in oxygen to give oxides of its elements, with heat (and light).'),
  sign:T('বাম পাশে O₂, ডান পাশে সব অক্সাইড (CO₂, H₂O, SO₂, MgO …)। O₂ ইলেকট্রন নেয়, তাই এটি রেডক্স।','O₂ on the left, only oxides on the right (CO₂, H₂O, SO₂, MgO …). O₂ takes electrons, so it is redox.'),
  ex:[['CH4(g) + O2(g) -> CO2(g) + H2O(l)','প্রাকৃতিক গ্যাস (মিথেন) পোড়ানো (বই)','Burning natural gas, methane (book)',['combust','redox','exo']],
   ['C(s) + O2(g) -> CO2(g)','কার্বনের দহন (বই)','Burning carbon (book)',['combust','redox']],
   ['S(s) + O2(g) -> SO2(g)','সালফারের দহন (বই)','Burning sulfur (book)',['combust','redox']],
   ['H2(g) + O2(g) -> H2O(l)','হাইড্রোজেনের দহন (বই)','Burning hydrogen (book)',['combust','redox','exo']],
   ['C6H12O6(aq) + O2(g) -> CO2(g) + H2O(l)','শ্বসন: গ্লুকোজের ধীর জারণ (অধ্যায় ৭.৪)','Respiration: slow oxidation of glucose (chapter 7.4)',['combust','redox']]]},
 neutral:{name:T('প্রশমন বিক্রিয়া','Neutralisation reaction'),ch:T('অধ্যায় ৭.২.৩ ও ৯.৫','Chapters 7.2.3 and 9.5'),tag:'neutral',
  def:T('এসিড আর ক্ষার (ক্ষারক) বিক্রিয়া করে লবণ ও পানি দেয়। আসলে H⁺ + OH⁻ → H₂O।','An acid and a base react to give a salt and water. At heart: H⁺ + OH⁻ → H₂O.'),
  sign:T('ডান পাশে লবণ ও পানি, কোনো জারণ সংখ্যা বদলায় না। তাপ বের হয়।','A salt and water on the right, no oxidation number changes. Heat is given out.'),
  ex:[['HCl(aq) + NaOH(aq) -> NaCl(aq) + H2O(l)','হাইড্রোক্লোরিক এসিড ও সোডিয়াম হাইড্রক্সাইড (বই)','Hydrochloric acid and sodium hydroxide (book)',['neutral','nonredox'],{dh:-57.34}],
   ['HCl(aq) + Mg(OH)2(s) -> MgCl2(aq) + H2O(l)','এন্টাসিড: পাকস্থলীর বাড়তি এসিড প্রশমন (বই)','Antacid neutralises extra stomach acid (book)',['neutral','nonredox']],
   ['HCl(aq) + Al(OH)3(s) -> AlCl3(aq) + H2O(l)','এন্টাসিডের অ্যালুমিনিয়াম হাইড্রক্সাইড (বই)','Aluminium hydroxide in antacids (book)',['neutral','nonredox']],
   ['H2SO4(aq) + Ca(OH)2(aq) -> CaSO4(s) + H2O(l)','সালফিউরিক এসিড ও চুনের পানি (অধ্যায় ১০)','Sulfuric acid and limewater (chapter 10)',['neutral','nonredox']]]},
 ppt:{name:T('অধঃক্ষেপণ বিক্রিয়া','Precipitation reaction'),ch:T('অধ্যায় ৭.২.৩','Chapter 7.2.3'),tag:'ppt',
  def:T('দুটি দ্রবণ মেশালে আয়ন অদলবদল হয়, আর একটি উৎপাদ পানিতে অদ্রবণীয় হওয়ায় তলানি (অধঃক্ষেপ) হয়ে জমে।','Two solutions are mixed, the ions swap, and one product is insoluble so it settles as a solid (precipitate).'),
  sign:T('বাম পাশে দুটি দ্রবণ (aq), ডান পাশে একটি কঠিন (s)। জারণ সংখ্যা বদলায় না।','Two solutions (aq) on the left, a solid (s) on the right. No oxidation number changes.'),
  ex:[['NaCl(aq) + AgNO3(aq) -> AgCl(s) + NaNO3(aq)','সাদা AgCl অধঃক্ষেপ (বই)','White AgCl precipitate (book)',['ppt','nonredox']],
   ['Na2SO4(aq) + BaCl2(aq) -> BaSO4(s) + NaCl(aq)','সাদা BaSO₄ অধঃক্ষেপ (বই)','White BaSO₄ precipitate (book)',['ppt','nonredox']],
   ['FeSO4(aq) + NaOH(aq) -> Fe(OH)2(s) + Na2SO4(aq)','সবুজ Fe(OH)₂ অধঃক্ষেপ (বই)','Green Fe(OH)₂ precipitate (book)',['ppt','nonredox']]]},
 hydrolysis:{name:T('আর্দ্র বিশ্লেষণ (পানি বিশ্লেষণ)','Hydrolysis'),ch:T('অধ্যায় ৭.৩','Chapter 7.3'),tag:'hydrolysis',
  def:T('পানি বিক্রিয়ক হিসেবে অন্য যৌগের সাথে বিক্রিয়া করে তাকে ভেঙে নতুন উৎপাদ দেয়।','Water reacts with another compound and splits it into new products.'),
  sign:T('বাম পাশে পানি ও একটি যৌগ, ডান পাশে একাধিক উৎপাদ, জারণ সংখ্যা বদলায় না। অদ্রবণীয় উৎপাদ হলে এটি অধঃক্ষেপণও।','Water and a compound on the left, more than one product, no oxidation number changes. An insoluble product makes it precipitation too.'),
  ex:[['SiCl4(l) + H2O(l) -> Si(OH)4(s) + HCl(aq)','সিলিকন টেট্রাক্লোরাইডের আর্দ্র বিশ্লেষণ (বই)','Hydrolysis of silicon tetrachloride (book)',['hydrolysis','nonredox']],
   ['AlCl3(s) + H2O(l) -> Al(OH)3(s) + HCl(aq)','AlCl₃: আর্দ্র বিশ্লেষণ ও অধঃক্ষেপণ (বই)','AlCl₃: hydrolysis and precipitation (book)',['hydrolysis','nonredox']]]},
 hydration:{name:T('পানিযোজন বিক্রিয়া','Hydration reaction'),ch:T('অধ্যায় ৭.৩','Chapter 7.3'),tag:'hydration',
  def:T('আয়নিক যৌগ কেলাস গঠনের সময় নির্দিষ্ট সংখ্যক পানির অণুর সাথে যুক্ত হয়; এই পানিকে কেলাস পানি বলে।','An ionic compound joins a fixed number of water molecules as it crystallises; this is water of crystallisation.'),
  sign:T('সংযোজনের মতো একটিমাত্র উৎপাদ, কিন্তু ইলেকট্রনের আদান-প্রদান নেই। সংকেতে বিন্দু (·) দিয়ে পানি লেখা হয়।','One product like combination, but no electrons move. The water is written after a dot (·).'),
  ex:[['CuSO4(s) + H2O(l) -> CuSO4·5H2O(s)','সাদা কপার সালফেট নীল হয় (বই)','White copper sulfate turns blue (book)',['hydration','nonredox']],
   ['ZnSO4(s) + H2O(l) -> ZnSO4·7H2O(s)','হেপ্টা হাইড্রেট জিংক সালফেট (বই)','Zinc sulfate heptahydrate (book)',['hydration','nonredox']],
   ['FeSO4(s) + H2O(l) -> FeSO4·7H2O(s)','হেপ্টা হাইড্রেট ফেরাস সালফেট (বই)','Iron(II) sulfate heptahydrate (book)',['hydration','nonredox']],
   ['CaCl2(s) + H2O(l) -> CaCl2·6H2O(s)','হেক্সা হাইড্রেট ক্যালসিয়াম ক্লোরাইড (বই)','Calcium chloride hexahydrate (book)',['hydration','nonredox']]]},
 isomer:{name:T('সমাণুকরণ বিক্রিয়া','Isomerisation'),ch:T('অধ্যায় ৭.৩','Chapter 7.3'),tag:'isomer',
  def:T('একই আণবিক সংকেত কিন্তু ভিন্ন গাঠনিক সংকেতের যৌগকে সমাণু বলে। একটি সমাণু থেকে আরেকটি তৈরি হওয়াই সমাণুকরণ।','Compounds with the same molecular formula but different structures are isomers. Turning one isomer into another is isomerisation.'),
  sign:T('দুই পাশে একই পরমাণু একই সংখ্যায়, শুধু সাজানো আলাদা।','The same atoms in the same numbers on both sides, just arranged differently.'),
  ex:[['NH4CNO(s) -> CO(NH2)2(s)','অ্যামোনিয়াম সায়ানেট উত্তপ্ত করলে ইউরিয়া (বই)','Heating ammonium cyanate gives urea (book)',['isomer'],{note:T('এখানে জারণ সংখ্যা যৌগের গড় হিসেবে বের হয় না, তাই রেডক্স অংশ ফাঁকা থাকে। বইয়ে এটি রেডক্স বা নন-রেডক্স কোনোটিতেই পড়ে না, "বিশেষ ধরন"।','Oxidation numbers are not worked out for these two, so the redox part stays empty. The book puts this under "special types", neither redox nor non-redox.')}]]},
 poly:{name:T('পলিমারকরণ বিক্রিয়া','Polymerisation'),ch:T('অধ্যায় ৭.৩ ও ১১.৭','Chapters 7.3 and 11.7'),tag:null,extra:'poly',
  def:T('অসংখ্য ছোট অণু (মনোমার) একে অপরের সাথে যুক্ত হয়ে একটি বিশাল অণু (পলিমার) হয়।','Very many small molecules (monomers) join into one giant molecule (a polymer).'),
  sign:T('ইথিন: 1000 atm, 200 °C, সামান্য O₂ প্রভাবক → পলিথিন (বই)। n এর মান লিখে শিকল লম্বা করো।','Ethene: 1000 atm, 200 °C, a trace of O₂ catalyst → polythene (book). Type a value of n to grow the chain.'),
  ex:[]},
 electro:{name:T('তড়িৎ বিশ্লেষণ','Electrolysis'),ch:T('অধ্যায় ৮.৩.২ ও ১০','Chapters 8.3.2 and 10'),tag:'decomp',extra:'cell',
  def:T('গলিত বা দ্রবীভূত তড়িৎ বিশ্লেষ্যের মধ্য দিয়ে বিদ্যুৎ চালালে যৌগ ভেঙে যায়। ক্যাথোডে (−) বিজারণ, অ্যানোডে (+) জারণ।','Passing electricity through a molten or dissolved electrolyte breaks the compound up. Reduction at the cathode (−), oxidation at the anode (+).'),
  sign:T('ধনাত্মক আয়ন ক্যাথোডে গিয়ে ইলেকট্রন নেয়, ঋণাত্মক আয়ন অ্যানোডে গিয়ে ইলেকট্রন দেয়।','Positive ions go to the cathode and take electrons; negative ions go to the anode and give electrons.'),
  ex:[['NaCl(l) -> Na(l) + Cl2(g)','গলিত সোডিয়াম ক্লোরাইড (বই)','Molten sodium chloride (book)',['decomp','redox'],{cell:{kind:'electro',cat:'Na⁺',an:'Cl⁻',cathode:'Na⁺ + e⁻ → Na',anode:'2Cl⁻ → Cl₂ + 2e⁻',cp:T('ক্যাথোডে সোডিয়াম ধাতু','Sodium metal at the cathode'),ap:T('অ্যানোডে ক্লোরিন গ্যাস','Chlorine gas at the anode')}}],
   ['H2O(l) -> H2(g) + O2(g)','এসিড মিশ্রিত পানি, প্লাটিনাম তড়িৎদ্বার (বই)','Acidified water, platinum electrodes (book)',['decomp','redox'],{cell:{kind:'electro',cat:'H⁺',an:'OH⁻',cathode:'4H⁺ + 4e⁻ → 2H₂',anode:'4OH⁻ → 2H₂O + O₂ + 4e⁻',cp:T('ক্যাথোডে H₂ (আয়তনে দ্বিগুণ)','H₂ at the cathode (twice the volume)'),ap:T('অ্যানোডে O₂','O₂ at the anode')}}],
   ['Al2O3(l) -> Al(l) + O2(g)','গলিত অ্যালুমিনা থেকে অ্যালুমিনিয়াম (অধ্যায় ১০)','Aluminium from molten alumina (chapter 10)',['decomp','redox'],{cell:{kind:'electro',cat:'Al³⁺',an:'O²⁻',cathode:'Al³⁺ + 3e⁻ → Al',anode:'2O²⁻ → O₂ + 4e⁻',cp:T('ক্যাথোডে গলিত অ্যালুমিনিয়াম','Molten aluminium at the cathode'),ap:T('অ্যানোডে O₂ (গ্রাফাইট অ্যানোড ক্ষয় হয়)','O₂ at the anode (the graphite anode wears away)')}}]]},
 cell:{name:T('গ্যালভানিক কোষ','Galvanic cell'),ch:T('অধ্যায় ৮.৩','Chapter 8.3'),tag:'displ',extra:'cell',
  def:T('একটি রেডক্স বিক্রিয়ার জারণ আর বিজারণ দুই আলাদা পাত্রে ঘটে, ইলেকট্রন তার দিয়ে যায়: রাসায়নিক শক্তি থেকে বিদ্যুৎ।','The oxidation and reduction halves of a redox reaction happen in two separate beakers, and electrons flow through a wire: chemical energy becomes electricity.'),
  sign:T('এখানে অ্যানোড ঋণাত্মক (−, জারণ), ক্যাথোড ধনাত্মক (+, বিজারণ); লবণ সেতু আয়ন চলাচলে সার্কিট পূর্ণ করে।','Here the anode is negative (−, oxidation) and the cathode positive (+, reduction); a salt bridge lets ions move and completes the circuit.'),
  ex:[['Zn(s) + CuSO4(aq) -> ZnSO4(aq) + Cu(s)','ড্যানিয়েল কোষ: Zn | Zn²⁺ ‖ Cu²⁺ | Cu (বই)','Daniell cell: Zn | Zn²⁺ ‖ Cu²⁺ | Cu (book)',['displ','redox'],{cell:{kind:'galvanic',anode:'Zn → Zn²⁺ + 2e⁻',cathode:'Cu²⁺ + 2e⁻ → Cu',am:'Zn',cm:'Cu',cat:'Cu²⁺',ap:T('জিংক দণ্ড ক্ষয় হয়','The zinc rod wears away'),cp:T('কপার দণ্ডে কপার জমে','Copper builds up on the copper rod')}}],
   ['Cu(s) + AgNO3(aq) -> Cu(NO3)2(aq) + Ag(s)','Cu | Cu²⁺ ‖ Ag⁺ | Ag (বই)','Cu | Cu²⁺ ‖ Ag⁺ | Ag (book)',['displ','redox'],{cell:{kind:'galvanic',anode:'Cu → Cu²⁺ + 2e⁻',cathode:'2Ag⁺ + 2e⁻ → 2Ag',am:'Cu',cm:'Ag',cat:'Ag⁺',ap:T('কপার দণ্ড ক্ষয় হয়','The copper rod wears away'),cp:T('সিলভার দণ্ডে সিলভার জমে','Silver builds up on the silver rod')}}]]},
 extract:{name:T('ধাতু নিষ্কাশন (বিজারণ)','Metal extraction (reduction)'),ch:T('অধ্যায় ১০','Chapter 10'),tag:'reduce',
  def:T('আকরিকের ধাতব অক্সাইড থেকে অক্সিজেন সরিয়ে ধাতু পাওয়া যায়। মাঝারি সক্রিয় ধাতুতে কার্বন বা CO বিজারক।','Taking the oxygen away from a metal oxide in an ore gives the metal. For middling metals, carbon or CO is the reducing agent.'),
  sign:T('বাম পাশে ধাতব অক্সাইড, ডান পাশে মুক্ত ধাতু: ধাতুর জারণ সংখ্যা কমে শূন্য হয়। খুব সক্রিয় ধাতু (Na, Mg, Al) তড়িৎ বিশ্লেষণে পাওয়া যায়।','A metal oxide on the left, the free metal on the right: the metal\'s oxidation number falls to zero. Very reactive metals (Na, Mg, Al) need electrolysis.'),
  ex:[['ZnO(s) + C(s) -> Zn(s) + CO(g)','কার্বন বিজারণে জিংক (বই)','Zinc by carbon reduction (book)',['reduce','redox']],
   ['PbO(s) + C(s) -> Pb(s) + CO(g)','কার্বন বিজারণে লেড (বই)','Lead by carbon reduction (book)',['reduce','redox']],
   ['CuO(s) + C(s) -> Cu(s) + CO(g)','কার্বন বিজারণে কপার (বই)','Copper by carbon reduction (book)',['reduce','redox']],
   ['Fe2O3(s) + CO(g) -> Fe(s) + CO2(g)','মারুতচুল্লিতে আয়রন','Iron in the blast furnace',['reduce','redox']]]},
 organic:{name:T('জৈব যৌগের সংযোজন','Addition to organic compounds'),ch:T('অধ্যায় ১১.৪','Chapter 11.4'),tag:'comb',
  def:T('অ্যালকিন ও অ্যালকাইনের দ্বিবন্ধন বা ত্রিবন্ধন ভেঙে অন্য অণু যুক্ত হয়, একটিমাত্র উৎপাদ হয়।','The double or triple bond of an alkene or alkyne opens and another molecule adds on, giving a single product.'),
  sign:T('লাল-বাদামি ব্রোমিন পানি ইথিনে মেশালে বর্ণহীন হয়: অসম্পৃক্ততার পরীক্ষা।','Red-brown bromine water turns colourless with ethene: the test for unsaturation.'),
  ex:[['C2H4(g) + Br2(aq) -> C2H4Br2(l)','ইথিন + ব্রোমিন → ডাইব্রোমো ইথেন (বই)','Ethene + bromine → dibromoethane (book)',['comb']],
   ['C2H4(g) + H2O(g) -> C2H5OH(g)','ইথিন + পানি → ইথানল, ফসফরিক এসিড প্রভাবক (বই)','Ethene + water → ethanol, phosphoric acid catalyst (book)',['comb']],
   ['C2H2(g) + H2(g) -> C2H6(g)','ইথাইন + হাইড্রোজেন → ইথেন, Ni প্রভাবক, 180–200 °C (বই)','Ethyne + hydrogen → ethane, Ni catalyst, 180–200 °C (book)',['comb']]]}
};
const NOT_COVERED=T('যা এখানে নেই: নিউক্লিয় ফিশন ও চেইন বিক্রিয়া (অধ্যায় ৮; পরমাণু গোনা দিয়ে দেখানো যায় না), বিক্রিয়ার হারের সংখ্যাগত হিসাব, সাম্যাঙ্ক K এর মান (HSC), ঘনীভবন পলিমার (নাইলন ৬:৬ শুধু বর্ণনা), গাঢ় HNO₃/H₂SO₄ এর জারণ বিক্রিয়া, আর তড়িৎ প্রলেপন/কপার বিশোধনের সমীকরণ (সামগ্রিক বিক্রিয়া শূন্য, তাই শুধু অর্ধ-বিক্রিয়া বইয়ে দেখো)।',
 'Not covered here: nuclear fission and chain reactions (chapter 8; atom counting cannot show them), numeric reaction rates, the value of the equilibrium constant K (HSC), condensation polymers (nylon 6:6 is described only), oxidation by concentrated HNO₃/H₂SO₄, and the equations of electroplating and copper refining (the overall change is nothing, so see the half-reactions in the book).');

// ---------------------------------------------------------------- classify any balanced equation
const ACIDS=/^(HCl|HBr|HI|HF|HNO3|H2SO4|H3PO4|H2CO3|CH3COOH|HCOOH)$/;
const elemOnly=t=>new Set(t.atoms).size===1&&!t.charge;
const metalOf=t=>elemOnly(t)&&!['H','O','N','Cl','Br','I','F','C','S','P','Si'].includes(t.atoms[0]);
const isBase=t=>!t.atoms.includes('C')&&(/OH\)?\d*$/.test(t.f)||t.f==='NH3'||/^(Na2O|K2O|CaO|MgO|CuO|ZnO|FeO|Fe2O3|Al2O3)$/.test(t.f));
const isOxide=t=>t.atoms.includes('O')&&(new Set(t.atoms).size===2||t.f==='H2O');
const sameAtoms=(a,b)=>{const k=x=>x.slice().sort().join();return k(a)===k(b)};
function classify(m,extra){
 const {L,R,changes}=m,tags=new Set();
 const rev=m.eq.includes('⇌');tags.add(rev?'rev':'irrev');
 const dh=Number.isFinite(extra?.dh)?extra.dh:Number.isFinite(m.delta)?m.delta:null;
 if(dh!=null&&Math.abs(dh)>1e-9)tags.add(dh<0?'exo':'endo');
 const redox=changes?changes.length>0:null;
 if(redox===true)tags.add('redox');if(redox===false)tags.add('nonredox');
 const water=t=>t.f==='H2O';
 if(R.length===1&&R[0].f.includes('·')&&L.some(water)&&redox===false)tags.add('hydration');
 else if(R.length===1&&L.length>=2)tags.add('comb');
 if(L.length===1&&R.length===1&&L[0].n===R[0].n&&sameAtoms(L[0].atoms,R[0].atoms)&&L[0].f!==R[0].f)tags.add('isomer');
 if(L.length===1&&R.length>=2)tags.add('decomp');
 const le=L.filter(elemOnly),re=R.filter(elemOnly);
 if(L.length===2&&R.length===2&&le.length===1&&re.length===1&&le[0].atoms[0]!==re[0].atoms[0]&&redox)tags.add('displ');
 const o2=L.find(t=>t.f==='O2'),fuel=L.find(t=>t!==o2);
 // a fuel: an element other than N2, or something holding C or H (not SO2 → SO3, not N2 → NO)
 if(fuel&&(elemOnly(fuel)?fuel.f!=='N2':fuel.atoms.some(a=>a==='C'||a==='H')))if(o2&&L.length===2&&redox&&R.every(isOxide)&&!L.every(elemOnly)||o2&&L.length===2&&redox&&R.length===1&&isOxide(R[0]))tags.add('combust');
 if(redox===false&&R.some(water)&&L.some(t=>ACIDS.test(t.f))&&L.some(isBase))tags.add('neutral');
 if(redox===false&&L.length===2&&L.every(t=>t.state==='aq')&&R.some(t=>t.state==='s'))tags.add('ppt');
 if(redox===false&&L.length===2&&L.some(water)&&R.length>=2&&!R.some(water)&&!tags.has('hydration'))tags.add('hydrolysis');
 if(redox&&L.some(t=>isOxide(t)&&t.atoms.some(a=>MASS[a]&&R.some(r=>metalOf(r)&&r.atoms[0]===a)))&&R.some(metalOf))tags.add('reduce');
 return tags;
}
const TAGNAME={rev:T('উভমুখী','Reversible'),irrev:T('একমুখী','Irreversible'),exo:T('তাপোৎপাদী','Exothermic'),endo:T('তাপহারী','Endothermic'),
 redox:T('রেডক্স','Redox'),nonredox:T('নন-রেডক্স','Non-redox'),comb:T('সংযোজন','Combination'),decomp:T('বিয়োজন','Decomposition'),
 displ:T('প্রতিস্থাপন','Displacement'),combust:T('দহন','Combustion'),neutral:T('প্রশমন','Neutralisation'),ppt:T('অধঃক্ষেপণ','Precipitation'),
 hydrolysis:T('আর্দ্র বিশ্লেষণ','Hydrolysis'),hydration:T('পানিযোজন','Hydration'),isomer:T('সমাণুকরণ','Isomerisation'),reduce:T('ধাতু নিষ্কাশন','Metal extraction')};
const molar=atoms=>atoms.reduce((s,a)=>s+(MASS[a]??NaN),0);
const round=(v,d=3)=>Number.isFinite(v)?String(+v.toPrecision(4)).replace(/e\+?/,'×10^'):'—';

// ---------------------------------------------------------------- UI
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
const CSS=`.rtlab{background:#fff;border:1px solid #c9ded9;border-radius:18px;margin:12px 0;font:15px/1.55 'Hind Siliguri',system-ui,sans-serif;color:#153b3a;overflow:hidden;container-type:inline-size;text-align:left}
.rtlab *{box-sizing:border-box}.rtlab .rthead{background:#124e4d;color:#fff;padding:13px 16px}.rtlab .rthead strong{font-size:17px}.rtlab .rthead small{display:block;opacity:.85}
.rtlab .rtbody{padding:12px 14px}.rtlab .rtgroups{display:grid;gap:8px}.rtlab .rtg{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.rtlab .rtg>span{font-size:.875rem;font-weight:700;color:#4c6d6a;min-width:118px}.rtlab button,.rtlab input,.rtlab select{font:inherit;border-radius:9px;border:1px solid #cadee0;background:#fff;color:#173e3c;padding:6px 10px;min-width:0}
.rtlab .rtg button{border-radius:999px;font-size:.875rem;font-weight:600;cursor:pointer}.rtlab .rtg button[aria-pressed=true]{background:#174f50;color:#fff;border-color:#174f50}
.rtlab .rtcard{margin:12px 0;padding:12px 14px;border-radius:14px;background:#f3f8f7;border:1px solid #d6e7e4}.rtlab .rtcard h3{margin:0 0 4px;font-size:17px}
.rtlab .rtcard .rtch{font-size:.875rem;color:#5d7a77}.rtlab .rtcard p{margin:6px 0}.rtlab .rtex{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.rtlab .rtex button{cursor:pointer;text-align:left;font-size:.875rem}.rtlab .rtex button[aria-pressed=true]{border-color:#174f50;box-shadow:0 0 0 2px #174f5033;background:#eef7f5}
.rtlab .rttags{display:flex;flex-wrap:wrap;gap:5px;align-items:center;margin:8px 0}.rtlab .rttag{font-size:.875rem;padding:2px 9px;border-radius:999px;background:#e6efee;color:#204641}
.rtlab .rttag.rtok{background:#dff3e3;color:#1d5b2c;font-weight:700}.rtlab .rtnote{font-size:.875rem;color:#77450f;background:#fff5df;border-radius:10px;padding:7px 10px;margin:6px 0}
.rtlab .rtpanel{margin:10px 0;padding:10px 12px;border:1px dashed #b9d9d6;border-radius:12px}.rtlab .rtpanel h4{margin:0 0 6px;font-size:15px}
.rtlab .rtrow{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:6px 0}.rtlab .rtrow label{display:flex;gap:6px;align-items:center;font-size:.875rem}
.rtlab .rtrow input{width:100px}.rtlab table{border-collapse:collapse;width:100%;font-size:.875rem;margin-top:6px}.rtlab td,.rtlab th{border-bottom:1px solid #e1ecea;padding:4px 6px;text-align:left}
.rtlab svg{width:100%;height:auto;display:block;max-height:280px}.rtlab .rtown{display:flex;gap:8px;margin-top:10px}.rtlab .rtown input{flex:1}
.rtlab .rtown button{background:#174f50;color:#fff;border-color:#174f50;cursor:pointer}.rtlab .rtmissing{font-size:.875rem;color:#5d7a77;margin-top:10px}
.rtlab .rtshift{font-weight:700}.rtlab .rtalert{color:#a3271b;font-size:.875rem}
@media (prefers-reduced-motion:reduce){.rtlab animate,.rtlab animateMotion{display:none}}`;
function style(){if(document.getElementById('rt-style'))return;const s=document.createElement('style');s.id='rt-style';s.textContent=CSS;document.head.append(s)}

function mount(el,values,lang){
 style();
 const bn=lang!=='en',tr=(b,e)=>bn?b:e,pick=a=>a?(bn?a[0]:a[1]):'';
 const root=document.createElement('div');root.className='rtlab';el.replaceChildren(root);
 let cur=TYPES[values?.type]?values.type:'comb',exi=0,custom='';
 root.innerHTML=`<div class="rthead"><strong>⚗ ${tr('বিক্রিয়ার প্রকারভেদ','Types of reactions')}</strong><small>${tr('NCTB নবম-দশম রসায়ন: প্রতিটি প্রকারের সংজ্ঞা, উদাহরণ, পরমাণু ও ইলেকট্রনের অ্যানিমেশন','NCTB class 9-10 Chemistry: each type with its definition, examples, and atom and electron animation')}</small></div>
 <div class="rtbody"><div class="rtgroups"></div><div class="rtcard"></div><div class="rtextra"></div><div class="rtstoich"></div><div class="rtlabslot"></div>
 <form class="rtown"><input maxlength="200" autocomplete="off" spellcheck="false" aria-label="${tr('নিজের সমীকরণ','Your own equation')}" placeholder="${tr('নিজের সমীকরণ লেখো, যেমন Mg + HCl -> MgCl2 + H2','Type your own equation, e.g. Mg + HCl -> MgCl2 + H2')}"><button>${tr('প্রকার বলো','Which type?')}</button></form>
 <p class="rtalert" role="alert"></p><p class="rtmissing">${esc(pick(NOT_COVERED))}</p></div>`;
 const q=s=>root.querySelector(s);
 q('.rtgroups').innerHTML=GROUPS.map(g=>`<div class="rtg"><span>${esc(pick(g.name))} <small>(${bn?'অধ্যায়':'ch.'} ${pick(g.ch)})</small></span>${g.types.map(id=>`<button type="button" data-t="${id}">${esc(pick(TYPES[id].name))}</button>`).join('')}</div>`).join('');
 q('.rtgroups').onclick=e=>{const b=e.target.closest('[data-t]');if(!b)return;cur=b.dataset.t;exi=0;custom='';render(true)};
 q('.rtcard').onclick=e=>{const b=e.target.closest('[data-x]');if(!b)return;exi=+b.dataset.x;custom='';render(true)};
 q('.rtown').onsubmit=e=>{e.preventDefault();const v=q('.rtown input').value.trim();if(v){custom=v;render(true)}};

 function render(auto){
  const ty=TYPES[cur];
  root.querySelectorAll('[data-t]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.t===cur)));
  q('.rtalert').textContent='';
  const ex=custom?null:ty.ex[exi];
  const eqText=custom||ex?.[0];
  let model=null;
  if(eqText){
   try{const g=RL.predict(eqText);model=RL.parse(g?.ok?g.eq:eqText,true)}
   catch{q('.rtalert').textContent=tr('এই সমীকরণটি সমতা করা যায়নি। সূত্র আর দুই পাশ পরীক্ষা করো, যেমন Zn + HCl -> ZnCl2 + H2।','This equation could not be balanced. Check the formulas and both sides, e.g. Zn + HCl -> ZnCl2 + H2.')}
  }
  const extra=ex?.[4]||{};
  const tags=model?classify(model,extra):new Set();
  const fits=ty.tag&&tags.has(ty.tag);
  const card=q('.rtcard');
  card.innerHTML=custom
   ?`<h3>${tr('তোমার সমীকরণ','Your equation')}</h3><p>${tr('Bondhu সমতাকৃত সমীকরণ থেকে নিয়ম দিয়ে প্রকার বের করেছে (AI অনুমান নয়)। একটি বিক্রিয়া একসাথে কয়েক প্রকারের হতে পারে।','Bondhu worked out the types from the balanced equation by fixed rules (not an AI guess). One reaction can belong to several types.')}</p>`
   :`<h3>${esc(pick(ty.name))}</h3><div class="rtch">${esc(pick(ty.ch))}</div><p>${esc(pick(ty.def))}</p><p><b>${tr('চেনার উপায়:','How to spot it:')}</b> ${esc(pick(ty.sign))}</p>
    ${ty.ex.length?`<div class="rtex">${ty.ex.map((x,i)=>`<button type="button" data-x="${i}" aria-pressed="${i===exi}">${esc(bn?x[1]:x[2])}</button>`).join('')}</div>`:''}`;
  if(model){
   const tagHtml=[...tags].map(t=>`<span class="rttag${t===ty.tag&&!custom?' rtok':''}">${t===ty.tag&&!custom?'✓ ':''}${esc(pick(TAGNAME[t]))}</span>`).join('');
   card.insertAdjacentHTML('beforeend',`<div class="rttags"><b>${tr('এই সমীকরণটি:','This equation is:')}</b> ${tagHtml||tr('কোনো নিয়মে মেলেনি','no rule matched')}</div>`);
   if(!custom&&ty.tag&&!fits)card.insertAdjacentHTML('beforeend',`<p class="rtnote">${tr('সতর্কতা: নিয়ম দিয়ে এই উদাহরণে প্রকারটি পাওয়া যায়নি।','Warning: the rules did not find this type in the example.')}</p>`);
   if(Number.isFinite(extra.dh))card.insertAdjacentHTML('beforeend',`<p class="rtnote">ΔH = ${extra.dh>0?'+':''}${extra.dh} kJ ${extra.dhNote?'· '+esc(pick(extra.dhNote)):tr('· NCTB বই থেকে','· from the NCTB book')}</p>`);
   if(extra.note)card.insertAdjacentHTML('beforeend',`<p class="rtnote">${esc(pick(extra.note))}</p>`);
   if(extra.tn)card.insertAdjacentHTML('beforeend',`<p class="rtnote">${esc(pick(extra.tn))}</p>`);
  }
  // type-specific panel
  const xs=q('.rtextra');xs.replaceChildren();
  if(!custom&&ty.extra==='poly')polyPanel(xs);
  else if(!custom&&ty.extra==='eqm'&&model)eqmPanel(xs,model,extra);
  else if(!custom&&ty.extra==='cell'&&extra.cell)cellPanel(xs,extra.cell);
  // amounts from a typed mass
  const st=q('.rtstoich');st.replaceChildren();
  if(model)stoichPanel(st,model);
  // the animated lab: atoms, electrons, beaker, oxidation numbers
  const slot=q('.rtlabslot');slot.replaceChildren();
  if(model&&RL?.mount)RL.mount(slot,{reaction:model.eq},lang);
 }

 function stoichPanel(box,m){
  const sp=m.all.filter(t=>!t.charge&&Number.isFinite(molar(t.atoms)));
  if(!sp.length)return;
  box.innerHTML=`<div class="rtpanel"><h4>${tr('ভর লিখে হিসাব করো','Type a mass and work it out')}</h4>
   <div class="rtrow"><label>${tr('পদার্থ','Substance')} <select>${sp.map((t,i)=>`<option value="${i}">${esc(t.label)}</option>`).join('')}</select></label>
   <label>${tr('ভর','Mass')} <input type="number" min="0" step="any" value="${+(molar(sp[0].atoms)*sp[0].n).toFixed(2)}"> g</label></div><div class="rttab"></div>
   <small>${tr('মোল = ভর ÷ মোলার ভর; সমতাকৃত সমীকরণের সহগ অনুপাতে বাকিগুলো। পারমাণবিক ভর NCTB বইয়ের মান (Cl = 35.5)। গ্যাসের আয়তন STP তে 22.4 L/mol ধরে। বিক্রিয়া সম্পূর্ণ হয় ধরে নেওয়া হয়েছে।','Moles = mass ÷ molar mass; the rest follow the balanced coefficients. Atomic masses as in the NCTB book (Cl = 35.5). Gas volume at STP with 22.4 L/mol. The reaction is assumed to go to completion.')}</small></div>`;
  const sel=box.querySelector('select'),inp=box.querySelector('input');
  const calc=()=>{
   const s=sp[+sel.value],g=parseFloat(inp.value);
   if(!(g>=0)){box.querySelector('.rttab').textContent=tr('ধনাত্মক ভর লেখো।','Type a positive mass.');return}
   const n0=g/molar(s.atoms)/s.n;
   box.querySelector('.rttab').innerHTML=`<table><thead><tr><th>${tr('পদার্থ','Substance')}</th><th>${tr('মোলার ভর','Molar mass')} (g/mol)</th><th>${tr('মোল','Moles')}</th><th>${tr('ভর','Mass')} (g)</th><th>${tr('আয়তন, STP','Volume, STP')}</th></tr></thead><tbody>${
    sp.map(t=>{const mm=molar(t.atoms),n=n0*t.n;return `<tr${t===s?' style="font-weight:700"':''}><td>${esc(t.label)}</td><td>${round(mm)}</td><td>${round(n)}</td><td>${round(n*mm)}</td><td>${t.state==='g'?round(n*22.4)+' L':'—'}</td></tr>`}).join('')}</tbody></table>`;
  };
  sel.onchange=()=>{const s=sp[+sel.value];inp.value=+(molar(s.atoms)*s.n).toFixed(2);calc()};inp.oninput=calc;calc();
 }

 function eqmPanel(box,m,ex){
  const gas=side=>side.filter(t=>t.state==='g').reduce((s,t)=>s+t.n,0);
  const gl=gas(m.L),gr=gas(m.R),dh=Number.isFinite(ex.dh)?ex.dh:null,base=ex.base||{t:25,p:1};
  box.innerHTML=`<div class="rtpanel"><h4>${tr('লা-শাতেলিয়ার নীতি: মান বদলে দেখো','Le Chatelier: change the values')}</h4>
   <div class="rtrow"><label>${tr('তাপমাত্রা','Temperature')} <input type="number" data-k="t" value="${base.t}" step="any"> °C</label><label>${tr('চাপ','Pressure')} <input type="number" data-k="p" value="${base.p}" min="0.01" step="any"> atm</label></div>
   <div class="rtrow"><label><input type="checkbox" data-k="addR" style="width:auto"> ${tr('আরও বিক্রিয়ক যোগ','Add more reactant')}</label><label><input type="checkbox" data-k="remP" style="width:auto"> ${tr('উৎপাদ সরিয়ে নাও','Remove product')}</label><label><input type="checkbox" data-k="cat" style="width:auto"> ${tr('প্রভাবক','Catalyst')}</label></div>
   <svg viewBox="0 0 600 150" role="img" aria-label="${tr('সাম্যাবস্থার সরণ','Equilibrium shift')}"><g class="rtbar"></g></svg><p class="rtshift"></p><ul class="rtwhy"></ul>
   <small>${tr(`শুরুর অবস্থা ${base.t} °C, ${base.p} atm। গ্যাসের মোল: বামে ${gl}, ডানে ${gr} (সমতাকৃত সমীকরণ থেকে)। ছবিটি গুণগত: কোন দিকে সরে তা দেখায়, আসল পরিমাণ বা K নয়।`,`Starting point ${base.t} °C, ${base.p} atm. Moles of gas: ${gl} on the left, ${gr} on the right (from the balanced equation). The picture is qualitative: it shows the direction of the shift, not real amounts or K.`)}</small></div>`;
  const val=k=>box.querySelector(`[data-k="${k}"]`);
  const upd=()=>{
   const t=parseFloat(val('t').value),p=parseFloat(val('p').value);let score=0,pushes=0;const why=[];
   if(Number.isFinite(t)&&t!==base.t&&dh!=null){const s=(t>base.t?1:-1)*(dh<0?-1:1);score+=s;pushes++;why.push(tr(`তাপমাত্রা ${t>base.t?'বাড়ালে':'কমালে'} সাম্য ${t>base.t?'তাপহারী':'তাপোৎপাদী'} দিকে সরে → ${s>0?'ডানে (বেশি উৎপাদ)':'বামে (কম উৎপাদ)'}।`,`${t>base.t?'Raising':'Lowering'} the temperature favours the ${t>base.t?'endothermic':'exothermic'} side → ${s>0?'right (more product)':'left (less product)'}.`))}
   else if(Number.isFinite(t)&&t!==base.t)why.push(tr('ΔH জানা নেই, তাই তাপের প্রভাব বলা যাচ্ছে না।','ΔH is not known, so the effect of temperature cannot be told.'));
   if(Number.isFinite(p)&&p>0&&p!==base.p){if(gl===gr)why.push(tr('দুই পাশে গ্যাসের মোল সমান, তাই চাপের কোনো প্রভাব নেই।','Both sides have the same moles of gas, so pressure has no effect.'));
    else{const s=(p>base.p?1:-1)*(gr<gl?1:-1);score+=s;pushes++;why.push(tr(`চাপ ${p>base.p?'বাড়ালে':'কমালে'} সাম্য ${p>base.p?'কম':'বেশি'} গ্যাস-মোলের দিকে সরে → ${s>0?'ডানে':'বামে'}।`,`${p>base.p?'Raising':'Lowering'} the pressure favours the side with ${p>base.p?'fewer':'more'} moles of gas → ${s>0?'right':'left'}.`))}}
   if(val('addR').checked){score+=1;pushes++;why.push(tr('বিক্রিয়ক যোগ করলে তা খরচ করতে সাম্য ডানে সরে।','Adding reactant moves the equilibrium right to use it up.'))}
   if(val('remP').checked){score+=1;pushes++;why.push(tr('উৎপাদ সরালে তা পূরণ করতে সাম্য ডানে সরে।','Removing product moves the equilibrium right to replace it.'))}
   if(val('cat').checked)why.push(tr('প্রভাবক দুই দিকের হারই সমানভাবে বাড়ায়: সাম্যাবস্থায় দ্রুত পৌঁছায়, কিন্তু সাম্য সরে না।','A catalyst speeds up both directions equally: equilibrium comes sooner, but it does not shift.'));
   const share=Math.max(.12,Math.min(.88,.5+.14*score));
   const nR=Math.round(20*(1-share)),nP=20-nR;
   let s=`<text x="300" y="18" text-anchor="middle" font-size="14" fill="#204641">${esc(m.eq)}</text><rect x="20" y="30" width="560" height="80" rx="12" fill="#f3f8f7" stroke="#cfe2df"/>`;
   for(let i=0;i<20;i++){const isP=i>=nR,x=40+(i%10)*54,y=52+Math.floor(i/10)*36;s+=`<circle cx="${x}" cy="${y}" r="12" fill="${isP?'#2f7fd8':'#bf3948'}" opacity=".85"><animate attributeName="cy" values="${y};${y-4};${y}" dur="${1.4+(i%5)*.2}s" repeatCount="indefinite"/></circle>`}
   s+=`<text x="20" y="135" font-size="13" fill="#bf3948">● ${tr('বিক্রিয়ক','Reactants')}</text><text x="580" y="135" text-anchor="end" font-size="13" fill="#2f7fd8">● ${tr('উৎপাদ','Products')}</text>`;
   box.querySelector('.rtbar').innerHTML=s;
   box.querySelector('.rtshift').textContent=score===0&&pushes>1?tr('⇄ দুটি পরিবর্তন উল্টো দিকে ঠেলে; কোনটি বেশি জোরালো তা এই গুণগত মডেল বলতে পারে না।','⇄ Two changes push opposite ways; this qualitative model cannot tell which is stronger.'):score>0?tr('→ সাম্য ডানে সরে: উৎপাদ বাড়ে','→ The equilibrium moves right: more product'):score<0?tr('← সাম্য বামে সরে: উৎপাদ কমে','← The equilibrium moves left: less product'):tr('⇌ সাম্য সরে না','⇌ No shift');
   box.querySelector('.rtwhy').innerHTML=why.map(w=>`<li>${esc(w)}</li>`).join('');
  };
  box.querySelectorAll('input').forEach(i=>i.oninput=upd);upd();
 }

 function polyPanel(box){
  const MON={ethene:{f:'C2H4',name:T('ইথিন → পলিথিন','Ethene → polythene'),unit:'–CH₂–CH₂–',mono:'CH₂=CH₂',poly:'polythene',x:'H',cond:T('1000 atm, 200 °C, সামান্য O₂ প্রভাবক (বই)','1000 atm, 200 °C, a trace of O₂ catalyst (book)')},
   vinyl:{f:'C2H3Cl',name:T('ভিনাইল ক্লোরাইড → পিভিসি','Vinyl chloride → PVC'),unit:'–CH₂–CHCl–',mono:'CH₂=CHCl',x:'Cl',cond:T('উচ্চ চাপ ও তাপ, জৈব পার-অক্সাইড (বই)','High pressure and heat, organic peroxide (book)')}};
  box.innerHTML=`<div class="rtpanel"><h4>${tr('পলিমারকরণ: n লিখে শিকল বানাও','Polymerisation: type n to build the chain')}</h4>
   <div class="rtrow"><label>${tr('মনোমার','Monomer')} <select>${Object.entries(MON).map(([k,v])=>`<option value="${k}">${esc(pick(v.name))}</option>`).join('')}</select></label><label>n <input type="number" min="2" max="100000" step="1" value="6"></label></div>
   <svg viewBox="0 0 600 170" role="img" aria-label="${tr('মনোমার জুড়ে পলিমার','Monomers joining into a polymer')}"></svg><p class="rteq"></p><table><tbody></tbody></table>
   <small>${tr('ছবিতে সর্বোচ্চ ১০টি একক দেখানো হয়; আসল পলিথিনে n হাজার হাজার। দ্বিবন্ধনের একটি বন্ধন ভেঙে মনোমারগুলো জোড়া লাগে, কোনো অণু বাদ যায় না (সংযোজন পলিমার)।','At most 10 units are drawn; real polythene has n in the thousands. One bond of each double bond opens and the monomers join, losing no molecule (an addition polymer).')}</small></div>`;
  const sel=box.querySelector('select'),inp=box.querySelector('input'),svg=box.querySelector('svg');
  const upd=()=>{
   const mo=MON[sel.value],n=Math.max(2,Math.min(100000,Math.round(+inp.value||2))),shown=Math.min(n,10),mm=molar(RL.parse(mo.f+' -> '+mo.f).L[0].atoms);
   const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
   let s='';const w=520/shown;
   for(let i=0;i<shown;i++){
    const x=40+i*w+w/2,from=i%2?150:20;
    const unit=`<g><line x1="${-w*.32}" y1="0" x2="${w*.32}" y2="0" stroke="#35404a" stroke-width="3"/><circle cx="${-w*.18}" r="${Math.min(11,w*.16)}" fill="#35404a"/><circle cx="${w*.18}" r="${Math.min(11,w*.16)}" fill="#35404a"/>
     <circle cx="${-w*.18}" cy="-20" r="6" fill="#08776c"/><circle cx="${-w*.18}" cy="20" r="6" fill="#08776c"/><circle cx="${w*.18}" cy="-20" r="6" fill="#08776c"/><circle cx="${w*.18}" cy="20" r="${mo.x==='Cl'?8:6}" fill="${mo.x==='Cl'?'#287529':'#08776c'}"/></g>`;
    // each monomer flies in from above or below, then the bond to its neighbour appears (CSS transitions)
    s+=`<g class="rtmono" data-x="${x}" style="transform:translate(${x}px,${reduce?85:from}px);transition:transform .7s ease ${i*.16}s">${unit}</g>`;
    if(i>0)s+=`<line class="rtbond" x1="${x-w*.68}" y1="85" x2="${x-w*.32}" y2="85" stroke="#174f50" stroke-width="3" style="opacity:${reduce?1:0};transition:opacity .3s ${.7+i*.16}s"/>`;
   }
   s+=`<text x="20" y="90" font-size="22" fill="#174f50">[</text><text x="575" y="90" font-size="22" fill="#174f50">]</text><text x="588" y="100" font-size="14" fill="#174f50">n</text>`;
   svg.innerHTML=s;
   requestAnimationFrame(()=>requestAnimationFrame(()=>{
    svg.querySelectorAll('.rtmono').forEach(g=>g.style.transform=`translate(${g.dataset.x}px,85px)`);
    svg.querySelectorAll('.rtbond').forEach(l=>l.style.opacity=1);
   }));
   box.querySelector('.rteq').innerHTML=`<b>n ${esc(mo.mono)} → ( ${esc(mo.unit)} )ₙ</b> · ${esc(pick(mo.cond))}`;
   box.querySelector('tbody').innerHTML=`<tr><td>${tr('মনোমারের মোলার ভর','Monomer molar mass')}</td><td>${round(mm)} g/mol</td></tr><tr><td>${tr(`n = ${n} হলে পলিমারের মোলার ভর`,`Polymer molar mass for n = ${n}`)}</td><td>${round(mm*n)} g/mol</td></tr><tr><td>${tr('শিকলে কার্বন পরমাণু','Carbon atoms in the chain')}</td><td>${2*n}</td></tr>`;
  };
  sel.onchange=upd;inp.oninput=upd;upd();
 }

 function cellPanel(box,c){
  const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const elec=(path,n,dur)=>reduce?'':Array.from({length:n},(_,i)=>`<circle r="5" fill="#f5b400" stroke="#8a6500"><animateMotion dur="${dur}s" begin="${-i*dur/n}s" repeatCount="indefinite" path="${path}"/></circle>`).join('');
  let s='';
  if(c.kind==='electro'){
   // battery on top; electrons leave the anode (+, right) and are pushed into the cathode (−, left)
   s=`<rect x="250" y="8" width="100" height="30" rx="6" fill="#eef3f2" stroke="#5d7f7c"/><text x="300" y="28" text-anchor="middle" font-size="13">${tr('ব্যাটারি','Battery')}</text>
    <path d="M150 60 V23 H250 M350 23 H450 V60" fill="none" stroke="#5d7f7c" stroke-width="3"/>
    <rect x="90" y="80" width="420" height="120" rx="12" fill="#dcf0fb" stroke="#5d7f7c" stroke-width="2"/>
    <rect x="138" y="55" width="24" height="125" fill="#6d7178"/><rect x="438" y="55" width="24" height="125" fill="#6d7178"/>
    <text x="150" y="222" text-anchor="middle" font-size="13" font-weight="700">${tr('ক্যাথোড (−) বিজারণ','Cathode (−) reduction')}</text><text x="450" y="222" text-anchor="middle" font-size="13" font-weight="700">${tr('অ্যানোড (+) জারণ','Anode (+) oxidation')}</text>
    ${elec('M450 60 V23 H350 M250 23 H150 V60',5,2.4)}
    ${[0,1,2].map(i=>`<g><circle cx="300" cy="${110+i*30}" r="13" fill="#455ea9"/><text x="300" y="${115+i*30}" text-anchor="middle" font-size="10" fill="#fff">${esc(c.cat)}</text>${reduce?'':`<animateTransform attributeName="transform" type="translate" values="0 0;-120 0" dur="${3+i*.5}s" repeatCount="indefinite"/>`}</g>`).join('')}
    ${[0,1].map(i=>`<g><circle cx="300" cy="${125+i*30}" r="13" fill="#bf3948"/><text x="300" y="${130+i*30}" text-anchor="middle" font-size="10" fill="#fff">${esc(c.an)}</text>${reduce?'':`<animateTransform attributeName="transform" type="translate" values="0 0;120 0" dur="${3.3+i*.5}s" repeatCount="indefinite"/>`}</g>`).join('')}`;
  }else{
   s=`<circle cx="300" cy="28" r="16" fill="#fff6c2" stroke="#8a6500"/><text x="300" y="33" text-anchor="middle" font-size="13">💡</text>
    <path d="M150 60 V28 H284 M316 28 H450 V60" fill="none" stroke="#5d7f7c" stroke-width="3"/>
    <rect x="80" y="90" width="150" height="110" rx="10" fill="#e9eef0" stroke="#5d7f7c" stroke-width="2"/><rect x="370" y="90" width="150" height="110" rx="10" fill="${c.cm==='Cu'?'#9cc8ef':'#e9eef0'}" stroke="#5d7f7c" stroke-width="2"/>
    <path d="M200 110 V70 H400 V110" fill="none" stroke="#c9b58a" stroke-width="14" stroke-linecap="round"/><text x="300" y="64" text-anchor="middle" font-size="11">${tr('লবণ সেতু','Salt bridge')}</text>
    <rect x="138" y="55" width="24" height="125" fill="${c.am==='Zn'?'#a3abb4':'#b5562b'}"/><rect x="438" y="55" width="24" height="125" fill="${c.cm==='Cu'?'#b5562b':'#c9ced3'}"/>
    <text x="150" y="222" text-anchor="middle" font-size="13" font-weight="700">${tr(`অ্যানোড (−) ${c.am}: জারণ`,`Anode (−) ${c.am}: oxidation`)}</text><text x="450" y="222" text-anchor="middle" font-size="13" font-weight="700">${tr(`ক্যাথোড (+) ${c.cm}: বিজারণ`,`Cathode (+) ${c.cm}: reduction`)}</text>
    ${elec('M150 60 V28 H450 V60',6,2.6)}
    ${[0,1].map(i=>`<g><circle cx="${400+i*40}" cy="${150+i*20}" r="12" fill="#455ea9"/><text x="${400+i*40}" y="${154+i*20}" text-anchor="middle" font-size="9" fill="#fff">${esc(c.cat)}</text>${reduce?'':`<animateTransform attributeName="transform" type="translate" values="0 0;${50-i*40} -10" dur="${2.6+i*.4}s" repeatCount="indefinite"/>`}</g>`).join('')}`;
  }
  box.innerHTML=`<div class="rtpanel"><h4>${c.kind==='electro'?tr('তড়িৎ বিশ্লেষ্য কোষ: ইলেকট্রন ও আয়নের চলাচল','Electrolytic cell: how electrons and ions move'):tr('গ্যালভানিক কোষ: তার দিয়ে ইলেকট্রন','Galvanic cell: electrons through the wire')}</h4>
   <svg viewBox="0 0 600 232" role="img" aria-label="${tr('কোষের চিত্র','Cell diagram')}" font-family="inherit" fill="#204641">${s}</svg>
   <table><tbody><tr><td><b>${c.kind==='electro'?tr('ক্যাথোড (বিজারণ)','Cathode (reduction)'):tr('ক্যাথোড (বিজারণ)','Cathode (reduction)')}</b></td><td><code>${esc(c.cathode)}</code></td><td>${esc(pick(c.cp))}</td></tr>
   <tr><td><b>${tr('অ্যানোড (জারণ)','Anode (oxidation)')}</b></td><td><code>${esc(c.anode)}</code></td><td>${esc(pick(c.ap))}</td></tr></tbody></table>
   <small>${tr('হলুদ বিন্দু = ইলেকট্রন (e⁻), তারের মধ্য দিয়ে চলে; দ্রবণে চলে আয়ন। অর্ধ-বিক্রিয়াগুলো NCTB বই থেকে।','Yellow dots = electrons (e⁻), which move through the wire; in the liquid, ions move. Half-reactions from the NCTB book.')}</small></div>`;
 }
 render(false);
 return {root};
}

window.ReactionTypes={TYPES,GROUPS,classify,molar,MASS};
if(window.BondhuSims?.register)window.BondhuSims.register('rxtypes',{icon:'⚗',title:{bn:'বিক্রিয়ার প্রকারভেদ',en:'Types of reactions'},mount});
})();
