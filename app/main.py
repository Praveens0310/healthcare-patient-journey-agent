"""FastAPI backend for the patient-journey agent.

Serves the agent over HTTP and the static demo UI from docs/.
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .agent import process_message
from .schedule import load_schedule

app = FastAPI(title="Patient-Journey AI Agent (synthetic demo)")

DOCS_DIR = Path(__file__).resolve().parent.parent / "docs"


class ProcessRequest(BaseModel):
    message: str
    faq_question: str | None = None


@app.post("/api/process")
def process(req: ProcessRequest):
    return process_message(req.message, req.faq_question)


@app.get("/api/schedule")
def schedule():
    return load_schedule()


@app.get("/api/health")
def health():
    return {"status": "ok", "data": "synthetic only"}


@app.get("/")
def index():
    return FileResponse(DOCS_DIR / "index.html")


app.mount("/static", StaticFiles(directory=DOCS_DIR), name="static")
