
import streamlit as st
import pandas as pd
import joblib
import os

# Page configuration
st.set_page_config(
    page_title="Customer Churn Prediction",
    page_icon="📊",
    layout="wide"
)

# Load trained model
model = joblib.load("models/churn_model.pkl")
feature_columns = joblib.load("models/feature_columns.pkl")

# Application title
st.title("📊 AI-Based Customer Churn Prediction")
st.subheader("Customer Retention and Risk Analysis System")

st.write(
    "Predict customer churn using Machine Learning "
    "and identify customers who need retention support."
)

# Sidebar navigation
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Page",
    ["Dashboard", "Churn Prediction", "Customer Risk Analysis", "About Project"]
)

# Dashboard page

if page == "Dashboard":

    st.header("📊 Customer Analytics Dashboard")

    # Load customer dataset
    df = pd.read_csv("dataset/Telco-Customer-Churn.csv")

    # Calculate statistics
    total_customers = len(df)
    churned_customers = (df["Churn"] == "Yes").sum()
    retained_customers = (df["Churn"] == "No").sum()

    churn_rate = (churned_customers / total_customers) * 100

    # Display metrics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Customers", total_customers)
    col2.metric("Churned Customers", churned_customers)
    col3.metric("Retained Customers", retained_customers)
    col4.metric("Churn Rate", f"{churn_rate:.2f}%")

    st.divider()

    # Customer distribution
    st.subheader("Customer Churn Distribution")
    churn_data = (
        df["Churn"]
        .value_counts()
        .rename_axis("Churn Status")
        .reset_index(name="Customers")
    )

    st.bar_chart(
        churn_data,
        x="Churn Status",
        y="Customers"
    )
    # Contract analysis
    st.subheader("Churn by Contract Type")

    contract_data = pd.crosstab(
        df["Contract"],
        df["Churn"]
    )

    st.bar_chart(contract_data)

    # Monthly charges analysis
    st.subheader("Average Monthly Charges")

    monthly_data = df.groupby("Churn")[
        "MonthlyCharges"
    ].mean()

    st.bar_chart(monthly_data)
    st.subheader("📈 Customer Churn Rate")

    churn_rate_data = df["Churn"].value_counts(
        normalize=True
    ) * 100

    st.bar_chart(churn_rate_data)

    st.write(
        "This chart displays the percentage of customers "
        "who left and customers who stayed."
    )
    st.success("Customer analytics loaded successfully!")

    st.header("Customer Churn Dashboard")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Customers", total_customers)

    col2.metric("Churned Customers", churned_customers)

    col3.metric("Retained Customers", retained_customers)

    col4.metric("Churn Rate", f"{churn_rate:.2f}%")

    st.info(
        "Use the Churn Prediction page to analyze individual customers."
    )

# Prediction page
elif page == "Churn Prediction":

    st.header("Enter Customer Details")

    col1, col2 = st.columns(2)

    with col1:

        gender = st.selectbox("Gender", ["Female", "Male"])

        senior = st.selectbox(
            "Senior Citizen", [0, 1]
        )

        partner = st.selectbox(
            "Partner", ["Yes", "No"]
        )

        dependents = st.selectbox(
            "Dependents", ["Yes", "No"]
        )

        tenure = st.slider(
            "Tenure (Months)", 0, 72, 12
        )

        phone = st.selectbox(
            "Phone Service", ["Yes", "No"]
        )

        multiple = st.selectbox(
            "Multiple Lines", ["No", "Yes", "No phone service"]
        )

        internet = st.selectbox(
            "Internet Service",
            ["DSL", "Fiber optic", "No"]
        )

        security = st.selectbox(
            "Online Security", ["Yes", "No", "No internet service"]
        )

        backup = st.selectbox(
            "Online Backup", ["Yes", "No", "No internet service"]
        )

    with col2:

        protection = st.selectbox(
            "Device Protection", ["Yes", "No", "No internet service"]
        )

        support = st.selectbox(
            "Tech Support", ["Yes", "No", "No internet service"]
        )

        tv = st.selectbox(
            "Streaming TV", ["Yes", "No", "No internet service"]
        )

        movies = st.selectbox(
            "Streaming Movies", ["Yes", "No", "No internet service"]
        )

        contract = st.selectbox(
            "Contract",
            ["Month-to-month", "One year", "Two year"]
        )

        paperless = st.selectbox(
            "Paperless Billing", ["Yes", "No"]
        )

        payment = st.selectbox(
            "Payment Method",
            [
                "Electronic check",
                "Mailed check",
                "Bank transfer (automatic)",
                "Credit card (automatic)"
            ]
        )

        monthly = st.number_input(
            "Monthly Charges", min_value=0.0, value=70.0
        )

        total = st.number_input(
            "Total Charges", min_value=0.0, value=840.0
        )

    if st.button("Predict Customer Churn"):

        # Prepare customer input
        customer = pd.DataFrame([{
            "gender": gender,
            "SeniorCitizen": senior,
            "Partner": partner,
            "Dependents": dependents,
            "tenure": tenure,
            "PhoneService": phone,
            "MultipleLines": multiple,
            "InternetService": internet,
            "OnlineSecurity": security,
            "OnlineBackup": backup,
            "DeviceProtection": protection,
            "TechSupport": support,
            "StreamingTV": tv,
            "StreamingMovies": movies,
            "Contract": contract,
            "PaperlessBilling": paperless,
            "PaymentMethod": payment,
            "MonthlyCharges": monthly,
            "TotalCharges": total
        }])

        # Convert categorical values
        customer_details = customer.copy()
        customer = pd.get_dummies(
            customer)

        # Match training columns
        customer = customer.reindex(
            columns=feature_columns,
            fill_value=0
        )

        # Prediction
        prediction = model.predict(customer)[0]

        probability = model.predict_proba(customer)[0][1] * 100

        st.divider()

        st.header("Prediction Result")

        st.metric(
            "Customer Churn Probability",
            f"{probability:.2f}%"
        )

        if prediction == 1:

            st.error("⚠️ Customer is likely to leave!")
            st.subheader("💡 Customer Retention Suggestions")

        suggestions = []
        if customer_details["Contract"].iloc[0] == "Month-to-month":
            suggestions.append("Offer a one-year contract discount.")

        if customer_details["MonthlyCharges"].iloc[0] > 70:
            suggestions.append("Provide a special discount.")

        if customer_details["OnlineSecurity"].iloc[0] == "No":
            suggestions.append("Offer online security services.")

        if customer_details["TechSupport"].iloc[0] == "No":
            suggestions.append("Provide a free technical support trial.")
        for suggestion in suggestions:
            st.write("✅", suggestion)

            if probability >= 70:
                st.warning("High Churn Risk")
                st.write("Recommended actions:")
                st.write("- Offer a special discount.")
                st.write("- Contact the customer personally.")
                st.write("- Provide a better subscription plan.")

            else:
                st.warning("Potential Churn Risk")
                st.write("Recommended actions:")
                st.write("- Provide personalized offers.")
                st.write("- Improve customer support.")

        else:

            st.success("✅ Customer is likely to stay!")

            st.write("Recommended actions:")
            st.write("- Provide loyalty rewards.")
            st.write("- Maintain good customer service.")
            st.write("- Offer suitable upgrades.")

elif page == "Customer Risk Analysis":
    st.header("⚠️ Customer Risk Analysis")

    df = pd.read_csv("dataset/Telco-Customer-Churn.csv")

    df["TotalCharges"] = pd.to_numeric(
        df["TotalCharges"], errors="coerce"
    )
    df = df.dropna().copy()

    customer_ids = df["customerID"]

    customer_data = df.drop(
        columns=["customerID", "Churn"]
    )

    customer_data = pd.get_dummies(
        customer_data, drop_first=True
    )

    customer_data = customer_data.reindex(
        columns=feature_columns, fill_value=0
    )

    probabilities = model.predict_proba(customer_data)[:, 1]

    results = pd.DataFrame({
        "Customer ID": customer_ids,
        "Churn Probability (%)": (probabilities * 100).round(2)
    })

    def get_risk(probability):
        if probability >= 70:
            return "High"
        elif probability >= 40:
            return "Medium"
        else:
            return "Low"

    results["Risk Level"] = results[
        "Churn Probability (%)"
    ].apply(get_risk)

    st.subheader("Customer Risk Overview")

    high = (results["Risk Level"] == "High").sum()
    medium = (results["Risk Level"] == "Medium").sum()
    low = (results["Risk Level"] == "Low").sum()

    col1, col2, col3 = st.columns(3)

    col1.metric("🔴 High Risk", high)
    col2.metric("🟡 Medium Risk", medium)
    col3.metric("🟢 Low Risk", low)

    st.divider()

    st.subheader("Customer Risk Details")

    selected_risk = st.selectbox(
        "Filter by Risk Level",
        ["All", "High", "Medium", "Low"]
    )

    if selected_risk != "All":
        filtered_results = results[
            results["Risk Level"] == selected_risk
        ]
    else:
        filtered_results = results

    st.dataframe(filtered_results, use_container_width=True)

    csv = filtered_results.to_csv(index=False).encode("utf-8")

    st.download_button(
        "📥 Download Risk Report",
        data=csv,
        file_name="customer_risk_report.csv",
        mime="text/csv"
    )

# About page
elif page == "About Project":

    st.header("About Our Project")

    st.write("""
    AI-Based Customer Churn Prediction and Retention System
    uses Machine Learning to identify customers who may
    stop using a company's services.

    Machine Learning Algorithm: Random Forest Classifier

    Technologies:
    - Python
    - Pandas
    - Scikit-learn
    - Streamlit
    - Joblib

    Objective:
    Predict customer churn and recommend retention strategies.
    """)

st.sidebar.markdown("---")
st.sidebar.caption("AI Customer Retention System | Python ML Project")
