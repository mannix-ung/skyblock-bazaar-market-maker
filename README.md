# SkyBlock Bazaar Market Maker
Tracks the Hypixel SkyBlock Bazaar economy to find the best flips and trades, then uses the data gathered to build a market-making simulator.

## What it does now
- bazaar.py: Gets the data from the public API, then converts the data into variables to find meaningful statistics. Items that are low value are discarded.
The results are then ranked using 'score'. The top are then outputted in a table, with id, score, profit, volume and then written to a .csv with time, id, profit, volume, score, buy, sell.
  
- flips.py: tracks the profit from each flip to track each session's profit and the all-time total. These outputs are written to a .csv.

## How profit is calculated
Profit is calculated through using the formula Sell price * (1 - tax) - Buy price. Profit is then used to calculate score by getting the profit * volume. 
Volume is the smaller of the weekly buy and sell volumes, because a flip needs both sides to fill, so the slower side limits how many flips are possible.

## Running it
Requires Python 3 and the requests library.

    pip install requests
    python bazaar.py   # ranks items and logs a snapshot every 5 minutes
    python flips.py    # type "item qty buy sell" per flip, q to quit

No API key needed, since the Bazaar endpoint is public.

## Roadmap
- [x] Spread tracker and CSV logger
- [x] Manual flip logger
- [x] Live spreads from the order book instead of weekly averages
- [ ] Trade velocity (sales per hour) from repeated snapshots
- [ ] Realistic profit/hour: margin × slower side's fill rate × my share
- [ ] Market-making simulator: replay logged data, quote bids/asks, manage inventory, backtest P&L
