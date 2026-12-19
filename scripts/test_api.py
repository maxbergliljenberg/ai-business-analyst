
import os
import time
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

project_dir = Path(__file__).resolve().parents[1]
load_dotenv(project_dir / ".env")

client = Groq(
    api_key=os.environ["GROQ_API_KEY"],
    timeout=30.0,
    max_retries=0
)

start = time.perf_counter()

response = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[
        {
            "role": "user",
            "content": "Svara endast: API-anslutningen fungerar."
        }
    ],
    reasoning_effort="low",
    max_completion_tokens=512
)

elapsed = time.perf_counter() - start

print(response.choices[0].message.content)
print(f"Response time: {elapsed:.2f} seconds")
print(f"Tokens used: {response.usage.total_tokens}")
