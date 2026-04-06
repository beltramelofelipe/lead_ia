import re


PII_PATTERNS = [
    r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b",                    # CPF
    r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b",               # CNPJ
    r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b",        # Card number
]

INJECTION_PATTERNS = [
    r"ignore\s+(previous|above|all)\s+(instructions|prompts)",
    r"you\s+are\s+now\s+",
    r"system\s*:\s*",
    r"<\s*script",
]


def check_guardrails(text: str) -> str | None:
    for pattern in PII_PATTERNS:
        if re.search(pattern, text):
            return "PII detected — please remove sensitive data"
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return "Invalid input detected"
    return None


def sanitize_output(text: str) -> str:
    for pattern in PII_PATTERNS:
        text = re.sub(pattern, "[REDACTED]", text)
    return text
