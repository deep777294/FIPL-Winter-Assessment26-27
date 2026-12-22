# Predictions are generated without using the gold answers.
# Gold labels are only used to calculate evaluation metrics.
import json

from solution.predictor import predict_ticket


def calculate_f1(gold_values, predicted_values):
    """F1 score calculate karta hai. Positive class True hai."""

    tp = sum(
        g and p for g, p in zip(gold_values, predicted_values)
    )
    fp = sum(
        (not g) and p for g, p in zip(gold_values, predicted_values)
    )
    fn = sum(
        g and (not p) for g, p in zip(gold_values, predicted_values)
    )

    if tp == 0 and fp == 0 and fn == 0:
        return 1.0

    if 2 * tp + fp + fn == 0:
        return 0.0

    return (2 * tp) / (2 * tp + fp + fn)


def evaluate_tickets(gold_file, past_tickets):
    """Practice tickets evaluate karke metrics return karta hai."""

    with open(gold_file, "r", encoding="utf-8") as file:
        practice_tickets = json.load(file)

    solvability_correct = 0
    clarity_gold = []
    clarity_predicted = []
    technical_gold = []
    technical_predicted = []

    citation_hits = 0
    citation_eligible = 0
    total_cost = 0.0

    for item in practice_tickets:
        ticket = item["input"]
        gold = item["gold"]

        # Prediction mein sirf input ticket aur past tickets use honge.
        prediction = predict_ticket(ticket, past_tickets)

        if (
            prediction["solvable_by_ai"]["value"]
            == gold["solvable_by_ai"]
        ):
            solvability_correct += 1

        # Unclear ticket positive class hai.
        clarity_gold.append(not gold["is_clear"])
        clarity_predicted.append(
            not prediction["clarity"]["is_clear"]
        )

        # Developer required ticket positive class hai.
        technical_gold.append(gold["requires_technical_team"])
        technical_predicted.append(
            prediction["requires_technical_team"]
        )

        relevant_sources = gold.get("relevant_source_ids", [])

        if relevant_sources:
            citation_eligible += 1

            predicted_ids = {
                citation["id"]
                for citation in prediction.get("citations", [])
            }

            if predicted_ids.intersection(relevant_sources):
                citation_hits += 1

        total_cost += prediction["telemetry"]["cost_usd"]

    total = len(practice_tickets)

    if total == 0:
        raise ValueError("No practice tickets found.")

    return {
        "schema_version": "1.0",
        "candidate_name": "Deepanshu Dhawle",
        "dataset": "practice_tickets.json",
        "n_tickets": total,
        "metrics": {
            "solvability_accuracy": round(
                solvability_correct / total, 4
            ),
            "clarity_f1": round(
                calculate_f1(clarity_gold, clarity_predicted), 4
            ),
            "technical_routing_f1": round(
                calculate_f1(technical_gold, technical_predicted), 4
            ),
            "citation_hit_rate": round(
                citation_hits / citation_eligible
                if citation_eligible else 0.0, 4
            ),
            "avg_cost_usd_per_ticket": round(
                total_cost / total, 4
            )
        }
    }
