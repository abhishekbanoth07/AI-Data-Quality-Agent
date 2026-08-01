import json

from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def ask_dataset(df, question):
    """
    Ask questions about the uploaded dataset.
    A compact dataset representation is sent to the LLM.
    """

    # Limit rows so we don't send huge datasets to the API
    sample_df = df.head(100)

    dataset_context = {
        "columns": list(df.columns),
        "rows": len(df),
        "data_types": {
            column: str(dtype)
            for column, dtype in df.dtypes.items()
        },
        "sample_data": sample_df.to_dict(orient="records"),
        "numeric_summary": json.loads(
            df.describe(include="number").to_json()
        )
        if not df.select_dtypes(include="number").empty
        else {}
    }

    prompt = f"""
You are an AI Data Analyst.

Answer the user's question using ONLY the dataset information
provided below.

If the answer cannot be determined from the supplied dataset,
clearly say that there is not enough information.

DATASET:
{json.dumps(dataset_context, indent=2, default=str)}

USER QUESTION:
{question}

Give a concise, business-friendly answer.
When appropriate, include the relevant numbers.
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a precise data analyst. "
                    "Never invent values that are not supported "
                    "by the supplied dataset."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.1
    )

    return response.choices[0].message.content