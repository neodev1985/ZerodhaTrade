import pandas as pd
from datetime import datetime, timedelta

def scan_open_conditions(kite, nse_instruments, nfo_instruments, date=None):
    """
    Splits F&O stocks into two groups:
    Group 1: Open = Low (first 15 min) and open < prev close
    Group 2: Open = High (first 15 min) and open > prev close
    """
    group1, group2 = [], []

    # Get all F&O symbols from Kite instruments
    
    # Extract underlying symbols from F&O contracts
    fno_symbols = list(set([i["name"] for i in nfo_instruments if i["instrument_type"] in ["FUT", "OPT"]]))
    print("Total F&O symbols:", len(fno_symbols))

    for sym in fno_symbols:
        try:
            # Get instrument token
            inst = [i for i in nse_instruments if i["tradingsymbol"] == sym]
            if not inst:
                continue
            token = inst[0]["instrument_token"]

            # Previous day OHLC
            yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
            hist_prev = kite.historical_data(token, yesterday, yesterday, "day")
            if not hist_prev:
                continue
            prev_close = hist_prev[0]["close"]

            # First 15-min candle of today
            today = datetime.now().strftime("%Y-%m-%d")
            candles = kite.historical_data(token, today, today, "15minute")
            if not candles:
                continue
            first_candle = candles[0]
            open_price = first_candle["open"]
            high_price = first_candle["high"]
            low_price = first_candle["low"]

            # Group 1 condition
            if open_price == low_price:
                group1.append({
                    "Stock": sym,
                    "Open": open_price,
                    "Low": low_price,
                    "Prev Close": prev_close
                })

            # Group 2 condition
            if open_price == high_price:
                group2.append({
                    "Stock": sym,
                    "Open": open_price,
                    "High": high_price,
                    "Prev Close": prev_close
                })

        except Exception:
            continue

    return pd.DataFrame(group1), pd.DataFrame(group2)
