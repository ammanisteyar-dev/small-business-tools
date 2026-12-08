import io
import re

import pandas as pd
import streamlit as st

from dates import parse_series

LINE = re.compile(
    r"^\[?(\d{1,2}[/.]\d{1,2}[/.]\d{2,4}),?\s+"
    r"(\d{1,2}:\d{2}(?::\d{2})?(?:\s?[APap][Mm])?)\]?\s*-?\s*"
    r"([^:]+?):\s(.*)$"
)
ITEM = re.compile(
    r"(\d+)\s*(?:(?:x|pcs|pieces|boxes|box)\b)?\s*([a-zA-Z][a-zA-Z ]*?)"
    r"(?=\s*(?:,|\band\b|\.|&|!|$))",
    re.I,
)
SKIP = {"pm", "am", "kg", "g"}


def parse_chat(text):
    messages = []
    for raw in text.splitlines():
        line = raw.replace("\u200e", "").replace("\u202f", " ").strip()
        m = LINE.match(line)
        if m:
            messages.append(
                {"date": m.group(1), "sender": m.group(3).strip(), "text": m.group(4)}
            )
        elif messages and line:
            messages[-1]["text"] += " " + line
    return messages


def extract_items(text):
    found = []
    for qty, item in ITEM.findall(text):
        item = re.sub(
            r"\b(please|pls|thanks|thank you|for)\b.*$", "", item, flags=re.I
        ).strip().lower()
        if item and item not in SKIP:
            found.append((int(qty), item))
    return found


def render():
    st.subheader("WhatsApp orders to order sheet")
    st.caption(
        "In WhatsApp use Export chat (without media) and upload the .txt file. "
        "It is processed in memory and never saved."
    )
    uploaded = st.file_uploader("WhatsApp chat export (.txt)", type="txt", key="wa_upload")
    if not uploaded:
        return

    text = uploaded.getvalue().decode("utf-8", errors="ignore")
    messages = parse_chat(text)
    if not messages:
        st.error("No messages found. Make sure this is a WhatsApp chat export (.txt).")
        return

    senders = sorted({m["sender"] for m in messages})
    ignore = st.multiselect(
        "Ignore messages from (for example, your own name or shop name)",
        senders,
        key="wa_ignore",
    )

    rows = []
    for m in messages:
        if m["sender"] in ignore:
            continue
        for qty, item in extract_items(m["text"]):
            rows.append(
                {"date": m["date"], "customer": m["sender"], "item": item, "quantity": qty}
            )

    if not rows:
        st.warning("No orders found. Try ignoring your own messages, or check the file.")
        return

    orders = pd.DataFrame(rows)
    orders["date"] = parse_series(orders["date"]).dt.strftime("%Y-%m-%d")
    totals = (
        orders.groupby("item", as_index=False)["quantity"]
        .sum()
        .sort_values("quantity", ascending=False)
    )
    by_customer = orders.pivot_table(
        index="customer", columns="item", values="quantity", aggfunc="sum", fill_value=0
    ).reset_index()

    m1, m2, m3 = st.columns(3)
    m1.metric("Messages read", len(messages))
    m2.metric("Order lines found", len(orders))
    m3.metric("Customers", orders["customer"].nunique())

    left, right = st.columns(2)
    left.markdown("**Total per item**")
    left.dataframe(totals, hide_index=True)
    left.bar_chart(totals.set_index("item"))
    right.markdown("**Per customer**")
    right.dataframe(by_customer, hide_index=True)

    st.markdown("**All order lines**")
    st.dataframe(orders, hide_index=True)
    st.caption("The tool reads orders from the message text, so check the lines before acting on them.")

    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        totals.to_excel(writer, sheet_name="Totals", index=False)
        by_customer.to_excel(writer, sheet_name="By Customer", index=False)
        orders.to_excel(writer, sheet_name="Order Lines", index=False)
    st.download_button(
        "Download order sheet (Excel)",
        data=buffer.getvalue(),
        file_name="order_sheet.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key="wa_download",
    )
