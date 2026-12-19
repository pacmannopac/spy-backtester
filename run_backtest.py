import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

import config
from backtester import run_backtest
from data import load_prices
from metrics import compute_metrics, drawdown, format_metrics
from strategies import buy_and_hold, sma_crossover

# The strategies to compare. Add a new one here to include it in the table and charts.
STRATEGIES = {
    "Buy and hold": buy_and_hold,
    "SMA 50/200": sma_crossover,
}


def main():
    prices = load_prices()
    results = {name: run_backtest(prices, strategy(prices))
               for name, strategy in STRATEGIES.items()}

    # Results table
    first, last = prices.index[0], prices.index[-1]
    print(f"{config.TICKER} from {first:%Y-%m-%d} to {last:%Y-%m-%d}, "
          f"trading cost {config.TRADING_COST:.2%} per trade\n")
    table = pd.DataFrame({name: format_metrics(compute_metrics(r))
                          for name, r in results.items()})
    print(table.to_string())

    # Charts: growth of the money on top, drawdowns underneath
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(11, 7), sharex=True,
                                      gridspec_kw={"height_ratios": [3, 1]})
    for name, r in results.items():
        top.plot(r.index, r["equity"], label=name)
        bottom.plot(r.index, drawdown(r["equity"]) * 100, label=name)

    top.set_yscale("log")  # log scale: the same % move looks the same size in 2002 and 2026
    dollars = FuncFormatter(lambda value, _: f"${value:,.0f}")
    top.yaxis.set_major_formatter(dollars)
    top.yaxis.set_minor_formatter(dollars)
    top.set_ylabel("Equity (log scale)")
    top.set_title(f"{config.TICKER} backtest: growth of ${config.INITIAL_CAPITAL:,}")
    top.legend()
    top.grid(alpha=0.3)

    bottom.set_ylabel("Drawdown (%)")
    bottom.grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig("results.png", dpi=150)
    print("\nChart saved to results.png")
    plt.show()


if __name__ == "__main__":
    main()