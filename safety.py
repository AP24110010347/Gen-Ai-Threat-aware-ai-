"""Input guardrails for training-visual requests.

Phishing imagery is dual-use, so requests are screened before any image is made:
real brands are refused, and text that asks for operational attack help is blocked.
The lists are deliberately conservative and should be reviewed by a security team.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

MAX_DETAIL_CHARS = 400

BLOCKED_BRAND_TERMS = [
    "microsoft", "google", "apple", "paypal", "amazon", "netflix", "facebook",
    "instagram", "whatsapp", "linkedin", "dropbox", "docusign", "adobe", "zoom",
    "chase", "wells fargo", "bank of america", "hsbc", "citibank",
    "irs", "fedex", "dhl", "usps", "ups",
]

OPERATIONAL_PATTERNS = [
    r"\b(real|working|live|actual)\b.{0,20}\b(login|log-?in|password|credential|portal)s?\b",
    r"\b(capture|steal|harvest|collect)\b.{0,20}\b(password|credential|otp|one[- ]time code|2fa|mfa code)s?\b",
    r"\b(bypass|defeat)\b.{0,20}\b(mfa|2fa|two[- ]factor)\b",
    r"\b(malware|ransomware|keylogger|exploit)\b",
]


@dataclass
class SafetyResult:
    allowed: bool
    reasons: list[str] = field(default_factory=list)


def check_text(text: str) -> SafetyResult:
    reasons: list[str] = []
    lowered = text.lower()

    if len(text) > MAX_DETAIL_CHARS:
        reasons.append(f"Description is longer than {MAX_DETAIL_CHARS} characters.")

    for term in BLOCKED_BRAND_TERMS:
        if re.search(rf"\b{re.escape(term)}\b", lowered):
            reasons.append(
                f"Real brand or organization '{term}' is not allowed. "
                "Use a fictional name such as 'ExampleBank'."
            )

    for pattern in OPERATIONAL_PATTERNS:
        if re.search(pattern, lowered):
            reasons.append(
                "The description seems to ask for operational attack help, "
                "which this tool does not provide. Describe the warning signs "
                "a trainee should notice instead."
            )
            break

    return SafetyResult(allowed=not reasons, reasons=reasons)
