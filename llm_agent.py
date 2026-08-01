import os
import json

from dotenv import load_dotenv
from groq import Groq

from prompts import SYSTEM_PROMPT


load_dotenv()


def generate_ai_insights(dataset_profile):
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY was not found in the .env file."
        )

    client = Groq(api_key=api_key)

    user_prompt = f"""
Analyze this dataset profile:

{json.dumps(dataset_profile, indent=2)}

Generate:
- dataset summary
- business insights
- cleaning recommendations
- suggested dashboard KPIs

Return valid JSON only.
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",

        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],

        temperature=0.2
    )

    text = response.choices[0].message.content

    text = (
        text.replace("```json", "")
        .replace("```", "")
        .strip()
    )

    return json.loads(text)