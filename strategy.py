import pandas as pd
import os
from datetime import datetime

import ohol_scanner

def simulate_option_strategy(kite, group1, group2, nfo_instruments, date=None):
    trades = []
    instruments = nfo_instruments

    # Group1 → CE options
    for _, row in group1.iterrows():
        sym = row["Stock"]
        spot = kite.ltp(f"NSE:{sym}")[f"NSE:{sym}"]["last_price"]
        ce_options = [i for i in instruments if i["instrument_type"] == "OPT" and i["name"] == sym and i["tradingsymbol"].endswith("CE")]
        if not ce_options: continue
        strikes = sorted(set([i["strike"] for i in ce_options]))
        otm_strike = min([s for s in strikes if s > spot], default=None)
        if otm_strike is None: continue
        opt = [i for i in ce_options if i["strike"] == otm_strike][0]
        candles = kite.historical_data(opt["instrument_token"], date, date, "15minute")
        if not candles: continue
        entry = candles[0]["open"]
        sl = entry / 2
        target = entry * 2
        trades.append({"Underlying": sym,"Option": opt["tradingsymbol"],"Type": "CE","Entry": entry,"StopLoss": sl,"Target": target,"Status": "OPEN"})

    # Group2 → PE options
    for _, row in group2.iterrows():
        sym = row["Stock"]
        spot = kite.ltp(f"NSE:{sym}")[f"NSE:{sym}"]["last_price"]
        pe_options = [i for i in instruments if i["instrument_type"] == "OPT" and i["name"] == sym and i["tradingsymbol"].endswith("PE")]
        if not pe_options: continue
        strikes = sorted(set([i["strike"] for i in pe_options]))
        otm_strike = max([s for s in strikes if s < spot], default=None)
        if otm_strike is None: continue
        opt = [i for i in pe_options if i["strike"] == otm_strike][0]
        candles = kite.historical_data(opt["instrument_token"], date, date, "15minute")
        if not candles: continue
        entry = candles[0]["open"]
        sl = entry / 2
        target = entry * 2
        trades.append({"Underlying": sym,"Option": opt["tradingsymbol"],"Type": "PE","Entry": entry,"StopLoss": sl,"Target": target,"Status": "OPEN"})

    return pd.DataFrame(trades)

def update_pnl(kite, trades_df):
    updated = []
    for _, trade in trades_df.iterrows():
        try:
            opt_symbol = trade["Option"]
            ltp = kite.ltp(f"NFO:{opt_symbol}")[f"NFO:{opt_symbol}"]["last_price"]
            status, pnl = "OPEN", ltp - trade["Entry"]
            if ltp <= trade["StopLoss"]:
                status, pnl = "STOPPED OUT", trade["StopLoss"] - trade["Entry"]
            elif ltp >= trade["Target"]:
                status, pnl = "TARGET HIT", trade["Target"] - trade["Entry"]
            updated.append({
            "Underlying": trade["Underlying"],
            "Option": opt_symbol,
            "Type": trade["Type"],
            "Entry": trade["Entry"],
            "StopLoss": trade["StopLoss"],
            "Target": trade["Target"],
            "LTP": ltp,
            "Status": status,        
            "PnL": round(pnl, 2),
            "Date": trade["Date"]
        })
        except: continue
    if not updated:
        return pd.DataFrame(columns=["Underlying","Option","Type","Entry","StopLoss","Target","LTP","Status","PnL","Date"])
    return pd.DataFrame(updated)

def save_trades_log(trades_df, filename="trades_log.csv"):
    if trades_df.empty: return
    if not os.path.exists(filename):
        trades_df.to_csv(filename, index=False)
    else:
        trades_df.to_csv(filename, mode="a", header=False, index=False)

import pandas as pd
from datetime import datetime, timedelta

def backtest_strategy(kite, nse_instruments, nfo_instruments, days):
    """
    Backtest the strategy for the last `days` sessions.
    """
    all_trades = []

    for d in range(days):
        date = (datetime.now() - timedelta(days=d)).strftime("%Y-%m-%d")

        # Scan open conditions for this date
        group1, group2 = ohol_scanner.scan_open_conditions(kite, nse_instruments, nfo_instruments, date=date)

        print(f"\ngroup1{group1.shape[0]} group2{group2.shape[0]}")

        # Print which stocks came in the scan
        print(f"\nDate: {date}")
        print("Group 1 (Open=Low & Open<PrevClose):")
        if not group1.empty:
            print(group1["Stock"].tolist())
        else:
            print("None")

        print("Group 2 (Open=High & Open>PrevClose):")
        if not group2.empty:
            print(group2["Stock"].tolist())
        else:
            print("None")

        # Simulate trades
        trades_df = simulate_option_strategy(kite, group1, group2, nfo_instruments, date=date)

        # Update PnL
        updated_df = update_pnl(kite, trades_df)

        # Add date column
        updated_df["Date"] = date

        all_trades.append(updated_df)

    if not all_trades:
        print("No trades found in backtest.")
        return pd.DataFrame()

    result_df = pd.concat(all_trades, ignore_index=True)

    if result_df.empty or "Status" not in result_df.columns:
        print("No trades found in backtest.")
        return result_df

    # Now safe to compute summary
    wins = (result_df["Status"] == "TARGET HIT").sum()
    losses = (result_df["Status"] == "STOPPED OUT").sum()
    open_trades = (result_df["Status"] == "OPEN").sum()
    net_pnl = result_df["PnL"].sum()


    print("\nBacktest Summary (last {} days):".format(days))
    print(f"Total trades: {len(result_df)}")
    print(f"Wins: {wins}, Losses: {losses}, Open: {open_trades}")
    print(f"Net PnL: {net_pnl:.2f}")


    return result_df

