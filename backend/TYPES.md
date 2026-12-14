# Bondhu math problem types (NCTB General Math, class 9-10)

Built from every exercise in both the Bangla-version and English-version 2026 NCTB books.
Each type has a recognizer (Bangla, Banglish, English), a SymPy solver that does the arithmetic, a hint, and step-by-step working in both languages.
The AI (when a key is set) only reads a problem into a type and its numbers; it never computes the answer.

**59 types.** Tested with 124 problems written fresh, not copied from the book, in Bangla, Banglish and English (tests/test_new_types.py), plus 40 textbook-style cases (tests/test_solvers.py) and the word problems in tests/test_limitations.py. Every expected answer was checked by hand.

| Ch | Chapter | Types | Coverage |
|---|---|---|---|
| 1 | বাস্তব সংখ্যা (Real numbers) | `recurring_decimal`, `arithmetic`, `prove_irrational`, `sqrt_approx`, `recurring_arithmetic` | Covered: recurring decimals (convert and calculate), √n irrational proofs, square roots to n places, number-pattern arithmetic. |
| 2 | সেট ও ফাংশন (Sets and functions) | `sets`, `venn_count`, `function_value`, `cartesian_product`, `relation_domain_range`, `set_builder` | Covered: union/intersection/complement/power set, Venn counts, set-builder to list, Cartesian product, relations (domain, range), f(a) and f(x)=0. |
| 3 | বীজগাণিতিক রাশি (Algebraic expressions) | `factorise`, `conditional_value`, `prove_identity`, `expand`, `algebraic_simplify`, `difference_of_squares`, `remainder_theorem` | Covered: squares and cubes by formula, simplify, difference of two squares, factorising, remainder and factor theorem, value from conditions (a+b, ab ...), identity proofs. |
| 4 | সূচক ও লগারিদম (Exponents and logarithms) | `logarithm`, `simplify`, `log_expression`, `scientific_form`, `log_from_given` | Covered: index laws, exponential equations, log values, log simplify and prove, log from given log2/log3, scientific form, characteristic. |
| 5 | এক চলকবিশিষ্ট সমীকরণ (Equations in one variable) | `equation_one_var`, `word_problem`, `word_ages`, `word_digits`, `word_boat`, `word_work`, `word_interest`, `word_mixture`, `word_train`, `word_meeting`, `word_profit` | Covered: linear, quadratic, fractional, exponential and surd equations; word problems on ages, two-digit numbers, boat and stream, work and time (pipes and tanks, people × days), simple and compound interest, mixing two kinds at different prices, trains (pole, platform or bridge, two trains), meeting and overtaking, and profit, loss and discount, all without the AI key. Word problems worded in other ways still need the AI key to set up the equations. |
| 6 | রেখা, কোণ ও ত্রিভুজ (Lines, angles and triangles) | `pythagoras`, `polygon_angles`, `triangle_angles`, `angle_pair`, `triangle_inequality` | Covered: angle sums, isosceles and exterior angles, complementary and supplementary pairs, triangle inequality, Pythagoras, polygon angles. Not covered: the theorem proofs (Bondhu shows the book's proof page instead). |
| 7 | ব্যবহারিক জ্যামিতি (Practical geometry) | none | Not solvable by code: these are ruler-and-compass constructions. Bondhu can show the book's steps from the OCR'd page. |
| 8 | বৃত্ত (Circle) | `circle_numbers` | Covered: chord, radius and distance; centre vs circumference angle; cyclic quadrilateral; tangent length. Not covered: the theorem proofs. |
| 9 | ত্রিকোণমিতিক অনুপাত (Trigonometric ratios) | `trig_value`, `trig_ratios_from_one`, `trig_equation` | Covered: exact values, all ratios from one ratio, trig equations, trig identity proofs. |
| 10 | দূরত্ব ও উচ্চতা (Distance and height) | `height_distance`, `broken_tree`, `angle_depression` | Covered: height and shadow, ladder, kite string, river width, two angles (walking closer), angle of depression, broken tree or pole. |
| 11 | বীজগাণিতিক অনুপাত ও সমানুপাত (Algebraic ratio and proportion) | `ratio`, `proportional`, `ratio_numbers`, `profit_loss_ratio` | Covered: a:b = c:x, mean/third/fourth proportional, numbers from ratio with LCM/HCF/sum, profit/loss ratio, ratio problems, proportion proofs (a/b = c/d ⇒ ...). |
| 12 | দুই চলকবিশিষ্ট সরল সহসমীকরণ (Simultaneous linear equations) | `simultaneous`, `system_consistency` | Covered: solving by elimination steps, consistency (one / infinite / no solution), drawing the graph of each equation (SVG plus the table of points) and reading the solution from where the lines meet. |
| 13 | সসীম ধারা (Finite series) | `series`, `series_more` | Covered: nth term, sum of n terms, number of terms from the last term, sum to the last term, S(2k−1) from the kth term, sums of 1..n, squares and cubes, geometric series. |
| 14 | অনুপাত, সদৃশতা ও প্রতিসমতা (Ratio, similarity and symmetry) | `similar_triangles`, `symmetry` | Covered: similar triangle side and area ratios, lines and order of symmetry. Not covered: constructions and proofs. |
| 15 | ক্ষেত্রফল সম্পর্কিত উপপাদ্য ও সম্পাদ্য (Area theorems and constructions) | none | Not solvable by code: area theorem proofs and constructions. Bondhu shows the book page. |
| 16 | পরিমিতি (Mensuration) | `mensuration`, `mensuration_more` | Covered: triangle (incl. Heron, two sides and angle, isosceles, equilateral), quadrilaterals, circle, arc, sector, hexagon, path around a field, cuboid, cube, cylinder, sphere, cone, diagonals. |
| 17 | পরিসংখ্যান (Statistics) | `statistics`, `stats_word`, `stats_chart` | Covered (book methods, steps cite the example and page): frequency table from raw data (range +1, interval, tally, cumulative, relative), midpoints and continuous boundaries, short-cut mean, weighted mean, discrete and grouped median (L = lower limit), grouped mode, median/modal class, missing frequencies from the mean/total, combined mean, removed/added/wrongly-copied value, unknown in a list, formula-given L/f1/f2/h, range with max/min, upper limit from midpoint; pie angles, polygon points, ogive. Beyond the book, marked: variance, SD, mean deviation, quartiles. Not covered: reading values off a drawn graph. |

## What Bondhu cannot solve yet

1. Geometry proofs and constructions (chapters 7 and 15, and the proof parts of 6, 8 and 14). These need a diagram and a written argument. Bondhu shows the matching book page instead.
2. Reading values off a graph that is only given as a picture. Bondhu draws graphs, histograms, frequency polygons, ogives and pie charts itself, but it cannot read numbers from a photo of someone else's graph.
3. Word problems that are not one of the kinds above (ages, digits, boat and stream, work and time, interest, mixture, trains, meeting and overtaking, profit-loss-discount). With the Gemini key the AI writes the equations and SymPy solves them (`word_problem`); without it Bondhu says it doesn't recognise the problem.

Multi-part creative questions (সৃজনশীল প্রশ্ন) are split into ক/খ/গ/ঘ and answered part by part (see SCIENCE_TYPES.md).

## Type list

| id | Chapter | বাংলা | English | Example |
|---|---|---|---|---|
| `arithmetic` | 1 | সংখ্যার হিসাব | Arithmetic | 6.35 × 6.35 + 2 × 6.35 × 3.65 + 3.65 × 3.65 |
| `prove_irrational` | 1 | অমূলদ সংখ্যা প্রমাণ | Prove a square root is irrational | Prove that √5 is irrational |
| `recurring_arithmetic` | 1 | আবৃত্ত দশমিকের যোগ-বিয়োগ-গুণ-ভাগ | Operations with recurring decimals | 0.(3) + 0.1(6) |
| `recurring_decimal` | 1 | আবৃত্ত দশমিক থেকে ভগ্নাংশ | Recurring decimal to fraction | 0.2(3) recurring to fraction |
| `sqrt_approx` | 1 | বর্গমূলের আসন্ন মান | Approximate square roots | Find √12 correct to 3 decimal places |
| `cartesian_product` | 2 | কার্তেসীয় গুণজ | Cartesian product | A = {2,3,4}, B = {1,2}; find A × B |
| `function_value` | 2 | ফাংশনের মান | Value of a function | f(x) = x^3 - 6x^2 + 11x - 6 hole f(2) ar f(x) = 0 er man |
| `relation_domain_range` | 2 | অন্বয়, ডোমেন ও রেঞ্জ | Relations, domain and range | S = {(x, y): x, y ∈ A and y - x = 1}, A = {-3, -2, -1, 0} |
| `set_builder` | 2 | সেট গঠন পদ্ধতি থেকে তালিকা | Set-builder to tabular form | {x ∈ N : x^2 > 9 and x^3 < 130} কে তালিকা পদ্ধতিতে প্রকাশ কর |
| `sets` | 2 | সেট | Sets | U = {1,2,3,4,5,6}, A = {1,2,3}, B = {2,4,6}; find A∪B, A∩B, A' |
| `venn_count` | 2 | ভেনচিত্রে গণনা | Counting with Venn diagrams | Of 30 students, 20 like football and 15 like cricket. 10 like both. How many like neither? |
| `algebraic_simplify` | 3 | বীজগাণিতিক রাশি সরলীকরণ | Simplify algebraic expressions | Simplify: (4x + 3y)^2 + 2(4x + 3y)(4x - 3y) + (4x - 3y)^2 |
| `conditional_value` | 3 | শর্তসাপেক্ষে রাশির মান | Value of an expression from given conditions | a + b = 5, ab = 6 hole a^2 + b^2 er man koto? |
| `difference_of_squares` | 3 | দুইটি বর্গের অন্তররূপে প্রকাশ | Write as a difference of two squares | Express x^2 + 10x + 24 as the difference of two squares |
| `expand` | 3 | সূত্রের সাহায্যে বর্গ ও ঘন | Squares and cubes with formulae | Find the square of 2a + 3b with the help of the formula |
| `factorise` | 3 | উৎপাদকে বিশ্লেষণ | Factorisation | Factorise: x^2 + 5x + 6 |
| `prove_identity` | 3 | অভেদ প্রমাণ (বীজগণিত ও ত্রিকোণমিতি) | Prove an identity (algebra or trigonometry) | Prove that (a+b)^2 - (a-b)^2 = 4ab |
| `remainder_theorem` | 3 | ভাগশেষ ও উৎপাদক উপপাদ্য | Remainder and factor theorem | Find the remainder when x^3 - 3x^2 + 4x - 4 is divided by (x - 2) |
| `log_expression` | 4 | লগারিদমের রাশি সরল ও প্রমাণ | Simplify or prove log expressions | Show that 5log5 - log25 = log125 |
| `log_from_given` | 4 | দেওয়া লগ থেকে মান | Logs from given values | If log2 = 0.30103, log3 = 0.47712 and log7 = 0.84510, find log 9, log 28, log 42 |
| `logarithm` | 4 | লগারিদম | Logarithms | log_2 32 |
| `scientific_form` | 4 | বৈজ্ঞানিক রূপ ও লগের পূর্ণক | Scientific form and characteristic of log | Express in scientific form: 0.000245 |
| `simplify` | 4 | সূচক ও সরলীকরণ | Exponents and simplification | Simplify: (2^5 * 2^3) / 2^6 |
| `equation_one_var` | 5 | এক চলকবিশিষ্ট সমীকরণ | Equations in one variable | 3x - 5 = 2x + 7 |
| `word_ages` | 5 | বয়স বিষয়ক সমস্যা | Age problems | Sum of the ages of father and son is 70 years. 7 years ago the ratio of their ages was 5:2. Find their present ages. |
| `word_digits` | 5 | অঙ্ক বিষয়ক সমস্যা | Two-digit number problems | The sum of the digits of a two-digit number is 9. If the digits are interchanged the number increases by 27. Find the number. |
| `word_boat` | 5 | নৌকা ও স্রোত | Boat and stream | A boat goes 24 km downstream in 2 hours and 16 km upstream in 2 hours. Find the speed of the boat and of the stream. |
| `word_interest` | 5 | সরল ও চক্রবৃদ্ধি মুনাফা | Simple and compound interest | Find the simple interest on Tk 5000 at 8% per annum for 3 years. |
| `word_mixture` | 5 | মিশ্রণ | Mixtures | In what ratio must rice at Tk 60 per kg be mixed with rice at Tk 45 per kg to cost Tk 50 per kg? |
| `word_meeting` | 5 | মিলিত হওয়া ও ধরে ফেলা | Meeting and overtaking | Two towns are 120 km apart. Two cyclists start towards each other at 15 km/h and 25 km/h. When do they meet? |
| `word_profit` | 5 | লাভ-ক্ষতি ও ছাড় | Profit, loss and discount | A watch is bought for Tk 800 and sold for Tk 920. Find the profit percentage. |
| `word_train` | 5 | ট্রেন সংক্রান্ত সমস্যা | Train problems | A train 150 m long runs at 54 km/h. How long will it take to cross a platform 300 m long? |
| `word_work` | 5 | কাজ ও সময় (নল-চৌবাচ্চা সহ) | Work and time (pipes and tanks) | A can do a piece of work in 10 days and B in 15 days. In how many days can they do it together? |
| `word_problem` | 5 | কথায় লেখা সমস্যা (সমীকরণ গঠন) | Word problems (forming equations) | Sum of the ages of father and son is 70 years. 7 years ago the ratio of their ages was 5:2. Find their present ages. |
| `angle_pair` | 6 | পূরক ও সম্পূরক কোণ | Complementary and supplementary angles | If ∠C and ∠D are supplementary and ∠C − ∠D = 60°, find the angles |
| `polygon_angles` | 6 | বহুভুজের কোণ | Polygon angles | Find the sum of interior angles of an 8-sided polygon |
| `pythagoras` | 6 | পিথাগোরাসের উপপাদ্য | Pythagoras' theorem | সমকোণী ত্রিভুজের দুই বাহু ৬ ও ৮ সেমি, অতিভুজ কত? |
| `triangle_angles` | 6 | ত্রিভুজের কোণ | Angles of a triangle | In a triangle two angles are 50° and 60°. Find the third angle. |
| `triangle_inequality` | 6 | ত্রিভুজের বাহুর শর্ত | Triangle inequality | Can 5, 7 and 14 cm form a triangle? |
| `circle_numbers` | 8 | বৃত্তের জ্যা, কোণ ও স্পর্শক | Circle: chords, angles, tangents | A circle has radius 10 cm. A chord is 6 cm from the centre. Find the chord length. |
| `trig_equation` | 9 | ত্রিকোণমিতিক সমীকরণ | Trigonometric equations | 2sinθ = 1 হলে θ = ? |
| `trig_ratios_from_one` | 9 | একটি অনুপাত থেকে অন্যগুলো | Other ratios from one given ratio | sinA = 3/5 hole cosA o tanA koto? |
| `trig_value` | 9 | ত্রিকোণমিতিক রাশির মান | Value of a trigonometric expression | sin^2 30 + cos^2 60 er man koto? |
| `angle_depression` | 10 | অবনতি কোণ | Angle of depression | From the top of a 50 m tower the angle of depression of a boat is 30°. How far is the boat? |
| `broken_tree` | 10 | ভাঙা গাছ/খুঁটি | Broken tree or pole | A pole of 64 m breaks and its top touches the ground making 30° with it. Find the lengths of the parts. |
| `height_distance` | 10 | দূরত্ব ও উচ্চতা | Heights and distances | chaya 30 m, kon 60 degree, uchchota koto? |
| `profit_loss_ratio` | 11 | লাভ-ক্ষতির অনুপাত | Cost and selling price ratio | A thing is bought and sold at 28% loss. Find the ratio of buying and selling price. |
| `proportional` | 11 | মধ্য, তৃতীয় ও চতুর্থ সমানুপাতী | Mean, third and fourth proportional | Find the mean proportional of 4 and 9 |
| `ratio` | 11 | অনুপাত ও সমানুপাত | Ratio and proportion | Divide 600 taka in the ratio 2:3:5 |
| `ratio_numbers` | 11 | অনুপাত ও ল.সা.গু/গ.সা.গু | Numbers from a ratio and their LCM/HCF/sum | If the ratio of two numbers is 3:4 and their LCM is 180, find the numbers |
| `simultaneous` | 12 | দুই চলকবিশিষ্ট সরল সহসমীকরণ | Simultaneous equations in two variables | x + y = 10, x - y = 2 |
| `system_consistency` | 12 | সমীকরণজোটের সমঞ্জসতা | Consistency of a system of equations | Is the system x - y - 4 = 0, 3x - 3y - 10 = 0 consistent? |
| `series` | 13 | সমান্তর ও গুণোত্তর ধারা | Arithmetic and geometric series | 2 + 5 + 8 + ... এর প্রথম ২০টি পদের সমষ্টি |
| `series_more` | 13 | ধারার পদসংখ্যা ও সমষ্টি (শেষ পদ জানা) | Number of terms and sums (last term known) | What is the number of terms of the series 13 + 20 + 27 + 34 + ... + 111? |
| `similar_triangles` | 14 | সদৃশ ত্রিভুজ | Similar triangles | Two similar triangles have sides in the ratio 3:5. Find the ratio of their areas. |
| `symmetry` | 14 | প্রতিসমতা | Symmetry | How many lines of symmetry does a regular hexagon have? |
| `mensuration` | 16 | পরিমিতি | Mensuration | একটি বেলনের ব্যাসার্ধ ৭ সেমি ও উচ্চতা ১০ সেমি হলে আয়তন কত? |
| `mensuration_more` | 16 | পরিমিতি (চাপ, ষড়ভুজ, রাস্তা, কর্ণ ইত্যাদি) | Mensuration: arcs, hexagons, paths, diagonals and more | Find the length of an arc of a circle of radius 7 cm subtending 60° |
| `statistics` | 17 | পরিসংখ্যান | Statistics | Find the mean, median and mode of 5, 8, 3, 8, 10, 7 |
