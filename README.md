# FIN 330 Final Project: Stock Trend Analysis & Portfolio Performance Dashboard

A Streamlit web application built with Python and Yahoo Finance (`yfinance`) for individual stock technical analysis and 5-stock portfolio performance evaluation.

## Features
- **Part 1: Individual Stock Analysis (6 Months)** — Closing prices, 20-day & 50-day moving averages, trend classification, 14-day RSI, 20-day annualized volatility, and automated Buy/Sell/Hold signal.
- **Part 2: Portfolio Performance Dashboard (1 Year)** — Customizable 5-stock portfolio with weights summing to 100%, benchmark comparison (`SPY`), cumulative return chart, allocation donut chart, risk-vs-return scatter plot, annualized volatility, Sharpe ratio, and automated financial interpretation.

## How to Run Locally (Windows PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
