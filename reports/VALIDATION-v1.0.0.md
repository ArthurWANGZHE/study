# Delivery verification · 2026-11-28

- Environment: Anaconda `auto-electronics`, Python 3.12; Node 24.16.0. Installed versions captured in package-lock.json and requirements-lock.txt.
- `npm run check`: TypeScript PASS; ESLint PASS; Vitest **27/27 PASS**; Vite production build PASS. Full output: frontend-check.log. Chapter data split into 20 independent chunks; Mermaid lazy-loaded. No oversized-chunk build warning in final build.
- `python -m pytest backend -q`: **2/2 PASS**. API health/catalog/chapter/verification filtering/detail/404 and production SPA checked. One upstream Starlette warning reports its httpx TestClient adapter is deprecated; no test failure or runtime error.
- `python scripts/audit_bank.py`: **500 actual questions**, **20 chapters × 25**, **12 types**, 0 duplicate IDs/stems, 0 high-similarity pairs at 0.88, 0 invalid answers/option explanations/chapter associations/reference URL formats. Related IDs validated through Vitest.
- Independent calculations: scripts/verify_calculations_01_07.py (21), scripts/verify_calculations_08_14.py (14), scripts/verify_calculations_15_20.py (11): **46/46 PASS**. Additional DLC, signed bytes, DTC and debounce vectors passed. Automated correctness does not replace semantic engineering review.
- Correct-position distribution of single choice: A 57 / B 51 / C 47 / D 47. Difficulty: L1 53 / L2 157 / L3 169 / L4 110 / L5 11. Retained warning: L1 proportion is >10 percentage points below the suggested 30%.

## Browser QA

Test records isolated at `localhost:8000`; delivered `127.0.0.1:8000` has no artificial attempt history.

- Desktop: rendered all 500-question catalog, selected CAN chapter (25 questions), opened real question, submitted wrong answer, checked full explanation, favorite and wrong reason, refreshed and verified saved wrong notebook.
- Exams: generated custom exam, answered and refreshed, observed answer and original countdown restored, submitted and checked actual domain/difficulty report; retested automatic transition to report.
- Learning: actual terms, independent explanations, references and Mermaid study diagram rendered.
- Labs: DLC=9 correctly shows FD=12 bytes versus Classical=8; output table rendered.
- Responsive: 390×844 viewport, mobile lab layout inspected, page width does not exceed viewport; temporary viewport override reset after QA.
- Theme and delivery screenshots recorded with desktop/mobile views. See dashboard.jpg and mobile-lab.jpg.
- Dark theme visually checked; browser console error log empty. Final user-facing browser tab opened on the clean 127.0.0.1 origin.
- Final background launcher smoke test PASS: Python Uvicorn started hidden, /api/health returned status=ok, 500 questions, 20 chapters. PowerShell scripts encoded UTF-8 with BOM for Windows PowerShell 5.1 compatibility. Temporary QA server stopped before launching the retained local service.

## Limits of verification

`verified` means author-checked public official/manufacturer sources or explicitly stated educational assumptions, not standards-body or independent expert certification. Link format checked for every question, URL reachability sampled by authors (all 21 distinct ch08–14 reference URLs returned HTTP 200). Paid ISO full text was not obtained. The remaining question targets, content breadth and simulator limitations are explicitly documented in README and QUESTION_BANK_STATUS.md.
