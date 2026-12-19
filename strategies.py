import pandas as pd


def buy_and_hold(prices):
    """Always in the market. This is the benchmark every strategy is compared with."""
    return pd.Series(1, index=prices.index)


def sma_crossover(prices, fast=50, slow=200):
    """In the market when the fast moving average is above the slow one, otherwise in cash."""
    close = prices["Close"]
    fast_ma = close.rolling(fast).mean()
    slow_ma = close.rolling(slow).mean()
    return (fast_ma > slow_ma).astype(int)

