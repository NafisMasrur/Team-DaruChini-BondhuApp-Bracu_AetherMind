# Bondhu (বন্ধু), Bangladesh's Personalized AI Study Companion

**Team:** **Team DaruChini**, **Event:** BRACU AetherMIND 2026 National Innovation Challenge (Round 1)  
**Category:** Education (EdTech), **UN SDG Alignment:** **UN SDG Target 4.1** (Main) & **UN SDG Target 4.5** (Supporting)  
**Live Prototype:** https://bondhu-xi.vercel.app/

> **AetherMIND 2026 Rulebook Compliance Notice (§3.2 & §5.3):**  
> Prior to **December 11, 2026 at 12:00 PM**, this newly created repository intentionally contains **only the static Round 1 frontend mockup and field validation docs** (HTML5, CSS3, vanilla JavaScript, and inline SVGs: **zero backend servers, database schemas, external API calls, or live AI/ML inference code**). All backend and AI/BKT development begins strictly during the 10-day sprint (**December 11 to 20, 2026**).

---

## Idea, Aims & Plan

### The Idea
In Bangladesh, 62 lakh students study in Class 9 to 12 and 85% pay for private tuition, yet around 12.8 lakh failed SSC or HSC in 2026 as SSC pass rates fell from 83% to 62% and HSC fell from 78% to 52%. A short COVID syllabus hid weak foundational basics until strict board checking returned. Existing apps add more recorded videos, and generic chatbots spoil the answer and forget the student right after one prompt.

Bondhu works like a structured study companion instead of a generic chatbot. It starts with a 3 minute Bangla check where "জানি না" is treated as a real answer, builds a daily 25 minute study plan ranked toward the next class test or board exam, teaches the concept first with guided hints, verifies math and accounting steps in Python code, cites exact NCTB textbook pages across General, Science, and Business subjects, sends guardians weekly WhatsApp or SMS summaries on the optional Family plan while keeping private student doubts hidden, and gives coaching centres a batch weakness heatmap with an anonymous doubt box.

### Core Aims
1. Give shy students a private, judgment free space to ask doubts any time (70% of surveyed students said they hesitate to ask questions in class).
2. Replace random studying with a clear daily plan built around weak chapters, board weightage, and days remaining until exams.
3. Make daily guidance affordable across all 64 districts with a permanent Free tier, Tk 149 Private plan, Tk 199 Family plan, Tk 50 per seat Coaching plan, bKash, Nagad, Rocket payments, and shared phone PIN login.
4. Keep parents informed with honest weekly progress updates without exposing a student's private mistakes or doubts (currently only 25% of guardians fully know their child's weak topics).
5. Support UN SDG Target 4.1 (quality secondary completion and readiness for college and jobs) and UN SDG Target 4.5 (equal support for rural, girl, and low income students outside Dhaka).

### Build & Rollout Plan
1. Round 1 (Before December 11): Static interactive Web and Phone prototype, bilingual field validation survey (40 students and 20 guardians), 7 slide pitch deck, and 3 minute demo video.
2. Round 2 Build Sprint (December 11 to December 20): Backend and deterministic AI logic using pyBKT mastery tracing, an adaptive daily planner, PostgreSQL with pgvector for NCTB textbook retrieval, SymPy code verification so numbers are never guessed, pre trained LLM only for friendly Bangla phrasing, and a Teacher Review option when confidence is low.
3. Market Rollout (Year 1 to Phase 2): Launch with 5 to 10 Dhaka coaching centres and free viral 3 minute Bangla checks, expand to all 8 divisional cities and 64 districts to reach 50,000 paying students and 400 centres (3 lakh total learners by Year 3, break even around Month 28), and expand in Phase 2 to Bondhu Kids (3.8 crore children ages 3 to 14, with 2.85 crore in smartphone homes) alongside Bondhu Org school dashboards.

---

## Primary Field Validation Summary (Dec 2026)

- **In-person survey (40 students & 20 guardians):** **70%** of students feel shy asking doubts in class, **73%** get stuck every week, **95%** would use a Bangla study app (63% definitely), **75%** of guardians would pay Tk 149+ a month, and only **25%** of guardians fully know their child's weak topics.

---

## What Is Included in This Repository

| File | Description |
|---|---|
| `index.html` (+ `styles.css`, `app.js`, `bondhu-hero.jpg`, `bondhu-logo.png`) | **Interactive Round 1 Static Web & Mobile Mockup** featuring the `"বন্ধু, বোঝে তোমাকে"` robot & student mascot splash intro, Midnight Navy, Academic & Sky Blue brand palette (plus Bondhu Gold, Progress Green, and Amber weak-topic highlights on clean ice-white surfaces), `বাংলা` / `English` UI toggle with **immutable per-chat, per-project & per-question language lock** (plus natural Banglish understanding), **General Subjects (`General Math`, `English`, `ICT`) alongside `Science` & `Business Studies`**, Camera Snap OCR mockup, clickable NCTB textbook & board-paper citations, `"Explain it my way"` adapter, Guided Hints Socratic replies, Creative Question (`সৃজনশীল / CQ`) practice, Smart Custom Mock Test (with fresh-number mistake re-test), unified live Predicted GPA, optional **Family Portal** (`1` shared subscription covering parent & child + `WhatsApp / SMS` summary), **Coaching B2B** portal (batch weakness heatmap + student-by-student weakness tracker & topic support filter), consumer plans (`Free ৳0`, `Private ৳99 → ৳149/mo`, `Family ৳199/mo` for 1 linked family account), and simulated **bKash / Nagad / Rocket** checkout. |
| `VALIDATION_SURVEY.md` | Bilingual Bangla + English questionnaire used for field validation with students and guardians. |
| `fonts/` + `fonts.css` | Self-hosted `Hind Siliguri` and `Plus Jakarta Sans` (SIL Open Font License 1.1) so all HTML screens work 100% offline. |
| `LICENSE` | **MIT License** permitting open evaluation while Team DaruChini retains 100% product & code ownership under AetherMIND Rule §7. |

---

## Planned Post-Dec 11 Tech & AI Architecture (Realistic 10-Day Build)

**Zero LLM trained from scratch.** During **December 11 to 20, 2026**, **Team DaruChini** will build a practical, verifiable pipeline focused on SSC General Subjects (`General Math`, `English`, `ICT`) alongside Physics & Accounting:

1. **Lightweight Knowledge Tracing (`pyBKT`, CPU):** Tracks mastery `P(L)` per question type (`angle of elevation`, `Ohm's law`, `accounting equation`, `ICT binary`, `English grammar`) in seconds on standard CPU hardware.
2. **Adaptive Daily Planner:** Ranks high-yield topics by `weakness × board marks weight × days left` into a prioritized daily `Study Plan`.
3. **Syllabus-Grounded Retrieval (`FastAPI + PostgreSQL + pgvector`):** Indexes NCTB textbook chunks and past board items by class, subject, and chapter so replies cite textbook pages.
4. **Deterministic Code Verification (`Python + SymPy`):** Verifies algebraic, physics, trigonometric, and accounting calculations in code so the AI cannot hallucinate numbers.
5. **Pre-Trained LLM (Bangla Phrasing Only) + Guardrail:** Used strictly to convert verified steps into friendly Bangla/Banglish; whenever retrieval confidence or code checks are uncertain, Bondhu says it is not sure and queues the question for a teacher reviewer.

---

## Privacy, Child Safety & Copyright Commitments

- **Bangladesh Personal Data Protection Act, 2026 (Act No. 63 of 2026, §9):** Under-18 learners require guardian phone verification and consent; private student doubts are never shared with coaching centres or parents (optional Family plan reports only study minutes, weekly topic progress, and predicted GPA). Mood/mental-health tracking is intentionally omitted.
- **Copyright Act 2023 (NCTB & Test Papers):** Free downloadable textbooks do not grant commercial redistribution rights. Round 1 uses hand-written static sample items; formal permission from NCTB and participating teachers/centres will be secured prior to commercial full-book indexing. As part of the Phase 2 / Year 2 roadmap, Bondhu will also author and upload its own original in-app guidebook (zero third-party guidebook copying), unlocked for users throughout their active subscription period.

---

## AI & Third-Party Tool Disclosure (AetherMIND Rule §7.2)

- **Round 1 Static Mockup:** Pure vanilla HTML5, CSS3, JavaScript, and inline SVGs (no backend, database, or external API calls).
- **Final-round build (Dec 2026):**
  - **Outside AI API:** Google Gemini API (`generativelanguage.googleapis.com`, model set in `backend/app/ai_config.py`, default `gemini-3.5-flash-lite`), optional and off unless `GEMINI_API_KEY` and `AI_LAYER=1` are set in `backend/.env`. It is used **only in the student chatbot**, under one rule: *AI reads and explains, the symbolic engine computes and verifies; AI never decides an answer.* It (1) rewrites a messy Bangla/Banglish/English question into one clean problem, which the student confirms on the "তোমার প্রশ্নটি আমি এভাবে বুঝেছি" card before the engine solves it, and (2) rewords the engine's verified steps in simple Bangla, shown only if every number matches the engine's, with an "AI helped · engine verified" label. A study-only safety guard (`backend/app/ai_guard.py`: rule pre-filter, strict system prompt and JSON topic classifier, output post-check, prompt-injection resistance, self-harm redirect to a helpline) refuses non-study questions in Bangla; refusals are not counted against the daily per-student limit, and student names, phone numbers and emails are removed before any text is sent. Teacher tools, photo reading and every answer or mark stay on Bondhu's own engine and local OCR.
  - **Local AI (optional):** Ollama running `qwen3:4b` on the same machine, used instead of Gemini when present.
  - **OCR:** Tesseract OCR (Bangla + English, Apache 2.0), the OCR built into Windows, and optionally `pix2tex` (MIT) for printed math, all running locally.
  - **Open-source backend libraries:** FastAPI, Uvicorn, SQLAlchemy, psycopg, SymPy, Pydantic, bcrypt, PyJWT, python-multipart, HTTPX, Pillow, pytest (see `backend/requirements*.txt`). SQLite locally, PostgreSQL optional.
  - **Linked outside resources:** YouTube (privacy-enhanced `youtube-nocookie.com` embeds) for related lesson videos, NIST Chemistry WebBook links in the reaction lab, and `wa.me` links for WhatsApp sharing. No user data is sent to them.
- **Fonts:** Self-hosted `Hind Siliguri` and `Plus Jakarta Sans` (SIL Open Font License 1.1) in `fonts/`.
- **Brand Hero Artwork & Logo (`bondhu-hero.jpg` / `bondhu-logo.png`):** Team DaruChini Robot & Student mascot illustration bundled offline for the static mockup.
- **Pitch Video B-Roll & Audio Credits:** All illustrative scenes generated with **Google Flow** are visibly labeled on screen (`AI-Generated Illustrative Scene, Google Flow`) and credited on the end card, alongside outro music credit **`"Bondhu"` by Topu** (`0:42` to `1:00`), in accordance with Rule §7.2.
- **Engineering & Prototyping Assistance:** All market research, field survey work, product architecture, and content verification were completed by **Team DaruChini**. AI tools (**Claude** and **Antigravity**) assisted with organizing notes and drafting the static mockup in Round 1. In the final-round build, **Claude Code** also helped write, test and review frontend and backend code under the team's direction; a team member reviewed, tested and committed every change. The math and science solvers are rule-based and answer only the question types they recognise; anything else gets an honest "I can't solve this yet" instead of a guess.

---

## License

Released under the open-source [MIT License](LICENSE). Team DaruChini retains 100% ownership of the product and code per AetherMIND 2026 Section 7.
