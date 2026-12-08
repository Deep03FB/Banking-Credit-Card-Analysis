
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

print("Banking Intelligence AI Project - Data Visualization")

# Load cleaned dataset
project_folder = Path(__file__).resolve().parent.parent
file_path = project_folder / "clean_credit_customers.csv"

df = pd.read_csv(file_path, sep=";")

# Create output folder for charts
output_folder = Path(__file__).resolve().parent / "outputs" / "charts"
output_folder.mkdir(parents=True, exist_ok=True)

print("Dataset loaded successfully!")
print(df.shape)

# Chart 1: Default Payment Distribution
default_counts = df["default_payment"].value_counts().sort_index()

plt.figure(figsize=(7, 5))
plt.bar(["No Default", "Default"], default_counts.values)
plt.title("Customer Default Payment Distribution")
plt.xlabel("Payment Status")
plt.ylabel("Number of Customers")
plt.tight_layout()
plt.savefig(output_folder / "default_distribution.png")
plt.close()


# Chart 2: Average Age by Default Status
age_summary = df.groupby("default_payment")["AGE"].mean()

plt.figure(figsize=(7, 5))
plt.bar(["No Default", "Default"], age_summary.values)
plt.title("Average Customer Age by Default Status")
plt.xlabel("Payment Status")
plt.ylabel("Average Age")
plt.tight_layout()
plt.savefig(output_folder / "average_age_by_default.png")
plt.close()


# Chart 3: Average Credit Limit by Default Status
credit_summary = df.groupby("default_payment")["LIMIT_BAL"].mean()

plt.figure(figsize=(7, 5))
plt.bar(["No Default", "Default"], credit_summary.values)
plt.title("Average Credit Limit by Default Status")
plt.xlabel("Payment Status")
plt.ylabel("Average Credit Limit")
plt.tight_layout()
plt.savefig(output_folder / "credit_limit_by_default.png")
plt.close()


# Chart 4: Average Repayment Status
pay_columns = ["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]
repayment_summary = df[pay_columns].mean()

plt.figure(figsize=(9, 5))
plt.plot(pay_columns, repayment_summary.values, marker="o")
plt.title("Average Repayment Status Across Months")
plt.xlabel("Repayment Month")
plt.ylabel("Average Repayment Status")
plt.tight_layout()
plt.savefig(output_folder / "repayment_trend.png")
plt.close()


print("All four charts saved successfully!")

# Exact default payment statistics
default_counts = df["default_payment"].value_counts()

total_customers = len(df)
default_customers = default_counts.get(1, 0)
non_default_customers = default_counts.get(0, 0)

default_rate = (default_customers / total_customers) * 100

print("\nDEFAULT PAYMENT INSIGHTS")
print("Total Customers:", total_customers)
print("Default Customers:", default_customers)
print("Non-Default Customers:", non_default_customers)
print("Default Rate:", round(default_rate, 2), "%")