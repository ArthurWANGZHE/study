# Current validation · independent learning documents · 2026-11-29

- Nine independent chapters06–14,124 sections; approximately60k characters including Markdown and references. Structure audit:0 errors. Complete index and current-source combined manual in docs/learning/.
- Author/source review plus cross-review for key protocol boundaries and assumptions. Thirty independent arithmetic/byte parsing vectors PASS; report learning-example-checks.json. This is teaching review, not independent expert or standards certification.
- TypeScript, ESLint,44 frontend tests and production build PASS. Two incomplete R03 staging preview tests intentionally skipped because question expansion was deferred to prioritize documents. Python13 tests PASS.
- Regression checks: headings/outline match, tables and code render, embedded HTML/unsafe links are not executed, teaching content precedes questions and does not expose answer explanations.
- Browser: all9 requested chapters render with correct title/outline; chapter14 anchor jumps to the worked download example; combined handbook download contains all9 chapters; follow-up practice opens ch14-001 in a56-question chapter queue. A final source-citation addition was subsequently included in the final build/manual; UI behavior was unchanged. Screenshot learning-documents.jpg.
- question_bank.json remains byte-identical to the895-record input, including145 user drafts. Current source hash and chapter source hashes are in learning-delivery.json. No R03 records have been merged.
- Existing catalog chunk-size advisory and Starlette/httpx deprecation remain non-failing. Logs:learning-frontend-check.log,learning-python-check.log. Content structure:learning-docs-quality.json.

Previous bank status correction validation is preserved in VALIDATION-status-fix.md; initial750-question release validation remains VALIDATION-v1.1.0.md.
