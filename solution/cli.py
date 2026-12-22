
import argparse
import json
from pathlib import Path

from solution.evaluator import evaluate_tickets
from solution.data_loader import load_past_tickets
from solution.predictor import predict_ticket
from solution.file_handler import read_jsonl, write_jsonl


def main():
    parser = argparse.ArgumentParser(
        description="AI Support Ticket Assistant"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    # 1. INDEX COMMAND
    index_parser = subparsers.add_parser("index")
    index_parser.add_argument("--tickets", required=True)

    # 2. PREDICT COMMAND
    predict_parser = subparsers.add_parser("predict")
    predict_parser.add_argument("--input", required=True)
    predict_parser.add_argument("--output", required=True)

    # 3. EVALUATE COMMAND
    evaluate_parser = subparsers.add_parser("evaluate")
    evaluate_parser.add_argument("--gold", required=True)
    evaluate_parser.add_argument("--out", required=True)

    # 4. VIEW COMMAND
    view_parser = subparsers.add_parser("view")
    view_parser.add_argument("--predictions", required=True)
    view_parser.add_argument("--ticket-id", required=True)

    view_parser.add_argument(
        "--role",
        choices=["client", "support", "functional", "developer"],
        required=True
    )

    view_parser.add_argument("--user")
    view_parser.add_argument("--assigned-to")

    args = parser.parse_args()

    # INDEX COMMAND
    if args.command == "index":

        with open(args.tickets, "r", encoding="utf-8") as file:
            tickets = json.load(file)

        index_file = Path("solution") / "ticket_index.json"

        with open(index_file, "w", encoding="utf-8") as file:
            json.dump(
                tickets,
                file,
                indent=2,
                ensure_ascii=False
            )

        print(f"Index created successfully: {len(tickets)} tickets")
        return

    # PREDICT COMMAND
    if args.command == "predict":

        past_tickets = load_past_tickets()
        input_tickets = read_jsonl(args.input)

        predictions = []

        for ticket in input_tickets:
            try:
                result = predict_ticket(ticket, past_tickets)

            except Exception as error:
                print(
                    f"Error processing {ticket.get('ticket_id')}: {error}"
                )
                result = {
    "ticket_id": ticket.get("ticket_id"),
    "solvable_by_ai": {
        "value": False,
        "confidence": 0.0,
        "reason": "Processing failed. Manual review is required."
    },
    "clarity": {
        "is_clear": False,
        "missing_information": [
            "Ticket processing failed; manual review is required."
        ],
        "suggested_rewrite": (
            "Please review the original ticket manually."
        )
    },
    "classification": {
        "module": "other"
    },
    "requires_technical_team": False,
    "visibility": "manual",
    "solution": None,
    "technical_solution": None,
    "citations": [],
    "similar_ticket_ids": [],
    "confidence": 0.0,
    "telemetry": {
        "latency_ms": 0.0,
        "input_tokens": 0,
        "output_tokens": 0,
        "cost_usd": 0.0,
        "model": "rules-v1"
    }
}

            predictions.append(result)

        write_jsonl(args.output, predictions)

        print(f"Predictions created: {len(predictions)}")
        return

    # EVALUATE COMMAND
    if args.command == "evaluate":

        past_tickets = load_past_tickets()

        metrics = evaluate_tickets(
            args.gold,
            past_tickets
        )

        output_file = Path(args.out)
        output_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(
                metrics,
                file,
                indent=2,
                ensure_ascii=False
            )

        print("Evaluation completed successfully!")
        print("Tickets evaluated:", metrics["n_tickets"])
        print("Metrics saved to:", output_file)
        return

    # VIEW COMMAND
    if args.command == "view":

        predictions = read_jsonl(args.predictions)

        selected_prediction = None

        for prediction in predictions:
            if prediction.get("ticket_id") == args.ticket_id:
                selected_prediction = prediction
                break

        if selected_prediction is None:
            print("Ticket prediction not found.")
            return

        # Prediction ki copy banao.
        visible_data = dict(selected_prediction)

        # Sirf assigned developer technical fix dekh sakta hai.
        is_assigned_developer = (
            args.role == "developer"
            and args.user is not None
            and args.assigned_to is not None
            and args.user == args.assigned_to
        )

        if not is_assigned_developer:
            visible_data.pop("technical_solution", None)

        print(
            json.dumps(
                visible_data,
                indent=2,
                ensure_ascii=False
            )
        )
        return


if __name__ == "__main__":
    main()
