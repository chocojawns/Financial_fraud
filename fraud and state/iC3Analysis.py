"""Inspect the extracted state loss observations before calculating GDP ratios."""
import json
import pandas as pd

with open("source_coverage.json", encoding="utf-8") as file:
    data = json.load(file)

df = pd.DataFrame(data["state_losses"])
df = df.sort_values(["year", "state"]).reset_index(drop=True)

print("One row = one state's annual reported IC3 loss, in nominal USD.")
print("These are overall internet-crime losses, not fraud-only or per-capita figures.")
print(df[["year", "state", "reported_loss_usd", "source_pdf_page"]].head(10).to_string(index=False))
print("Rows:", len(df), "| States:", df["state"].nunique(), "| Years:", df["year"].nunique())
print("Complete 50-state GDP years:", data.get("gdp_source", {}).get("complete_years", []))
