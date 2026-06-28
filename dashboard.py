import streamlit as st
import pandas as pd
from kiteconnect import KiteConnect
import config
import login, market, trade, monitor, arbitrage, ohol_scanner, opt_vpa, strategy

# --- Kite Session Handling ---
@st.cache_resource
def get_kite(request_token=None):
    kite = KiteConnect(api_key=config.API_KEY)
    if request_token:
        # Generate access token from request token
        data = kite.generate_session(request_token, api_secret=config.API_SECRET)
        kite.set_access_token(data["access_token"])
    return kite

st.title("📊 Zerodha Trading Dashboard")

# --- Sidebar login ---
st.sidebar.header("Login")
st.sidebar.write("Click the login URL, copy the request token, and paste it here:")

login_url = f"https://kite.zerodha.com/connect/login?api_key={config.API_KEY}&v=3"
st.sidebar.markdown(f"[Login here]({login_url})")

request_token = st.sidebar.text_input("Request Token")

kite = None
if st.sidebar.button("Login"):
    kite = get_kite(request_token)
    st.success("✅ Kite session established")

    # --- Refresh Button ---
    if st.button("🔄 Refresh Session"):
        st.cache_resource.clear()
        st.experimental_rerun()

    # --- Monitor ---
    if st.button("Show Positions & Orders"):
        st.subheader("Positions")
        positions = monitor.show_positions(kite)
        if positions is not None and not positions.empty:
            st.dataframe(positions)   # ✅ use dataframe renderer
            st.download_button("Download Positions CSV", positions.to_csv(index=False), "positions.csv")
        else:
            st.info("No open positions.")

        st.subheader("Orders")
        orders = monitor.show_orders(kite)
        if orders is not None and not orders.empty:
            st.dataframe(orders)
            st.download_button("Download Orders CSV", orders.to_csv(index=False), "orders.csv")
        else:
            st.info("No orders found.")


    # --- Arbitrage ---
    if st.button("Run Arbitrage Scan"):
        st.subheader("Arbitrage Opportunities")
        df = arbitrage.scan_backwardation(kite, threshold=0.5)
        st.write(df)
        if not df.empty:
            st.download_button("Download Arbitrage CSV", df.to_csv(index=False), "arbitrage.csv")

    # --- OHLC ---
    if st.button("Run OHLC Scan"):
        st.subheader("OHLC Conditions")
        group1, group2 = ohol_scanner.scan_open_conditions(kite)
        st.write("Group 1: Open=Low & Open<PrevClose")
        st.write(group1)
        st.write("Group 2: Open=High & Open>PrevClose")
        st.write(group2)
        if not group1.empty:
            st.download_button("Download Group1 CSV", group1.to_csv(index=False), "group1.csv")
        if not group2.empty:
            st.download_button("Download Group2 CSV", group2.to_csv(index=False), "group2.csv")

    # --- Weekly Options ---
    if st.button("Run Weekly Option Trend"):
        st.subheader("Weekly Option Trends")
        df = opt_vpa.scan_weekly_option_trend(kite, underlyings=["NIFTY","SENSEX"], lookback=5)
        st.write(df)
        if not df.empty:
            st.download_button("Download Weekly Options CSV", df.to_csv(index=False), "weekly_options.csv")

    # --- Strategy Simulation ---
    if st.button("Run Strategy Simulation"):
        st.subheader("Option Strategy Simulation")
        group1, group2 = ohol_scanner.scan_open_conditions(kite)
        trades_df = strategy.simulate_option_strategy(kite, group1, group2, kite.instruments("NFO"))
        updated_df = strategy.update_pnl(kite, trades_df)
        st.write(updated_df)
        if not updated_df.empty:
            st.download_button("Download Strategy CSV", updated_df.to_csv(index=False), "strategy.csv")

    # --- Backtest ---
    if st.button("Run 10-Day Backtest"):
        st.subheader("Backtest Results (10 days)")
        nse_instruments = kite.instruments("NSE")
        nfo_instruments = kite.instruments("NFO")
        result_df = strategy.backtest_strategy(kite, nse_instruments, nfo_instruments, days=10)
        st.write(result_df)
        if not result_df.empty:
            st.download_button("Download Backtest CSV", result_df.to_csv(index=False), "backtest.csv")
