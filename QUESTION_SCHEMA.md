# Current editable question schema · v1.1.0

Authoritative file: `question_bank.json`, with `{ "version": "1.1.0", "questions": [...] }`.

Only `single`, `multiple`, `boolean` are accepted in this file. Required author fields: id, chapterId (ch01–ch20), type, difficulty (1–5), question, options (except default true/false choices), answers (array), explanation, optionExplanations for every choice. Optional title, knowledgePoints, references, verificationStatus and advanced teaching material fields.

`options` can be a convenient ID-to-text object or legacy `{id,text}[]`. `answers` aliases the internal correctAnswers field. Boolean defaults to A=正确/B=错误 when options is omitted. Single/boolean require one correct ID; multiple requires at least two distinct IDs. Drafts default to needs_review; verified entries require real reference URLs. Zod and backend validation reject invalid entries before imports replace the source.

The authoring alias `unverified` is accepted and normalized to `needs_review` by both the browser and Python loader. It never gains verified status or eligibility for formal exams.

Additional metadata defaults are added by normalization; related IDs absent from the current file are pruned so deleting one question is self-contained. File edits do not delete user learning records. Full author guidance and valid examples are in 题库维护指南.md and question_bank.example.json.

Internal legacy Question and backup schema still recognize historical types solely to preserve old exam snapshots/backups; they cannot enter the active catalog, new imports or new exams. Historical chapter JSON is not an active data source.
