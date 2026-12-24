
import os
from datetime import datetime, timedelta
import csv

LOG = r"C:\Users\Manni\AppData\Roaming\PrismLauncher\instances\Skyblocker Modpack - Hypixel Skyblock\minecraft\logs\latest.log"
OUT = "data/trades.csv"
trades = []
day = 0
prev_hour = 0

def parse_sell(line):
    time = line.split(" [")[0]
    time = time.replace("[", "").replace("]", "")
    right = line.split(" from selling ")[1]

    left, price = right.split(" at ")        
    qty, item = left.split("x ", 1)
    qty = qty.replace(",", "")           

    price = price.replace(",", "").replace(" each!", "")   
    return time, int(qty), item, float(price)

def parse_buy(line):
    time = line.split(" [")[0]
    time = time.replace("[", "").replace("]", "")
    right = line.split(" Claimed ")[1]

    left, price = right.split(" for ")        
    qty, item = left.split("x ", 1)
    item = item.split(" worth ")[0]
    qty = qty.replace(",", "")           

    price = price.replace(",", "").replace(" each!", "")   
    return time, int(qty), item, float(price)



with open(LOG, encoding="utf-8", errors="replace") as f:
    for line in f:
        if line[0:1] == "[" and line[3:4] == ":":    # starts with a time
            hour = int(line[1:3])
            if hour < prev_hour:
                day += 1
            prev_hour = hour

        if "[System] [CHAT] [Bazaar] Claimed" not in line:
            continue
        if "selling " in line:           # sell
            time, qty, item, price = parse_sell(line)
            trades.append([day, time, "SELL", item, qty, price]) 
        elif "bought " in line:         # buy
            time, qty, item, price = parse_buy(line)
            trades.append([day, time, "BUY", item, qty, price]) 

last_date = datetime.fromtimestamp(os.path.getmtime(LOG)).date()

for t in trades:
    days_ago = day - t[0]            
    t[0] = str(last_date - timedelta(days=days_ago))

seen = []
if os.path.exists(OUT):
    with open(OUT, newline="") as f:
        seen = list(csv.reader(f))       

new = 0
with open(OUT, "a", newline="") as f:    
    writer = csv.writer(f)
    if not seen:
        writer.writerow(["date", "time", "side", "item", "qty", "price"])
    for t in trades:
        row = [str(x) for x in t]
        if row in seen:
            continue
        writer.writerow(row)
        new += 1

print(new, "new trades saved")