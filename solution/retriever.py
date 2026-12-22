# This file finds similar past tickets using word-based similarity.
# I use these matches to retrieve relevant historical solutions.
import re
import math
from pathlib import Path
from collections import Counter


STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were",
    "our", "their", "they", "we", "you", "i",
    "and", "or", "but", "to", "of", "in", "on",
    "for", "with", "from", "it", "this", "that",
    "please", "help", "issue", "problem", "refuses"
}


MODULE_IDS = {
    "finance": "MOD-FINANCE",
    "inventory": "MOD-INVENTORY",
    "sales": "MOD-SALES",
    "procurement": "MOD-PROCUREMENT",
    "hr_payroll": "MOD-HR_PAYROLL"
}


def get_words(text):
    words = re.findall(r"[a-z0-9]+", str(text).lower())
    return [word for word in words if word not in STOP_WORDS]


def calculate_score(query_words, document_words, all_documents):
    common = query_words.intersection(document_words)

    if not common:
        return 0.0

    document_frequency = Counter()
    for words in all_documents:
        document_frequency.update(words)

    score = sum(
        math.log((len(all_documents) + 1) /
                 (document_frequency[word] + 1)) + 1
        for word in common
    )

    total = sum(
        math.log((len(all_documents) + 1) /
                 (document_frequency[word] + 1)) + 1
        for word in query_words
    )

    return score / total if total else 0.0


def find_similar_tickets(new_ticket, past_tickets, limit=10):
    new_text = (
        str(new_ticket.get("subject", "")) + " " +
        str(new_ticket.get("description", "")) + " " +
        str(new_ticket.get("attachments_text", "") or "")
    )

    new_words = set(get_words(new_text))
    documents = []

    for ticket in past_tickets:
        text = " ".join(
            str(ticket.get(field, "") or "")
            for field in [
                "subject", "description", "error_codes",
                "root_cause", "solution", "resolution_steps",
                "config_keys"
            ]
        )
        documents.append(set(get_words(text)))

    results = []

    for old_ticket, old_words in zip(past_tickets, documents):
        score = calculate_score(new_words, old_words, documents)

        if score <= 0:
            continue

        results.append({
            "ticket_id": old_ticket.get("ticket_id"),
            "score": round(score, 3),
            "subject": old_ticket.get("subject", ""),
            "module": old_ticket.get("module")
        })

    results.sort(key=lambda item: item["score"], reverse=True)
    return results[:limit]


def find_relevant_module_notes(new_ticket, limit=5):
    """Ticket ke liye relevant module notes search karta hai."""

    project_folder = Path(__file__).resolve().parent.parent
    modules_folder = project_folder / "data" / "modules"

    new_text = (
        str(new_ticket.get("subject", "")) + " " +
        str(new_ticket.get("description", "")) + " " +
        str(new_ticket.get("attachments_text", "") or "")
    )

    query_words = set(get_words(new_text))
    documents = []
    notes = []

    for module, note_id in MODULE_IDS.items():
        file_path = modules_folder / f"{module}.txt"

        if not file_path.exists():
            continue

        content = file_path.read_text(encoding="utf-8")
        words = set(get_words(content))

        documents.append(words)
        notes.append({
            "id": note_id,
            "module": module,
            "text": content
        })

    results = []

    for note, words in zip(notes, documents):
        score = calculate_score(query_words, words, documents)

        if score <= 0:
            continue

        results.append({
            "id": note["id"],
            "module": note["module"],
            "score": round(score, 3),
            "text": note["text"]
        })

    results.sort(key=lambda item: item["score"], reverse=True)
    return results[:limit]