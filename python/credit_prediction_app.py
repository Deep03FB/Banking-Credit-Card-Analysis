
import csv
import os
import joblib
import streamlit as st

# ==================================================
# 1. PROJECT PATHS
# ==================================================

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_FILE = os.path.join(
    PROJECT_ROOT,
    "clean_credit_customers.csv"
)

MODEL_FILE = os.path.join(
    PROJECT_ROOT,
    "python",
    "outputs",
    "random_forest_credit_default.pkl"
)

# ==================================================
# 2. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Credit Default Risk Prediction",
    page_icon="🏦",
    layout="wide"
)

st.title("🏦 Credit Card Default Risk Prediction")

st.write(
    "Enter customer financial details to estimate "
    "the probability of credit card payment default."
)

# ==================================================
# 3. LOAD DATASET
# ==================================================

@st.cache_data
def load_data():
    with open(
        DATA_FILE,
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as file:
        reader = csv.DictReader(file, delimiter=";")
        return list(reader)


# ==================================================
# 4. LOAD TRAINED MODEL
# ==================================================

@st.cache_resource
def load_model():

    package = joblib.load(MODEL_FILE)

    if isinstance(package, dict):

        model = (
            package.get("model")
            or package.get("random_forest_model")
            or package.get("classifier")
        )

        if model is None:
            raise ValueError(
                "Could not find the trained model in the saved file."
            )

        feature_columns = package.get("feature_columns")

        return model, feature_columns

    return package, None


# ==================================================
# 5. CHECK FILES AND LOAD MODEL
# ==================================================

if not os.path.exists(DATA_FILE):
    st.error(f"Dataset not found: {DATA_FILE}")
    st.stop()

if not os.path.exists(MODEL_FILE):
    st.error(f"Trained model not found: {MODEL_FILE}")
    st.stop()

try:
    data = load_data()
    model, saved_feature_columns = load_model()

except Exception as error:
    st.error(f"Unable to load project files: {error}")
    st.stop()

if not data:
    st.error("The dataset is empty.")
    st.stop()


# ==================================================
# 6. FEATURE COLUMNS
# ==================================================

if saved_feature_columns:
    feature_columns = list(saved_feature_columns)

else:
    feature_columns = [
        column
        for column in data[0].keys()
        if column not in ("ID", "default_payment")
    ]

if not hasattr(model, "predict"):
    st.error("The loaded model does not support prediction.")
    st.stop()

if (
    hasattr(model, "n_features_in_")
    and len(feature_columns) != model.n_features_in_
):
    st.error(
        "The number of input features does not match "
        "the trained model."
    )
    st.stop()


# ==================================================
# 7. CUSTOMER INFORMATION FORM
# ==================================================

st.divider()
st.subheader("Customer Information")

st.info(
    "The form uses the first dataset record as its starting values. "
    "Change the values to test another customer profile."
)

customer_values = {}
first_record = data[0]

with st.form("customer_prediction_form"):

    columns = st.columns(3)

    for index, feature in enumerate(feature_columns):

        with columns[index % 3]:

            try:
                default_value = float(first_record[feature])
            except (ValueError, TypeError):
                default_value = 0.0

            customer_values[feature] = st.number_input(
                feature,
                value=default_value,
                format="%.2f",
                key=f"customer_{feature}"
            )

    submitted = st.form_submit_button(
        "Predict Default Risk",
        use_container_width=True
    )


# ==================================================
# 8. PREDICTION
# ==================================================

if submitted:

    try:

        input_values = [
            customer_values[feature]
            for feature in feature_columns
        ]

        prediction = model.predict([input_values])[0]

        probability = None

        if hasattr(model, "predict_proba"):

            probabilities = model.predict_proba(
                [input_values]
            )[0]

            classes = list(model.classes_)

            if 1 in classes:
                probability = float(
                    probabilities[classes.index(1)]
                )

        # ==========================================
        # 9. PREDICTION RESULTS
        # ==========================================

        st.divider()
        st.subheader("Prediction Results")

        if int(prediction) == 1:
            st.error(
                "⚠️ Predicted Result: HIGHER DEFAULT RISK"
            )
        else:
            st.success(
                "✅ Predicted Result: LOWER DEFAULT RISK"
            )

        if probability is not None:

            st.metric(
                "Estimated Default Probability",
                f"{probability * 100:.2f}%"
            )

            st.progress(
                max(0.0, min(1.0, probability))
            )

            if probability >= 0.50:
                st.warning(
                    "The model estimates a higher probability "
                    "of payment default."
                )
            else:
                st.info(
                    "The model estimates a lower probability "
                    "of payment default."
                )

        else:
            st.info(
                "Probability estimates are not available "
                "for this model."
            )

        # ==========================================
        # 10. MODEL EXPLAINABILITY
        # ==========================================

        st.divider()
        st.subheader("Top Factors Influencing Default Risk")

        if hasattr(model, "feature_importances_"):

            importance = sorted(
                zip(
                    feature_columns,
                    model.feature_importances_
                ),
                key=lambda item: item[1],
                reverse=True
            )

            st.write(
                "These features have the highest overall "
                "importance in the Random Forest model."
            )

            for feature, score in importance[:10]:

                st.write(
                    f"**{feature}** — {score * 100:.2f}%"
                )

                st.progress(float(score))

            st.caption(
                "Feature importance describes the model overall. "
                "It does not prove that a particular feature caused "
                "this individual customer's prediction."
            )

        else:
            st.info(
                "Feature importance is not available for this model."
            )

        # ==========================================
        # 11. DISCLAIMER
        # ==========================================

        st.divider()

        st.caption(
            "This is an educational machine-learning demonstration, "
            "not a real lending or credit approval decision."
        )

    except Exception as error:
        st.error(f"Prediction failed: {error}")


# ==================================================
# 12. FOOTER
# ==================================================

st.divider()

st.caption(
    "Banking Credit Card Analysis | Python | Streamlit | "
    "Random Forest"
)
