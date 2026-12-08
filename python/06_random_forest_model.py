
import csv
import os
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

# ==========================================
# 1. LOAD DATA
# ==========================================

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DATA_FILE = os.path.join(
    PROJECT_ROOT,
    "clean_credit_customers.csv"
)

with open(DATA_FILE, "r", newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file, delimiter=";")
    rows = list(reader)

print("\nRANDOM FOREST CREDIT DEFAULT MODEL")
print("=" * 50)
print("Total records:", len(rows))


# ==========================================
# 2. PREPARE FEATURES AND TARGET
# ==========================================

excluded_columns = {"ID", "default_payment"}

feature_columns = [
    column for column in rows[0].keys()
    if column not in excluded_columns
]

X = []
y = []

for row in rows:
    try:
        features = [
            float(row[column])
            for column in feature_columns
        ]

        target = int(float(row["default_payment"]))

        if target not in (0, 1):
            continue

        X.append(features)
        y.append(target)

    except (ValueError, TypeError, KeyError):
        continue

print("Usable records:", len(X))
print("Features:", len(feature_columns))


# ==========================================
# 3. SPLIT DATA
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("Training records:", len(X_train))
print("Testing records:", len(X_test))


# ==========================================
# 4. TRAIN RANDOM FOREST
# ==========================================

model = RandomForestClassifier(
    n_estimators=150,
    max_depth=12,
    min_samples_split=10,
    min_samples_leaf=5,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

print("\nTraining Random Forest model...")

model.fit(X_train, y_train)

print("Training completed!")


# ==========================================
# 5. MAKE PREDICTIONS
# ==========================================

y_pred = model.predict(X_test)


# ==========================================
# 6. MODEL EVALUATION
# ==========================================

accuracy = accuracy_score(y_test, y_pred)

precision = precision_score(
    y_test, y_pred, zero_division=0
)

recall = recall_score(
    y_test, y_pred, zero_division=0
)

f1 = f1_score(
    y_test, y_pred, zero_division=0
)

conf_matrix = confusion_matrix(y_test, y_pred)

report = classification_report(
    y_test,
    y_pred,
    target_names=["Non-default", "Default"],
    zero_division=0
)

print("\nRANDOM FOREST PERFORMANCE")
print("=" * 50)

print(f"Accuracy:  {accuracy * 100:.2f}%")
print(f"Precision: {precision * 100:.2f}%")
print(f"Recall:    {recall * 100:.2f}%")
print(f"F1 Score:  {f1 * 100:.2f}%")

print("\nCONFUSION MATRIX")
print(conf_matrix)

print("\nCLASSIFICATION REPORT")
print(report)


# ==========================================
# 7. FEATURE IMPORTANCE
# ==========================================

importance = sorted(
    zip(feature_columns, model.feature_importances_),
    key=lambda item: item[1],
    reverse=True
)

print("\nTOP 10 IMPORTANT FEATURES")
print("=" * 50)

for feature, score in importance[:10]:
    print(f"{feature}: {score:.4f}")


# ==========================================
# 8. CREATE OUTPUT DIRECTORY
# ==========================================

OUTPUT_DIR = os.path.join(
    os.path.dirname(__file__),
    "outputs"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)


# ==========================================
# 9. SAVE MODEL RESULTS
# ==========================================

RESULT_FILE = os.path.join(
    OUTPUT_DIR,
    "random_forest_model_results.txt"
)

with open(RESULT_FILE, "w", encoding="utf-8") as file:

    file.write("RANDOM FOREST CREDIT DEFAULT MODEL\n")
    file.write("=" * 45 + "\n")

    file.write(f"Total records: {len(rows)}\n")
    file.write(f"Usable records: {len(X)}\n")
    file.write(f"Features: {len(feature_columns)}\n")

    file.write(f"Accuracy: {accuracy * 100:.2f}%\n")
    file.write(f"Precision: {precision * 100:.2f}%\n")
    file.write(f"Recall: {recall * 100:.2f}%\n")
    file.write(f"F1 Score: {f1 * 100:.2f}%\n")

    file.write("\nConfusion Matrix:\n")
    file.write(str(conf_matrix))

    file.write("\n\nClassification Report:\n")
    file.write(report)

    file.write("\n\nTop 10 Important Features:\n")

    for feature, score in importance[:10]:
        file.write(f"{feature}: {score:.4f}\n")

print("\nResults saved to:", RESULT_FILE)


# ==========================================
# 10. SAVE TRAINED MODEL
# ==========================================

MODEL_FILE = os.path.join(
    OUTPUT_DIR,
    "random_forest_credit_default.pkl"
)

model_package = {
    "model": model,
    "feature_columns": feature_columns
}

joblib.dump(model_package, MODEL_FILE)

print("\nTrained model saved successfully!")
print("Model location:", MODEL_FILE)


# ==========================================
# 11. COMPLETION
# ==========================================

print("\n" + "=" * 50)
print("RANDOM FOREST EXECUTION COMPLETED!")
print("=" * 50)
