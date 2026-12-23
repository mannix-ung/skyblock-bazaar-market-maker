import requests
import csv
from datetime import datetime
import os
import time
URL = "https://api.hypixel.net/v2/skyblock/bazaar"
tax = 0.01


def get_ranked():
    response = requests.get(URL, timeout=10)
    data = response.json()
    


    results = []

    for product_id, product in data["products"].items():
        item = product["quick_status"]
        buy_price = item['buyPrice']
        sell_price = item['sellPrice']
        buy_week = item['buyMovingWeek']
        sell_week = item['sellMovingWeek']
        profit = (buy_price * (1 - tax)) - (sell_price)
        volume = min(buy_week, sell_week)
        score = profit * volume

        if buy_price == 0 or sell_price == 0:
            continue 
        
        if volume < 10000 or profit <= 0:
            continue

        results.append({"id": product_id, "profit":profit, "volume":volume, "score":score, "buy": buy_price, "sell": sell_price})

    ranked = sorted(results, key=lambda r:r["score"], reverse=True)
    return ranked


while True:
    try:
        top = get_ranked()
    except Exception as e:
        print(f"Error: {e}, retrying next round")
        time.sleep(60)
        continue

    print(f"{'Item':<30} {'Score':>15} {'Profit':>12} {'Volume':>12}")
    for r in top[:10]:
        print(f"{r['id']:<30} {r['score']:>15,.0f} {r['profit']:>12,.0f} {r['volume']:>12,}")

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    file_exists = os.path.exists("data/bazaar_log.csv")

    with open("data/bazaar_log.csv", "a", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["time", "id", "profit", "volume", "score", "buy", "sell"])
        for r in top:
            writer.writerow([now, r["id"], r["profit"], r["volume"], r["score"], r["buy"], r["sell"]])

    print(f"Logged {len(top)} items at {now}")
    time.sleep(300)