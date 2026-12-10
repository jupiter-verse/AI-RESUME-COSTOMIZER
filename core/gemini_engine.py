import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()


class TailoredResumeOutput(BaseModel):
    ats_match_score_before: int = Field(description="Estimated ATS match score (0-100) of the original resume.")
    ats_match_score_after: int = Field(description="Estimated ATS match score (0-100) of the customized resume.")
    missing_keywords_added: list[str] = Field(description="Key skills/terms from the JD naturally woven into the resume.")
    key_changes_summary: list[str] = Field(description="3-5 bullet points explaining the main edits made.")
    tailored_resume_markdown: str = Field(
        description="The complete, ready-to-use customized resume formatted cleanly in Markdown."
    )
    cover_letter_snippet: str = Field(
        description="A short, high-impact 3-sentence pitch tailored to the hiring manager."
    )


def customize_resume(resume_text: str, job_description: str, tone: str = "Professional & Impact-Driven") -> TailoredResumeOutput:
    """Uses Gemini API to customize a resume against a target job description."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not found. Please set it in your .env file.")

    client = genai.Client(api_key=api_key)

    system_instruction = (
        "You are an expert executive resume writer and ATS optimization specialist. "
        "Your task is to tailor the candidate's existing resume to match a target job description.\n\n"
        "STRICT RULES:\n"
        "1. NEVER fabricate employers, degrees, certifications, dates, or fake metrics.\n"
        "2. Reframe existing experience using strong action verbs and exact terminology from the Job Description.\n"
        "3. Reorder skills and bullet points so the most relevant qualifications appear first.\n"
        "4. Preserve all contact details, links, education, and employment dates accurately.\n"
        "5. Format the tailored resume cleanly using Markdown (# for Name, ## for Sections, - for bullet points)."
    )

    prompt = (
        f"Desired Tone: {tone}\n\n"
        f"--- ORIGINAL RESUME ---\n{resume_text}\n\n"
        f"--- TARGET JOB DESCRIPTION ---\n{job_description}"
    )

    response = client.models.generate_content(
        model="gemini-4-hydrogen",
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.3,
            response_mime_type="application/json",
            response_schema=TailoredResumeOutput,
        ),
    )

    return response.parsed