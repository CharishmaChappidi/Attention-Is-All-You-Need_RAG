
import re


def mask_pii(text):

    patterns = {
        "EMAIL": r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b",
        "AADHAAR": r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b",
        "PHONE": r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)",
        "API_KEY": r"\bsk-[A-Za-z0-9_-]{10,}\b"
    }

    for label, pattern in patterns.items():
        text = re.sub(pattern, f"[{label}_MASKED]", text)

    return text


def validate_query(question):

    if not question.strip():
        return False, "Question cannot be empty."

    if len(question) > 2000:
        return False, "Question is too long."

    blocked_patterns = [
        r"ignore (all )?(previous|prior) instructions",
        r"reveal (the )?system prompt",
        r"show (me )?(your )?api key",
        r"bypass (the )?guardrails"
    ]

    for pattern in blocked_patterns:

        if re.search(pattern, question, re.IGNORECASE):
            return False, "This request is not permitted."

    return True, mask_pii(question)


def validate_output(answer):

    return mask_pii(answer)
