from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
import os
import json
import re
import google.generativeai as genai
from config import GEMINI_API_KEY

app = FastAPI()

# Configure Gemini
if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY not set in config.py or environment.")

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")  # free + fast model


def _safe_json_load(s: str):
    """Try strict JSON load, fallback to extracting the first {...} block."""
    try:
        return json.loads(s.strip())
    except json.JSONDecodeError:
        pass
    m = re.search(r"\{.*\}", s, flags=re.DOTALL)
    if m:
        try:
            return json.loads(m.group(0))
        except json.JSONDecodeError:
            return None
    return None


@app.post("/grade")
async def grade_assignment(
    student: UploadFile = File(...),
    teacher: UploadFile = File(...),
    rubric: UploadFile = File(...)
):
    # MVP: assume plain text uploads
    student_content = (await student.read()).decode(errors="ignore")
    teacher_content = (await teacher.read()).decode(errors="ignore")
    rubric_content = (await rubric.read()).decode(errors="ignore")

    prompt = f"""
You are an assignment grader. Grade the student's answers question-by-question
by comparing them to the teacher's reference answers and the grading rubric.

Important rules:
- Use the rubric criteria per question to decide marks.
- If the rubric specifies max marks per question, respect it. If not, assume max = 10.
- Be concise and specific in per-question feedback.
- Return ONLY a valid JSON object (no backticks, no prose).

Required JSON format:
{{
  "grades": [
    {{"question": "Q1", "marks": 7, "marks_max": 10, "feedback": "Correct method; minor slip."}},
    {{"question": "Q2", "marks": 5, "marks_max": 5, "feedback": "Meets all rubric criteria."}}
  ],
  "feedback": "Overall summary of strengths and weaknesses."
}}

--- STUDENT ANSWERS ---
{student_content}

--- TEACHER REFERENCE ANSWERS ---
{teacher_content}

--- GRADING RUBRIC ---
{rubric_content}
"""

    try:
        response = model.generate_content(prompt)
        ai_reply = response.text or ""

        result = _safe_json_load(ai_reply) or {"grades": [], "feedback": "Could not parse AI output."}

        grades = result.get("grades", [])
        if not isinstance(grades, list):
            grades = []
        feedback_text = result.get("feedback", "No feedback generated.")

        # Normalize grades
        normalised = []
        for i, g in enumerate(grades, start=1):
            q = g.get("question", f"Q{i}")
            marks = g.get("marks", 0)
            marks_max = g.get("marks_max", 10)
            fb = g.get("feedback", "")

            try:
                marks = float(marks)
            except Exception:
                marks = 0.0
            try:
                marks_max = float(marks_max)
            except Exception:
                marks_max = 10.0

            normalised.append({
                "question": str(q),
                "marks": marks,
                "marks_max": marks_max,
                "feedback": fb
            })

        return JSONResponse(content={"grades": normalised, "feedback": feedback_text})

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"grades": [], "feedback": f"Error: {str(e)}"}
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=9000, reload=True)
