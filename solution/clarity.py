
def check_clarity(ticket):
    """Check karta hai ki ticket mein information sufficient hai ya nahi."""

    description = ticket.get("description", "").lower()
    subject = ticket.get("subject", "").lower()

    text = subject + " " + description

    missing_information = []

    unclear_phrases = [
        "no sample",
        "don't have",
        "dont have",
        "do not have",
        "not sure",
        "don't know",
        "dont know",
        "can't provide",
        "cannot provide",
        "no sample",
    "don't have",
    "dont have",
    "do not have",
    "not sure",
    "don't know",
    "dont know",
    "can't provide",
    "cannot provide",
    "not specified",
    "not mentioned",
    "which employee",
    "which date",
    "which period",
    "which workshop",
    "need more details"
]
    

    for phrase in unclear_phrases:
        if phrase in text:
            missing_information.append(
                "Please provide the missing details or supporting evidence."
            )
            break

    if len(description.strip()) < 15:
        missing_information.append(
            "A more detailed description of the problem is needed."
        )
    if "workshop" in text:
        missing_information.append(
            "Please specify the required workshop topic, participants and preferred date."
        )
    is_clear = len(missing_information) == 0

    if is_clear:
        suggested_rewrite = None
    else:
        suggested_rewrite = (
            "Please describe the problem in detail and provide the "
            "relevant sample file, screenshot, error message or other "
            "supporting information, if available."
        )

    return {
        "is_clear": is_clear,
        "missing_information": missing_information,
        "suggested_rewrite": suggested_rewrite
    }
