import login, market, trade, monitor, arbitrage, ohol_scanner, opt_vpa, strategy

def run_monitor(kite):
    monitor.show_positions(kite)
    monitor.show_orders(kite)

def run_arbitrage(kite):
    print("Scanning for arbitrage opportunities...")
    df = arbitrage.scan_backwardation(kite, threshold=0.5)
    if df.empty:
        print("No arbitrage opportunities found.")
    else:
        print(df.to_string(index=False))

def run_ohlc(kite):
    print("\nScanning for OHLC conditions...")
    group1, group2 = ohol_scanner.scan_open_conditions(kite)
    print("Group 1: Open=Low & Open<PrevClose")
    print(group1.to_string(index=False))
    print("\nGroup 2: Open=High & Open>PrevClose")
    print(group2.to_string(index=False))

def run_weekly_options(kite):
    print("\nScanning for weekly option trends...")
    df = opt_vpa.scan_weekly_option_trend(kite, underlyings=["NIFTY", "SENSEX"], lookback=5)
    print(df.to_string(index=False))

def run_strategy(kite):
    print("\nScanning for open conditions...")
    group1, group2 = ohol_scanner.scan_open_conditions(kite)

    print("Group 1: Open=Low & Open<PrevClose")
    print(group1.to_string(index=False))
    print("\nGroup 2: Open=High & Open>PrevClose")
    print(group2.to_string(index=False))

    print("\nSimulating option strategy...")
    trades_df = strategy.simulate_option_strategy(kite, group1, group2)
    print(trades_df.to_string(index=False))

    print("\nUpdating PnL...")
    updated_df = strategy.update_pnl(kite, trades_df)
    print(updated_df.to_string(index=False))

    print("\nSaving trades log...")
    strategy.save_trades_log(updated_df)

def run():
    kite = login.get_kite_session()
    print("Kite session established.")

    print("Fetching instruments...")
    nse_instruments = kite.instruments("NSE")
    nfo_instruments = kite.instruments("NFO")
    print("Instruments fetched.")

    # Monitor
    # run_monitor(kite)

    # Arbitrage
    # df = arbitrage.scan_backwardation(kite, nfo_instruments, threshold=0.5)
    # if df.empty:
    #     print("No arbitrage opportunities found.")
    # else:
    #     print(df.to_string(index=False))

    # OHLC
    group1, group2 = ohol_scanner.scan_open_conditions(kite, nse_instruments, nfo_instruments)
    # print("Group 1: Open=Low & Open<PrevClose")
    # print(group1.to_string(index=False))
    # print("\nGroup 2: Open=High & Open>PrevClose")
    # print(group2.to_string(index=False))

    # Strategy
    trades_df = strategy.simulate_option_strategy(kite, group1, group2, nfo_instruments)
    updated_df = strategy.update_pnl(kite, trades_df)
    strategy.save_trades_log(updated_df)

    # Run backtest for last 10 days
    result_df = strategy.backtest_strategy(kite, nse_instruments, nfo_instruments, days=1)
    print(result_df.to_string(index=False))

if __name__ == "__main__":
    run()
