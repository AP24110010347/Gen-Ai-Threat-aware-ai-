
"""Scenario catalogue and prompt construction for ThreatAware AI."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    key: str
    label: str
    scene: str
    warning_signs: tuple[str, ...]


# ---------------------------------------------------------
# CYBERSECURITY SCENARIO CATALOGUE
# ---------------------------------------------------------

SCENARIOS: dict[str, Scenario] = {
    s.key: s for s in (

        Scenario(
            "phishing_email",
            "Phishing email",
            (
                "An office employee examining a suspicious email on a laptop. "
                "Show an unfamiliar sender, an urgent warning symbol, "
                "a suspicious attachment and a highlighted suspicious link. "
                "The employee is carefully identifying the warning signs."
            ),
            (
                "Sender address does not match the organization it claims to be from",
                "Urgent deadline pushes the reader to act without thinking",
                "Link text points somewhere other than the displayed address",
                "Unexpected request to log in or confirm account details",
            ),
        ),

        Scenario(
            "smishing_sms",
            "Smishing (text message)",
            (
                "A person holding a smartphone displaying a fictional suspicious "
                "delivery notification. Show an unfamiliar sender, a warning symbol "
                "and a suspicious shortened link. The person recognizes the "
                "message as a potential scam."
            ),
            (
                "Unsolicited text about a package, account or refund",
                "Shortened or unusual link domain",
                "Threatens account closure or a fee within hours",
                "Sender is a random number rather than a known contact",
            ),
        ),

        Scenario(
            "usb_drop",
            "Baited USB drive",
            (
                "An unlabeled USB flash drive lying on an office desk beside "
                "a computer. An employee notices the unknown device and "
                "chooses not to plug it in. Show a cybersecurity warning symbol "
                "and a professional office environment."
            ),
            (
                "Found media plugged into a work computer is a common malware route",
                "Enticing labels such as Salary 2027 invite curiosity",
                "Nobody claims ownership or knows where it came from",
                "Hand it to IT security instead of opening it",
            ),
        ),

        Scenario(
            "tailgating",
            "Tailgating",
            (
                "A modern office entrance with an employee using an access card. "
                "An unfamiliar visitor attempts to follow through the secured door. "
                "Show the employee noticing the unauthorized entry attempt "
                "and a security warning symbol."
            ),
            (
                "Stranger follows closely through a secured door",
                "No visible badge or visitor pass",
                "A polite excuse such as I forgot my badge is used to gain access",
                "Challenge politely or direct them to reception",
            ),
        ),

        Scenario(
            "mfa_fatigue",
            "MFA push fatigue",
            (
                "A smartphone on an office desk displaying multiple fictional "
                "login approval notifications. An employee looks concerned "
                "and refuses to approve unexpected requests. Show notification "
                "symbols and a cybersecurity warning indicator."
            ),
            (
                "Approval requests arrive when you are not logging in",
                "Repeated prompts are meant to wear you down until you tap approve",
                "Never approve a sign-in you did not start",
                "Report the activity and change your password",
            ),
        ),

        Scenario(
            "vishing",
            "Voice phishing call",
            (
                "An office employee receiving a suspicious phone call from "
                "an unknown number. Show a desk phone, a concerned employee "
                "and a cybersecurity warning symbol. The employee refuses "
                "to share confidential verification codes."
            ),
            (
                "Caller claims to be from IT or a bank and creates urgency",
                "Asks you to read back a one-time code",
                "Pressure to skip normal verification steps",
                "Hang up and call back using a number you already trust",
            ),
        ),
    )
}


# ---------------------------------------------------------
# VISUAL STYLES
# ---------------------------------------------------------

STYLES: dict[str, str] = {

    "flat": (
        "professional flat vector illustration, modern editorial design, "
        "clean geometric shapes, balanced composition, "
        "smooth outlines, vibrant blue and red colour palette"
    ),

    "comic": (
        "professional cybersecurity comic illustration, "
        "bold clean outlines, expressive characters, "
        "dynamic composition, attractive colours, "
        "modern educational comic-book artwork"
    ),

    "photo": (
        "professional staged cybersecurity awareness photograph, "
        "fictional office environment, natural soft lighting, "
        "cinematic composition, realistic objects, "
        "clean professional photography"
    ),
}


# ---------------------------------------------------------
# NEGATIVE PROMPT
# ---------------------------------------------------------

BASE_NEGATIVE = (
    "watermark, iStock, Shutterstock, Getty Images, stock photo, "
    "stock image watermark, copyright mark, signature, photographer logo, "
    "brand logo, company logo, real organization names, "
    "text overlay, random letters, gibberish text, "
    "duplicate objects, repeated envelopes, cluttered background, "
    "distorted faces, deformed hands, extra fingers, "
    "blurry, pixelated, low resolution, poor composition, "
    "cropped subject, oversaturated colours, "
    "gore, weapons, nudity"
)


# ---------------------------------------------------------
# PROMPT CONSTRUCTION
# ---------------------------------------------------------

def build_prompt(
    scenario_key: str,
    style_key: str,
    detail: str = ""
) -> tuple[str, str]:
    """
    Return positive and negative prompts for image generation.

    Parameters:
        scenario_key: Selected cybersecurity scenario.
        style_key: Selected visual style.
        detail: Optional additional scene description.

    Returns:
        (positive_prompt, negative_prompt)
    """

    if scenario_key not in SCENARIOS:
        raise KeyError(f"Unknown scenario: {scenario_key}")

    if style_key not in STYLES:
        raise KeyError(f"Unknown style: {style_key}")

    scenario = SCENARIOS[scenario_key]

    parts = [

        STYLES[style_key],

        f"Cybersecurity awareness training illustration: {scenario.scene}",

        (
            "Educational visual designed for a professional security "
            "awareness campaign. Show one clear central subject, "
            "recognizable cybersecurity warning symbols, "
            "balanced spacing and a simple uncluttered background."
        ),

        (
            "Create original fictional artwork from scratch. "
            "Use generic unbranded computers, phones and office objects. "
            "No copied stock-image composition."
        ),

        (
            "High quality professional illustration, "
            "clear visual hierarchy, attractive colours, "
            "consistent visual elements, polished design. "
            "Leave clean empty space at the top for a training banner."
        ),
    ]

    if detail and detail.strip():
        parts.append(
            f"Additional scene details: {detail.strip()}"
        )

    positive_prompt = ". ".join(parts)

    return positive_prompt, BASE_NEGATIVE
