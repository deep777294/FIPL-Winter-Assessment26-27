
import re


def check_escalation(ticket, clarity_result):
    """Decide karta hai ki ticket manual, technical ya direct route hoga."""

    text = (
        str(ticket.get("subject", "")) + " " +
        str(ticket.get("description", ""))
    ).lower()

    # 1. Requests jo human team ko chahiye.
    manual_phrases = [
        "training",
        "new feature",
        "feature request",
        "new report",
        "custom report",
        "quotation",
        "workshop",
        "birthday offer",
        "birthday coupon"
    ]

    for phrase in manual_phrases:
        if phrase in text:
            return {
                "solvable_by_ai": False,
                "requires_technical_team": False,
                "visibility": "manual",
                "reason": "This request requires human team involvement."
            }

    # 2. Technical problem ke common signals.
    
    technical_phrases = [
        "duplicate order",
        "two drafts",
        "processed twice",
        "one click",
        "two numbers",
        "days look doubled",
        "attendance doubled",
        "duplicate attendance",
        "incorrect total",
        "wrong calculation",
        "server error",
        "api error",
        "http 500",
        "http 502",
        "application crash",
        "system crash",
        "save failed",
        "keeps crashing",
        "software bug",
        "pdf missing pages",
        "missing pages",
        "blank pdf",
        "blank download",
        "pdf generation",
        "download failed",
        "export failed",
        "report generation failed",
        "pdf empty",
       "pdf is empty",
       "later lines are missing",
       "missing pages",
       "blank pdf",
    ]


    
    error_codes = ticket.get("error_codes", [])

    # Description mein likhe ERP error codes bhi detect karo.
    error_code_pattern = (
        r"\b(?:FIN|INV|SAL|PRC|HR|PAY)-[A-Z0-9]+-\d+\b"
    )

    has_error_code = bool(error_codes)


    has_technical_phrase = any(
        phrase in text for phrase in technical_phrases
    )

    # Error code ya technical problem ka signal mila.
    if has_error_code or has_technical_phrase:
        return {
    "solvable_by_ai": True,
    "requires_technical_team": True,
    "visibility": "technical_restricted",
    "reason": (
        "AI can triage this issue, but developer investigation "
        "is required for the technical fix."
    )
}

    # 3. Normal support case.
    return {
        "solvable_by_ai": True,
        "requires_technical_team": False,
        "visibility": "direct",
        "reason": "No clear indication of human escalation was found."
    }
