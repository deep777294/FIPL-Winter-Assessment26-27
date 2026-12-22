# Client-facing responses must not expose internal
# developer investigation details.
import time

from solution.retriever import (
    find_similar_tickets,
    find_relevant_module_notes
)
from solution.classifier import classify_module
from solution.clarity import check_clarity
from solution.escalation import check_escalation
from solution.solution_generator import generate_solution


MIN_TECHNICAL_SIMILARITY = 0.15


def predict_ticket(ticket, past_tickets):
    """Generate a structured support ticket prediction."""

    start_time = time.perf_counter()

    similar_tickets = find_similar_tickets(
        ticket, past_tickets, limit=10
    )

    module_notes = find_relevant_module_notes(
        ticket, limit=5
    )

    classification = classify_module(ticket, similar_tickets)
    clarity = check_clarity(ticket)
    escalation = check_escalation(ticket, clarity)

    solution_data = generate_solution(
        similar_tickets, past_tickets
    )

    solvable = escalation["solvable_by_ai"]
    requires_technical = escalation["requires_technical_team"]

    final_solution = None
    technical_solution = None
    technical_source = None

    # Technical issue: safe client-facing response.
    if requires_technical:
        final_solution = {
            "summary": (
                "This issue requires technical investigation. "
                "The support team will review it and follow up."
            ),
            "steps": [],
            "audience": "client"
        }

        # Find a sufficiently similar developer-resolved ticket.
        for similar in similar_tickets:
            if similar.get("score", 0) < MIN_TECHNICAL_SIMILARITY:
                continue

            for old_ticket in past_tickets:
                if (
                    old_ticket.get("ticket_id")
                    == similar.get("ticket_id")
                    and old_ticket.get("resolved_by_role") == "developer"
                ):
                    technical_source = old_ticket
                    break

            if technical_source:
                break

        if technical_source:
            technical_solution = {
                "root_cause_hypothesis": (
                    technical_source.get("root_cause")
                    or "Root cause is not documented."
                ),
                "fix_steps": technical_source.get(
                    "resolution_steps", []
                )
            }
        else:
            technical_solution = {
                "root_cause_hypothesis": (
                    "No sufficiently similar developer-resolved "
                    "reference was found."
                ),
                "fix_steps": [
                    "Developer investigation is required. "
                    "No verified fix is available in the knowledge base."
                ]
            }

    # Normal AI-solvable ticket.
    elif solvable:
        final_solution = {
            "summary": solution_data["summary"],
            "steps": solution_data["steps"],
            "audience": "client"
        }

    # Build citations.
    citations = []

    if solution_data["source_id"] and solvable and not requires_technical:
        ticket_score = next(
            (
                item["score"]
                for item in similar_tickets
                if item["ticket_id"] == solution_data["source_id"]
            ),
            0.0
        )

        citations.append({
            "id": solution_data["source_id"],
            "source_type": "ticket",
            "relevance": ticket_score,
            "quote": None
        })

    if technical_source:
        technical_score = next(
            (
                item["score"]
                for item in similar_tickets
                if item["ticket_id"] == technical_source["ticket_id"]
            ),
            0.0
        )

        citations.append({
            "id": technical_source["ticket_id"],
            "source_type": "ticket",
            "relevance": technical_score,
            "quote": None
        })

    matching_notes = [
        note for note in module_notes
        if (
            note["module"] == classification["module"]
            and note["score"] >= 0.08
        )
    ]

    if matching_notes:
        best_note = matching_notes[0]

        citations.append({
            "id": best_note["id"],
            "source_type": "module_note",
            "relevance": best_note["score"],
            "quote": None
        })

    unique_citations = {
        item["id"]: item for item in citations
    }

    # Confidence is based on retrieval evidence.
    solution_confidence = solution_data.get("confidence", 0.0)

    if not solvable:
        solution_confidence = 0.0

    if requires_technical:
        if technical_source:
            solution_confidence = next(
                (
                    item["score"]
                    for item in similar_tickets
                    if item["ticket_id"]
                    == technical_source["ticket_id"]
                ),
                0.0
            )
        else:
            solution_confidence = 0.0

    latency = (time.perf_counter() - start_time) * 1000

    return {
        "ticket_id": ticket.get("ticket_id"),

        "solvable_by_ai": {
            "value": solvable,
            "confidence": round(solution_confidence, 3),
            "reason": escalation["reason"]
        },

        "clarity": clarity,

        "classification": {
            "module": classification["module"]
        },

        "requires_technical_team": requires_technical,

        "visibility": escalation["visibility"],

        "solution": final_solution,

        "technical_solution": technical_solution,

        "citations": list(unique_citations.values()),

        "similar_ticket_ids": [
            item["ticket_id"] for item in similar_tickets
        ],

        "confidence": round(solution_confidence, 3),

        "telemetry": {
            "latency_ms": round(latency, 2),
            "input_tokens": 0,
            "output_tokens": 0,
            "cost_usd": 0.0,
            "model": "rules-v1"
        }
    }
