import io

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Small Business Tools", page_icon="??", layout="wide")
st.title("Small Business Tools")

CATEGORIES = {
    "Groceries": ["carrefour", "grocery", "supermarket", "lulu", "walmart"],
    "Transport": ["uber", "taxi", "careem", "shell", "fuel", "petrol", "parking"],
    "Food & Drink": ["starbucks", "restaurant", "cafe", "mcdonald", "pizza"],
    "Subscriptions": ["netflix", "spotify", "subscription"],
    "Bills & Utilities": ["electricity", "water", "internet", "phone", "bill"],
    "Shopping": ["amazon", "ikea", "store"],
    "Rent": ["rent"],
}


def categorize(description, amount):
    if amount > 0:
        return "Income"
    text = str(description).lower()
    for category, words in CATEGORIES.items():
        if any(w in text for w in words):
            return category
    return "Other"


def guess(columns, words):
    for i, col in enumerate(columns):
        if any(w in col.lower() for w in words):
            return i
    return 0


tab1, tab2, tab3 = st.tabs(["Bank Statement", "WhatsApp Orders", "Invoices"])

with tab1:
    st.subheader("Bank statement to categorized expenses")
    st.caption("Upload a CSV. It is processed in memory and never saved.")
    uploaded = st.file_uploader("Bank statement (CSV)", type="csv")

    if uploaded:
        raw = pd.read_csv(uploaded, dtype=str)
        cols = list(raw.columns)

        c1, c2, c3 = st.columns(3)
        date_col = c1.selectbox("Date column", cols, index=guess(cols, ["date"]))
        desc_col = c2.selectbox("Description column", cols, index=guess(cols, ["desc", "detail", "narr", "merchant"]))
        amt_col = c3.selectbox("Amount column", cols, index=guess(cols, ["amount", "value"]))

        df = pd.DataFrame({
            "date": pd.to_datetime(raw[date_col], errors="coerce", dayfirst=True),
            "description": raw[desc_col],
            "amount": pd.to_numeric(
                raw[amt_col].astype(str).str.replace(r"[^\d.\-]", "", regex=True),
                errors="coerce",
            ),
        })
        before = len(df)
        df = df.dropna(subset=["date", "amount"]).copy()
        if before - len(df):
            st.warning(f"Skipped {before - len(df)} rows with an unreadable date or amount.")

        df["category"] = [categorize(d, a) for d, a in zip(df["description"], df["amount"])]
        df["month"] = df["date"].dt.to_period("M").astype(str)

        income = df.loc[df["amount"] > 0, "amount"].sum()
        spent = -df.loc[df["amount"] < 0, "amount"].sum()
        m1, m2, m3 = st.columns(3)
        m1.metric("Total income", f"{income:,.2f}")
        m2.metric("Total spending", f"{spent:,.2f}")
        m3.metric("Net", f"{income - spent:,.2f}")

        by_cat = (
            (-df[df["amount"] < 0].groupby("category")["amount"].sum())
            .sort_values(ascending=False)
            .reset_index()
            .rename(columns={"amount": "spent"})
        )
        monthly = pd.DataFrame({
            "income": df[df["amount"] > 0].groupby("month")["amount"].sum(),
            "spending": -df[df["amount"] < 0].groupby("month")["amount"].sum(),
        }).fillna(0).reset_index()

        left, right = st.columns(2)
        left.markdown("**Spending by category**")
        left.dataframe(by_cat, hide_index=True)
        left.bar_chart(by_cat.set_index("category"))
        right.markdown("**By month**")
        right.dataframe(monthly, hide_index=True)

        st.markdown("**All transactions**")
        shown = df[["date", "description", "amount", "category"]].copy()
        shown["date"] = shown["date"].dt.strftime("%Y-%m-%d")
        st.dataframe(shown, hide_index=True)

        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            by_cat.to_excel(writer, sheet_name="By Category", index=False)
            monthly.to_excel(writer, sheet_name="By Month", index=False)
            shown.to_excel(writer, sheet_name="Transactions", index=False)
        st.download_button(
            "Download Excel report",
            data=buffer.getvalue(),
            file_name="expense_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

with tab2:
    st.info("Coming soon: turn an exported WhatsApp chat into an order sheet.")

with tab3:
    st.info("Coming soon: turn invoice PDFs into one Excel table.")
