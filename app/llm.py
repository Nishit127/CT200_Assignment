import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel(
    "gemini-1.5-flash"
)


def generate_test_cases(text):

    prompt = f"""
You are a Medical Device QA Engineer.

Generate exactly FIVE QA Test Cases.

Each test case must contain:

Title:
Steps:
Expected Result:

Document:

{text}

Return plain text.
"""

    response = model.generate_content(prompt)

    return response.text