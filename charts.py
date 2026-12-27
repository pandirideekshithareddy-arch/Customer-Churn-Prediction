"""All dashboard charts (interactive Plotly charts)."""
import pandas as pd
import plotly.express as px
import streamlit as st

from ui import CYAN, PURPLE, RED

# "No" (stayed) is cyan and "Yes" (churned) is red in every chart
COLORS = {"No": CYAN, "Yes": RED}
NAMES = {"No": "Stayed", "Yes": "Churned"}


def show(fig, title):
    """Apply one common style to a chart and display it."""
    fig.update_layout(
        title=title, height=380, margin=dict(l=60, r=20, t=90, b=60),
        legend=dict(orientation="h", y=1.12, x=0),
        paper_bgcolor="rgba(23,33,68,.85)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#E8ECF8", family="Inter, sans-serif"), legend_title_text="",
    )
    fig.update_xaxes(automargin=True)
    fig.update_yaxes(gridcolor="#26335f", automargin=True)
    st.plotly_chart(fig, width="stretch", theme=None, config={"displaylogo": False})


def dashboard_charts(df):
    data = df.assign(Status=df["Churn"].map(NAMES))
    colors = {NAMES[key]: value for key, value in COLORS.items()}
    left, right = st.columns(2)
    order = {"Status": ["Stayed", "Churned"]}  # same legend order everywhere

    counts = data["Status"].value_counts().reset_index(name="Customers")
    with left:
        fig = px.bar(counts, x="Status", y="Customers", color="Status",
                     color_discrete_map=colors, category_orders=order, text_auto=True)
        show(fig, "Customer Churn Distribution")

    with right:
        fig = px.pie(counts, names="Status", values="Customers", hole=0.65,
                     color="Status", color_discrete_map=colors, category_orders=order)
        show(fig, "Customer Churn Rate (%)")

    contract = data.groupby(["Contract", "Status"]).size().reset_index(name="Customers")
    with left:
        fig = px.bar(contract, x="Contract", y="Customers", color="Status",
                     barmode="group", color_discrete_map=colors, category_orders=order, text_auto=True)
        show(fig, "Churn by Contract Type")

    monthly = data.groupby("Status")["MonthlyCharges"].mean().reset_index()
    with right:
        fig = px.bar(monthly, x="Status", y="MonthlyCharges", color="Status",
                     color_discrete_map=colors, category_orders=order, text_auto=".2f",
                     labels={"MonthlyCharges": "Average monthly charges"})
        show(fig, "Average Monthly Charges")
