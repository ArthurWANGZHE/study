"""Local Python entry point. Learning data stays in browser IndexedDB."""
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request, Body
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from backend.bank import read_bank, replace_bank
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
app = FastAPI(title="AutoLab Local API", version="1.1.0")
BANK_FILE = ROOT / 'question_bank.json'

def load_questions():
    try:
        return read_bank(BANK_FILE)['questions']
    except (ValueError, OSError) as exc:
        raise HTTPException(422, f'question_bank.json 格式错误：{exc}') from exc

@app.get('/question_bank.json')
def editable_question_bank():
    return FileResponse(BANK_FILE, media_type='application/json', headers={'Cache-Control': 'no-store'})

@app.put('/api/question-bank')
def replace_question_bank(request:Request, payload:dict|list=Body(...)):
    origin=request.headers.get('origin')
    if origin and urlparse(origin).hostname not in ('localhost','127.0.0.1','::1'):
        raise HTTPException(403,'Only the local application may update the question bank')
    try:
        parsed=replace_bank(BANK_FILE,payload)
        return {'version':parsed['version'],'count':len(parsed['questions'])}
    except (ValueError,OSError) as exc:
        raise HTTPException(422,str(exc)) from exc

@app.get("/api/health")
def health():
    questions = load_questions()
    return {"status": "ok", "questions": len(questions), "chapters": len({q['chapterId'] for q in questions}), "storage": "browser-indexeddb"}

@app.get("/api/questions")
def questions(chapter: str | None = None, verified_only: bool = False):
    return [q for q in load_questions() if (not chapter or q["chapterId"] == chapter)
            and (not verified_only or q["verificationStatus"] == "verified")]

@app.get("/api/questions/{question_id}")
def question(question_id: str):
    for q in load_questions():
        if q["id"] == question_id:
            return q
    raise HTTPException(404, "Question not found")

DIST = ROOT / "dist"
if (DIST / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

@app.get("/{path:path}")
def index(path: str):
    if path.startswith("api/"):
        raise HTTPException(404, "API route not found")
    if not (DIST / "index.html").is_file():
        raise HTTPException(503, "Run npm install && npm run build first")
    return FileResponse(DIST / "index.html")
