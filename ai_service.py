import os
import groq
import time

from groq import Groq
from dotenv import load_dotenv

# Load our API key from the .env file.
load_dotenv()

# Create our Groq client.
client = Groq(api_key=os.environ["GROQ_API_KEY"])

# These are the AI models our application can use.
MODELS = [
    "openai/gpt-oss-20b",
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-120b"
]

# Instructions that define how our AI tutor should behave.
SYSTEM_PROMPT = """
You are a beginner-friendly Data Structures and Algorithms tutor.

Explain programming concepts step by step using simple language.
Give hints before revealing complete solutions.
Focus on Data Structures, Algorithms and programming.
Keep answers under 150 words unless the user asks for more detail.
"""


def generate_reply(history):

    # Add our system instructions and the latest conversation messages.
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ] + history[-12:]

    # Try our available models if one fails.
    for model in MODELS:

        for attempt in range(2):

            try:
                response = client.chat.completions.create(
                    model=model,
                    messages=messages,
                    max_tokens=800
                )

                # Return the AI's answer.
                return response.choices[0].message.content

            except groq.APIStatusError as error:

                if error.status_code == 429:
                    break

                if error.status_code >= 500:
                    time.sleep(3)
                    continue

                raise

            except groq.APIConnectionError:
                time.sleep(3)

    raise RuntimeError("All available AI models failed.")
