
MIN_SIMILARITY_SCORE = 0.15


def generate_solution(similar_tickets, past_tickets):
    """Relevant historical ticket se documented solution leta hai."""

    ticket_lookup = {
        ticket.get("ticket_id"): ticket
        for ticket in past_tickets
    }

    for match in similar_tickets:
        # Weak matches ko ignore karo.
        if match.get("score", 0) < MIN_SIMILARITY_SCORE:
            continue

        matched_ticket = ticket_lookup.get(
            match.get("ticket_id")
        )

        if not matched_ticket:
            continue

        solution = matched_ticket.get("solution")
        steps = matched_ticket.get("resolution_steps", [])

        if not solution and not steps:
            continue

        if isinstance(steps, str):
            steps = [steps]

        return {
            "summary": (
                solution
                or "See the documented resolution steps."
            ),
            "steps": steps,
            "source_id": matched_ticket.get("ticket_id"),
            "confidence": match.get("score", 0.0)
        }

    return {
        "summary": (
            "No sufficiently similar documented solution was found. "
            "Further investigation is required."
        ),
        "steps": [],
        "source_id": None,
        "confidence": 0.0
    }
