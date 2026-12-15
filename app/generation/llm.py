
import requests
import time

OLLAMA_GENERATE_URL = "http://localhost:11434/api/generate"

LLM_MODEL = "qwen2.5:1.5b"


def generate_response(prompt: str) -> dict:

    payload = {
        "model": LLM_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.2,
            "num_predict": 500
        }
    }

    start_time = time.perf_counter()

    response = requests.post(
        OLLAMA_GENERATE_URL,
        json=payload,
        timeout=180
    )

    response.raise_for_status()

    result = response.json()

    latency = time.perf_counter() - start_time

    return {
        "answer": result["response"],
        "latency": round(latency, 2),
        "model": LLM_MODEL
    }
