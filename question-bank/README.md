# Bondhu question source collection

Checked 12 December 2026. This is a partial, researched source catalog, not a complete imported question bank. Nothing was deployed.

Open `index.html` directly to filter source links. `sources.json` contains machine-readable metadata. Existing Bondhu questions are untouched.

## Current coverage

| Segment | Evidence | Remaining work |
|---|---|---|
| SSC Bangla Physics, Chemistry, General Math, Higher Math | 10 publisher PDF bundles, covering 2023–2025; 811 pages total | Download, verify each board/set, split papers, extract and review |
| HSC Bangla Higher Math | 119-page Newton PDF; first-paper contents list all nine general boards in 2021 and 2022 plus college tests | Audit second-paper sections and institute years |
| HSC English Physics, Chemistry, Higher Math papers 1 and 2 | Six Chorcha collection links | Registration/access, exact years, export availability and permission for reuse |
| SSC Bangla institute Physics and Chemistry | Satt Academy institute listings for 2026 | Original-paper verification and CQ completeness |
| Other HSC years/subjects | Cognify discovery archive | Verify each paper, language, source and completeness |
| SSC English; older years; remaining institute subjects | Not yet verified | Still missing |

General Math belongs under SSC; HSC Higher Math has separate papers. Board names to audit separately: Dhaka, Rajshahi, Cumilla, Jashore, Chattogram, Barishal, Sylhet, Dinajpur, Mymensingh. Do not assume every board existed or held every exam in every year. Madrasah and technical equivalents need a separate scope and source audit.

## Download and ingestion

Local network requests failed with DNS resolution errors during collection. No PDF is claimed as downloaded. Run `python download.py` when network access is available; the script records successes/failures in `download-status.json` and stores PDFs by level/subject/language/year. It validates PDF signatures and records SHA-256 hashes. It does not scrape login-only collections.

Before importing into Bondhu, preserve original PDFs, verify board/year/paper/version from the actual headers, split MCQ and CQ, retain diagrams and equations, and review answers. Several publisher PDFs use legacy Bangla fonts: raw extracted text is garbled and must not be inserted into quizzes. Use font conversion or OCR with human review. Public access does not establish a license for republishing publisher solutions.

Per-question fields should include: id, level, subject, paper, language, year, board or institute, exam_type, set, question_number, MCQ/CQ, chapter, topic, question, options, answer, explanation, source_url, source_page, source_sha256 and review_status. Keep missing data null, and translations separately labelled. Only reviewed questions should enter the existing practice bank.
