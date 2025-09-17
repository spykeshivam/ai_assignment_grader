# Assignment Grader

A simple AI-powered assignment grader using Streamlit for UI, FastAPI for backend, and OpenAI API for grading. Upload student and teacher answer sheets, get per-question grades and feedback.

## Features
- Upload answer sheets via Streamlit UI
- FastAPI backend for processing
- OpenAI API for grading and feedback
- Per-question grading

## Quick Start
1. Install dependencies: `pip install -r requirements.txt`
2. Run FastAPI backend: `uvicorn main:app --reload`
3. Run Streamlit UI: `streamlit run ui.py`

## Project Structure
- `main.py`: FastAPI backend
- `ui.py`: Streamlit UI
- `requirements.txt`: Python dependencies
- `.github/copilot-instructions.md`: Copilot instructions
