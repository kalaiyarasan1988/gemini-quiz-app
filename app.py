import os
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass

from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename

from pypdf import PdfReader
from dotenv import load_dotenv

# --- Gemini SDK (GA) ---
# Docs: https://ai.google.dev/api/generate-content  | Python reference: https://googleapis.github.io/python-genai/
from google import genai
from google.genai import types

# ------------ Config ------------
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
assert GEMINI_API_KEY, "Set GEMINI_API_KEY in .env"

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

app = Flask(__name__)
app.secret_key = os.urandom(16)  # session for quiz state

# Initialize Gemini client (Developer API backend by default)
client = genai.Client(api_key=GEMINI_API_KEY)

# ------------ Data types ------------
@dataclass
class MCQ:
    question: str
    options: List[str]
    answer: str          # exact option text (not index)
    explanation: str     # short explanation

# JSON schema for controlled output (JSON Mode)
QuizSchema = list[dict]  # we'll validate shape lightly at runtime

def read_pdf_text(path: Path, max_chars: int = 15000) -> str:
    """Extract plain text from PDF with pypdf (simple & dependency-light)."""
    reader = PdfReader(str(path))
    chunks = []
    for page in reader.pages:
        try:
            t = page.extract_text() or ""
        except Exception:
            t = ""
        if not t:
            continue
        chunks.append(t)
        if sum(len(c) for c in chunks) > max_chars:
            break
    text = "\n".join(chunks)
    # Light cleanup
    return " ".join(text.split())

def build_prompt(topic: str | None, source_text: str | None, level: str, num_q: int) -> str:
    context = source_text if source_text else f"Topic: {topic}"
    return f"""
You are a careful quiz-setter. Create {num_q} multiple-choice questions at {level} level.

Use ONLY the given context. Do not invent facts. Avoid ambiguity. Ensure exactly one correct option.

Context:
\"\"\"{context}\"\"\"
"""

def generate_quiz(contents_text: str, num_q: int = 5, level: str = "beginner") -> List[MCQ]:
    """
    Calls Gemini with JSON Mode for deterministic MCQ structure.
    """
    # Define response schema for JSON Mode
    # See: JSON Mode in SDK (response_mime_type + response_schema)
    # https://ai.google.dev/api/generate-content#json-mode
    schema = types.Schema(
        type=types.Type.ARRAY,
        items=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "question": types.Schema(type=types.Type.STRING),
                "options": types.Schema(type=types.Type.ARRAY, items=types.Schema(type=types.Type.STRING)),
                "answer": types.Schema(type=types.Type.STRING),
                "explanation": types.Schema(type=types.Type.STRING),
            },
            required=["question", "options", "answer", "explanation"],
        ),
    )

    prompt = f"""
Create {num_q} MCQs from the context below.
Rules:
- Exactly 4 options per question.
- 'answer' must equal one of the 'options' verbatim.
- Keep explanations short (<= 2 lines), grounded in the context.

Context:
\"\"\"{contents_text}\"\"\"
"""

    result = client.models.generate_content(
        model="gemini-2.0-flash",  # fast & cost-effective for this task
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=schema
        ),
    )
    # result.text will be JSON because of JSON Mode
    import json
    try:
        data = json.loads(result.text)
    except json.JSONDecodeError:
        # Fallback: try to sanitize stray code fences
        cleaned = result.text.strip().strip("```").strip()
        data = json.loads(cleaned)

    quiz: List[MCQ] = []
    for item in data:
        # minimal runtime checks
        q = item.get("question", "").strip()
        opts = item.get("options", [])[:4]
        ans = item.get("answer", "").strip()
        exp = item.get("explanation", "").strip()
        if not q or len(opts) != 4 or ans not in opts:
            # skip malformed
            continue
        quiz.append(MCQ(q, opts, ans, exp))

    if not quiz:
        raise RuntimeError("Gemini returned no valid questions. Try again or change input.")
    return quiz

# ------------ Routes ------------
@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/generate", methods=["POST"])
def generate():
    mode = request.form.get("mode", "topic")
    num_q = int(request.form.get("num_q", 5))
    level = request.form.get("level", "beginner")

    source_text = None
    topic = None

    if mode == "topic":
        topic = (request.form.get("topic") or "").strip()
        if not topic:
            flash("Please enter a topic.")
            return redirect(url_for("index"))
        prompt_text = build_prompt(topic, None, level, num_q)
        contents_text = prompt_text

    elif mode == "pdf":
        file = request.files.get("pdf")
        if not file or not file.filename.lower().endswith(".pdf"):
            flash("Please upload a .pdf file.")
            return redirect(url_for("index"))

        filename = secure_filename(file.filename)
        path = UPLOAD_DIR / filename
        file.save(path)
        extracted = read_pdf_text(path)
        if not extracted:
            flash("Could not extract text from the uploaded PDF.")
            return redirect(url_for("index"))

        contents_text = build_prompt(None, extracted, level, num_q)
    else:
        flash("Unknown mode.")
        return redirect(url_for("index"))

    try:
        quiz = generate_quiz(contents_text, num_q=num_q, level=level)
    except Exception as e:
        flash(f"Quiz generation failed: {e}")
        return redirect(url_for("index"))

    # Persist quiz in session for grading
    session["quiz"] = [q.__dict__ for q in quiz]
    return render_template("quiz.html", quiz=quiz)

@app.route("/grade", methods=["POST"])
def grade():
    stored = session.get("quiz", [])
    # Map q index -> correct answer
    answers = [q["answer"] for q in stored]
    user = []
    score = 0
    for i in range(len(answers)):
        sel = request.form.get(f"q{i}")
        user.append(sel)
        if sel == answers[i]:
            score += 1
    return render_template("quiz.html", quiz=stored, user=user, score=score, done=True)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
