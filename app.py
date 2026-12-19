import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from matplotlib.ticker import FuncFormatter

import config
from backtester import run_backtest
from data import load_prices
from metrics import compute_metrics, drawdown, format_metrics
from strategies import buy_and_hold, sma_crossover

st.set_page_config(page_title="SPY Backtester", layout="wide")


@st.cache_data(ttl=12 * 60 * 60)  # download fresh prices at most every 12 hours
def get_prices():
    try:
        return load_prices(refresh=True)
    except Exception:
        return load_prices()  # download failed: fall back to the saved CSV


prices = get_prices()
first_day = prices.index[0].date()
last_day = prices.index[-1].date()

# ---------- Sidebar: the controls ----------
st.sidebar.header("Settings")
start = st.sidebar.date_input("Start date", first_day,
                              min_value=first_day, max_value=last_day)
end = st.sidebar.date_input("End date", last_day,
                            min_value=first_day, max_value=last_day)
capital = st.sidebar.number_input("Starting capital ($)", min_value=100,
                                  value=config.INITIAL_CAPITAL, step=1000)
cost_pct = st.sidebar.number_input("Trading cost per trade (%)", min_value=0.0,
                                   max_value=5.0, value=config.TRADING_COST * 100,
                                   step=0.05, format="%.2f")

st.sidebar.header("Moving-average strategy")
fast = st.sidebar.slider("Fast average (days)", 5, 150, 50)
slow = st.sidebar.slider("Slow average (days)", 20, 300, 200)

# ---------- Check the inputs ----------
if start >= end:
    st.error("The start date must be before the end date.")
    st.stop()
if fast >= slow:
    st.error("The fast average must be shorter than the slow one.")
    st.stop()

# ---------- Run the backtests ----------
strategies = {
    "Buy and hold": buy_and_hold,
    f"SMA {fast}/{slow}": lambda p: sma_crossover(p, fast, slow),
}

# Signals use the full price history, so the moving averages are ready on the start date.
period = prices.loc[str(start):str(end)]
results = {}
for name, strategy in strategies.items():
    signal = strategy(prices).loc[period.index]
    results[name] = run_backtest(period, signal, cost=cost_pct / 100, capital=capital)

# ---------- Show the results ----------
st.title(f"{config.TICKER} backtester")
st.caption(f"{period.index[0]:%d %b %Y} to {period.index[-1]:%d %b %Y} · "
           f"long or cash only · trading cost {cost_pct:.2f}% per trade · "
           f"risk-free rate {config.RISK_FREE_RATE:.0%}")

table = pd.DataFrame({name: format_metrics(compute_metrics(r))
                      for name, r in results.items()})
st.table(table)

fig, (top, bottom) = plt.subplots(2, 1, figsize=(11, 7), sharex=True,
                                  gridspec_kw={"height_ratios": [3, 1]})
for name, r in results.items():
    top.plot(r.index, r["equity"], label=name)
    bottom.plot(r.index, drawdown(r["equity"]) * 100, label=name)

top.set_yscale("log")
dollars = FuncFormatter(lambda value, _: f"${value:,.0f}")
top.yaxis.set_major_formatter(dollars)
top.yaxis.set_minor_formatter(dollars)
top.set_ylabel("Equity (log scale)")
top.set_title(f"Growth of ${capital:,}")
top.legend()
top.grid(alpha=0.3)
bottom.set_ylabel("Drawdown (%)")
bottom.grid(alpha=0.3)
fig.tight_layout()
st.pyplot(fig)

st.caption("Past results do not predict future returns. This is not investment advice.")