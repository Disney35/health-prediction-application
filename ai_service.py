import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel(
    "gemini-2.5-flash"
)

def generate_health_prediction(
        glucose,
        haemoglobin,
        cholesterol):

    prompt = f"""
You are a healthcare assistant.

Patient Blood Test Results:

Glucose: {glucose}
Haemoglobin: {haemoglobin}
Cholesterol: {cholesterol}

Return the response exactly in this format:

Risks:
[write risks]

Explanation:
[write explanation]

Recommendation:
[write recommendation]

Rules:
- Keep response under 60 words.
- Plain text only.
- Each section must start on a new line.
- Do not combine sections into one paragraph.
- Do not use markdown.
- Do not use bullets.
- Do not use special symbols.
"""
    try:

        response = model.generate_content(
            prompt
        )

        return response.text.strip()

    except Exception as e:

        return f"Prediction Error: {str(e)}"