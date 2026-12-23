import csv
import os
from datetime import datetime
import pandas as pd
known = set(pd.read_csv("data/bazaar_log.csv")["id"])

while True:
    line = input("item filled minutes, q to quit): ")
    if line == 'q':
        break
    parts = line.split()

    try:
        item, filled, minutes = parts
        filled = int(filled)
        minutes = float(minutes)

    except ValueError:
        print("Format: item filled minutes")
        continue

    if item not in known:
        print("Item not known")
        continue
    
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    file_exists = os.path.exists("data/fills.csv")

    with open("data/fills.csv", "a", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(['time', 'item', 'filled', 'minutes'])
        writer.writerow([now, item, filled, minutes])