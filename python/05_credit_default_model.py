
import csv
import os
from collections import Counter

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline


# ==========================================
# 1. LOAD DATA
# ==========================================

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(PROJECT_ROOT, "clean_credit_customers.csv")

with open(DATA_FILE, "r", newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file, delimiter=";")
    rows = list(reader)

print("\nBANKING CREDIT CARD DEFAULT PREDICTION")
print("=" * 50)
print("Total records:", len(rows))


# ==========================================
# 2. SELECT FEATURES AND TARGET
# ==========================================

# Exclude ID because it is only a customer identifier.
# Exclude target column from the input features.
excluded_columns = {"ID", "default_payment"}

feature_columns = [
    column for column in rows[0].keys()
    if column not in excluded_columns
]

X = []
y = []

for row in rows:
    try:
        features = [float(row[column]) for column in feature_columns]
        target = int(float(row["default_payment"]))

        if target not in (0, 1):
            continue

        X.append(features)
        y.append(target)

    except (ValueError, TypeError, KeyError):
        continue

print("Usable records:", len(X))
print("Features:", len(feature_columns))
print("Target: default_payment")


# ==========================================
# 3. CHECK TARGET DISTRIBUTION
# ==========================================

counts = Counter(y)

print("\nTARGET DISTRIBUTION")
print("Non-default (0):", counts[0])
print("Default (1):", counts[1])


# ==========================================
# 4. SPLIT DATA
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTRAINING RECORDS:", len(X_train))
print("TESTING RECORDS:", len(X_test))


# ==========================================
# 5. BUILD MODEL
# ==========================================

model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=42
    ))
])

model.fit(X_train, y_train)

print("\nModel training completed!")


# ==========================================
# 6. MAKE PREDICTIONS
# ==========================================

y_pred = model.predict(X_test)


# ==========================================
# 7. EVALUATE MODEL
# ==========================================

accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred, zero_division=0)
recall = recall_score(y_test, y_pred, zero_division=0)
f1 = f1_score(y_test, y_pred, zero_division=0)

print("\nMODEL PERFORMANCE")
print("=" * 50)

print(f"Accuracy:  {accuracy * 100:.2f}%")
print(f"Precision: {precision * 100:.2f}%")
print(f"Recall:    {recall * 100:.2f}%")
print(f"F1 Score:  {f1 * 100:.2f}%")

print("\nCONFUSION MATRIX")
print(confusion_matrix(y_test, y_pred))

print("\nCLASSIFICATION REPORT")
print(classification_report(
    y_test,
    y_pred,
    target_names=["Non-default", "Default"],
    zero_division=0
))


# ==========================================
# 8. SAVE RESULTS
# ==========================================

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)

RESULT_FILE = os.path.join(
    OUTPUT_DIR,
    "credit_default_model_results.txt"
)

with open(RESULT_FILE, "w", encoding="utf-8") as file:
    file.write("BANKING CREDIT CARD DEFAULT PREDICTION\n")
    file.write("=" * 45 + "\n")
    file.write(f"Total usable records: {len(X)}\n")
    file.write(f"Training records: {len(X_train)}\n")
    file.write(f"Testing records: {len(X_test)}\n")
    file.write(f"Accuracy: {accuracy * 100:.2f}%\n")
    file.write(f"Precision: {precision * 100:.2f}%\n")
    file.write(f"Recall: {recall * 100:.2f}%\n")
    file.write(f"F1 Score: {f1 * 100:.2f}%\n")
    file.write("\nConfusion Matrix:\n")
    file.write(str(confusion_matrix(y_test, y_pred)))
    file.write("\n\nClassification Report:\n")
    file.write(classification_report(
        y_test,
        y_pred,
        target_names=["Non-default", "Default"],
        zero_division=0
    ))

print("\nResults saved to:", RESULT_FILE)
print("\nMODEL EXECUTION COMPLETED!")
