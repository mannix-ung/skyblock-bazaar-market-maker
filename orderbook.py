import requests
URL = "https://api.hypixel.net/v2/skyblock/bazaar"
response = requests.get(URL)
data = response.json()
tax = 0.01

product = data["products"]["ENCHANTED_MITHRIL"]
buy_unit = product["sell_summary"][0]["pricePerUnit"]
sell_unit = product["buy_summary"][0]["pricePerUnit"]

sell_price = product["quick_status"]["buyPrice"]
buy_price = product["quick_status"]["sellPrice"]

live_profit = sell_unit * (1-tax) - buy_unit

profit = sell_price * (1-tax) - buy_price

print(f"live buy: {buy_unit:,.1f}, 2% buy: {buy_price:,.1f}")
print(f"live sell: {sell_unit:,.1f}, 2% sell: {sell_price:,.1f}")

print(f"Live profit: {live_profit:,.1f}, 2% profit: {profit:,.1f}")