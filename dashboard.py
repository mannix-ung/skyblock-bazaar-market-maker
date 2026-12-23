import streamlit as st
import pandas as pd
import altair as alt
import requests
URL = "https://api.hypixel.net/v2/skyblock/bazaar"

options = [round(10 ** (x / 10)) for x in range(60, 91)]
budget = st.sidebar.select_slider("Budget",value=options[13], options=options, format_func=lambda v: f"{v/1000000:,.1f}m")

max_cv = st.sidebar.slider("Max swing (cv %)", 0, 50, 20)
roi_min, roi_max = st.sidebar.slider("ROI range (%)", 0, 100, (5, 50))
min_hour = st.sidebar.select_slider("Min coins / hour", options=range(0, 2000001, 50000), value=300000, format_func=lambda v: f"{v:,}")
cols = ["coins_per_hour", "live", "live vs avg", "per_hour", "cost", "roi", "share %"]
tax = 0.01

st.title("Bazaar flip Finder")

@st.cache_data(ttl=300)
def load():
    df = pd.read_csv("data/bazaar_log.csv")
    df["roi"] = df["profit"] / df["sell"]
    df['time'] = pd.to_datetime(df['time'])
    snapshot = df["time"].nunique()
    stats = df.groupby("id").agg(mean=("profit", "mean"), std=("profit", "std"), count=("profit", "count"), volume=("volume", "mean"), roi=("roi", "mean"), cost=("sell", "mean"))
    stats["roi"] *= 100
    stats["cv"] = stats["std"] / stats["mean"]
    stats["cv"] *= 100
    return df, stats, snapshot
@st.cache_data(ttl=60)
def get_live():
    data = requests.get(URL, timeout=10).json()
    return data["products"]

df, stats, snapshot = load()
fills = pd.read_csv("data/fills.csv")
hourly = stats["volume"] / 168
totals = fills.groupby("item")[["filled", "minutes"]].sum()
totals["expected"] = stats["volume"] / 168 * totals["minutes"] / 60
totals["share"] = (totals["filled"] + 0.10 * hourly) / (totals["expected"] + hourly)
shares = totals["share"].to_dict()
top = stats[stats["count"] >= 0.9*snapshot].sort_values("mean", ascending=False)
top = top[top["cv"] <= max_cv]



batch = top[(top["cost"] * 64 <= budget) & (top["roi"] <= roi_max) & (top["roi"] >= roi_min)].sort_values("roi", ascending=False)

# Live profit
live = {}
products = get_live()
for item_id in batch.index:
    p = products[item_id]
    if not p['sell_summary'] or not p['buy_summary']:
        continue
    buy_unit = p["sell_summary"][0]["pricePerUnit"]
    sell_unit = p["buy_summary"][0]["pricePerUnit"]
    live[item_id] = (sell_unit * (1-tax) - buy_unit)
batch["live"] = batch.index.map(live)
batch["live vs avg"] = (batch["live"] / batch["mean"] ) * 100

# Coins per hour
batch["share"] = batch.index.map(lambda item: shares.get(item, 0.1))
batch["per_hour"] = batch["volume"] / 168 * 0.10
batch["coins_per_hour"] = batch["live"] * batch["per_hour"]
batch["share %"] = batch["share"] * 100
batch = batch.sort_values("coins_per_hour", ascending=False)
batch = batch[batch["coins_per_hour"] >= min_hour]
batch = batch[(batch["live vs avg"] >= 80)  & (batch["live vs avg"] <= 150)]

# Top 3
untested = batch[~batch.index.isin(shares)]
rest = batch.iloc[2:]
untested = rest[~rest.index.isin(shares)]
picks = pd.concat([batch.head(2), untested.head(1)])

boxes = st.columns(3)
for box, (item, row) in zip(boxes, picks.iterrows()):
    box.metric(item, f"{row['coins_per_hour']/1000000:.2f}m / hour", f"{row['live vs avg'] - 100:+.0f}% vs average")
st.caption("Box 3 is the best item you haven't tested yet.")


# Table
st.dataframe(
    batch[cols].style.format("{:,.0f}"),
    column_config={
    "coins_per_hour": st.column_config.Column("Coins / hour", help="Profit each x items per hour."),
    "live": st.column_config.Column("Profit / item", help="Profit on one item right now, after tax."),
    "live vs avg": st.column_config.Column("vs average (%)", help="100 = normal. Under 80 = wait. Far above 100 may be a spike."),
    "per_hour": st.column_config.Column("Items / hour", help="How many you might get, assuming you get 25% of the market."),
    "cost": st.column_config.Column("Cost", help="Average price."),
    "roi": st.column_config.Column("ROI (%)", help="Profit / cost. Higher is better up to about 50."),
    "share %": st.column_config.Column("Your share (%)", help="From your buy fills only. 10 = not tested yet."),
},
)


# Chart selection
choice = st.selectbox("Item", batch.index)
plot = df[df["id"] == choice]
profit_chart = alt.Chart(plot).mark_line().encode(
    x=alt.X("time:T", axis=alt.Axis(format="%a %d, %I %p")), y="profit:Q",)

st.altair_chart(profit_chart, use_container_width=True)

bs_chart = alt.Chart(plot).transform_fold(["buy", "sell"], as_=["side", "price"]).mark_line().encode(
   x=alt.X("time:T", axis=alt.Axis(format="%a %d, %I %p")), y="price:Q", color="side:N", )

st.altair_chart(bs_chart, use_container_width=True)