import os
import re
import time
from collections import defaultdict, deque
from pathlib import Path

from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

import ai
import demo
import exams
import pay
import rules
import scoring

app = FastAPI(title="PriorKey by Quantum Pillar", docs_url=None, redoc_url=None, openapi_url=None)
WEB = Path(__file__).parent / "web"
MAX_TOTAL = 4 * 1024 * 1024
HITS = defaultdict(deque)   # best-effort limit: resets when the server restarts

HEADERS = {
    "Content-Security-Policy": (
        "default-src 'self'; script-src 'self' https://checkout.razorpay.com; "
        "style-src 'self' 'unsafe-inline'; img-src 'self' data: https://*.razorpay.com; "
        "connect-src 'self' https://*.razorpay.com; "
        "frame-src https://api.razorpay.com https://checkout.razorpay.com; "
        "object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"),
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "Strict-Transport-Security": "max-age=31536000",
}


@app.middleware("http")
async def secure(request: Request, call_next):
    length = request.headers.get("content-length", "0")
    if length.isdigit() and int(length) > MAX_TOTAL + 200_000:
        response = JSONResponse({"detail": "Files are too big. Keep the total under 4 MB."}, 413)
    else:
        response = await call_next(request)
    response.headers.update(HEADERS)
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


def limit(request: Request):
    who = request.headers.get("x-forwarded-for", "").split(",")[0].strip() or (request.client.host if request.client else "?")
    q, now = HITS[(who, request.url.path)], time.time()
    while q and now - q[0] > 600:
        q.popleft()
    if len(q) >= 10:
        raise HTTPException(429, "Too many tries. Please wait 10 minutes.")
    q.append(now)


def paid(x_pass: str = Header("")):
    if pay.enabled() and not pay.read_pass(x_pass):
        raise HTTPException(402, "You need an active Rs 29 pass.")


def gemini(x_gemini_key: str = Header(""), x_model: str = Header("")):
    if not re.fullmatch(r"[A-Za-z0-9_.\-]{20,200}", x_gemini_key):
        raise HTTPException(400, "Add your Gemini API key first.")
    model = x_model or ai.DEFAULT_MODEL
    if not re.fullmatch(r"gemini-[a-z0-9.\-]{1,50}", model):
        raise HTTPException(400, "That model name is not valid.")
    return x_gemini_key, model


def read_pdfs(groups):
    files, total = [], 0
    for label, uploads in groups:
        for u in uploads:
            data = u.file.read(MAX_TOTAL + 1)
            total += len(data)
            if total > MAX_TOTAL:
                raise HTTPException(413, "Files are too big. Keep the total under 4 MB.")
            if not data.startswith(b"%PDF"):
                raise HTTPException(400, "Every file must be a PDF.")
            files.append((label, u.filename, data))
    return files


def run_ai(fn, *args):
    try:
        try:
            return fn(*args)
        except Exception as error:
            # If the chosen model is busy, limited or unavailable, try the lighter one once.
            if getattr(error, "code", None) not in (404, 429, 500, 503, 504) or args[-1] == ai.BACKUP_MODEL:
                raise
            print("Switching to backup model. First error code:", error.code)
            return fn(*args[:-1], ai.BACKUP_MODEL)
    except Exception as error:
        code = getattr(error, "code", None)
        print("AI error:", type(error).__name__, code)   # never log the message: it may hold private data
        message = {
            400: "Google rejected the request. Check your API key and files.",
            401: "Your API key was not accepted.",
            403: "Your API key is not allowed to do this.",
            404: "This model is not available to your key. Choose the default model.",
            429: "Your Gemini limit is used up. Wait, or check your limits in Google AI Studio.",
        }.get(code, "The AI could not finish. Wait a minute and try again, or use smaller files.")
        raise HTTPException(502, message)


def page(name):
    return FileResponse(WEB / name)


@app.get("/")
def home():
    return page("index.html")


@app.get("/privacy")
def privacy():
    return page("privacy.html")


@app.get("/terms")
def terms():
    return page("terms.html")


@app.get("/style.css")
def css():
    return page("style.css")


@app.get("/app.js")
def js():
    return page("app.js")


@app.get("/api/status")
def status(x_pass: str = Header("")):
    on = pay.enabled()
    expires = pay.read_pass(x_pass) if on else None
    return {"payments": on, "paid": bool(expires), "expires": expires, "support": os.getenv("SUPPORT_EMAIL", "")}


@app.get("/api/sample")
def sample():
    return {"sample": True, "topics": rules.rank_topics(demo.QUESTIONS), **demo.SHEET}


@app.get("/api/exams")
def exam_profiles():
    return {"profiles": exams.list_profiles()}


@app.get("/api/exams/{profile_id}")
def exam_profile(profile_id: str):
    profile = exams.get_profile(profile_id)
    if profile is None:
        raise HTTPException(404, "That exam profile is not in the catalogue.")
    return profile


class ScoreSubmission(BaseModel):
    component_id: str
    correct: int
    incorrect: int
    unanswered: int


@app.post("/api/exams/{profile_id}/score")
def score_exam(profile_id: str, submission: ScoreSubmission):
    profile = exams.get_profile(profile_id)
    if profile is None:
        raise HTTPException(404, "That exam profile is not in the catalogue.")
    component = next((item for item in profile["components"] if item["id"] == submission.component_id), None)
    if component is None or component.get("kind") != "objective" or "correct_marks" not in component:
        raise HTTPException(409, "This paper has no verified automatic scoring rule in PriorKey.")
    try:
        result = scoring.score_objective(
            correct=submission.correct,
            incorrect=submission.incorrect,
            unanswered=submission.unanswered,
            question_count=component["question_count"],
            correct_marks=component["correct_marks"],
            incorrect_penalty=component["incorrect_penalty"],
        )
    except scoring.ScoringError as error:
        raise HTTPException(422, str(error)) from error
    result.update({"profile_id": profile_id, "component_id": component["id"], "component_name": component["name"]})
    if component.get("qualifying"):
        result["qualifying_marks"] = component["qualifying_marks"]
        result["meets_qualifying_marks"] = result["raw_score"] >= component["qualifying_marks"]
    return result


def need_payments():
    if not pay.enabled():
        raise HTTPException(400, "Payments are not switched on.")


@app.post("/api/order", dependencies=[Depends(need_payments), Depends(limit)])
def order():
    return pay.new_order()


@app.post("/api/verify", dependencies=[Depends(need_payments), Depends(limit)])
def verify(razorpay_order_id: str = Form(...), razorpay_payment_id: str = Form(...), razorpay_signature: str = Form(...)):
    return pay.verify(razorpay_order_id, razorpay_payment_id, razorpay_signature)


@app.post("/api/restore", dependencies=[Depends(need_payments), Depends(limit)])
def restore(payment_id: str = Form(...), contact: str = Form(...)):
    return pay.restore(payment_id, contact)


@app.post("/api/analyse", dependencies=[Depends(limit), Depends(paid)])
def analyse(
    papers: list[UploadFile] = File(...),
    syllabus: list[UploadFile] = File(...),
    notes: list[UploadFile] = File(default=[]),
    mode: str = Form("full"),
    language: str = Form("English"),
    exam_profile: str = Form("general"),
    exam_context: str = Form(""),
    ai_key: tuple = Depends(gemini),
):
    language = language if language in ("English", "Hindi", "Hinglish") else "English"
    profile = exams.get_profile(exam_profile)
    if profile is None:
        raise HTTPException(422, "Choose an exam profile from the catalogue.")
    if profile.get("context_label") and not exam_context.strip():
        raise HTTPException(422, f"Add {profile['context_label'].lower()} before using this profile.")
    if len(exam_context) > 300:
        raise HTTPException(422, "Exam context must be 300 characters or fewer.")
    files = read_pdfs([("PAST PAPER", papers), ("SYLLABUS AND PATTERN", syllabus), ("NOTES", notes)])
    indexed_papers, paper_sources = rules.index_past_papers(files)
    if not indexed_papers:
        raise HTTPException(422, "Upload at least one past paper PDF.")
    questions = run_ai(ai.extract_questions, indexed_papers, exam_profile, exam_context, *ai_key)
    if not questions:
        raise HTTPException(422, "No questions could be read from the old papers.")
    ranked = rules.rank_topics(questions, paper_sources)
    if not ranked:
        raise HTTPException(422, "No topic evidence could be tied to the uploaded questions.")
    sheet = run_ai(ai.make_sheet, files, ranked, mode, language, exam_profile, exam_context, *ai_key)
    return {"sample": False, "exam_profile": exam_profile, "topics": ranked, **sheet}


@app.post("/api/test", dependencies=[Depends(limit), Depends(paid)])
def test_accuracy(hidden: UploadFile = File(...), questions: str = Form(...), ai_key: tuple = Depends(gemini)):
    if len(questions) > 20000:
        raise HTTPException(400, "Too many questions.")
    matches = run_ai(ai.check_paper, questions, read_pdfs([("HIDDEN PAPER", [hidden])]), *ai_key)
    total = sum(max(m["marks"], 0) for m in matches)
    if total:
        got, unit = sum(max(m["marks"], 0) for m in matches if m["covered"]), "marks"
    else:
        total, got, unit = len(matches), sum(m["covered"] for m in matches), "questions"
    return {"percent": round(100 * got / total) if total else 0, "got": got, "total": total,
            "unit": unit, "matches": matches}
