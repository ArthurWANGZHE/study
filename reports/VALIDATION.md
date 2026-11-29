# Current validation · GitHub Actions + Pages adaptation · 2026-11-29

- Local production build and static Pages build PASS. TypeScript, ESLint and49 frontend tests PASS;2 deferred R03 staging tests intentionally skipped. Python13 tests PASS. Bank audit0 errors; learning structure audit9 chapters/0 errors.
- Regression covers root/repository URL resolution, static write rejection before fetch, local PUT and backend error propagation, backup restoration UI, and the local maintenance UI.
- Project-path preview /autolab-check/:8 HTML-linked assets returned200, question_bank.json returned895 records and no frontend catalog error. Browser verified document reading, outline, combined handbook download, backup restore option and absence of server bank-import option. Download matches all9 current chapter sources.
- Root Pages build validated separately; assets, question bank and .nojekyll exist in dist-pages. Ordinary local build remains in dist; Python health remains available on8000. The owned preview server was stopped after checks.
- Workflow YAML parsed; official action refs verified, default-branch and PR guards checked, permissions scoped, artifact path dist-pages. CI runs ordinary build before Python API tests to provide their SPA fixture. Actual GitHub Actions execution/deployment awaits a GitHub repository with Pages enabled.
- Existing895-question source is byte-identical. Logs:pages-local-check.log, pages-build-check.log, pages-root-build-check.log, pages-python-check.log, pages-bank-check.log. Report:pages-validation.json. Screenshot:pages-settings.jpg.
- Existing catalog size advisory and upstream TestClient deprecation remain non-failing.

Previous teaching-document checks:VALIDATION-learning-docs.md. Prior question status fix:VALIDATION-status-fix.md.
