"""Step 1: open the JSON in this working directory and inspect its rows."""
import json
import pandas as pd

with open("source_coverage.json", encoding="utf-8") as file:
    data = json.load(file)

df = pd.DataFrame(data["ic3_reports"])

print("One row = one annual report's coverage information, not a fraud incident.")
print(df.head())
