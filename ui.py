import streamlit as st
import requests

st.set_page_config(page_title="AI Assignment Grader", page_icon="📘")

st.title("📘 AI Assignment Grader (Gemini Edition)")

st.write("Upload plain text files:")
student_file = st.file_uploader("Student's Answer Sheet (.txt)", type=["txt"])
teacher_file = st.file_uploader("Teacher's Answer Sheet (.txt)", type=["txt"])
rubric_file  = st.file_uploader("Grading Rubric (.txt)", type=["txt"])

# Updated backend URL (FastAPI on port 9000)
backend_url = "http://localhost:9000/grade"

if st.button("Grade Assignment"):
    if student_file and teacher_file and rubric_file:
        files = {
            "student": (student_file.name, student_file, "text/plain"),
            "teacher": (teacher_file.name, teacher_file, "text/plain"),
            "rubric":  (rubric_file.name, rubric_file, "text/plain")
        }
        try:
            resp = requests.post(backend_url, files=files, timeout=120)
            if not resp.ok:
                st.error(f"❌ Backend error: {resp.status_code} {resp.text}")
            else:
                result = resp.json()
                grades = result.get("grades", [])
                overall = result.get("feedback", "")

                st.success("✅ Grading Complete!")

                if grades:
                    st.subheader("Per-Question Grades")
                    total_scored = 0.0
                    total_max = 0.0
                    for g in grades:
                        q = g.get("question", "")
                        marks = g.get("marks", 0)
                        marks_max = g.get("marks_max", 10)
                        fb = g.get("feedback", "")

                        try:
                            total_scored += float(marks)
                            total_max += float(marks_max)
                        except Exception:
                            pass

                        st.markdown(f"**{q}**")
                        st.write(f"- Marks: {marks} / {marks_max}")
                        st.write(f"- Feedback: {fb}")
                        st.markdown("---")

                    if total_max > 0:
                        st.subheader("Total")
                        st.write(f"**{total_scored} / {total_max}**")
                else:
                    st.info("No per-question grades returned.")

                st.subheader("Overall Feedback")
                st.write(overall)
        except Exception as e:
            st.error(f"Request failed: {e}")
    else:
        st.warning("⚠️ Please upload the Student sheet, Teacher sheet, and the Grading Rubric.")
