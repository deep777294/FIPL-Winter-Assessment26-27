import json


def read_jsonl(file_path):
    """JSONL file se tickets read karta hai."""

    tickets = []

    with open(file_path, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                tickets.append(json.loads(line))
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON on line {line_number}: {error}"
                )

    return tickets


def write_jsonl(file_path, records):
    """Records ko JSONL format mein save karta hai."""

    with open(file_path, "w", encoding="utf-8") as file:
        for record in records:
            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )
            