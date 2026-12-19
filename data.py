from pathlib import Path

import pandas as pd
import yfinance as yf

import config


def load_prices(ticker=config.TICKER, start=config.START, end=config.END, refresh=False):
    """Return daily prices for a ticker, adjusted for dividends and splits.

    The first run downloads from Yahoo Finance and saves a CSV copy.
    Later runs read the CSV. Pass refresh=True to download fresh data.
    """
    path = Path(config.DATA_DIR) / f"{ticker}.csv"

    if path.exists() and not refresh:
        prices = pd.read_csv(path, index_col="Date", parse_dates=True)
    else:
        prices = yf.download(ticker, start=start, end=end, auto_adjust=True,
                             progress=False, multi_level_index=False)
        if prices.empty:
            raise ValueError(f"No data downloaded for {ticker}")
        path.parent.mkdir(exist_ok=True)
        prices.to_csv(path)

    return prices.loc[start:end]