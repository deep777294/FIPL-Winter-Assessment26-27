
import json
from pathlib import Path


def load_past_tickets():
    # Project ke main folder ka path find karo
    project_folder = Path(__file__).resolve().parent.parent

    # Past tickets file ka path
    tickets_file = project_folder / "data" / "tickets" / "past_tickets.json"

    # JSON file read karo
    with open(tickets_file, "r", encoding="utf-8") as file:
        tickets = json.load(file)

    return tickets
