import csv
import os
from datetime import datetime
tax = 0.01

while True:
    line = input("Flip (item buy qty sell, q to quit): ")
    if line == 'q':
        break
    parts = line.split()

    try:
        item, buy, qty, sell = parts
        qty = int(qty)
        buy = float(buy)
        sell = float(sell)

    except ValueError:
        print("Format: item buy qty sell")
        continue

    profit = qty * ((sell * (1-tax)) - buy)
    print(f"{item}: {profit:,.0f} coins")

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    file_exists = os.path.exists("data/flips.csv")

    with open("data/flips.csv", "a", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(['time', 'item', 'buy', 'qty', 'sell', 'profit'])
        writer.writerow([now, item, buy, qty, sell, profit])

    total = 0
    with open("data/flips.csv", "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            total += float(row['profit'])
    print(f"Total profit: {total:,.0f} coins")