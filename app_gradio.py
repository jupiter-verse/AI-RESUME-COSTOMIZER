import tempfile
import gradio as gr
from core.parser import extract_resume_text
from core.gemini_engine import customize_resume
from core.exporter import markdown_to_docx


def process_resume(file_obj, job_description: str, tone: str):
    if file_obj is None or not job_description.strip():
        raise gr.Error("Please upload a resume file and paste a job description.")

    resume_text = extract_resume_text(file_obj.name)
    result = customize_resume(resume_text, job_description, tone)

    # Generate downloadable DOCX
    out_docx = tempfile.NamedTemporaryFile(delete=False, suffix=".docx").name
    markdown_to_docx(result.tailored_resume_markdown, out_docx)

    delta = result.ats_match_score_after - result.ats_match_score_before
    score_report = (
        f"### ATS Match Score: {result.ats_match_score_before}% → **{result.ats_match_score_after}%** (+{delta}%)\n\n"
        f"**Keywords Integrated:** {', '.join(result.missing_keywords_added)}\n\n"
        f"**Key Improvements:**\n" + "\n".join(f"- {c}" for c in result.key_changes_summary)
    )

    return result.tailored_resume_markdown, score_report, result.cover_letter_snippet, out_docx


with gr.Blocks(title="AI Resume Customizer", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 📄 AI Resume Customizer (Gemini API)")
    gr.Markdown("Upload your resume and target Job Description to generate an ATS-optimized resume and DOCX download.")

    with gr.Row():
        with gr.Column(scale=1):
            resume_input = gr.File(label="Upload Standard Resume (PDF, DOCX, TXT)", file_types=[".pdf", ".docx", ".txt"])
            tone_input = gr.Dropdown(
                choices=["Professional & Impact-Driven", "Technical & Concise", "Executive & Strategic", "Startup & Growth-Focused"],
                value="Professional & Impact-Driven",
                label="Writing Tone",
            )
            jd_input = gr.Textbox(label="Target Job Description", lines=12, placeholder="Paste the full job description here...")
            submit_btn = gr.Button("✨ Customize Resume", variant="primary")

        with gr.Column(scale=1):
            download_output = gr.File(label="⬇️ Download Tailored Resume (.DOCX)")
            with gr.Tabs():
                with gr.Tab("Tailored Resume"):
                    resume_output = gr.Markdown()
                with gr.Tab("ATS Analysis & Changes"):
                    analysis_output = gr.Markdown()
                with gr.Tab("Short Recruiter Pitch"):
                    pitch_output = gr.Textbox(label="Cover Letter / LinkedIn Message", lines=5)

    submit_btn.click(
        fn=process_resume,
        inputs=[resume_input, jd_input, tone_input],
        outputs=[resume_output, analysis_output, pitch_output, download_output],
    )

if __name__ == "__main__":
    # share=True creates a public https://xxxx.gradio.live URL printed in your terminal
    demo.launch(share=True)