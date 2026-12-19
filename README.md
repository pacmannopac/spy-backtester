# SPY Backtester

Backtest long-or-cash trading strategies on SPY (S&P 500 ETF).

- Long or in cash only (no shorting), 0% risk-free rate
- Trading cost charged on every buy and sell (default 0.10%, adjustable)
- Compares strategies with buy-and-hold: return, volatility, Sharpe ratio, max drawdown

## Run it

    pip install -r requirements.txt
    streamlit run app.py

Or without the web app: `python run_backtest.py`
