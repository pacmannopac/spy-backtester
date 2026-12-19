import numpy as np

import config

TRADING_DAYS = 252  # trading days in a year


def drawdown(equity):
    """How far below its previous peak the equity is on each day (0 = at a new high)."""
    return equity / equity.cummax() - 1


def compute_metrics(result, rf=config.RISK_FREE_RATE):
    """Summary numbers for one backtest result."""
    ret = result["return"]
    equity = result["equity"]

    years = len(ret) / TRADING_DAYS
    total_return = equity.iloc[-1] / equity.iloc[0] - 1
    annual_return = (1 + total_return) ** (1 / years) - 1
    volatility = ret.std() * np.sqrt(TRADING_DAYS)

    # Sharpe ratio: return above the risk-free rate per unit of volatility
    excess = ret - ((1 + rf) ** (1 / TRADING_DAYS) - 1)
    sharpe = excess.mean() / excess.std() * np.sqrt(TRADING_DAYS)

    return {
        "Final equity": equity.iloc[-1],
        "Total return": total_return,
        "Annual return": annual_return,
        "Volatility": volatility,
        "Sharpe ratio": sharpe,
        "Max drawdown": drawdown(equity).min(),
        "Trades": int(result["trade"].sum()),
        "Time in market": result["position"].mean(),
    }


FORMATS = {
    "Final equity": "${:,.0f}",
    "Total return": "{:.0%}",
    "Annual return": "{:.2%}",
    "Volatility": "{:.2%}",
    "Sharpe ratio": "{:.2f}",
    "Max drawdown": "{:.2%}",
    "Trades": "{:d}",
    "Time in market": "{:.0%}",
}


def format_metrics(metrics):
    """Turn the numbers into readable text, for example 0.0812 -> '8.12%'."""
    return {name: FORMATS[name].format(value) for name, value in metrics.items()}