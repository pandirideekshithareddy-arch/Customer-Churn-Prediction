import joblib
import pandas as pd
import streamlit as st

import ui
from charts import dashboard_charts

st.set_page_config(page_title="Customer Churn Intelligence", page_icon="📊", layout="wide")
ui.load_styles()


# ---------- Loading (cached, so files are read only once) ----------
@st.cache_resource
def load_model():
    model = joblib.load("models/churn_model.pkl")
    feature_columns = joblib.load("models/feature_columns.pkl")
    return model, feature_columns


@st.cache_data
def load_data():
    return pd.read_csv("dataset/Telco-Customer-Churn.csv")


def get_risk(probability):
    if probability >= 70:
        return "High"
    elif probability >= 40:
        return "Medium"
    return "Low"


# ---------- Page 1: Dashboard ----------
def dashboard_page():
    df = load_data()
    total = len(df)
    churned = (df["Churn"] == "Yes").sum()
    retained = (df["Churn"] == "No").sum()

    ui.cards([
        ("👥", "Total Customers", f"{total:,}", ui.BLUE),
        ("📉", "Churned Customers", f"{churned:,}", ui.RED),
        ("🤝", "Retained Customers", f"{retained:,}", ui.GREEN),
        ("📊", "Churn Rate", f"{churned / total * 100:.2f}%", ui.PURPLE),
    ])
    dashboard_charts(df)
    st.info("Use the Churn Prediction page to analyze individual customers.")


# ---------- Page 2: Prediction ----------
def customer_form():
    """Draw the input form and return the customer's details."""
    yes_no = ["Yes", "No"]
    profile, services, billing = st.columns(3)

    with profile.container(border=True):
        st.subheader("👤 Profile")
        gender = st.selectbox("Gender", ["Female", "Male"])
        senior = st.selectbox("Senior Citizen", [0, 1],
                              format_func=lambda v: "Yes" if v == 1 else "No")
        partner = st.selectbox("Partner", yes_no)
        dependents = st.selectbox("Dependents", yes_no)
        tenure = st.slider("Tenure (Months)", 0, 72, 12)

    with services.container(border=True):
        st.subheader("📡 Services")
        phone = st.selectbox("Phone Service", yes_no)
        if phone == "Yes":
            multiple = st.selectbox("Multiple Lines", ["No", "Yes"])
        else:
            multiple = st.selectbox("Multiple Lines", ["No phone service"], disabled=True)
        internet = st.selectbox("Internet Service", ["DSL", "Fiber optic", "No"])

        def internet_option(label):
            # Without internet, the only valid answer is "No internet service"
            if internet == "No":
                return st.selectbox(label, ["No internet service"], disabled=True)
            return st.selectbox(label, yes_no)

        security = internet_option("Online Security")
        backup = internet_option("Online Backup")
        protection = internet_option("Device Protection")
        support = internet_option("Tech Support")
        tv = internet_option("Streaming TV")
        movies = internet_option("Streaming Movies")

    with billing.container(border=True):
        st.subheader("💳 Billing")
        contract = st.selectbox("Contract", ["Month-to-month", "One year", "Two year"])
        paperless = st.selectbox("Paperless Billing", yes_no)
        payment = st.selectbox("Payment Method", [
            "Electronic check", "Mailed check",
            "Bank transfer (automatic)", "Credit card (automatic)"])
        monthly = st.number_input("Monthly Charges", min_value=0.0, value=70.0)
        total = st.number_input("Total Charges", min_value=0.0, value=840.0)

    return {
        "gender": gender, "SeniorCitizen": senior, "Partner": partner,
        "Dependents": dependents, "tenure": tenure, "PhoneService": phone,
        "MultipleLines": multiple, "InternetService": internet,
        "OnlineSecurity": security, "OnlineBackup": backup,
        "DeviceProtection": protection, "TechSupport": support,
        "StreamingTV": tv, "StreamingMovies": movies, "Contract": contract,
        "PaperlessBilling": paperless, "PaymentMethod": payment,
        "MonthlyCharges": monthly, "TotalCharges": total,
    }


def get_suggestions(details, probability):
    """Rule-based retention ideas. Returns a list of (icon, text)."""
    if probability < 40:
        return [("🎁", "Provide loyalty rewards."),
                ("😊", "Maintain good customer service."),
                ("⬆️", "Offer suitable upgrades.")]

    suggestions = []
    if details["Contract"] == "Month-to-month":
        suggestions.append(("📝", "Offer a one-year contract discount."))
    if details["MonthlyCharges"] > 70:
        suggestions.append(("💰", "Provide a special discount."))
    if details["OnlineSecurity"] == "No":
        suggestions.append(("🔒", "Offer online security services."))
    if details["TechSupport"] == "No":
        suggestions.append(("🛠️", "Provide a free technical support trial."))

    if probability >= 70:
        suggestions.append(("📞", "Contact the customer personally."))
        suggestions.append(("📦", "Suggest a better subscription plan."))
    else:
        suggestions.append(("✉️", "Send personalized offers."))
        suggestions.append(("🎧", "Improve customer support."))
    return suggestions


def prediction_page(model, feature_columns):
    st.header("Enter Customer Details")
    details = customer_form()

    if st.button("✨ Predict Customer Churn", width="stretch"):
        # Same preparation and prediction as before
        customer = pd.get_dummies(pd.DataFrame([details]))
        customer = customer.reindex(columns=feature_columns, fill_value=0)
        prediction = model.predict(customer)[0]
        probability = model.predict_proba(customer)[0][1] * 100
        risk = get_risk(probability)

        st.header("Prediction Result")
        left, right = st.columns([1, 1])
        with left:
            ui.gauge(probability, risk)
        with right:
            if prediction == 1:
                st.error("⚠️ Customer is likely to leave!")
            else:
                st.success("✅ Customer is likely to stay!")
            st.write("**Risk levels:** 🟢 Low: below 40% · "
                     "🟡 Medium: 40% to below 70% · 🔴 High: 70% or more")

        st.subheader("💡 Customer Retention Suggestions")
        ui.recommendation_cards(get_suggestions(details, probability), ui.RISK_COLORS[risk])


# ---------- Page 3: Risk analysis ----------
def risk_page(model, feature_columns):
    st.header("Customer Risk Analysis")

    df = load_data().copy()
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    df = df.dropna().copy()

    customer_data = df.drop(columns=["customerID", "Churn"])
    customer_data = pd.get_dummies(customer_data, drop_first=True)
    customer_data = customer_data.reindex(columns=feature_columns, fill_value=0)
    probabilities = model.predict_proba(customer_data)[:, 1]

    results = pd.DataFrame({
        "Customer ID": df["customerID"],
        "Churn Probability (%)": (probabilities * 100).round(2),
    })
    results["Risk Level"] = results["Churn Probability (%)"].apply(get_risk)

    counts = results["Risk Level"].value_counts()
    ui.cards([
        ("🔴", "High Risk", f"{counts.get('High', 0):,}", ui.RED),
        ("🟡", "Medium Risk", f"{counts.get('Medium', 0):,}", ui.AMBER),
        ("🟢", "Low Risk", f"{counts.get('Low', 0):,}", ui.GREEN),
    ])
    st.caption("Scores cover the whole dataset, including customers who already left "
               "and records used to train the model.")

    st.subheader("Customer Risk Details")
    selected = st.selectbox("Filter by Risk Level", ["All", "High", "Medium", "Low"])
    filtered = results if selected == "All" else results[results["Risk Level"] == selected]

    st.dataframe(
        filtered, width="stretch", hide_index=True,
        column_config={"Churn Probability (%)": st.column_config.ProgressColumn(
            min_value=0, max_value=100, format="%.2f%%")},
    )
    st.download_button("📥 Download Risk Report",
                       data=filtered.to_csv(index=False).encode("utf-8"),
                       file_name="customer_risk_report.csv", mime="text/csv")


# ---------- Page 4: About ----------
def about_page():
    st.header("About Our Project")
    st.write("AI-Based Customer Churn Prediction and Retention System uses Machine "
             "Learning to identify customers who may stop using a company's services.")
    ui.cards([
        ("🌲", "Algorithm", "Random Forest", ui.PURPLE),
        ("🎯", "Objective", "Retention", ui.CYAN),
    ])
    st.write("**Technologies:** Python, Pandas, NumPy, Scikit-learn, Streamlit, Plotly, Joblib")
    st.write("**Goal:** Predict customer churn and recommend retention strategies.")


# ---------- Sidebar and navigation ----------
PAGES = {
    "Dashboard": ":material/dashboard:",
    "Churn Prediction": ":material/online_prediction:",
    "Customer Risk Analysis": ":material/warning:",
    "About Project": ":material/info:",
}

st.sidebar.title("📊 Churn Intelligence")
page = st.sidebar.radio("Navigation", list(PAGES),
                        format_func=lambda name: f"{PAGES[name]} {name}")
st.sidebar.divider()
st.sidebar.caption("AI Customer Retention System | Python ML Project")

ui.header()
model, feature_columns = load_model()

if page == "Dashboard":
    dashboard_page()
elif page == "Churn Prediction":
    prediction_page(model, feature_columns)
elif page == "Customer Risk Analysis":
    risk_page(model, feature_columns)
else:
    about_page()
