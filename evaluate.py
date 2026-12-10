import csv
import httpx
import os
from dotenv import load_dotenv

load_dotenv()

port = os.getenv("PORT", "8000")
url = f"http://127.0.0.1:{port}/ask"

with open("test_questions.csv", encoding="utf-8-sig") as file:
    questions = list(csv.DictReader(file))

results = []

for row in questions:
    question = row["question"]

    try:
        response = httpx.post(
            url,
            json={"question": question},
            timeout=60
        )

        response.raise_for_status()
        data = response.json()

        citations = ";".join(
            dict.fromkeys(
                f"{c['doc_id']}#{c['section']}"
                for c in data["citations"]
            )
        )

        result = {
            "id": row["id"],
            "question": question,
            "answered": str(data["answered"]).lower(),
            "answer": data["answer"],
            "citations": citations,
            "outcome": "",
            "notes": ""
        }

    except (httpx.HTTPError, ValueError, KeyError) as exc:
        result = {
            "id": row["id"],
            "question": question,
            "answered": "false",
            "answer": "",
            "citations": "",
            "outcome": "incorrect",
            "notes": f"Processing failure: {type(exc).__name__}"
        }

    results.append(result)

    print(row["id"], result["answer"])
    print("-" * 50)

with open("results.csv", "w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=[
            "id",
            "question",
            "answered",
            "answer",
            "citations",
            "outcome",
            "notes"
        ]
    )

    writer.writeheader()
    writer.writerows(results)

print("Evaluation saved to results.csv")