# Automotive Electronics Learning & Assessment Platform

## Technical decisions
- Local-only delivery in the requested workspace. Python uses a new Anaconda environment `auto-electronics` (Python 3.12); FastAPI serves the production SPA, validates question files and exposes read-only catalog/health endpoints. React + TypeScript + Vite provides the browser UI. No accounts or paid APIs.
- Browser-local IndexedDB (Dexie) is the source of truth for attempts, review schedules, notes, favorites, exam sessions and imported catalog updates. JSON backup/restore and CSV/Markdown exports support portability.
- Chapter JSON files are independent of UI. Zod validation plus Python content audit. Only `verified` questions may enter formal exams; unverified platform-specific claims remain `needs_review`.
- First deliverable: >=500 original questions across all 20 chapters. The requested full-bank target is recorded separately; do not claim 3300 questions are finished. The chapter target table actually totals 3500, so both numbers are reported.
- Academic simulations explicitly identify their assumptions; no OEM-specific constants are represented as universal requirements.

## Execution
1. Foundation: environment, models, data architecture, navigation.
2. Core: filtering, answers/explanations, persistent notebook, timed exams, backups.
3. Content: independently author 25 questions per chapter; official references and QA.
4. Advanced: knowledge map, lessons, glossary, flashcards, 24 labs, analytics.
5. Verification: typecheck, lint, unit tests, data audit, build, browser review; document remaining gaps.

## Resumption
Read PROGRESS.md and QUESTION_BANK_STATUS.md; run `npm run check` and `python scripts/audit_bank.py` inside the Conda environment. Stable IDs must remain unchanged across edits.

## Second content batch and keyboard update · 2026-11-28
- Expand to 1000 real questions: add IDs 026–050 in every chapter, preserving the first 500. Prioritize previously uncovered foundations to improve the L1 balance; retain official sources, independent calculation checks and meaningful distractors.
- Practice: first Enter submits an objective answer; after a persisted correct answer, a fresh Enter advances. Wrong answers remain for review. Ignore held keys, IME composition and editing personal notes. At the end keep the explanation visible and show completion feedback.
- Keep filtered/random order; direct knowledge/glossary entry falls back to its chapter queue. Exams continue to withhold answers until submission.
- Make base authoring scripts merge stable IDs so rebuilding the original batch cannot erase later additions. Run unified audit, tests, build and browser QA before delivering.

## Latest user revision supersedes the earlier batch target
- Active questions are now limited to single/multiple/boolean. Deliver 750 checked objective questions; all previous other types remain archival only. Do not count archived 1000 mixed-format author records as live content.
- Sole maintained content source: question_bank.json. Frontend reads it at runtime without cache; Python serves it directly and normalizes it for API. Save + refresh applies manual additions/deletions without frontend rebuild.
- Provide a compact authoring adapter, three-type example file and Chinese maintenance guide. Optional UI import validates then atomically replaces the same file and keeps one previous copy.
- Imported browser catalog overlays no longer compete with the single file. Learning history, notes and old exam snapshots remain preserved.

## Objective engineering batch R03
- Start with the user's895 current records, including145 needs_review drafts; preserve every existing record and ID without editing them.
- Author240 new three-type questions in staging:20 each for chapters04/05/07/08/09/11/12/13/14/15/18/20. Focus on new L3/L4 engineering reasoning, not paraphrases or number-only variants.
- Use IDs chXX-r03-001…020 to avoid collisions with the user's numeric additions. Peer/source review and independent numerical checks precede append.
- Merge only new IDs with validation, concurrency checks and byte-exact backup. Runtime maintenance remains the single question_bank.json file.
- Run schema, duplicate/similarity/position audits, tests and production build; report actual counts and review statuses.

## Independent learning documents · current priority
- User redirected priority to knowledge before questions; deliver specific learning documents for chapters06–14 and connect them to Knowledge Learning.
- Write nine independent Markdown sources with concepts, field/state/module tables, worked examples, troubleshooting, self-check and primary references. Keep practice after reading.
- Preserve question_bank.json and all learning records. The unfinished R03 question batch remains deferred authoring work and is not counted as delivered.
- Provide a chapter outline, offline downloads, a combined manual and explicit availability for chapters outside this scope. Verify content, rendering, navigation and production build.

## GitHub Actions + Pages compatibility
- Add an explicit static build with repository/root/custom-domain base support; keep the Python/local build separate.
- Block server-side catalog replacement in static mode, retain browser backup/recovery and show accurate maintenance guidance.
- Default-branch CI validates frontend/backend/question bank/learning documents, builds dist-pages and deploys through official Pages actions. PRs validate only.
- Verify project subpath assets/catalog/documents/downloads and static settings, ordinary local compatibility, and record actual publishing status. Repository creation/push/Pages enablement require the user's GitHub destination; this task prepares files without claiming deployment.
