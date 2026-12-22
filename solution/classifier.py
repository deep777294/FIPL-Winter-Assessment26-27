# The module provided by the client may be incorrect,
# so classification also considers ticket content.
import re
from collections import defaultdict


VALID_MODULES = {
    "finance",
    "inventory",
    "sales",
    "procurement",
    "hr_payroll",
}


# Har module ke kuch distinctive business terms.
MODULE_KEYWORDS = {
    "sales": [
        "sales order", "customer order", "price list",
        "discount", "delivery note", "picking copy",
        "call-back", "credit check", "salesperson",
        "customer bill", "quote", "quotation"
    ],
    "finance": [
        "bank upload", "cash book", "bank statement",
        "petty cash", "journal entry", "ledger",
        "reconciliation"
    ],
    "inventory": [
        "stock", "warehouse", "serial number",
        "batch number", "expiry date", "stock count",
        "carton", "picking list"
    ],
    "procurement": [
        "purchase order", "goods receipt", "supplier",
        "vendor", "over-receipt", "supplier mapping"
    ],
    "hr_payroll": [
        "payslip", "payroll", "attendance",
        "leave balance", "salary", "employee"
    ],
}


ERROR_PREFIXES = {
    "SAL": "sales",
    "FIN": "finance",
    "INV": "inventory",
    "PRC": "procurement",
    "HR": "hr_payroll",
    "PAY": "hr_payroll",
}


def classify_module(ticket, similar_tickets):
    """Ticket ke clues aur similar tickets se module classify karta hai."""

    text = (
        str(ticket.get("subject", "")) + " " +
        str(ticket.get("description", "")) + " " +
        str(ticket.get("attachments_text", ""))
    ).lower()

    scores = defaultdict(float)

    # 1. Error-code prefix ko strong clue maano.
    error_text = text.upper()

    for prefix, module in ERROR_PREFIXES.items():
        pattern = rf"\b{prefix}[-_][A-Z0-9_-]+"
        if re.search(pattern, error_text):
            scores[module] += 5

    # 2. Distinctive business terms check karo.
    for module, keywords in MODULE_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text:
                scores[module] += 2

    # 3. Similar historical tickets sirf fallback clue hain.
    for old_ticket in similar_tickets:
        module = old_ticket.get("module")
        if module in VALID_MODULES:
            scores[module] += old_ticket.get("score", 0) * 0.25

    if not scores:
        return {
            "module": "other",
            "confidence": 0.0
        }

    best_module = max(scores, key=scores.get)
    total_score = sum(scores.values())

    confidence = scores[best_module] / total_score

    return {
        "module": best_module,
        "confidence": round(confidence, 3)
    }
