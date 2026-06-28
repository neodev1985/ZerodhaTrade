def get_quote(kite, symbol="NSE:INFY"):
    quote = kite.quote(symbol)
    return quote

def get_instruments(kite):
    instruments = kite.instruments()
    return instruments
