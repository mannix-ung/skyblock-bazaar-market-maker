import pandas as pd
pd.options.display.float_format = "{:,.0f}".format
budget = 20000000
df = pd.read_csv("data/bazaar_log.csv")


print(df.head())
print(df.shape)
print(df["time"].nunique())
print(df["id"].nunique())
df["roi"] = df["profit"] / df["sell"]

mithril = df[df["id"] == "ENCHANTED_MITHRIL"]

print(mithril.nunique())

griffin_feather = df[df["id"] == "GRIFFIN_FEATHER"]
print(griffin_feather["profit"].min())
print(griffin_feather["profit"].max())
print(griffin_feather["profit"].mean())

stats = df.groupby("id").agg(mean=("profit", "mean"), std=("profit", "std"), count=("profit", "count"), volume=("volume", "mean"), roi=("roi", "mean"), cost=("sell", "mean"))
print(stats.head(10))
stats["roi"] *= 100
stats["cv"] = stats["std"] / stats["mean"]
top = stats[stats["count"] >= 190].sort_values("mean", ascending=False)
top = top[top["cv"] <= 0.2]
top["cv"] *= 100

print(top.head(15))

batch = top[(top["cost"] * 64 <= budget) & (top["roi"] <= 50) & (top["mean"] >= 20000)].sort_values("roi", ascending=False)
print(batch.head(15))
