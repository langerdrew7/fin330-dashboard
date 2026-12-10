import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf

st.set_page_config(
    page_title="FIN 330 | Equity & Portfolio Terminal",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Custom Fintech Terminal CSS
st.markdown(
    """
    <style>
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #131A2A, #0F1523);
        border: 1px solid #1E293B;
        border-radius: 12px;
        padding: 14px 18px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25);
    }
    div[data-testid="stMetricLabel"] {
        font-size: 0.85rem;
        color: #94A3B8;
        font-weight: 600;
        letter-spacing: 0.03em;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.65rem;
        font-weight: 700;
        color: #F8FAFC;
    }
    .signal-card {
        border-radius: 14px;
        padding: 18px 22px;
        margin: 12px 0 20px 0;
        border-left: 6px solid;
        background: #131A2A;
        box-shadow: 0 4px 18px rgba(0, 0, 0, 0.3);
    }
    .badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        margin-right: 8px;
    }
    .interp-box {
        background: linear-gradient(145deg, #131A2A, #101726);
        border: 1px solid #1E293B;
        border-left: 4px solid #00D4AA;
        border-radius: 12px;
        padding: 18px 22px;
        margin-top: 10px;
        line-height: 1.6;
        color: #E2E8F0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Header
st.markdown(
    """
    <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:0.25rem;">
        <div>
            <h1 style="margin:0; font-size:2.1rem; font-weight:800; letter-spacing:-0.02em;">
                📈 Equity & Portfolio Analytics Terminal
            </h1>
            <p style="margin:0.2rem 0 0 0; color:#94A3B8; font-size:0.95rem;">
                FIN 330: Data Analytics in Finance  •  Live Market Data via Yahoo Finance
            </p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.divider()


@st.cache_data(ttl=3600, show_spinner=False)
def get_close_prices(tickers, period):
    raw = yf.download(tickers, period=period, auto_adjust=True, progress=False)
    if raw.empty:
        return pd.DataFrame()
    if isinstance(raw.columns, pd.MultiIndex):
        close = raw["Close"]
    else:
        col_name = tickers if isinstance(tickers, str) else tickers[0]
        close = raw[["Close"]].rename(columns={"Close": col_name})
    return close.dropna(how="all")


def compute_rsi(series, window=14):
    delta = series.diff()
    gain = delta.clip(lower=0).rolling(window=window).mean()
    loss = (-delta.clip(upper=0)).rolling(window=window).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


tab1, tab2 = st.tabs(["📊 Part 1: Individual Stock Analysis", "💼 Part 2: Portfolio Performance Dashboard"])

# ==============================================================================
# PART 1: INDIVIDUAL STOCK ANALYSIS
# ==============================================================================
with tab1:
    c_in, c_quick = st.columns([2, 3])
    with c_in:
        ticker = st.text_input("Enter Stock Ticker (6-Month Analysis)", value="AAPL", key="p1_ticker").strip().upper()
    with c_quick:
        st.markdown(
            "<div style='padding-top:1.85rem; color:#94A3B8; font-size:0.88rem;'>"
            "Try any public ticker: <code>AAPL</code>, <code>NVDA</code>, <code>MSFT</code>, <code>TSLA</code>, <code>JPM</code>"
            "</div>",
            unsafe_allow_html=True,
        )

    if ticker:
        with st.spinner(f"Fetching 6-month market data for {ticker}..."):
            df_raw = get_close_prices(ticker, period="6mo")

        if df_raw.empty or ticker not in df_raw.columns or len(df_raw[ticker].dropna()) < 50:
            st.error(f"Could not load enough
