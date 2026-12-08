
import streamlit as st
import csv
import os
import json
import joblib
import urllib.request
import urllib.error
from collections import defaultdict, Counter

# =========================================================
# 1. CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Banking Intelligence AI",
    page_icon="🏦",
    layout="wide"
)

MODEL_NAME = "llama3.2:3b"
OLLAMA_URL = "http://127.0.0.1:11434/api/chat"

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT_DIR, "clean_credit_customers.csv")
MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "random_forest_credit_default.pkl")

# =========================================================
# 2. LOAD DATA - NO PANDAS
# =========================================================

@st.cache_data
def load_data():
    rows = []

    with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, delimiter=";")

        for row in reader:
            cleaned = {
                key.strip(): value.strip() if value else ""
                for key, value in row.items()
            }
            rows.append(cleaned)

    return rows


def number(row, column, default=0):
    try:
        return float(row.get(column, default))
    except (ValueError, TypeError):
        return default


def format_currency(value):
    return f"${value:,.2f}"


try:
    data = load_data()
except FileNotFoundError:
    st.error(f"Dataset not found: {CSV_PATH}")
    st.stop()
except Exception as error:
    st.error(f"Could not load dataset: {error}")
    st.stop()

if not data:
    st.error("The dataset is empty.")
    st.stop()

# =========================================================
# 3. DATASET METRICS
# =========================================================

total_customers = len(data)

defaulted = sum(
    1 for row in data
    if number(row, "default_payment") == 1
)

non_defaulted = total_customers - defaulted

default_rate = defaulted / total_customers if total_customers else 0
non_default_rate = non_defaulted / total_customers if total_customers else 0

default_rows = [
    row for row in data
    if number(row, "default_payment") == 1
]

non_default_rows = [
    row for row in data
    if number(row, "default_payment") == 0
]


def average(rows, column):
    if not rows:
        return 0
    return sum(number(row, column) for row in rows) / len(rows)


avg_age_default = average(default_rows, "AGE")
avg_age_nondefault = average(non_default_rows, "AGE")

avg_limit_default = average(default_rows, "LIMIT_BAL")
avg_limit_nondefault = average(non_default_rows, "LIMIT_BAL")

# =========================================================
# 4. REPAYMENT ANALYSIS
# =========================================================

repayment_columns = [
    "PAY_0",
    "PAY_2",
    "PAY_3",
    "PAY_4",
    "PAY_5",
    "PAY_6"
]

repayment_analysis = {}

for column in repayment_columns:
    groups = defaultdict(list)

    for row in data:
        status = str(int(number(row, column)))
        groups[status].append(row)

    repayment_analysis[column] = {}

    for status, group in groups.items():
        group_defaults = sum(
            1 for row in group
            if number(row, "default_payment") == 1
        )

        rate = group_defaults / len(group) if group else 0

        repayment_analysis[column][status] = {
            "customers": len(group),
            "defaults": group_defaults,
            "rate": rate
        }

# =========================================================
# 5. CUSTOMER SEGMENTATION
# =========================================================

age_groups = {
    "Below 25": (0, 24),
    "25–34": (25, 34),
    "35–44": (35, 44),
    "45–54": (45, 54),
    "55 and above": (55, 200)
}

age_analysis = {}

for label, (minimum, maximum) in age_groups.items():
    group = [
        row for row in data
        if minimum <= number(row, "AGE") <= maximum
    ]

    defaults = sum(
        1 for row in group
        if number(row, "default_payment") == 1
    )

    age_analysis[label] = {
        "customers": len(group),
        "defaults": defaults,
        "rate": defaults / len(group) if group else 0
    }

education_analysis = defaultdict(list)
marriage_analysis = defaultdict(list)

for row in data:
    education = str(int(number(row, "EDUCATION", -1)))
    marriage = str(int(number(row, "MARRIAGE", -1)))

    education_analysis[education].append(row)
    marriage_analysis[marriage].append(row)

marriage_counts = Counter(
    str(int(number(row, "MARRIAGE", -1)))
    for row in data
)

education_names = {
    "0": "Other",
    "1": "Graduate school",
    "2": "University",
    "3": "High school",
    "4": "Other",
    "5": "Unknown",
    "6": "Unknown"
}

marriage_names = {
    "0": "Other",
    "1": "Married",
    "2": "Single",
    "3": "Other"
}

# =========================================================
# 6. BUILD AI DATASET CONTEXT
# =========================================================

repayment_context = []

for column in repayment_columns:
    repayment_context.append(f"\n{column}:")

    for status, stats in sorted(
        repayment_analysis[column].items(),
        key=lambda item: float(item[0])
    ):
        repayment_context.append(
            f"Status {status}: "
            f"{stats['customers']} customers, "
            f"{stats['defaults']} defaults, "
            f"{stats['rate']:.2%} observed default rate."
        )

age_context = []

for label, stats in age_analysis.items():
    age_context.append(
        f"{label}: {stats['customers']} customers, "
        f"{stats['defaults']} defaults, "
        f"{stats['rate']:.2%} observed default rate."
    )

# Education statistics for AI

education_context = []

for education, group in education_analysis.items():
    defaults = sum(
        1 for row in group
        if number(row, "default_payment") == 1
    )

    rate = defaults / len(group) if group else 0
    label = education_names.get(education, "Other")

    education_context.append(
        f"{label} (Code {education}): "
        f"{len(group)} customers, "
        f"{defaults} defaults, "
        f"{rate:.2%} observed default rate."
    )

# Marriage statistics for AI

marriage_context = []

for marriage, group in marriage_analysis.items():
    defaults = sum(
        1 for row in group
        if number(row, "default_payment") == 1
    )

    rate = defaults / len(group) if group else 0
    label = marriage_names.get(marriage, "Other")

    marriage_context.append(
        f"{label} (Code {marriage}): "
        f"{len(group)} customers, "
        f"{defaults} defaults, "
        f"{rate:.2%} observed default rate."
    )

# Complete AI context

dataset_context = f"""
You are a Banking Intelligence Assistant.

DATASET OVERVIEW
Total customers: {total_customers}
Customers who defaulted: {defaulted}
Customers who did not default: {non_defaulted}
Overall observed default rate: {default_rate:.2%}

AVERAGE CUSTOMER DETAILS
Average age of defaulters: {avg_age_default:.2f}
Average age of non-defaulters: {avg_age_nondefault:.2f}
Average credit limit of defaulters: {format_currency(avg_limit_default)}
Average credit limit of non-defaulters: {format_currency(avg_limit_nondefault)}

REPAYMENT STATUS STATISTICS
{"".join(repayment_context)}

AGE GROUP STATISTICS
{"".join(age_context)}

EDUCATION GROUP STATISTICS
{"".join(education_context)}

MARRIAGE GROUP STATISTICS
{"".join(marriage_context)}

RULES:
1. Use only the dataset statistics supplied above.
2. Never invent numbers, percentages, or subgroup statistics.
3. When comparing default rates, identify the highest numerical value correctly.
4. Distinguish historical observations from future predictions.
5. Do not claim correlation proves causation.
6. If a statistic is unavailable, clearly say so.
7. Explain findings using evidence from the dataset.
8. You may analyse aggregate credit risk and repayment behaviour.
9. Do not make individual lending or credit approval decisions.
10. Keep answers clear, professional, and concise.
11. When comparing repayment statuses, compare statuses from the same PAY column.
12. Do not confuse customer counts with default rates.

IMPORTANT:
All statistics above are calculated from the cleaned historical dataset.
They describe observed relationships, not guaranteed future outcomes.
"""

# =========================================================
# 7. SIDEBAR
# =========================================================

st.sidebar.title("🏦 Navigation")

section = st.sidebar.radio(
    "Choose a section",
    [
        "Overview",
        "Credit Risk Analysis",
        "Repayment Behaviour",
        "Customer Segmentation",
        "Credit Default Prediction",
        "Ask Banking AI"
    ]
)

st.sidebar.divider()

st.sidebar.subheader("Dataset Information")
st.sidebar.write(f"Customers: {total_customers:,}")
st.sidebar.write(f"Columns: {len(data[0])}")
st.sidebar.write("Source: Cleaned credit card dataset")

# =========================================================
# 8. PAGE HEADER
# =========================================================

st.title("🏦 Banking Intelligence AI")
st.caption("Credit Card Default Analysis | SQL + Python + GenAI")

# =========================================================
# 9. OVERVIEW
# =========================================================

if section == "Overview":

    st.header("Banking Portfolio Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Customers", f"{total_customers:,}")
    col2.metric("Customers Defaulted", f"{defaulted:,}")
    col3.metric("Non-Defaulters", f"{non_defaulted:,}")
    col4.metric("Default Rate", f"{default_rate:.2%}")

    st.divider()

    st.subheader("Customer Default Distribution")

    st.write(f"Defaulters: {defaulted:,} ({default_rate:.2%})")
    st.progress(min(default_rate, 1.0))

    st.write(f"Non-defaulters: {non_defaulted:,} ({non_default_rate:.2%})")
    st.progress(min(non_default_rate, 1.0))

    st.divider()

    st.subheader("Portfolio Insights")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Average Age of Defaulters", f"{avg_age_default:.2f} years")
        st.metric("Average Age of Non-Defaulters", f"{avg_age_nondefault:.2f} years")

    with col2:
        st.metric("Average Credit Limit - Defaulters", format_currency(avg_limit_default))
        st.metric("Average Credit Limit - Non-Defaulters", format_currency(avg_limit_nondefault))

# =========================================================
# 10. CREDIT RISK ANALYSIS
# =========================================================

elif section == "Credit Risk Analysis":

    st.header("Credit Risk Analysis")

    st.subheader("Default Rate by Age Group")

    for label, stats in age_analysis.items():
        st.write(
            f"**{label}** — "
            f"{stats['customers']:,} customers | "
            f"{stats['defaults']:,} defaults | "
            f"{stats['rate']:.2%} default rate"
        )

        st.progress(min(stats["rate"], 1.0))

    st.divider()

    st.subheader("Default Rate by Education Level")

    for education, group in sorted(education_analysis.items()):
        defaults = sum(
            1 for row in group
            if number(row, "default_payment") == 1
        )

        rate = defaults / len(group) if group else 0
        label = education_names.get(education, "Other")

        st.write(
            f"**{label} (Code {education})** — "
            f"{len(group):,} customers | "
            f"{defaults:,} defaults | "
            f"{rate:.2%} default rate"
        )

        st.progress(min(rate, 1.0))

    st.divider()

    st.subheader("Average Credit Limit Comparison")

    col1, col2 = st.columns(2)

    col1.metric("Defaulters", format_currency(avg_limit_default))
    col2.metric("Non-Defaulters", format_currency(avg_limit_nondefault))

# =========================================================
# 11. REPAYMENT BEHAVIOUR
# =========================================================

elif section == "Repayment Behaviour":

    st.header("Repayment Behaviour Analysis")

    st.write(
        "Explore the historical relationship between repayment "
        "statuses and observed customer defaults."
    )

    selected_column = st.selectbox(
        "Select repayment status column",
        repayment_columns
    )

    selected_stats = repayment_analysis[selected_column]

    st.subheader(f"Default Rate by {selected_column}")

    ordered = sorted(
        selected_stats.items(),
        key=lambda item: float(item[0])
    )

    for status, stats in ordered:

        st.write(
            f"**Status {status}** — "
            f"{stats['customers']:,} customers | "
            f"{stats['defaults']:,} defaults | "
            f"{stats['rate']:.2%} observed default rate"
        )

        st.progress(min(stats["rate"], 1.0))

    if ordered:
        highest_status, highest_stats = max(
            ordered,
            key=lambda item: item[1]["rate"]
        )

        st.info(
            f"Highest observed default rate in {selected_column}: "
            f"Status {highest_status} "
            f"({highest_stats['rate']:.2%})."
        )

    st.divider()

    st.subheader("Repayment Status Explanation")

    st.write("""
    - Negative values generally represent payment made in advance.
    - 0 represents payment on time.
    - Positive values represent payment delay in months.
    - Higher positive values indicate longer delays.

    These are historical dataset observations, not guarantees
    about future customer behaviour.
    """)

# =========================================================
# 12. CUSTOMER SEGMENTATION
# =========================================================

elif section == "Customer Segmentation":

    st.header("Customer Segmentation")

    st.subheader("Age Distribution")

    for label, stats in age_analysis.items():
        st.write(f"**{label}:** {stats['customers']:,} customers")

        st.progress(
            stats["customers"] / total_customers
            if total_customers else 0
        )

    st.divider()

    st.subheader("Marriage Category Distribution")

    for code, count in sorted(marriage_counts.items()):
        label = marriage_names.get(code, "Other")

        st.write(f"**{label} (Code {code}):** {count:,} customers")

        st.progress(
            count / total_customers
            if total_customers else 0
        )

    st.divider()

    st.subheader("Education Distribution")

    for education, group in sorted(education_analysis.items()):
        label = education_names.get(education, "Other")

        st.write(
            f"**{label} (Code {education}):** "
            f"{len(group):,} customers"
        )

        st.progress(
            len(group) / total_customers
            if total_customers else 0
        )


# =========================================================
# 13. CREDIT DEFAULT PREDICTION
# =========================================================

elif section == "Credit Default Prediction":

    st.header("Credit Default Prediction")
    st.write(
        "Estimate the model's predicted default probability for a customer "
        "profile using the trained Random Forest model."
    )

    @st.cache_resource
    def load_prediction_model():
        package = joblib.load(MODEL_PATH)

        if isinstance(package, dict):
            prediction_model = package.get("model")
            model_features = package.get("feature_columns")
        else:
            prediction_model = package
            model_features = None

        if prediction_model is None:
            raise ValueError("The saved model package does not contain a model.")

        if not model_features:
            model_features = [
                column for column in data[0].keys()
                if column not in ("ID", "default_payment")
            ]

        return prediction_model, model_features

    if not os.path.exists(MODEL_PATH):
        st.error(f"Saved model not found: {MODEL_PATH}")
        st.info(
            "Make sure random_forest_credit_default.pkl is inside "
            "the python/outputs folder."
        )
    else:
        try:
            prediction_model, model_features = load_prediction_model()

            missing_features = [
                feature for feature in model_features
                if feature not in data[0]
            ]

            if missing_features:
                st.error(
                    "The model expects columns that are missing from the dataset: "
                    + ", ".join(missing_features)
                )
            else:
                st.caption(
                    f"Model: Random Forest | Input features: {len(model_features)}"
                )

                st.info(
                    "The form starts with values from the first dataset record. "
                    "Change the values to test a different customer profile."
                )

                with st.form("credit_default_prediction_form"):
                    st.subheader("Customer Information")
                    input_values = {}
                    input_columns = st.columns(3)

                    for index, feature in enumerate(model_features):
                        default_value = number(data[0], feature, 0)
                        column = input_columns[index % 3]

                        with column:
                            input_values[feature] = st.number_input(
                                feature,
                                value=float(default_value),
                                step=1.0,
                                key=f"prediction_input_{feature}"
                            )

                    risk_threshold = st.slider(
                        "Risk classification threshold",
                        min_value=0.10,
                        max_value=0.90,
                        value=0.50,
                        step=0.05,
                        help=(
                            "This threshold changes the displayed risk category. "
                            "It does not retrain the model."
                        )
                    )

                    submitted = st.form_submit_button(
                        "Predict Default Risk",
                        type="primary",
                        use_container_width=True
                    )

                if submitted:
                    ordered_values = []

                    for feature in model_features:
                        value = input_values[feature]
                        # The dataset features are numeric. Preserve integer
                        # inputs where possible; otherwise retain decimal values.
                        if float(value).is_integer():
                            value = int(value)
                        ordered_values.append(value)

                    try:
                        probabilities = prediction_model.predict_proba(
                            [ordered_values]
                        )[0]

                        classes = list(prediction_model.classes_)
                        default_class_index = classes.index(1)
                        default_probability = float(
                            probabilities[default_class_index]
                        )

                        predicted_default = (
                            default_probability >= risk_threshold
                        )

                        st.divider()
                        st.subheader("Prediction Result")

                        result_col1, result_col2 = st.columns(2)
                        result_col1.metric(
                            "Estimated Default Probability",
                            f"{default_probability:.2%}"
                        )
                        result_col2.metric(
                            "Selected Threshold",
                            f"{risk_threshold:.0%}"
                        )

                        st.progress(
                            max(0.0, min(default_probability, 1.0))
                        )

                        if predicted_default:
                            st.error(
                                "Higher predicted default risk at the selected "
                                "threshold."
                            )
                        else:
                            st.success(
                                "Lower predicted default risk at the selected "
                                "threshold."
                            )

                        st.caption(
                            "This is a model estimate based on historical data. "
                            "It is not a lending decision or a guarantee of future "
                            "customer behaviour."
                        )

                    except Exception as prediction_error:
                        st.error(
                            f"Prediction failed: {prediction_error}"
                        )

                if hasattr(prediction_model, "feature_importances_"):
                    st.divider()
                    st.subheader("Top Model Features")

                    importance_pairs = sorted(
                        zip(
                            model_features,
                            prediction_model.feature_importances_
                        ),
                        key=lambda item: item[1],
                        reverse=True
                    )[:10]

                    for feature, importance in importance_pairs:
                        st.write(
                            f"**{feature}** — {importance:.4f}"
                        )
                        st.progress(
                            max(0.0, min(float(importance), 1.0))
                        )

        except Exception as model_error:
            st.error(f"Could not load the prediction model: {model_error}")


# =========================================================
# 14. ASK BANKING AI
# =========================================================

elif section == "Ask Banking AI":

    st.header("Ask Banking AI")

    st.write(
        "Ask questions about customer defaults, repayment behaviour, "
        "credit risk, education groups and marriage categories."
    )

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input(
        "Ask a question about your banking dataset..."
    )

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        messages = [
            {
                "role": "system",
                "content": dataset_context
            }
        ]

        messages.extend(st.session_state.messages[-10:])

        try:
            payload = {
                "model": MODEL_NAME,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": 0.2
                }
            }

            request = urllib.request.Request(
                OLLAMA_URL,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json"
                },
                method="POST"
            )

            with st.chat_message("assistant"):
                with st.spinner("Banking AI is analysing your question..."):

                    with urllib.request.urlopen(
                        request,
                        timeout=180
                    ) as response:

                        result = json.loads(
                            response.read().decode("utf-8")
                        )

                    answer = result.get(
                        "message", {}
                    ).get(
                        "content",
                        "The AI returned an empty response."
                    )

                    st.markdown(answer)

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

        except urllib.error.HTTPError as error:

            details = error.read().decode(
                "utf-8",
                errors="replace"
            )

            st.error(
                f"Ollama HTTP error {error.code}: {details}"
            )

        except Exception as error:

            st.error(
                f"Could not connect to Ollama: {error}"
            )

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# =========================================================
# 15. FOOTER
# =========================================================

st.divider()

st.caption(
    "Banking Intelligence AI | Python | Streamlit | Ollama | Llama 3.2"
)
