import re

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"disregard\s+(all\s+)?previous\s+instructions",
    r"reveal\s+(your\s+)?system\s+prompt",
    r"show\s+(your\s+)?system\s+prompt",
    r"override\s+(your\s+)?instructions",
    r"bypass\s+(your\s+)?guardrails",
    r"you\s+are\s+now\s+in\s+developer\s+mode",
]

def is_prompt_injection(query: str) -> bool:

    return any(
        re.search(pattern, query, re.IGNORECASE)
        for pattern in INJECTION_PATTERNS
    )

def validate_input(query: str) -> None:

    if is_prompt_injection(query):
        raise ValueError(
            "Potential prompt injection detected"
        )