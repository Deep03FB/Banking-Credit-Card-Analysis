
from pathlib import Path
import csv
import matplotlib.pyplot as plt

# ==========================================
# 1. PROJECT PATHS
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

# ==========================================
# 2. MODEL PERFORMANCE RESULTS
# ==========================================

models = {
    "Logistic Regression": {
        "Accuracy": 68.00,
        "Precision": 37.00,
        "Recall": 62.00,
        "F1 Score": 46.00
    },
    "Random Forest": {
        "Accuracy": 77.77,
        "Precision": 49.78,
        "Recall": 59.61,
        "F1 Score": 54.25
    }
}

# ==========================================
# 3. PRINT COMPARISON
# ==========================================

print("\nBANKING CREDIT DEFAULT MODEL COMPARISON")
print("=" * 55)

print(f"{'Metric':<15} {'Logistic Regression':>20} {'Random Forest':>15}")
print("-" * 55)

for metric in models["Logistic Regression"]:
    logistic = models["Logistic Regression"][metric]
    forest = models["Random Forest"][metric]

    print(f"{metric:<15} {logistic:>19.2f}% {forest:>14.2f}%")

# ==========================================
# 4. SAVE COMPARISON CSV
# ==========================================

csv_file = OUTPUT_DIR / "model_comparison.csv"

with open(csv_file, "w", newline="") as file:
    writer = csv.writer(file)

    writer.writerow([
        "Metric",
        "Logistic Regression",
        "Random Forest"
    ])

    for metric in models["Logistic Regression"]:
        writer.writerow([
            metric,
            models["Logistic Regression"][metric],
            models["Random Forest"][metric]
        ])

# ==========================================
# 5. CREATE COMPARISON CHART
# ==========================================

metrics = list(models["Logistic Regression"].keys())

logistic_scores = [
    models["Logistic Regression"][metric]
    for metric in metrics
]

forest_scores = [
    models["Random Forest"][metric]
    for metric in metrics
]

x = range(len(metrics))
width = 0.35

plt.figure(figsize=(10, 6))

plt.bar(
    [i - width / 2 for i in x],
    logistic_scores,
    width,
    label="Logistic Regression"
)

plt.bar(
    [i + width / 2 for i in x],
    forest_scores,
    width,
    label="Random Forest"
)

plt.title("Credit Default Model Performance Comparison")
plt.xlabel("Performance Metrics")
plt.ylabel("Score (%)")
plt.xticks(list(x), metrics)
plt.ylim(0, 100)
plt.legend()
plt.grid(axis="y", alpha=0.3)

plt.tight_layout()

chart_file = OUTPUT_DIR / "model_comparison.png"
plt.savefig(chart_file, dpi=300)
plt.close()

# ==========================================
# 6. SAVE TEXT REPORT
# ==========================================

report_file = OUTPUT_DIR / "model_comparison_report.txt"

with open(report_file, "w") as file:
    file.write("BANKING CREDIT DEFAULT MODEL COMPARISON\n")
    file.write("=" * 50 + "\n\n")

    for metric in metrics:
        logistic = models["Logistic Regression"][metric]
        forest = models["Random Forest"][metric]

        file.write(f"{metric}:\n")
        file.write(f"Logistic Regression: {logistic:.2f}%\n")
        file.write(f"Random Forest: {forest:.2f}%\n\n")

    file.write("CONCLUSION\n")
    file.write("-" * 30 + "\n")
    file.write(
        "Random Forest has higher accuracy and F1 score.\n"
    )
    file.write(
        "Logistic Regression has slightly higher default-class recall.\n"
    )
    file.write(
        "Model selection should consider the cost of missed defaults "
        "as well as overall performance.\n"
    )

# ==========================================
# 7. COMPLETION MESSAGE
# ==========================================

print("\nCOMPARISON COMPLETED SUCCESSFULLY!")

print("\nFiles saved:")
print(csv_file)
print(chart_file)
print(report_file)
