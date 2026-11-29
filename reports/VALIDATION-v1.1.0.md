# Validation · v1.1.0 · 2026-11-28

Current scope follows the latest user request: only single choice, multiple choice and true/false. Authoritative source is question_bank.json, not the archived chapter files.

- Active bank: **750**, all20 chapters; single635 / multiple54 / boolean61. Stable original objective IDs and option meanings retained; prior non-objective history/snapshots remain compatible but are not active questions.
- TypeScript PASS, ESLint PASS, Vitest **39/39 PASS**, production build PASS. Full log: frontend-check.log.
- Python **7/7 PASS**. Includes compact schema, only-three-types, runtime file additions/deletions without frontend build, atomic replacement/backup, rejected malformed input and unrelated origin, catalog/detail/SPA and safe authoring merge. Full log: python-check.log.
- Active content audit: **0 errors, 0 high-similarity pairs** (threshold0.88), valid answers/options/reasons/chapter associations/reference formats. Five choice/boolean numerical examples independently recomputed. Report: question-bank-quality.json.
- Difficulty L1=328, L2=331, L3=78, L4=13, L5=0. Four warnings retain deviations from the original suggested distribution; no artificial difficulty inflation. Full target and independent expert review remain pending.
- Reference availability:96 unique URLs checked;92 reachable through HTTP or separately recorded official web-tool reads. Three ISO pages blocked automated access and an IEEE page timed out. No TLS checks disabled. Availability does not certify semantic correctness; author review limits are documented in README.
- One upstream Starlette TestClient/httpx deprecation warning remains. Vite reports the standalone question-data chunk at about1.21MB raw (268KB gzip) above its1.2MB advisory threshold; build and app behavior passed. UI and data are separate chunks.

## Browser verification

QA used localhost rather than the user's127.0.0.1 learning origin.

1. Dashboard showed750 questions; type selector contained exactly单选/多选/判断.
2. Ch01 correct answer: Enter submitted, correct feedback appeared, fresh Enter advanced from ch01-001 to ch01-002.
3. Wrong answer remained for review; editing an error-reason field did not trigger advancement (development check).
4. A one-question filtered queue stayed on its final explanation and showed completion rather than wrapping.
5. Settings previewed the actual750-question file; importing the identical file successfully wrote question_bank.json, kept question_bank.previous.json and retained learning records.
6. Browser console error log empty. Screenshot enter-next.jpg shows the enabled“下一题 · Enter”control and footer hint.

## Editable-file delivery

question_bank.example.json contains three valid, real format examples and is not counted in the live bank. 题库维护指南.md covers add/delete/edit, IDs/options, exact answer arrays, drafts/review, manual refresh, optional UI replacement, source-vs-history behavior and static-host deployment differences. The existing Conda auto-electronics environment remains in use.
