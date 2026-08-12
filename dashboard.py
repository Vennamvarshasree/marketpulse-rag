"""
MarketPulse - Day 6, Part B: Dashboard
Ties together everything built so far into one interface:
- Ticker selector with price summary
- Chat box powered by the agentic RAG system (Day 3/4)
- Anomaly alerts (Day 6, Part A)

Run with: streamlit run dashboard.py
(Run this on your own machine, not Colab - Streamlit needs a persistent local server.)
"""

import streamlit as st
import pandas as pd
import os
import sys

# Import your existing project modules - make sure this file sits in the same
# folder as agentic_router.py and anomaly_detection.py
from agentic_router import agentic_answer_data, classify_question, get_price_summary
from anomaly_detection import detect_anomalies

st.set_page_config(page_title="MarketPulse", layout="wide")

DATA_DIR = "data"
TICKERS = ["NVDA", "TSLA", "AAPL"]

st.title("📊 MarketPulse — Real-Time Financial Intelligence Agent")
st.caption("Agentic RAG over live prices, SEC filings, and news")

# ---------- Sidebar: ticker selector ----------
with st.sidebar:
    st.header("Select a ticker")
    selected_ticker = st.selectbox("Ticker", TICKERS)

    price_path = f"{DATA_DIR}/price_{selected_ticker}.csv"
    if os.path.exists(price_path):
        df = pd.read_csv(price_path)
        st.line_chart(df.set_index("Date")["Close"])

        latest = df.iloc[-1]
        first = df.iloc[0]
        pct_change = ((latest["Close"] - first["Close"]) / first["Close"]) * 100
        st.metric(
            label=f"{selected_ticker} Latest Close",
            value=f"${latest['Close']:.2f}",
            delta=f"{pct_change:+.2f}% (period)",
        )
    else:
        st.warning(f"No price data found for {selected_ticker}. Run Day 1's ingestion first.")

    st.divider()
    st.header("⚠️ Anomaly Alerts")
    try:
        anomaly_df = detect_anomalies(selected_ticker)
        flagged = anomaly_df[anomaly_df["is_anomaly"]]
        if flagged.empty:
            st.success("No anomalies detected.")
        else:
            for _, row in flagged.iterrows():
                st.warning(
                    f"{row['Date']}: price {row['pct_change']:+.2f}%, "
                    f"volume {row['volume_change']:+.2f}%"
                )
    except Exception as e:
        st.error(f"Could not run anomaly detection: {e}")

# ---------- Main area: chat interface ----------
st.header("Ask MarketPulse")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

user_question = st.chat_input("Ask about a company's price, risks, or recent news...")

if user_question:
    st.session_state.messages.append({"role": "user", "content": user_question})
    with st.chat_message("user"):
        st.write(user_question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            answer, price_summaries, text_chunks = agentic_answer_data(user_question)
            st.write(answer)

            if price_summaries:
                with st.expander("Price data used"):
                    for p in price_summaries:
                        st.text(p)
            if text_chunks:
                with st.expander("Sources used"):
                    for i, c in enumerate(text_chunks):
                        meta = c["metadata"]
                        st.text(f"[Source {i+1}] {meta.get('source')} - {meta.get('ticker')}")

    st.session_state.messages.append({"role": "assistant", "content": answer})
