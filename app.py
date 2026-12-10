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
            st.error(f"Could not load enough 6-month price data for '{ticker}'. Check the ticker and try again.")
        else:
            close = df_raw[ticker].dropna()
            df = pd.DataFrame({"Close": close})
            df["MA20"] = df["Close"].rolling(20).mean()
            df["MA50"] = df["Close"].rolling(50).mean()
            df["RSI14"] = compute_rsi(df["Close"], 14)
            df["Daily_Return"] = df["Close"].pct_change()
            df["Vol20_Ann"] = df["Daily_Return"].rolling(20).std() * np.sqrt(252)

            latest = df.iloc[-1]
            price = float(latest["Close"])
            ma20 = float(latest["MA20"])
            ma50 = float(latest["MA50"])
            rsi = float(latest["RSI14"])
            vol = float(latest["Vol20_Ann"])
            six_mo_ret = float(close.iloc[-1] / close.iloc[0] - 1)

            # Trend classification
            if price > ma20 > ma50:
                trend = "Strong Uptrend"
                trend_color = "#10B981"
            elif price < ma20 < ma50:
                trend = "Strong Downtrend"
                trend_color = "#EF4444"
            else:
                trend = "Mixed Trend"
                trend_color = "#F59E0B"

            # RSI classification
            if rsi > 70:
                rsi_label = "Overbought"
                rsi_color = "#EF4444"
            elif rsi < 30:
                rsi_label = "Oversold"
                rsi_color = "#10B981"
            else:
                rsi_label = "Neutral"
                rsi_color = "#38BDF8"

            # Volatility classification
            if vol > 0.40:
                vol_label = "High"
                vol_color = "#EF4444"
            elif vol > 0.25:
                vol_label = "Medium"
                vol_color = "#F59E0B"
            else:
                vol_label = "Low"
                vol_color = "#10B981"

            # Trading recommendation
            if trend == "Strong Uptrend" and rsi_label != "Overbought" and vol_label != "High":
                rec, rec_color = "BUY", "#10B981"
                rec_reason = (
                    f"{ticker} is in a <b>Strong Uptrend</b> (Price > 20-day MA > 50-day MA) with <b>{rsi_label}</b> "
                    f"momentum (RSI {rsi:.1f}) and <b>{vol_label}</b> annualized volatility ({vol:.1%}). "
                    f"Technical trend and risk levels support a Buy stance."
                )
            elif (trend == "Strong Downtrend" and rsi_label != "Oversold") or (rsi_label == "Overbought" and vol_label == "High"):
                rec, rec_color = "SELL", "#EF4444"
                rec_reason = (
                    f"{ticker} exhibits bearish or stretched conditions (<b>{trend}</b>, RSI {rsi:.1f} [{rsi_label}], "
                    f"volatility {vol:.1%} [{vol_label}]), indicating elevated downside risk."
                )
            else:
                rec, rec_color = "HOLD", "#F59E0B"
                rec_reason = (
                    f"{ticker} displays mixed or cautious signals (<b>{trend}</b>, RSI {rsi:.1f} [{rsi_label}], "
                    f"volatility {vol:.1%} [{vol_label}]). Holding and waiting for a clearer breakout or pullback is prudent."
                )

            # KPI Row
            m1, m2, m3, m4, m5 = st.columns(5)
            m1.metric("Current Price", f"${price:,.2f}", f"{six_mo_ret:+.1%} (6M)")
            m2.metric("20-Day MA", f"${ma20:,.2f}", f"{(price / ma20 - 1):+.1%} vs MA")
            m3.metric("50-Day MA", f"${ma50:,.2f}", f"{(price / ma50 - 1):+.1%} vs MA")
            m4.metric("14-Day RSI", f"{rsi:.1f}", rsi_label)
            m5.metric("20-Day Ann. Vol", f"{vol:.1%}", f"{vol_label} Risk")

            # Signal Banner
            st.markdown(
                f"""
                <div class="signal-card" style="border-left-color:{rec_color};">
                    <div style="margin-bottom:8px;">
                        <span class="badge" style="background:{rec_color}22; color:{rec_color}; border:1px solid {rec_color};">SIGNAL: {rec}</span>
                        <span class="badge" style="background:{trend_color}22; color:{trend_color};">{trend}</span>
                        <span class="badge" style="background:{rsi_color}22; color:{rsi_color};">RSI: {rsi_label}</span>
                        <span class="badge" style="background:{vol_color}22; color:{vol_color};">Volatility: {vol_label}</span>
                    </div>
                    <div style="color:#E2E8F0; font-size:0.96rem; line-height:1.55;">{rec_reason}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Price + Moving Averages Chart
            fig_price = go.Figure()
            fig_price.add_trace(
                go.Scatter(
                    x=df.index,
                    y=df["Close"],
                    name="Close Price",
                    line=dict(color="#00D4AA", width=2.5),
                    fill="tozeroy",
                    fillcolor="rgba(0, 212, 170, 0.08)",
                )
            )
            fig_price.add_trace(
                go.Scatter(x=df.index, y=df["MA20"], name="20-Day MA", line=dict(color="#38BDF8", width=1.8, dash="dash"))
            )
            fig_price.add_trace(
                go.Scatter(x=df.index, y=df["MA50"], name="50-Day MA", line=dict(color="#F59E0B", width=1.8, dash="dot"))
            )
            fig_price.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                title=f"{ticker} Price Action & Moving Averages (6 Months)",
                xaxis_title="",
                yaxis_title="Price ($)",
                height=420,
                hovermode="x unified",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                margin=dict(l=20, r=20, t=55, b=20),
            )
            fig_price.update_xaxes(showgrid=False)
            fig_price.update_yaxes(gridcolor="#1E293B")
            st.plotly_chart(fig_price, use_container_width=True)

            # RSI Chart with Shaded Zones
            fig_rsi = go.Figure()
            fig_rsi.add_hrect(y0=70, y1=100, fillcolor="rgba(239, 68, 68, 0.12)", line_width=0)
            fig_rsi.add_hrect(y0=0, y1=30, fillcolor="rgba(16, 185, 129, 0.12)", line_width=0)
            fig_rsi.add_trace(
                go.Scatter(x=df.index, y=df["RSI14"], name="14-Day RSI", line=dict(color="#A78BFA", width=2.2))
            )
            fig_rsi.add_hline(y=70, line_dash="dash", line_color="#EF4444", annotation_text="Overbought (70)")
            fig_rsi.add_hline(y=30, line_dash="dash", line_color="#10B981", annotation_text="Oversold (30)")
            fig_rsi.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                title=f"{ticker} 14-Day Relative Strength Index (RSI)",
                xaxis_title="",
                yaxis_title="RSI",
                yaxis=dict(range=[0, 100], gridcolor="#1E293B"),
                height=290,
                hovermode="x unified",
                margin=dict(l=20, r=20, t=50, b=20),
            )
            fig_rsi.update_xaxes(showgrid=False)
            st.plotly_chart(fig_rsi, use_container_width=True)

            with st.expander("📋 View Recent Price & Technical Indicator Table"):
                st.dataframe(
                    df.tail(20).style.format(
                        {
                            "Close": "${:,.2f}",
                            "MA20": "${:,.2f}",
                            "MA50": "${:,.2f}",
                            "RSI14": "{:.2f}",
                            "Daily_Return": "{:+.2%}",
                            "Vol20_Ann": "{:.2%}",
                        }
                    ),
                    use_container_width=True,
                )

# ==============================================================================
# PART 2: PORTFOLIO PERFORMANCE DASHBOARD
# ==============================================================================
with tab2:
    default_stocks = ["AAPL", "MSFT", "JPM", "JNJ", "XOM"]
    default_weights = [25.0, 25.0, 20.0, 15.0, 15.0]

    with st.expander("⚙️ Configure 5-Stock Portfolio & Benchmark", expanded=True):
        cols = st.columns(5)
        tickers_p2, weights_pct = [], []
        for i in range(5):
            with cols[i]:
                t = st.text_input(f"Stock {i+1}", value=default_stocks[i], key=f"t_{i}").strip().upper()
                w = st.number_input(f"Weight {i+1} (%)", 0.0, 100.0, default_weights[i], step=5.0, key=f"w_{i}")
                tickers_p2.append(t)
                weights_pct.append(w)

        b1, b2, b3 = st.columns([2, 2, 2])
        with b1:
            benchmark = st.text_input("Benchmark ETF", value="SPY", key="p2_bench").strip().upper()
        with b2:
            rf_rate = st.number_input("Risk-Free Rate (%)", 0.0, 10.0, 4.0, step=0.25) / 100.0
        with b3:
            total_weight = sum(weights_pct)
            st.markdown(
                f"<div style='padding-top:1.85rem; font-weight:700; color:{'#10B981' if np.isclose(total_weight, 100.0) else '#EF4444'};'>"
                f"Total Weight: {total_weight:.1f}% / 100.0%</div>",
                unsafe_allow_html=True,
            )

    if not np.isclose(total_weight, 100.0):
        st.error(f"Portfolio weights currently sum to **{total_weight:.1f}%**. Adjust them to equal **100.0%**.")
    elif len(set(tickers_p2)) < 5 or any(not t for t in tickers_p2) or not benchmark:
        st.error("Enter 5 unique stock tickers and a valid benchmark ETF.")
    else:
        weights = np.array(weights_pct) / 100.0
        all_tickers = tickers_p2 + [benchmark]

        with st.spinner("Downloading 1-year portfolio and benchmark data..."):
            prices = get_close_prices(all_tickers, period="1y")

        missing = [t for t in all_tickers if t not in prices.columns or prices[t].dropna().empty]
        if missing:
            st.error(f"Could not retrieve 1-year data for: {', '.join(missing)}")
        else:
            prices = prices[all_tickers].dropna()
            daily_returns = prices.pct_change().dropna()

            stock_returns = daily_returns[tickers_p2]
            bench_returns = daily_returns[benchmark]
            port_returns = (stock_returns * weights).sum(axis=1)

            port_cum = (1 + port_returns).cumprod() - 1
            bench_cum = (1 + bench_returns).cumprod() - 1

            port_total_ret = float(port_cum.iloc[-1])
            bench_total_ret = float(bench_cum.iloc[-1])
            rel_perf = port_total_ret - bench_total_ret

            port_vol = float(port_returns.std() * np.sqrt(252))
            bench_vol = float(bench_returns.std() * np.sqrt(252))

            port_ann_ret = float((1 + port_returns.mean()) ** 252 - 1)
            bench_ann_ret = float((1 + bench_returns.mean()) ** 252 - 1)

            port_sharpe = (port_ann_ret - rf_rate) / port_vol if port_vol > 0 else 0.0
            bench_sharpe = (bench_ann_ret - rf_rate) / bench_vol if bench_vol > 0 else 0.0

            # KPI Row
            k1, k2, k3, k4, k5 = st.columns(5)
            k1.metric("Portfolio 1Y Return", f"{port_total_ret:+.2%}")
            k2.metric(f"{benchmark} 1Y Return", f"{bench_total_ret:+.2%}")
            k3.metric("Relative Performance", f"{rel_perf:+.2%}", "Outperformed" if rel_perf >= 0 else "Underperformed")
            k4.metric("Portfolio Volatility", f"{port_vol:.2%}", f"{(port_vol - bench_vol):+.2%} vs {benchmark}", delta_color="inverse")
            k5.metric("Portfolio Sharpe Ratio", f"{port_sharpe:.2f}", f"{(port_sharpe - bench_sharpe):+.2f} vs {benchmark}")

            # Row 1 Charts: Cumulative Return + Allocation Donut
            ch1, ch2 = st.columns([2.2, 1])
            with ch1:
                fig_cum = go.Figure()
                fig_cum.add_trace(
                    go.Scatter(
                        x=port_cum.index,
                        y=port_cum * 100,
                        name="5-Stock Portfolio",
                        line=dict(color="#00D4AA", width=2.8),
                        fill="tozeroy",
                        fillcolor="rgba(0, 212, 170, 0.08)",
                    )
                )
                fig_cum.add_trace(
                    go.Scatter(
                        x=bench_cum.index,
                        y=bench_cum * 100,
                        name=f"Benchmark ({benchmark})",
                        line=dict(color="#94A3B8", width=2, dash="dash"),
                    )
                )
                fig_cum.update_layout(
                    template="plotly_dark",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    title="Cumulative Return: Portfolio vs. Benchmark (1 Year)",
                    yaxis_title="Return (%)",
                    height=390,
                    hovermode="x unified",
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                    margin=dict(l=20, r=20, t=55, b=20),
                )
                fig_cum.update_xaxes(showgrid=False)
                fig_cum.update_yaxes(gridcolor="#1E293B")
                st.plotly_chart(fig_cum, use_container_width=True)

            with ch2:
                fig_pie = go.Figure(
                    data=[
                        go.Pie(
                            labels=tickers_p2,
                            values=weights_pct,
                            hole=0.58,
                            textinfo="label+percent",
                            marker=dict(colors=["#00D4AA", "#38BDF8", "#818CF8", "#F59E0B", "#FB7185"]),
                        )
                    ]
                )
                fig_pie.update_layout(
                    template="plotly_dark",
                    paper_bgcolor="rgba(0,0,0,0)",
                    title="Portfolio Allocation",
                    showlegend=False,
                    height=390,
                    margin=dict(l=10, r=10, t=55, b=20),
                )
                st.plotly_chart(fig_pie, use_container_width=True)

            # Row 2: Risk vs. Return Scatter + Tables
            indiv_rets = [(1 + stock_returns[t]).prod() - 1 for t in tickers_p2]
            indiv_vols = [stock_returns[t].std() * np.sqrt(252) for t in tickers_p2]

            fig_rr = go.Figure()
            fig_rr.add_trace(
                go.Scatter(
                    x=[v * 100 for v in indiv_vols],
                    y=[r * 100 for r in indiv_rets],
                    mode="markers+text",
                    text=tickers_p2,
                    textposition="top center",
                    name="Individual Stocks",
                    marker=dict(size=12, color="#38BDF8"),
                )
            )
            fig_rr.add_trace(
                go.Scatter(
                    x=[port_vol * 100],
                    y=[port_total_ret * 100],
                    mode="markers+text",
                    text=["Portfolio"],
                    textposition="top center",
                    name="Portfolio",
                    marker=dict(size=16, color="#00D4AA", symbol="diamond"),
                )
            )
            fig_rr.add_trace(
                go.Scatter(
                    x=[bench_vol * 100],
                    y=[bench_total_ret * 100],
                    mode="markers+text",
                    text=[benchmark],
                    textposition="top center",
                    name=benchmark,
                    marker=dict(size=14, color="#F59E0B", symbol="star"),
                )
            )
            fig_rr.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                title="Risk vs. Return Profile (1-Year Return vs. Annualized Volatility)",
                xaxis_title="Annualized Volatility (%)",
                yaxis_title="1-Year Total Return (%)",
                height=340,
                margin=dict(l=20, r=20, t=50, b=20),
            )
            fig_rr.update_xaxes(gridcolor="#1E293B")
            fig_rr.update_yaxes(gridcolor="#1E293B")
            st.plotly_chart(fig_rr, use_container_width=True)

            # Summary Tables
            t_col1, t_col2 = st.columns(2)
            with t_col1:
                st.markdown("##### Individual Stock Performance (1 Year)")
                indiv_df = pd.DataFrame(
                    {
                        "Ticker": tickers_p2,
                        "Weight": weights,
                        "1Y Total Return": indiv_rets,
                        "Ann. Volatility": indiv_vols,
                    }
                )
                st.dataframe(
                    indiv_df.style.format({"Weight": "{:.1%}", "1Y Total Return": "{:+.2%}", "Ann. Volatility": "{:.2%}"}),
                    hide_index=True,
                    use_container_width=True,
                )

            with t_col2:
                st.markdown("##### Portfolio vs. Benchmark Summary")
                comp_df = pd.DataFrame(
                    {
                        "Metric": ["1-Year Total Return", "Annualized Volatility", "Sharpe Ratio"],
                        "Portfolio": [f"{port_total_ret:+.2%}", f"{port_vol:.2%}", f"{port_sharpe:.2f}"],
                        benchmark: [f"{bench_total_ret:+.2%}", f"{bench_vol:.2%}", f"{bench_sharpe:.2f}"],
                    }
                )
                st.dataframe(comp_df, hide_index=True, use_container_width=True)

            # Financial Interpretation
            perf_word = "outperformed" if rel_perf >= 0 else "underperformed"
            risk_word = "more volatile (higher risk)" if port_vol > bench_vol else "less volatile (lower risk)"
            eff_word = "more risk-efficient" if port_sharpe >= bench_sharpe else "less risk-efficient"

            st.markdown(
                f"""
                <div class="interp-box">
                    <h4 style="margin-top:0; color:#00D4AA;">Financial Interpretation</h4>
                    Over the past year, the 5-stock portfolio <b>{perf_word}</b> the <b>{benchmark}</b> benchmark by
                    <b>{rel_perf:+.2%}</b> ({port_total_ret:+.2%} vs. {bench_total_ret:+.2%}).
                    The portfolio was <b>{risk_word}</b> than {benchmark}, posting an annualized volatility of
                    <b>{port_vol:.2%}</b> compared to <b>{bench_vol:.2%}</b>. With a Sharpe ratio of
                    <b>{port_sharpe:.2f}</b> versus <b>{bench_sharpe:.2f}</b> for {benchmark}
                    (assuming a {rf_rate:.2%} risk-free rate), the portfolio was <b>{eff_word}</b> on a risk-adjusted basis.
                </div>
                """,
                unsafe_allow_html=True,
            )

            with st.expander("📋 View Recent Daily Returns"):
                ret_view = stock_returns.copy()
                ret_view["Portfolio"] = port_returns
                ret_view[benchmark] = bench_returns
                st.dataframe(ret_view.tail(15).style.format("{:+.2%}"), use_container_width=True)
