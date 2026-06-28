import pandas as pd

def show_positions(kite):
    """
    Fetches positions from Kite and displays them in a tabular form.
    """
    positions = kite.positions()
    if not positions:
        print("No open positions.")
        return pd.DataFrame()

    df = pd.DataFrame(positions)
    cols = ["tradingsymbol", "quantity", "average_price", "last_price", "pnl", "product"]
    df = df[cols]
    print(df.to_string(index=False))
    return df


def show_orders(kite):
    """
    Fetches orders from Kite and displays them in a tabular form.
    """
    orders = kite.orders()
    if not orders:
        print("No orders found.")
        return pd.DataFrame()

    df = pd.DataFrame(orders)
    cols = ["order_id", "tradingsymbol", "transaction_type", "quantity",
            "price", "status", "order_timestamp", "exchange"]
    df = df[cols]
    print(df.to_string(index=False))
    return df
