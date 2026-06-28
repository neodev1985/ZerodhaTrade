import pandas as pd

def scan_backwardation(kite, threshold=1.0):
    results = []

    # Get all NFO instruments (derivatives)
    instruments = kite.instruments("NFO")
    print(f"Total NFO instruments: {len(instruments)}")

    # Filter only futures contracts
    fno_instruments = [i for i in instruments if i['instrument_type'] == 'FUT']
    print(f"Total Futures instruments: {len(fno_instruments)}")

    # Group contracts by underlying symbol (using 'name')
    grouped = {}
    for inst in fno_instruments:
        sym = inst['name']
        grouped.setdefault(sym, []).append(inst)

    for sym, contracts in grouped.items():
        try:
            # Sort contracts by expiry
            contracts = sorted(contracts, key=lambda x: x['expiry'])
            if len(contracts) < 2:
                continue

            # Spot price
            spot = kite.ltp(f"NSE:{sym}")[f"NSE:{sym}"]['last_price']

            # Current and next futures
            current_fut_symbol = contracts[0]['tradingsymbol']
            next_fut_symbol = contracts[1]['tradingsymbol']

            current_fut = kite.ltp(f"NFO:{current_fut_symbol}")[f"NFO:{current_fut_symbol}"]['last_price']
            next_fut = kite.ltp(f"NFO:{next_fut_symbol}")[f"NFO:{next_fut_symbol}"]['last_price']

            # Conditions
            pct_diff = ((spot - current_fut) / current_fut) * 100
            if pct_diff >= threshold and current_fut > next_fut:
                results.append({
                    "Stock": sym,
                    "Spot": spot,
                    "Current Fut": current_fut,
                    "Next Fut": next_fut,
                    "Spot vs Fut %": round(pct_diff, 2)
                })

        except Exception:
            continue

    return pd.DataFrame(results)
