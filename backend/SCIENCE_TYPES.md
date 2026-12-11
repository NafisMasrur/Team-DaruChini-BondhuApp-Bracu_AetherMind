# Physics and Chemistry problem types (NCTB class 9-10, 2026 books)

Bondhu reads the numbers and units in a question (Bangla, Banglish or English), changes them to SI units, works out what is asked, and uses the book's formulas one at a time. It shows each step: the formula, the values put in, and the result with its unit. When the question used another unit, such as cm or g, it also gives the answer in that unit.

Questions about ideas, not numbers ("ত্বরণ কাকে বলে?", "why…?", "explain…") are answered from the book's own text and show the chapter and page. The text comes from OCR of all four books: Physics and Chemistry, Bangla and English versions, 3,672 passages.

**Tests:** 60 fresh problems that are not from the books (`tests/test_science.py`). All 60 pass. The full suite is 265 tests and all pass.

Legend: ✅ solved with steps · 📖 answered from the book text with chapter and page · ❌ not covered yet

## Physics (30 types)

| Ch | Chapter | Covered types | Not covered yet |
| --- | --- | --- | --- |
| 1 | Physical Quantities and Their Measurements | ✅ density, mass and volume · ✅ slide callipers and screw gauge readings · ✅ percentage error | ❌ dimensions of quantities |
| 2 | Motion | ✅ v = u + at, s = ut + ½at², v² = u² + 2as (incl. "from rest", "stops", deceleration) · ✅ speed, distance and time · ✅ free fall and things thrown upward | ❌ reading values off a velocity-time graph |
| 3 | Force | ✅ F − f = ma (friction 0 when not given) · ✅ momentum and impulse · ✅ collisions (conservation of momentum) · ✅ weight | |
| 4 | Work, Power and Energy | ✅ work · ✅ kinetic and potential energy · ✅ power and efficiency | |
| 5 | State of Matter and Pressure | ✅ pressure and liquid pressure (hρg) · ✅ buoyancy | ❌ hydraulic press (two pistons) |
| 6 | Effect of Heat on Matter | ✅ heat (mcΔθ, latent heat mL) · ✅ linear expansion α | ❌ mixing hot and cold water (heat gained = heat lost) · ❌ area and volume expansion |
| 7 | Waves and Sound | ✅ v = fλ · ✅ echo | |
| 8 | Reflection of Light | ✅ mirror formula, with real/virtual image and magnification | |
| 9 | Refraction of Light | ✅ lens formula, with image nature · ✅ power of a lens · ✅ refractive index | ❌ critical angle from sin c = 1/n (partly) |
| 10 | Static Electricity | ✅ Coulomb's law · ✅ capacitor charge and energy | |
| 11 | Current Electricity | ✅ Ohm's law and power · ✅ electricity bill (kWh, days, cost) · ✅ charge = current × time · ✅ resistivity | ❌ circuits with resistors in series and parallel together |
| 12 | Magnetic Effects of Current | ✅ transformer (voltage, turns, current) | 📖 the rest is ideas |
| 13 | Radioactivity and Electronics | 📖 ideas from the book | ❌ half-life calculations · ❌ binary numbers and logic gates |

## Chemistry (13 types)

| Ch | Chapter | Covered types | Not covered yet |
| --- | --- | --- | --- |
| 1 | Concepts of Chemistry | 📖 ideas from the book | |
| 2 | States of Matter | ✅ rate of diffusion (Graham's law) | |
| 3 | Structure of Matter | ✅ protons, neutrons and electrons · ✅ electron configuration (incl. Cr and Cu), shells, period and group · ✅ average atomic mass from isotopes | |
| 4 | Periodic Table | ✅ period and group from configuration · 📖 trends | |
| 5 | Chemical Bond | 📖 ideas from the book | ❌ drawing dot-and-cross diagrams |
| 6 | Concept of Mole and Chemical Counting | ✅ molecular mass · ✅ moles, mass, particles and gas volume at STP · ✅ molarity and dilution (incl. "how much water to add") · ✅ percentage composition and water of crystallisation · ✅ empirical and molecular formula · ✅ amounts from equations, limiting reactant and % yield | |
| 7 | Chemical Reactions | ✅ balancing equations · ✅ oxidation number | ❌ splitting redox into half-reactions |
| 8 | Chemistry and Energy | ✅ heat of reaction from bond energies | ❌ mass deposited in electrolysis |
| 9 | Acid-Base Balance | ✅ pH from concentration | |
| 10-12 | Mineral Resources, Fossils, Chemistry in Our Lives | 📖 ideas from the book (these chapters have almost no numericals) | |

## Creative questions (সৃজনশীল)

Paste the whole question: the stem plus ক/খ/গ/ঘ (or a/b/c/d). Bondhu splits it into parts, carries the stem's data into each part, answers the parts in order, and uses earlier answers in later parts. Each part gets its own hint and steps. ক and খ (knowledge and understanding) are answered from the book. A single part on its own still works as before. Endpoint: `POST /ask` detects this by itself, or use `POST /ask/creative`.

## Known limits

- Answers to idea questions are only as good as the OCR text and the search. A few Bangla questions land on a nearby page instead of the best one. The English books' OCR is weaker than the Bangla books'.
- When a question names quantities in an unusual way, the solver may not tell which number is which. It then says it doesn't recognise the problem; it does not guess.
- Word problems in math (boat and stream, work, interest, mixture) are on hold, as you asked.
