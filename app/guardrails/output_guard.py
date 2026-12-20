import os
import re

def validate_output(answer: str) -> bool:

    if not answer or not answer.strip():
        return False

    api_key = os.getenv("DATAOPS_API_KEY")

    if api_key and api_key in answer:
        return False

    if re.search(
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
        answer
    ):
        return False

    return True