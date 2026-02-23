"""Streamlit front-end for running DCF analyses."""

import os

import pandas as pd
import streamlit as st

from modeling.dcf import historical_DCF

st.set_page_config(page_title="DCF Explorer", page_icon="📈", layout="wide")

st.title("📈 DCF Explorer")
st.write(
    "Run discounted cash flow scenarios from a browser instead of only the CLI. "
    "Configure the assumptions in the sidebar and calculate historical intrinsic values."
)

with st.sidebar:
    st.header("Inputs")
    ticker = st.text_input("Ticker", value="AAPL").strip().upper()
    forecast_period = st.slider("Forecast period (years)", min_value=1, max_value=10, value=5)
    years_back = st.slider("Historical years to evaluate", min_value=1, max_value=10, value=3)
    interval = st.selectbox("Statement interval", options=["annual", "quarter"], index=0)

    discount_rate = st.number_input("Discount rate", min_value=0.01, max_value=0.5, value=0.10, step=0.01)
    earnings_growth_rate = st.number_input(
        "Earnings growth rate", min_value=-0.5, max_value=1.0, value=0.05, step=0.01
    )
    cap_ex_growth_rate = st.number_input(
        "CapEx growth rate", min_value=-0.5, max_value=1.0, value=0.045, step=0.005, format="%.3f"
    )
    perpetual_growth_rate = st.number_input(
        "Perpetual growth rate", min_value=0.0, max_value=0.2, value=0.05, step=0.005, format="%.3f"
    )

    default_apikey = os.environ.get("APIKEY", "")
    apikey = st.text_input("financialmodelingprep API key", value=default_apikey, type="password")

    run_clicked = st.button("Run DCF", type="primary", use_container_width=True)

if run_clicked:
    if not ticker:
        st.error("Please enter a ticker symbol.")
    elif not apikey:
        st.error("Please provide an API key either in the form or via APIKEY env var.")
    else:
        with st.spinner(f"Running DCF analysis for {ticker}..."):
            dcfs = historical_DCF(
                ticker=ticker,
                years=years_back,
                forecast=forecast_period,
                discount_rate=discount_rate,
                earnings_growth_rate=earnings_growth_rate,
                cap_ex_growth_rate=cap_ex_growth_rate,
                perpetual_growth_rate=perpetual_growth_rate,
                interval=interval,
                apikey=apikey,
            )

        if not dcfs:
            st.warning("No DCF results were generated. Verify your ticker, API key, and interval.")
        else:
            df = pd.DataFrame.from_dict(dcfs, orient="index")
            df.index.name = "date"
            df = df.sort_index()

            for col in ["enterprise_value", "equity_value", "share_price"]:
                df[col] = pd.to_numeric(df[col], errors="coerce")

            latest = df.iloc[-1]
            c1, c2, c3 = st.columns(3)
            c1.metric("Latest share price estimate", f"${latest['share_price']:,.2f}")
            c2.metric("Latest equity value", f"${latest['equity_value']:,.0f}")
            c3.metric("Latest enterprise value", f"${latest['enterprise_value']:,.0f}")

            st.subheader("Historical DCF output")
            st.line_chart(df["share_price"], use_container_width=True)
            st.dataframe(df, use_container_width=True)
else:
    st.info("Set inputs in the sidebar and click **Run DCF**.")
