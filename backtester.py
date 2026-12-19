import pandas as pd

import config


def run_backtest(prices, signal, cost=config.TRADING_COST,
                 capital=config.INITIAL_CAPITAL, rf=config.RISK_FREE_RATE):
    """Simulate a long-or-cash strategy and return one row per day."""
    if not signal.isin([0, 1]).all():
        raise ValueError("Signal must be 0 (cash) or 1 (in SPY). Shorting is not allowed.")

    market_ret = prices["Close"].pct_change().fillna(0)

    # The signal is decided at today's close, so it can only earn tomorrow's return.
    # Shifting by one day stops the strategy from using prices it couldn't have seen yet.
    position = signal.shift(1).fillna(0)

    # A trade happens on every day the position changes (0 -> 1 is a buy, 1 -> 0 is a sell).
    trades = position.diff().abs().fillna(0)

    cash_ret = (1 + rf) ** (1 / 252) - 1   # daily rate on cash; 0 while rf is 0%
    strat_ret = position * market_ret + (1 - position) * cash_ret - trades * cost

    equity = capital * (1 + strat_ret).cumprod()

    return pd.DataFrame({
        "position": position,
        "trade": trades,
        "return": strat_ret,
        "equity": equity,
    })