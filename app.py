import streamlit as st

from analyzer import analyze_resume, extract_text_from_pdf


st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")

st.title("AI Resume Analyzer")
st.caption("Upload a resume PDF, run NLP analysis, get improvements, and score ATS readiness.")

uploaded_pdf = st.file_uploader("Upload Resume (PDF)", type=["pdf"])
target_job_description = st.text_area(
    "Target Job Description (Optional)",
    placeholder="Paste the job description to compare keyword alignment...",
    height=200,
)

analyze_clicked = st.button("Analyze Resume", type="primary")

if analyze_clicked:
    if not uploaded_pdf:
        st.error("Please upload a PDF resume.")
    else:
        with st.spinner("Extracting text and analyzing resume..."):
            try:
                resume_text = extract_text_from_pdf(uploaded_pdf)
                if not resume_text.strip():
                    st.error("No readable text found in the PDF. Try another file.")
                    st.stop()

                report = analyze_resume(resume_text, target_job_description)
            except Exception as exc:
                st.error(f"Failed to process resume: {exc}")
                st.stop()

        st.success("Analysis complete.")

        score = report["score"]
        st.subheader("Resume Score")
        st.metric("Overall Score", f"{score}/100")
        st.progress(score / 100)

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Words", report["signals"]["word_count"])
        with col2:
            st.metric("Detected Skills", len(report["skills_found"]))
        with col3:
            st.metric("Bullets", report["signals"]["bullet_line_count"])
        with col4:
            if target_job_description.strip():
                st.metric("Keyword Match", f"{report['keyword_overlap_pct']}%")
            else:
                st.metric("Action Verbs", report["signals"]["action_verb_count"])

        st.subheader("Score Breakdown")
        breakdown = report["score_breakdown"]
        st.write(
            {
                "Contact": f"{breakdown['contact']}/10",
                "Sections": f"{breakdown['sections']}/25",
                "Skills": f"{breakdown['skills']}/25",
                "Keywords": f"{breakdown['keywords']}/20",
                "Formatting": f"{breakdown['formatting']}/20",
            }
        )

        st.subheader("Sections Found")
        st.write({k.title(): ("Yes" if v else "No") for k, v in report["sections_found"].items()})

        st.subheader("Skills Found")
        if report["skills_found"]:
            st.write(", ".join(report["skills_found"]))
        else:
            st.info("No cataloged skills were detected.")

        if target_job_description.strip():
            st.subheader("Keyword Alignment")
            st.write("Matched Keywords:")
            if report["matched_keywords"]:
                st.write(", ".join(report["matched_keywords"]))
            else:
                st.write("No target keywords matched.")

            st.write("Missing Keywords:")
            if report["missing_keywords"]:
                st.write(", ".join(report["missing_keywords"]))
            else:
                st.write("No major keywords missing.")

        st.subheader("Suggested Improvements")
        for idx, suggestion in enumerate(report["suggestions"], start=1):
            st.write(f"{idx}. {suggestion}")

        with st.expander("Extracted Resume Text"):
            st.text_area("Extracted text", resume_text, height=350)
