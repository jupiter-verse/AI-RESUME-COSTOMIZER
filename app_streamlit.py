import tempfile
from pathlib import Path
import streamlit as st
from core.parser import extract_resume_text
from core.gemini_engine import customize_resume
from core.exporter import markdown_to_docx

st.set_page_config(page_title="AI Resume Customizer", page_icon="📄", layout="wide")

st.title("📄 AI Resume Customizer (Gemini API)")
st.caption("Upload your standard resume, paste the target Job Description, and get an ATS-tailored resume.")

col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.subheader("1. Inputs")
    uploaded_file = st.file_uploader("Upload Standard Resume (PDF, DOCX, TXT)", type=["pdf", "docx", "txt"])
    tone = st.selectbox(
        "Writing Style / Tone",
        ["Professional & Impact-Driven", "Technical & Concise", "Executive & Strategic", "Startup & Growth-Focused"],
    )
    job_description = st.text_area("Paste Target Job Description", height=280, placeholder="Paste the full job posting here...")
    generate_btn = st.button("✨ Customize My Resume", type="primary", use_container_width=True)

with col2:
    st.subheader("2. Tailored Output")
    if generate_btn:
        if not uploaded_file or not job_description.strip():
            st.error("Please upload a resume and paste a job description first.")
        else:
            with st.spinner("Analyzing Job Description and tailoring your resume..."):
                try:
                    suffix = Path(uploaded_file.name).suffix
                    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_in:
                        tmp_in.write(uploaded_file.getvalue())
                        tmp_in_path = tmp_in.name

                    resume_text = extract_resume_text(tmp_in_path)
                    result = customize_resume(resume_text, job_description, tone)

                    # Export DOCX for download
                    tmp_out_path = tempfile.NamedTemporaryFile(delete=False, suffix=".docx").name
                    markdown_to_docx(result.tailored_resume_markdown, tmp_out_path)

                    # Score comparison metrics
                    m1, m2, m3 = st.columns(3)
                    m1.metric("Original ATS Fit", f"{result.ats_match_score_before}%")
                    delta = result.ats_match_score_after - result.ats_match_score_before
                    m2.metric("Tailored ATS Fit", f"{result.ats_match_score_after}%", f"+{delta}%")
                    m3.metric("Keywords Integrated", len(result.missing_keywords_added))

                    with open(tmp_out_path, "rb") as f:
                        st.download_button(
                            label="⬇️ Download Tailored Resume (.DOCX)",
                            data=f.read(),
                            file_name="Tailored_Resume.docx",
                            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                            use_container_width=True,
                        )

                    tab1, tab2, tab3 = st.tabs(["Tailored Resume", "What Changed & Keywords", "Recruiter Pitch"])
                    with tab1:
                        st.markdown(result.tailored_resume_markdown)
                    with tab2:
                        st.markdown("**Keywords Integrated:** " + ", ".join(f"`{kw}`" for kw in result.missing_keywords_added))
                        st.markdown("**Key Improvements:**")
                        for change in result.key_changes_summary:
                            st.markdown(f"- {change}")
                    with tab3:
                        st.info(result.cover_letter_snippet)

                except Exception as e:
                    st.error(f"Error: {e}")
    else:
        st.info("Your tailored resume, ATS score boost, and downloadable DOCX will appear here.")