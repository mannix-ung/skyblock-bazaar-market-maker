import streamlit as st
import pandas as pd
import altair as alt
import requests
URL = "https://api.hypixel.net/v2/skyblock/bazaar"

options = [round(10 ** (x / 10)) for x in range(60, 91)]
budget = st.sidebar.select_slider("Budget",value=options[13], options=options, format_func=lambda v: f"{v/1000000:,.1f}m")

max_cv = st.sidebar.slider("Max swing (cv %)", 0, 50, 20)
roi_min, roi_max = st.sidebar.slider("ROI range (%)", 0, 100, (5, 50))
min_profit = st.sidebar.slider("Min profit", 0, 200000, 20000, step=5000)
tax = 0.01

st.title("Bazaar flip Finder")

@st.cache_data(ttl=300)
def load():
    df = pd.read_csv("bazaar_log.csv")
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
top = stats[stats["count"] >= 0.9*snapshot].sort_values("mean", ascending=False)
top = top[top["cv"] <= max_cv]


batch = top[(top["cost"] * 64 <= budget) & (top["roi"] <= roi_max) & (top["roi"] >= roi_min) & (top["mean"] >= min_profit)].sort_values("roi", ascending=False)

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

# Table
st.dataframe(batch.style.format("{:,.0f}"))


# Chart selection
choice = st.selectbox("Item", batch.index)
plot = df[df["id"] == choice]
profit_chart = alt.Chart(plot).mark_line().encode(
    x=alt.X("time:T", axis=alt.Axis(format="%a %d, %I %p")), y="profit:Q",)

st.altair_chart(profit_chart, use_container_width=True)

bs_chart = alt.Chart(plot).transform_fold(["buy", "sell"], as_=["side", "price"]).mark_line().encode(
   x=alt.X("time:T", axis=alt.Axis(format="%a %d, %I %p")), y="price:Q", color="side:N", )

st.altair_chart(bs_chart, use_container_width=True)