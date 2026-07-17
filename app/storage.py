import json
import os

FILE_PATH = "generated/test_cases.json"


def save_generation(record):
    os.makedirs("generated", exist_ok=True)

    if os.path.exists(FILE_PATH):
        with open(FILE_PATH, "r") as f:
            try:
                data = json.load(f)
            except:
                data = []
    else:
        data = []

    data.append(record)

    with open(FILE_PATH, "w") as f:
        json.dump(data, f, indent=4)


def get_all_generations():
    if not os.path.exists(FILE_PATH):
        return []

    with open(FILE_PATH, "r") as f:
        try:
            return json.load(f)
        except:
            return []


def get_generation(selection_id):
    records = get_all_generations()

    for record in records:
        if record["selection_id"] == selection_id:
            return record

    return None