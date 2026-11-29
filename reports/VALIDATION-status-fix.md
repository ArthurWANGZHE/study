# Current validation · user-added status fix · 2026-11-28

-895 actual questions:750 verified and145 needs_review. Type counts:single750 / multiple74 / boolean71.
-145 source entries used the unverified alias. Original file backed up before a status-only correction; IDs, question text, choices, answers and other content preserved exactly.
-Browser/Python loaders now accept unverified as an alias for needs_review. It is not promoted to verified; formal exam filtering remains750 eligible questions.
-TypeScript, ESLint,40/40 Vitest tests,8/8 Python tests and production build PASS. Regression covers alias loading, practice eligibility, formal-exam exclusion and rejection of truly unknown statuses.
-Whole-bank and per-row validation PASS. No duplicate IDs, duplicate choices/answers, invalid related IDs, exact duplicate stems or similarity candidates >=0.88.
-Active audit:0 errors;20 non-blocking quality warnings (short explanations and difficulty distribution). This format check is not a comprehensive review of the145 new questions' technical facts.
-Production service restarted and /api/health returned895 questions/20 chapters. /api/questions/ch12-055 returned needs_review. /api/questions?verified_only=true returned750 records.
-Existing upstream TestClient deprecation and catalog-bundle size advisory remain non-failing warnings. Logs:frontend-check.log,python-check.log,bank-check.log.

Previous750-question release/browser verification is preserved in VALIDATION-v1.1.0.md.
