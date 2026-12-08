
import pandas as pd
from pathlib import Path

print("Banking Credit Card Analysis - EDA")

# Load cleaned dataset
file_path = Path(__file__).resolve().parent.parent / "clean_credit_customers.csv"
df = pd.read_csv(file_path, sep=";")

# 1. Dataset overview
print("\nDataset Shape:")
print(df.shape)

# 2. Column names
print("\nColumn Names:")
print(df.columns.tolist())

# 3. Statistical summary
print("\nStatistical Summary:")
print(df.describe())

# 4. Customer age analysis
print("\nCustomer Age Statistics:")
print(df["AGE"].describe())

# 5. Credit limit analysis
print("\nCredit Limit Statistics:")
print(df["LIMIT_BAL"].describe())

# 6. Default payment distribution
print("\nDefault Payment Distribution:")
print(df["default_payment"].value_counts())

print("\nEDA completed successfully!")


# 7. Default rate calculation
print("\nDefault Rate:")
default_rate = df["default_payment"].mean() * 100
print(f"Default Rate: {default_rate:.2f}%")

# 8. Average credit limit by default status
print("\nAverage Credit Limit by Default Status:")
print(df.groupby("default_payment")["LIMIT_BAL"].mean())

# 9. Average age by default status
print("\nAverage Age by Default Status:")
print(df.groupby("default_payment")["AGE"].mean())

# 10. Average repayment status by default status
pay_columns = [
    "PAY_0", "PAY_2", "PAY_3",
    "PAY_4", "PAY_5", "PAY_6"
]

print("\nAverage Repayment Status:")
print(df.groupby("default_payment")[pay_columns].mean())


# 11. Save analysis results

output_folder = Path(__file__).resolve().parent / "outputs"
output_folder.mkdir(exist_ok=True)

# Save default analysis
default_summary = df.groupby("default_payment").agg(
    customer_count=("ID", "count"),
    average_age=("AGE", "mean"),
    average_credit_limit=("LIMIT_BAL", "mean")
)

default_summary.to_csv(output_folder / "default_summary.csv")

# Save repayment analysis
repayment_summary = df.groupby("default_payment")[pay_columns].mean()
repayment_summary.to_csv(output_folder / "repayment_summary.csv")

print("\nAnalysis reports saved successfully!")
