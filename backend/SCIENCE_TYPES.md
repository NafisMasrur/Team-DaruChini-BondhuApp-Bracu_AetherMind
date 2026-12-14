# Physics and Chemistry problem types (NCTB class 9-10, 2026 books)

Bondhu reads the numbers and units in a question (Bangla, Banglish or English), changes them to SI units, works out what is asked, and uses the book's formulas one at a time. It shows each step: the formula, the values put in, and the result with its unit. When the question used another unit, such as cm or g, it also gives the answer in that unit.

Questions about ideas, not numbers ("ত্বরণ কাকে বলে?", "why…?", "explain…") are answered from the book's own text and show the chapter and page. The text comes from OCR of all four books: Physics and Chemistry, Bangla and English versions, 3,672 passages.

**Tests:** 60 fresh problems that are not from the books (`tests/test_science.py`), plus the types added later in `tests/test_limitations.py`. The full backend suite is 572 tests and all pass.

Legend: ✅ solved with steps · 📖 answered from the book text with chapter and page · ❌ not covered yet

## Physics (39 types)

| Ch | Chapter | Covered types | Not covered yet |
| --- | --- | --- | --- |
| 1 | Physical Quantities and Their Measurements | ✅ density, mass and volume · ✅ slide callipers and screw gauge readings · ✅ percentage error · ✅ dimensions of quantities and checking an equation's dimensions | |
| 2 | Motion | ✅ v = u + at, s = ut + ½at², v² = u² + 2as (incl. "from rest", "stops", deceleration) · ✅ speed, distance and time · ✅ free fall and things thrown upward · ✅ velocity-time graph from its points: acceleration of each part, distance (area), with the graph drawn | ❌ reading values off a photo of a graph |
| 3 | Force | ✅ F − f = ma (friction 0 when not given) · ✅ momentum and impulse · ✅ collisions (conservation of momentum) · ✅ weight | |
| 4 | Work, Power and Energy | ✅ work · ✅ kinetic and potential energy · ✅ power and efficiency | |
| 5 | State of Matter and Pressure | ✅ pressure and liquid pressure (hρg) · ✅ buoyancy · ✅ hydraulic press (two pistons, by area, radius or diameter) | |
| 6 | Effect of Heat on Matter | ✅ heat (mcΔθ, latent heat mL) · ✅ linear expansion α · ✅ mixing hot and cold bodies (heat lost = heat gained: final temperature, specific heat or mass) · ✅ area and volume expansion (β = 2α, γ = 3α, new area or volume) | ❌ mixing that also melts ice |
| 7 | Waves and Sound | ✅ v = fλ · ✅ echo | |
| 8 | Reflection of Light | ✅ mirror formula, with real/virtual image and magnification | |
| 9 | Refraction of Light | ✅ lens formula, with image nature · ✅ power of a lens · ✅ refractive index · ✅ critical angle from sin c = 1/n (both ways) | |
| 10 | Static Electricity | ✅ Coulomb's law · ✅ capacitor charge and energy | |
| 11 | Current Electricity | ✅ Ohm's law and power · ✅ electricity bill (kWh, days, cost) · ✅ charge = current × time · ✅ resistivity · ✅ resistors in series, in parallel, and both together (with the total current when the voltage is given) | ❌ bridge circuits and circuits that need Kirchhoff's laws |
| 12 | Magnetic Effects of Current | ✅ transformer (voltage, turns, current) | 📖 the rest is ideas |
| 13 | Radioactivity and Electronics | 📖 ideas from the book · ✅ half-life (amount left, time, half-life, fraction left) · ✅ binary, octal and hexadecimal conversion and binary arithmetic · ✅ logic gates: truth tables and the output for given inputs | |

## Chemistry (16 types)

| Ch | Chapter | Covered types | Not covered yet |
| --- | --- | --- | --- |
| 1 | Concepts of Chemistry | 📖 ideas from the book | |
| 2 | States of Matter | ✅ rate of diffusion (Graham's law) | |
| 3 | Structure of Matter | ✅ protons, neutrons and electrons · ✅ electron configuration (incl. Cr and Cu), shells, period and group · ✅ average atomic mass from isotopes | |
| 4 | Periodic Table | ✅ period and group from configuration · 📖 trends | |
| 5 | Chemical Bond | 📖 ideas from the book · ✅ dot-and-cross diagrams (drawn as a picture, with shared and lone pairs) for common molecules (H2, Cl2, O2, N2, HCl, H2O, NH3, CH4, CO2, CCl4 and more) and ionic compounds of a metal and a non-metal (NaCl, MgO, CaCl2 ...)  · ✅ hybridization, molecular shape and bond angle (HSC Chemistry 1st paper ch 3, beyond the SSC book, marked so in every answer): sp, sp², sp³, sp³d, sp³d² for BeCl2, CO2, C2H2, HCN, BF3, C2H4, CH4, CCl4, C2H6, NH3, NH4⁺, H2O, PCl5, SF6, with a 3D picture, the bond angle marked, orbital boxes and the rotating 'hybrid' sim | ❌ molecules outside those lists (Bondhu says so and does not guess) |
| 6 | Concept of Mole and Chemical Counting | ✅ molecular mass · ✅ moles, mass, particles and gas volume at STP · ✅ molarity and dilution (incl. "how much water to add") · ✅ percentage composition and water of crystallisation · ✅ empirical and molecular formula · ✅ amounts from equations, limiting reactant and % yield | |
| 7 | Chemical Reactions | ✅ balancing equations · ✅ oxidation number · ✅ redox: oxidation and reduction half-reactions, oxidising and reducing agent | ❌ balancing half-reactions in acid or base with H⁺/OH⁻ and water |
| 8 | Chemistry and Energy | ✅ heat of reaction from bond energies · ✅ electrolysis (Faraday): mass deposited, gas volume at STP, time or current needed | |
| 9 | Acid-Base Balance | ✅ pH from concentration | |
| 10-12 | Mineral Resources, Fossils, Chemistry in Our Lives | 📖 ideas from the book (these chapters have almost no numericals) | |

## Creative questions (সৃজনশীল)

Paste the whole question: the stem plus ক/খ/গ/ঘ (or a/b/c/d). Bondhu splits it into parts, carries the stem's data into each part, answers the parts in order, and uses earlier answers in later parts. Each part gets its own hint and steps. ক and খ (knowledge and understanding) are answered from the book. A single part on its own still works as before. Endpoint: `POST /ask` detects this by itself, or use `POST /ask/creative`.

## Known limits

- Answers to idea questions are only as good as the OCR text and the search. A few Bangla questions land on a nearby page instead of the best one. The English books' OCR is weaker than the Bangla books'.
- When a question names quantities in an unusual way, the solver may not tell which number is which. It then says it doesn't recognise the problem; it does not guess.
- Math word problems on boat and stream, work and time, interest, mixtures, trains, meeting and overtaking, and profit-loss-discount are now solved without the AI (see TYPES.md, chapter 5). Word problems worded in other ways still need the AI key.
