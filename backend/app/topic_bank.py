"""Hand-written MCQs with full metadata, by topic: used for targeted practice and reassessments a teacher
assigns after a consultation, and by the X School demo exams (tools/seed_support_demo.py).

Each wrong option that is written to catch one specific mistake says so in `distractors`
(concept | calculation | unit | reading). The weakness report names a kind of mistake only from these tags.
`qform` is theory (knowing/understanding) or numeric (applying a formula with numbers).
"""

PHY_BOOK = 'নবম-দশম শ্রেণির পদার্থবিজ্ঞান (NCTB)'
CHEM_BOOK = 'নবম-দশম শ্রেণির রসায়ন (NCTB)'
MATH_BOOK = 'নবম-দশম শ্রেণির গণিত (NCTB)'


def mcq(subject, chapter, chapter_no, topic, subtopic, qtype, text, options, correct, *, qform='numeric', difficulty='medium',
        concept='', solution='', distractors=None, book='', sim=None, concept_tested=''):
    return dict(kind='mcq', subject=subject, level='SSC', paper='', chapter=chapter, chapter_no=chapter_no, topic=topic,
                subtopic=subtopic, question_type=qtype, text=text, options=options, correct=correct, marks=1,
                difficulty=difficulty, qform=qform, concept=concept, solution=solution, concept_tested=concept_tested or subtopic,
                distractors={str(k): v for k, v in (distractors or {}).items()}, book_ref=book, video_id=None, video_start=0,
                simulation_id=sim)


ELEC = ('চল বিদ্যুৎ', 11)
PAR = [
    mcq('physics', *ELEC, 'রোধের সমবায়', 'সমান্তরাল সমবায়', 'সমান্তরাল রোধের তুল্যরোধ', '৬ Ω ও ৩ Ω রোধ দুটি সমান্তরালে যুক্ত। তুল্যরোধ কত?',
        ['৯ Ω', '২ Ω', '৩ Ω', '০.৫ Ω'], 1, concept='সমান্তরালে 1/R = 1/R₁ + 1/R₂, তাই তুল্যরোধ সবচেয়ে ছোট রোধের চেয়েও কম হয়।',
        solution='1/R = 1/6 + 1/3 = 1/6 + 2/6 = 3/6\nR = 6/3 = 2 Ω', distractors={0: 'concept', 3: 'calculation'},
        book=PHY_BOOK + ', অধ্যায় ১১: চল বিদ্যুৎ (রোধের সমান্তরাল সংযোগ)', sim='ohm'),
    mcq('physics', *ELEC, 'রোধের সমবায়', 'সমান্তরাল সমবায়', 'সমান্তরাল রোধের তুল্যরোধ', '৪ Ω মানের দুটি সমান রোধ সমান্তরালে যুক্ত করলে তুল্যরোধ কত?',
        ['৮ Ω', '৪ Ω', '২ Ω', '১৬ Ω'], 2, concept='n টি সমান রোধ R সমান্তরালে থাকলে তুল্যরোধ R/n।',
        solution='R = 4/2 = 2 Ω', distractors={0: 'concept', 3: 'calculation'},
        book=PHY_BOOK + ', অধ্যায় ১১: চল বিদ্যুৎ (রোধের সমান্তরাল সংযোগ)', sim='ohm'),
    mcq('physics', *ELEC, 'রোধের সমবায়', 'সমান্তরাল সমবায়', 'সমান্তরালে প্রবাহ', '১২ V উৎসের সাথে ৪ Ω ও ১২ Ω রোধ সমান্তরালে যুক্ত। উৎস থেকে মোট কত প্রবাহ আসবে?',
        ['০.৭৫ A', '৪ A', '৩ A', '১ A'], 1, concept='আগে তুল্যরোধ বের করে তারপর I = V/R।',
        solution='1/R = 1/4 + 1/12 = 4/12, R = 3 Ω\nI = 12/3 = 4 A', distractors={0: 'concept', 2: 'calculation'},
        book=PHY_BOOK + ', অধ্যায় ১১: চল বিদ্যুৎ', sim='ohm'),
    mcq('physics', *ELEC, 'রোধের সমবায়', 'সমান্তরাল সমবায়', 'সমান্তরাল রোধের তুল্যরোধ', '১০ Ω, ১০ Ω ও ৫ Ω রোধ তিনটি সমান্তরালে যুক্ত। তুল্যরোধ কত?',
        ['২৫ Ω', '২.৫ Ω', '৫ Ω', '০.৪ Ω'], 1, solution='1/R = 1/10 + 1/10 + 1/5 = 4/10\nR = 2.5 Ω',
        distractors={0: 'concept', 3: 'calculation'}, book=PHY_BOOK + ', অধ্যায় ১১: চল বিদ্যুৎ', sim='ohm'),
    mcq('physics', *ELEC, 'রোধের সমবায়', 'সমান্তরাল সমবায়', 'সমান্তরাল সংযোগের ধারণা', 'সমান্তরাল সংযোগে কোন রাশিটি প্রতিটি রোধে একই থাকে?',
        ['প্রবাহ', 'বিভব পার্থক্য', 'রোধ', 'ক্ষমতা'], 1, qform='theory', difficulty='easy',
        concept='সমান্তরালে প্রতিটি রোধের দুই প্রান্ত একই দুই বিন্দুতে, তাই বিভব পার্থক্য সমান।',
        distractors={0: 'concept'}, book=PHY_BOOK + ', অধ্যায় ১১: চল বিদ্যুৎ'),
    mcq('physics', *ELEC, 'রোধের সমবায়', 'সমান্তরাল সমবায়', 'সমান্তরাল রোধের তুল্যরোধ', '২০ Ω ও ৫ Ω রোধ সমান্তরালে যুক্ত। তুল্যরোধ কত?',
        ['২৫ Ω', '৪ Ω', '১৫ Ω', '০.২৫ Ω'], 1, solution='1/R = 1/20 + 1/5 = 5/20\nR = 4 Ω',
        distractors={0: 'concept', 3: 'calculation'}, book=PHY_BOOK + ', অধ্যায় ১১: চল বিদ্যুৎ', sim='ohm'),
]
SER = [
    mcq('physics', *ELEC, 'রোধের সমবায়', 'শ্রেণি সমবায়', 'শ্রেণি রোধের তুল্যরোধ', '৫ Ω, ১০ Ω ও ১৫ Ω রোধ শ্রেণিতে যুক্ত। তুল্যরোধ কত?',
        ['৩০ Ω', '২.৭ Ω', '১৫ Ω', '৭৫০ Ω'], 0, difficulty='easy', solution='R = 5 + 10 + 15 = 30 Ω',
        distractors={1: 'concept'}, book=PHY_BOOK + ', অধ্যায় ১১: চল বিদ্যুৎ (রোধের শ্রেণি সংযোগ)', sim='ohm'),
    mcq('physics', *ELEC, 'রোধের সমবায়', 'শ্রেণি সমবায়', 'শ্রেণি সংযোগের ধারণা', 'শ্রেণি সংযোগে কোন রাশিটি সব রোধে একই থাকে?',
        ['বিভব পার্থক্য', 'প্রবাহ', 'ক্ষমতা', 'রোধ'], 1, qform='theory', difficulty='easy',
        distractors={0: 'concept'}, book=PHY_BOOK + ', অধ্যায় ১১: চল বিদ্যুৎ'),
]
OHM = [
    mcq('physics', *ELEC, 'ওহমের সূত্র', 'V = IR প্রয়োগ', 'বিভব পার্থক্য নির্ণয়', '১০ Ω রোধের মধ্য দিয়ে ২ A প্রবাহ চললে বিভব পার্থক্য কত?',
        ['৫ V', '১২ V', '২০ V', '০.২ V'], 2, difficulty='easy', concept='ওহমের সূত্র V = IR।', solution='V = 2 × 10 = 20 V',
        distractors={0: 'concept', 3: 'concept'}, book=PHY_BOOK + ', অধ্যায় ১১: চল বিদ্যুৎ (ওহমের সূত্র)', sim='ohm'),
    mcq('physics', *ELEC, 'ওহমের সূত্র', 'V = IR প্রয়োগ', 'প্রবাহ নির্ণয়', '২২০ V উৎসে ৪৪ Ω রোধের বাতি জ্বললে প্রবাহ কত?',
        ['৫ A', '০.২ A', '৯৬৮০ A', '১৭৬ A'], 0, solution='I = V/R = 220/44 = 5 A',
        distractors={1: 'concept', 2: 'concept'}, book=PHY_BOOK + ', অধ্যায় ১১: চল বিদ্যুৎ (ওহমের সূত্র)', sim='ohm'),
    mcq('physics', *ELEC, 'ওহমের সূত্র', 'ওহমের সূত্রের ধারণা', 'লেখচিত্রের ধারণা', 'স্থির তাপমাত্রায় কোনো পরিবাহকের V-I লেখচিত্র কেমন হয়?',
        ['মূলবিন্দুগামী সরলরেখা', 'অধিবৃত্ত', 'x-অক্ষের সমান্তরাল রেখা', 'বৃত্ত'], 0, qform='theory',
        concept='V ∝ I, তাই লেখচিত্র মূলবিন্দুগামী সরলরেখা; ঢাল = রোধ।', distractors={2: 'concept'}, book=PHY_BOOK + ', অধ্যায় ১১'),
    mcq('physics', *ELEC, 'ওহমের সূত্র', 'V = IR প্রয়োগ', 'রোধ নির্ণয়', '৯ V ব্যাটারি থেকে ৩ A প্রবাহ চললে বর্তনীর রোধ কত?',
        ['২৭ Ω', '৩ Ω', '১২ Ω', '০.৩৩ Ω'], 1, difficulty='easy', solution='R = V/I = 9/3 = 3 Ω',
        distractors={0: 'concept', 3: 'concept'}, book=PHY_BOOK + ', অধ্যায় ১১', sim='ohm'),
]
DIAG = [
    mcq('physics', *ELEC, 'বর্তনী চিত্র', 'চিত্র পড়া', 'চিত্রে সংযোগ চেনা', 'বর্তনী চিত্রে দুটি রোধের দুই প্রান্তই একই দুই বিন্দুতে যুক্ত। এরা কীভাবে যুক্ত?',
        ['শ্রেণিতে', 'সমান্তরালে', 'মিশ্রভাবে', 'যুক্ত নয়'], 1, qform='theory', difficulty='easy',
        distractors={0: 'reading'}, book=PHY_BOOK + ', অধ্যায় ১১ (বর্তনী চিত্র)'),
    mcq('physics', *ELEC, 'বর্তনী চিত্র', 'চিত্র পড়া', 'অ্যামিটার-ভোল্টমিটার', 'বর্তনীতে অ্যামিটার কীভাবে যুক্ত করতে হয়?',
        ['রোধের সাথে সমান্তরালে', 'রোধের সাথে শ্রেণিতে', 'ব্যাটারির সাথে সমান্তরালে', 'যেকোনোভাবে'], 1, qform='theory',
        distractors={0: 'reading'}, book=PHY_BOOK + ', অধ্যায় ১১ (বর্তনী চিত্র)'),
    mcq('physics', *ELEC, 'বর্তনী চিত্র', 'চিত্র পড়া', 'চিত্র থেকে মান নির্ণয়', 'চিত্রে ১২ V ব্যাটারির সাথে ২ Ω ও ৪ Ω রোধ এক সারিতে (একটির পরে আরেকটি) যুক্ত। প্রবাহ কত?',
        ['২ A', '৯ A', '৬ A', '৩ A'], 0, solution='এক সারিতে মানে শ্রেণি: R = 2 + 4 = 6 Ω\nI = 12/6 = 2 A',
        distractors={1: 'reading', 2: 'concept'}, book=PHY_BOOK + ', অধ্যায় ১১ (বর্তনী চিত্র)', sim='ohm'),
]
UNIT = [
    mcq('physics', 'ভৌত রাশি এবং পরিমাপ', 1, 'এককের রূপান্তর', 'একক রূপান্তর', 'km/h থেকে m/s', '৭২ km/h বেগকে m/s এ প্রকাশ করলে কত হয়?',
        ['২০ m/s', '৭২ m/s', '২৫৯.২ m/s', '৭.২ m/s'], 0, concept='km/h কে m/s করতে 5/18 দিয়ে গুণ করো।', solution='72 × 5/18 = 20 m/s',
        distractors={1: 'unit', 2: 'unit', 3: 'calculation'}, book=PHY_BOOK + ', অধ্যায় ১: ভৌত রাশি এবং পরিমাপ'),
    mcq('physics', 'ভৌত রাশি এবং পরিমাপ', 1, 'এককের রূপান্তর', 'একক রূপান্তর', 'mA থেকে A', '৫০০ mA প্রবাহ কত অ্যাম্পিয়ার?',
        ['৫০০ A', '০.৫ A', '৫ A', '০.০৫ A'], 1, solution='500 mA = 500/1000 A = 0.5 A',
        distractors={0: 'unit', 2: 'calculation', 3: 'calculation'}, book=PHY_BOOK + ', অধ্যায় ১'),
    mcq('physics', 'ভৌত রাশি এবং পরিমাপ', 1, 'এককের রূপান্তর', 'একক রূপান্তর', 'g থেকে kg', '২৫০ g ভর কত kg?',
        ['২৫০ kg', '২.৫ kg', '০.২৫ kg', '২৫ kg'], 2, difficulty='easy', solution='250/1000 = 0.25 kg',
        distractors={0: 'unit', 1: 'calculation'}, book=PHY_BOOK + ', অধ্যায় ১'),
    mcq('physics', 'ভৌত রাশি এবং পরিমাপ', 1, 'এককের রূপান্তর', 'একক রূপান্তর', 'cm² থেকে m²', '১ m² সমান কত cm²?',
        ['১০০', '১০০০', '১০,০০০', '১০'], 2, solution='1 m = 100 cm, তাই 1 m² = 100 × 100 = 10,000 cm²',
        distractors={0: 'unit'}, book=PHY_BOOK + ', অধ্যায় ১'),
]
CHEM_RX = ('রাসায়নিক বিক্রিয়া', 7)
EQN = [
    mcq('chemistry', *CHEM_RX, 'রাসায়নিক সমীকরণ', 'সমীকরণ সমতাকরণ', 'সমীকরণ সমতা করা', 'H₂ + O₂ → H₂O সমীকরণটি সমতা করলে H₂O এর সহগ কত?',
        ['১', '২', '৩', '৪'], 1, solution='2H₂ + O₂ → 2H₂O', distractors={0: 'concept'}, book=CHEM_BOOK + ', অধ্যায় ৭: রাসায়নিক বিক্রিয়া'),
    mcq('chemistry', *CHEM_RX, 'রাসায়নিক সমীকরণ', 'সমীকরণ সমতাকরণ', 'সমীকরণ সমতা করা', 'N₂ + H₂ → NH₃ সমতা করলে H₂ এর সহগ কত?',
        ['১', '২', '৩', '৬'], 2, solution='N₂ + 3H₂ → 2NH₃', distractors={3: 'calculation'}, book=CHEM_BOOK + ', অধ্যায় ৭'),
    mcq('chemistry', *CHEM_RX, 'রাসায়নিক সমীকরণ', 'সমীকরণের অর্থ', 'ভরের সংরক্ষণ', 'রাসায়নিক সমীকরণ সমতা করতে হয় কোন সূত্রের জন্য?',
        ['ভরের নিত্যতা সূত্র', 'বয়েলের সূত্র', 'ওহমের সূত্র', 'অ্যাভোগাড্রোর সূত্র'], 0, qform='theory', difficulty='easy',
        distractors={3: 'concept'}, book=CHEM_BOOK + ', অধ্যায় ৭'),
    mcq('chemistry', *CHEM_RX, 'রাসায়নিক সমীকরণ', 'সমীকরণ সমতাকরণ', 'সমীকরণ সমতা করা', 'CH₄ + O₂ → CO₂ + H₂O সমতা করলে O₂ এর সহগ কত?',
        ['১', '২', '৩', '৪'], 1, solution='CH₄ + 2O₂ → CO₂ + 2H₂O', distractors={2: 'calculation', 0: 'concept'}, book=CHEM_BOOK + ', অধ্যায় ৭'),
]
REDOX = [
    mcq('chemistry', *CHEM_RX, 'জারণ-বিজারণ', 'জারণ সংখ্যা', 'জারণ সংখ্যা নির্ণয়', 'KMnO₄ যৌগে Mn এর জারণ সংখ্যা কত?',
        ['+২', '+৪', '+৭', '−১'], 2, solution='K(+1) + Mn + 4 × (−2) = 0\nMn = +7', distractors={1: 'calculation'}, book=CHEM_BOOK + ', অধ্যায় ৭ (জারণ-বিজারণ)'),
    mcq('chemistry', *CHEM_RX, 'জারণ-বিজারণ', 'জারণ-বিজারণের ধারণা', 'ইলেকট্রন আদান-প্রদান', 'জারণ বিক্রিয়ায় কোনো পরমাণু কী করে?',
        ['ইলেকট্রন গ্রহণ করে', 'ইলেকট্রন ত্যাগ করে', 'প্রোটন ত্যাগ করে', 'নিউট্রন গ্রহণ করে'], 1, qform='theory', difficulty='easy',
        concept='জারণ = ইলেকট্রন ত্যাগ, বিজারণ = ইলেকট্রন গ্রহণ।', distractors={0: 'concept'}, book=CHEM_BOOK + ', অধ্যায় ৭ (জারণ-বিজারণ)'),
    mcq('chemistry', *CHEM_RX, 'জারণ-বিজারণ', 'জারক ও বিজারক', 'জারক চেনা', 'Zn + CuSO₄ → ZnSO₄ + Cu বিক্রিয়ায় জারক কোনটি?',
        ['Zn', 'CuSO₄', 'ZnSO₄', 'Cu'], 1, qform='theory', concept='যে ইলেকট্রন গ্রহণ করে (নিজে বিজারিত হয়) সে জারক।',
        distractors={0: 'concept'}, book=CHEM_BOOK + ', অধ্যায় ৭ (জারণ-বিজারণ)'),
    mcq('chemistry', *CHEM_RX, 'জারণ-বিজারণ', 'জারণ সংখ্যা', 'জারণ সংখ্যা নির্ণয়', 'H₂SO₄ যৌগে S এর জারণ সংখ্যা কত?',
        ['+৪', '+৬', '−২', '+২'], 1, solution='2 × (+1) + S + 4 × (−2) = 0\nS = +6', distractors={0: 'calculation'}, book=CHEM_BOOK + ', অধ্যায় ৭'),
]
ALG = ('বীজগাণিতিক রাশি', 3)
FACT = [
    mcq('math', *ALG, 'উৎপাদকে বিশ্লেষণ', 'মধ্যপদ বিভক্তি', 'দ্বিঘাত রাশির উৎপাদক', 'x² + 5x + 6 এর উৎপাদক কোনটি?',
        ['(x + 2)(x + 3)', '(x + 1)(x + 6)', '(x − 2)(x − 3)', '(x + 5)(x + 1)'], 0, solution='দুটি সংখ্যা যাদের যোগফল 5, গুণফল 6: 2 ও 3\n= (x + 2)(x + 3)',
        distractors={1: 'calculation', 2: 'concept'}, book=MATH_BOOK + ', অধ্যায় ৩: বীজগাণিতিক রাশি'),
    mcq('math', *ALG, 'উৎপাদকে বিশ্লেষণ', 'বর্গের অন্তর', 'a² − b² সূত্র', '9x² − 16 এর উৎপাদক কোনটি?',
        ['(3x − 4)²', '(3x + 4)(3x − 4)', '(9x + 4)(x − 4)', '(3x + 16)(3x − 1)'], 1, solution='9x² − 16 = (3x)² − 4² = (3x + 4)(3x − 4)',
        distractors={0: 'concept'}, book=MATH_BOOK + ', অধ্যায় ৩'),
    mcq('math', *ALG, 'উৎপাদকে বিশ্লেষণ', 'মধ্যপদ বিভক্তি', 'দ্বিঘাত রাশির উৎপাদক', 'x² − 7x + 12 এর উৎপাদক কোনটি?',
        ['(x − 3)(x − 4)', '(x + 3)(x + 4)', '(x − 2)(x − 6)', '(x − 1)(x − 12)'], 0, solution='যোগফল −7, গুণফল 12: −3 ও −4',
        distractors={1: 'concept', 2: 'calculation'}, book=MATH_BOOK + ', অধ্যায় ৩'),
    mcq('math', *ALG, 'বীজগাণিতিক সূত্র', 'ঘনের সূত্র', '(a + b)³ সূত্র', '(a + b)³ এর বিস্তৃতি কোনটি?',
        ['a³ + b³', 'a³ + 3a²b + 3ab² + b³', 'a³ + 3ab + b³', 'a³ + a²b + ab² + b³'], 1, qform='theory',
        distractors={0: 'concept'}, book=MATH_BOOK + ', অধ্যায় ৩'),
]
TRIG_CH = ('ত্রিকোণমিতিক অনুপাত', 9)
TRIG = [
    mcq('math', *TRIG_CH, 'ত্রিকোণমিতিক অনুপাত', 'অনুপাতের সংজ্ঞা', 'বাহু থেকে অনুপাত', 'একটি সমকোণী ত্রিভুজে লম্ব ৩, ভূমি ৪ হলে sin θ কত?',
        ['৩/৪', '৩/৫', '৪/৫', '৫/৩'], 1, solution='অতিভুজ = √(9 + 16) = 5\nsin θ = লম্ব/অতিভুজ = 3/5', distractors={0: 'concept', 2: 'concept'},
        book=MATH_BOOK + ', অধ্যায় ৯: ত্রিকোণমিতিক অনুপাত', sim='trig_height'),
    mcq('math', *TRIG_CH, 'ত্রিকোণমিতিক অনুপাত', 'অনুপাতের সম্পর্ক', 'tan = sin/cos', 'sin θ = ১/২ এবং cos θ = √৩/২ হলে tan θ কত?',
        ['√৩', '১/√৩', '১', '২'], 1, solution='tan θ = sin θ / cos θ = (1/2)/(√3/2) = 1/√3', distractors={0: 'calculation'},
        book=MATH_BOOK + ', অধ্যায় ৯'),
    mcq('math', *TRIG_CH, 'ত্রিকোণমিতিক অনুপাত', 'আদর্শ কোণ', 'আদর্শ কোণের মান', 'cos 30° এর মান কত?',
        ['১/২', '√৩/২', '১/√২', '১'], 1, qform='theory', difficulty='easy', distractors={0: 'concept'}, book=MATH_BOOK + ', অধ্যায় ৯'),
]

BANK = {
    'রোধের সমবায়': PAR + SER,
    'ওহমের সূত্র': OHM,
    'বর্তনী চিত্র': DIAG,
    'এককের রূপান্তর': UNIT,
    'রাসায়নিক সমীকরণ': EQN,
    'জারণ-বিজারণ': REDOX,
    'উৎপাদকে বিশ্লেষণ': FACT[:3],
    'বীজগাণিতিক সূত্র': FACT[3:],
    'ত্রিকোণমিতিক অনুপাত': TRIG,
}


def for_topic(topic: str, extra: list[dict] = (), count: int = 5, prefer: str = '') -> list[dict]:
    """Up to `count` MCQs on a topic: this bank first, then the institution's own exam questions on it.
    prefer: a subtopic to put first (for example 'সমান্তরাল সমবায়')."""
    seen, out = set(), []
    pool = [q for q in BANK.get(topic, [])] + [q for q in extra if q.get('topic') == topic and q.get('kind', 'mcq') == 'mcq']
    pool.sort(key=lambda q: 0 if prefer and q.get('subtopic') == prefer else 1)
    for q in pool:
        if q['text'] in seen:
            continue
        seen.add(q['text'])
        out.append(dict(q))
        if len(out) >= count:
            break
    return out
