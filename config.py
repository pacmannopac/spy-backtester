# All settings in one place. Change values here, not in the other files.

TICKER = "SPY"            # S&P 500 ETF
START = "2000-01-01"      # first date of the backtest
END = None                # None = up to today

INITIAL_CAPITAL = 10_000  # starting money in dollars
TRADING_COST = 0.001      # 0.10% charged on every buy and every sell
RISK_FREE_RATE = 0.0      # 0% a year, so cash earns nothing

DATA_DIR = "data"         # folder for the saved price file
