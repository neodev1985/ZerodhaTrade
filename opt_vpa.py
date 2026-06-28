import pandas as pd
from datetime import datetime, timedelta

def scan_weekly_option_trend(kite, underlyings=["NIFTY", "SENSEX"], lookback=5):
    """
    Finds current week's options for given underlyings (e.g. NIFTY, SENSEX),
    and checks if volume is increasing while price is decreasing
    on 1-hour candles.
    """
    results = []

    # Get all NFO instruments
    instruments = kite.instruments("NFO")

    for underlying in underlyings:
        # Filter only options for the underlying
        options = [i for i in instruments if i["instrument_type"] == "OPT" and i["name"] == underlying]

        # Find current week's expiry (nearest expiry date >= today)
        today = datetime.now().date()
        expiries = sorted(set([i["expiry"].date() for i in options if i["expiry"].date() >= today]))
        if not expiries:
            continue
        current_expiry = expiries[0]

        # Filter only current week’s options
        weekly_options = [i for i in options if i["expiry"].date() == current_expiry]

        for inst in weekly_options:
            try:
                token = inst["instrument_token"]
                tradingsymbol = inst["tradingsymbol"]

                # Get last few 1-hour candles
                candles = kite.historical_data(
                    token,
                    from_date=(datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d"),
                    to_date=datetime.now().strftime("%Y-%m-%d"),
                    interval="60minute"
                )

                if not candles or len(candles) < lookback:
                    continue

                df = pd.DataFrame(candles)[-lookback:]
                df = df[["date", "close", "volume"]]

                vol_increasing = all(df["volume"].iloc[i] < df["volume"].iloc[i+1] for i in range(len(df)-1))
                price_decreasing = all(df["close"].iloc[i] > df["close"].iloc[i+1] for i in range(len(df)-1))

                if vol_increasing and price_decreasing:
                    results.append({
                        "Underlying": underlying,
                        "Symbol": tradingsymbol,
                        "Expiry": current_expiry,
                        "Volume Increasing": vol_increasing,
                        "Price Decreasing": price_decreasing
                    })

            except Exception:
                continue

    return pd.DataFrame(results)
