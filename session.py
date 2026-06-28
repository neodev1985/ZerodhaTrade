from kiteconnect import KiteConnect
import config, os, json

kite = KiteConnect(api_key=config.API_KEY)

def get_kite_session():
    # Reuse saved access token if available
    if os.path.exists("access_token.json"):
        with open("access_token.json", "r") as f:
            data = json.load(f)
            kite.set_access_token(data["access_token"])
            return kite

    # First-time login flow
    print("Login URL:", kite.login_url())
    request_token = input("Enter request token: ")
    data = kite.generate_session(request_token, api_secret=config.API_SECRET)
    access_token = data["access_token"]

    # Save for reuse
    with open("access_token.json", "w") as f:
        json.dump({"access_token": access_token}, f)

    kite.set_access_token(access_token)
    return kite
