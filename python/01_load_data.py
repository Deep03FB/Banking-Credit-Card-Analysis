import pandas as pd
from pathlib import Path

print("Banking Intelligence AI Project")

# Locate the CSV file in the main project folder
file_path = Path(__file__).resolve().parent.parent / "clean_credit_customers.csv"

# Load the cleaned dataset
df = pd.read_csv(file_path, sep=';')

# Display first 5 records
print("\nFirst 5 Records:")
print(df.head())

# Display dataset dimensions
print("\nDataset Shape:")
print(df.shape)

# Display column information
print("\nDataset Information:")
print(df.info())

# Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Check duplicate records
print("\nDuplicate Records:")
print(df.duplicated().sum())

# Check dataset shape
print("\nFinal Dataset Shape:")
print(df.shape)