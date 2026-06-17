from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import uuid

from database import Database, init_db
from analyzers.python_analyzer import PythonAnalyzer
from analyzers.java_analyzer import JavaAnalyzer
from analyzers.c_analyzer import CAnalyzer

app = FastAPI(title="CodeCheckr API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

LANGUAGE_MAP = {
    ".py":   ("python", PythonAnalyzer),
    ".java": ("java",   JavaAnalyzer),
    ".c":    ("c",      CAnalyzer),
}


@app.on_event("startup")
def startup():
    init_db()


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    name = file.filename or ""
    ext = ("." + name.rsplit(".", 1)[-1].lower()) if "." in name else ""

    if ext not in LANGUAGE_MAP:
        raise HTTPException(400, f"Unsupported file type '{ext}'. Accepted: .py, .java, .c")

    language, AnalyzerClass = LANGUAGE_MAP[ext]
    raw = await file.read()

    try:
        code = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(400, "File must be UTF-8 encoded text")

    if len(code) > 100_000:
        raise HTTPException(400, "File too large (max 100 KB)")

    result = AnalyzerClass().analyze(code)

    report = {
        "id":          str(uuid.uuid4()),
        "filename":    name,
        "language":    language,
        "uploaded_at": datetime.utcnow().isoformat(),
        **result,
    }

    Database().save_report(report)
    return report


@app.get("/reports")
def get_reports():
    return Database().get_all_reports()


@app.get("/reports/{report_id}")
def get_report(report_id: str):
    report = Database().get_report(report_id)
    if not report:
        raise HTTPException(404, "Report not found")
    return report


@app.delete("/reports/{report_id}")
def delete_report(report_id: str):
    db = Database()
    if not db.get_report(report_id):
        raise HTTPException(404, "Report not found")
    db.delete_report(report_id)
    return {"message": "deleted"}
