
import csv
from pathlib import Path
from ollama import chat

MODEL = "llama3.2:3b"

# Load the cleaned banking dataset
file_path = Path(__file__).resolve().parents[2] / "clean_credit_customers.csv"

with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file, delimiter=";")
    data = list(reader)

if not data:
    raise ValueError("The banking dataset is empty.")

columns = data[0].keys()

# Calculate dataset insights
total_customers = len(data)

default_column = "default_payment"
age_column = "AGE"
credit_column = "LIMIT_BAL"

defaults = [
    row for row in data
    if row.get(default_column, "").strip() == "1"
]

non_defaults = [
    row for row in data
    if row.get(default_column, "").strip() == "0"
]

default_rate = len(defaults) / total_customers * 100

def average(rows, column):
    values = [
        float(row[column])
        for row in rows
        if row.get(column, "").strip()
    ]
    return sum(values) / len(values) if values else 0

insights = f"""
BANKING CREDIT CARD DATASET INSIGHTS

Total customers: {total_customers}
Customers who defaulted: {len(defaults)}
Customers who did not default: {len(non_defaults)}
Default rate: {default_rate:.2f}%

Average age of defaulting customers: {average(defaults, age_column):.2f}
Average age of non-defaulting customers: {average(non_defaults, age_column):.2f}

Average credit limit of defaulting customers:
{average(defaults, credit_column):.2f}

Average credit limit of non-defaulting customers:
{average(non_defaults, credit_column):.2f}

Available dataset columns:
{", ".join(columns)}
"""

print("=" * 50)
print("       BANKING INTELLIGENCE AI ASSISTANT")
print("=" * 50)
print(f"Dataset loaded: {total_customers} customers")
print(f"Default rate: {default_rate:.2f}%")
print("Ask questions about your banking dataset.")
print("Type 'exit' to stop.")

while True:
    question = input("\nYou: ").strip()

    if question.lower() == "exit":
        print("Assistant: Goodbye!")
        break

    if not question:
        continue

    try:
        response = chat(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a Banking Intelligence AI Assistant. "
                        "Answer questions using the actual dataset insights "
                        "provided below. Explain results in simple language. "
                        "Do not invent statistics or claim the dataset "
                        "supports information that is not provided. "
                        "If a question needs detailed row-level analysis, "
                        "say that this version does not support it yet.\n\n"
                        + insights
                    )
                },
                {
                    "role": "user",
                    "content": question
                }
            ],
            options={"temperature": 0.2}
        )

        print("\nAssistant:", response["message"]["content"])

    except Exception as error:
        print("\nError:", error)
