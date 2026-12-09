"""One run: validate IC3 tables, compare changes, and explore state clusters."""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, adjusted_rand_score
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits


# Both input files belong beside this script. No arguments or API keys.
folder = Path(__file__).resolve().parent
data = json.loads((folder / "source_coverage.json").read_text(encoding="utf-8"))
reports = json.loads((folder / "ic3_report_text.json").read_text(encoding="utf-8"))
notes = ["# IC3 state analysis: 2016–2025", "Draft exploratory results."]


def show(title, table):
    print(title)
    notes.append("\n## " + title)
    if table.empty:
        notes.append("No eligible observations.")
        return
    table = table.copy()
    table = table.rename(columns={
        "reported_loss_usd_change": "Reported loss change (USD)",
        "reported_loss_usd_pct_change": "Reported loss growth (%)",
        "gdp_current_usd_pct_change": "Nominal GDP growth (%)",
        "loss_per_billion_gdp_pct_change": "Change in loss/GDP ratio (%)",
        "loss_per_billion_gdp": "Reported losses per $1bn GDP (USD)",
    })
    for column in table.select_dtypes(include="number"):
        table[column] = table[column].map(
            lambda value: "missing" if pd.isna(value) else f"{value:,.2f}"
        )
    notes.append("| " + " | ".join(map(str, table.columns)) + " |")
    notes.append("| " + " | ".join(["---"] * len(table.columns)) + " |")
    for row in table.itertuples(index=False, name=None):
        notes.append("| " + " | ".join(str(v).replace("|", "/") for v in row) + " |")


def read_table(text, heading, value_heading, money=False):
    if text.count(heading) != 1:
        raise ValueError(f"Expected one heading: {heading}")
    lines = []
    for line in text.split(heading, 1)[1].splitlines():
        line = line.strip()
        if line.startswith(("Descriptors", "Crime Type by", "Victims by Age")):
            break
        if line and line not in {"Crime Type", value_heading}:
            lines.append(line)
    if not lines or len(lines) % 2:
        raise ValueError(f"Unexpected layout: {heading}")
    result = {}
    pattern = r"\$\s*[\d,]+(?:\.\d{1,2})?" if money else r"[\d,]+"
    for name, value in zip(lines[::2], lines[1::2]):
        if name in result or not re.fullmatch(pattern, value):
            raise ValueError(f"Check category/value: {name!r}, {value!r}")
        value = value.replace("$", "").replace(",", "").strip()
        result[name] = float(value) if money else int(value)
    return result


def add_changes(frame, groups, columns):
    frame = frame.sort_values(groups + ["year"]).copy()
    grouped = frame.groupby(groups)
    frame["previous_year"] = grouped["year"].shift(1)
    consecutive = frame["year"].eq(frame["previous_year"] + 1)
    for column in columns:
        previous = grouped[column].shift(1)
        frame[column + "_previous"] = previous.where(consecutive)
        frame[column + "_change"] = (frame[column] - previous).where(consecutive)
        frame[column + "_pct_change"] = (
            (frame[column] - previous) / previous.replace(0, np.nan) * 100
        ).where(consecutive)
    return frame


# 1. Read every state table, retaining source names and excluding descriptors.
rows, category_sets, keys = [], [], set()
for report in reports["state_reports"]:
    year, state = report["year"], report["state"]
    if not 2016 <= year <= 2025:
        continue
    if (year, state) in keys:
        raise ValueError(f"Duplicate state/year: {state}, {year}")
    keys.add((year, state))
    expected = rf"\b{year}\s+{re.escape(state)}\s+IC3\b"
    if not re.search(expected, report["returned_title"], re.IGNORECASE):
        raise ValueError(f"Wrong report title: {state}, {year}")
    counts = read_table(report["text"], "Crime Type by Victim Count", "Victim Count")
    losses = read_table(report["text"], "Crime Type by Victim Loss", "Loss Amount", True)
    if counts.keys() != losses.keys():
        raise ValueError(f"Count/loss categories differ: {state}, {year}")
    category_sets.append(set(losses))
    for category, loss in losses.items():
        rows.append(dict(year=year, state=state, category=category,
                         victim_count=counts[category], reported_loss_usd=loss,
                         source_url=report["source_url"]))

categories = pd.DataFrame(rows)
if categories.empty:
    raise ValueError("No state-category records found")
expected_states = set(pd.DataFrame(data["state_losses"])["state"])
for year in range(2016, 2026):
    present = set(categories.loc[categories.year == year, "state"])
    if present != expected_states:
        raise ValueError(f"Incomplete or unexpected state coverage in {year}")

common = sorted(set.intersection(*category_sets))
notes.append("Shared labels: " + ", ".join(common))
notes.append("Matching labels do not prove unchanged definitions. Other and No Lead Value are broad buckets. Crime types include non-fraud offenses. Descriptors are excluded. Missing values are not zero.")
show("Category availability by year", categories.groupby("year").agg(
    states=("state", "nunique"), categories=("category", "nunique")
).reset_index())

# 2. Keep annual totals distinct from sums of category tables.
annual = pd.DataFrame(data["state_losses"])[["state", "year", "reported_loss_usd"]]
annual = annual[annual.year.between(2016, 2025)]
gdp = pd.DataFrame(data["state_gdp"])[["state", "year", "gdp_current_usd"]]
annual = annual.merge(gdp, on=["state", "year"], validate="one_to_one")
if annual["gdp_current_usd"].le(0).any() or annual["gdp_current_usd"].isna().any():
    raise ValueError("Missing or nonpositive GDP")
sums = categories.groupby(["state", "year"])["reported_loss_usd"].sum().rename("category_sum")
check = annual.merge(sums, on=["state", "year"], validate="one_to_one")
check["difference_usd"] = check.category_sum - check.reported_loss_usd
show("Largest category-sum discrepancies: investigate, do not force equality",
     check.loc[check.difference_usd.abs().sort_values(ascending=False).index,
               ["state", "year", "category_sum", "reported_loss_usd", "difference_usd"]].head(10))

annual["loss_per_billion_gdp"] = annual.reported_loss_usd / annual.gdp_current_usd * 1e9
annual = add_changes(annual, ["state"], ["reported_loss_usd", "gdp_current_usd", "loss_per_billion_gdp"])
selected = categories[categories.category.isin(common)].copy()
category_changes = add_changes(selected, ["state", "category"], ["reported_loss_usd", "victim_count"])

# 3. Compare each category across the same 50 states, separately.
national = selected.groupby(["year", "category"])[["reported_loss_usd", "victim_count"]].sum().reset_index()
national = add_changes(national, ["category"], ["reported_loss_usd", "victim_count"])
show("Shared-category history: sums of the 50 states, not overall fraud totals", national)


def cluster_states(frame, features, title):
    # Exclude undefined growth and constant columns; never fill them with zero.
    usable = [c for c in features if frame[c].notna().all() and np.isfinite(frame[c]).all()
              and frame[c].nunique() > 1]
    notes.append("\nClustering features: " + ", ".join(usable))
    notes.append("Omitted features: " + ", ".join(sorted(set(features) - set(usable))))
    if len(usable) < 2 or len(frame) < 8:
        notes.append("Clustering skipped: insufficient usable features or states.")
        return
    scaled = StandardScaler().fit_transform(frame[usable])
    trials, models = [], {}
    with threadpool_limits(limits=1):
        for k in range(2, 7):
            model = KMeans(n_clusters=k, random_state=42, n_init=10)
            labels = model.fit_predict(scaled)
            if len(set(labels)) != k:
                continue
            trials.append(dict(k=k, silhouette=silhouette_score(scaled, labels)))
            models[k] = labels
    if not trials:
        notes.append("No eligible clustering solution.")
        return
    scores = pd.DataFrame(trials)
    best_k = int(scores.loc[scores.silhouette.idxmax(), "k"])
    frame = frame.copy()
    frame["cluster"] = models[best_k] + 1
    stability = []
    with threadpool_limits(limits=1):
        for seed in [11, 23, 67, 101]:
            alternative = KMeans(n_clusters=best_k, random_state=seed, n_init=10).fit_predict(scaled)
            stability.append(adjusted_rand_score(models[best_k], alternative))
    notes.append(f"Best tested k={best_k}. Minimum cluster size={int(frame.groupby('cluster').size().min())}. "
                 f"Fixed-k seed stability: minimum adjusted Rand index={min(stability):.3f}. "
                 "This measures agreement between initializations, not causal validity or predictive accuracy.")
    show(title + ": silhouette comparisons", scores)
    show(title + ": state memberships", frame[["state", "cluster"]].sort_values(["cluster", "state"]))
    show(title + ": cluster median features", frame.groupby("cluster")[usable].median().reset_index())


# 4. Repeat changes and category-growth clustering for every annual interval.
for year in range(2017, 2026):
    interval = f"{year - 1} to {year}"
    current = annual[annual.year == year]
    fields = ["state", "reported_loss_usd_change", "reported_loss_usd_pct_change",
              "gdp_current_usd_pct_change", "loss_per_billion_gdp_pct_change"]
    ranking = current.sort_values("loss_per_billion_gdp_pct_change", ascending=False)
    show(interval + ": ten largest increases in the reported-loss/GDP ratio (not GDP growth)", ranking[fields].head(10))
    show(interval + ": ten smallest changes (not necessarily decreases)", ranking[fields].tail(10))
    current_categories = category_changes[category_changes.year == year]
    show(interval + ": ten largest shared-category dollar increases",
         current_categories.sort_values("reported_loss_usd_change", ascending=False)[
             ["state", "category", "reported_loss_usd_previous", "reported_loss_usd_change", "reported_loss_usd_pct_change"]].head(10))
    growth = current_categories.pivot(index="state", columns="category", values="reported_loss_usd_pct_change").reset_index()
    cluster_states(growth, common, interval + ": category-growth clusters")

# Retain the original latest-year clustering as a separate comparison.
latest = int(annual.year.max())
cluster_states(annual[annual.year == latest],
               ["loss_per_billion_gdp", "loss_per_billion_gdp_pct_change"],
               f"{latest}: overall GDP-relative level/growth clusters")

# 5. Describe the full distribution instead of assuming a normal bell curve.
distribution = category_changes[category_changes.previous_year.notna()].groupby(
    ["year", "category"]
)["reported_loss_usd_pct_change"].agg(
    defined_states="count", mean_pct="mean", median_pct="median", std_dev_pct="std",
    q25_pct=lambda s: s.quantile(.25), q75_pct=lambda s: s.quantile(.75),
    minimum_pct="min", maximum_pct="max", skewness="skew"
).reset_index()
distribution["undefined_states"] = 50 - distribution.defined_states
distribution["iqr_pct"] = distribution.q75_pct - distribution.q25_pct
show("Category-growth distributions across states: all annual intervals", distribution)
overall_distribution = annual[annual.previous_year.notna()].groupby("year")[
    "loss_per_billion_gdp_pct_change"
].agg(states="count", mean_pct="mean", median_pct="median", std_dev_pct="std",
      q25_pct=lambda s:s.quantile(.25), q75_pct=lambda s:s.quantile(.75),
      minimum_pct="min", maximum_pct="max", skewness="skew").reset_index()
show("GDP-relative growth distributions across states", overall_distribution)
notes.append("Standard deviations use the sample convention (ddof=1) as a descriptive spread. These are the 50 observed states, not a random sample of unreported crime. Means are unweighted across states and are not national aggregate growth. Quartiles and medians are less sensitive to extreme percentages. No normal distribution is assumed. Undefined growth is explicitly counted. No significance test or F1 classification score is claimed.")
# 6. Ask whether scaling changes the answer and whether clusters depend on tails.
latest_states = annual[annual.year == latest].copy()
show("Does GDP scaling change the comparison? Descriptive Spearman rank correlations", pd.DataFrame([
    {"comparison": "Raw losses versus nominal GDP", "rank_correlation": latest_states.reported_loss_usd.corr(latest_states.gdp_current_usd, method="spearman")},
    {"comparison": "Raw losses versus GDP-scaled losses", "rank_correlation": latest_states.reported_loss_usd.corr(latest_states.loss_per_billion_gdp, method="spearman")}
]))
breadth = annual[annual.previous_year.notna()].copy()
breadth["losses_grew_faster_than_gdp"] = breadth.reported_loss_usd_pct_change > breadth.gdp_current_usd_pct_change
show("Breadth: number of states where reported losses grew faster than GDP", breadth.groupby("year").agg(
    observed_states=("state", "count"), states_loss_growth_exceeds_gdp=("losses_grew_faster_than_gdp", "sum")
).reset_index())
original = latest_states[["loss_per_billion_gdp", "loss_per_billion_gdp_pct_change"]].to_numpy()
limited = np.clip(original, np.quantile(original, .05, axis=0), np.quantile(original, .95, axis=0))
partitions, sensitivity = [], []
with threadpool_limits(limits=1):
    for name, values in [("Original features", original), ("Features capped at 5th/95th percentiles", limited)]:
        scaled = StandardScaler().fit_transform(values)
        candidates = []
        for k in range(2, 7):
            labels = KMeans(n_clusters=k, random_state=42, n_init=10).fit_predict(scaled)
            candidates.append((silhouette_score(scaled, labels), k, labels))
        score, k, labels = max(candidates, key=lambda item: item[0])
        partitions.append(labels)
        sensitivity.append({"feature_design": name, "best_tested_k": k, "silhouette": score})
show("Overall-cluster sensitivity to extreme observations", pd.DataFrame(sensitivity))
notes.append(f"Agreement between original and tail-limited partitions: adjusted Rand index={adjusted_rand_score(*partitions):.3f}. This is sensitivity analysis, not an alternative ground truth. The GDP-scaled indicator is algebraically derived and does not independently measure economic damage. Rank correlation documents comparison changes; it does not validate GDP as a bank-exposure denominator.")
notes.append("\n## Interpretation limits\nGDP is nominal, like the losses. Ratios describe scale, not GDP destroyed or causal effects. Counts are category-level reported victim counts, not necessarily unique people across categories. Zero-base percentage changes are undefined. Raw percentage growth can be dominated by small starting losses. Cluster numbers are labels, not rankings; silhouette chooses among tested k values only. Cluster labels are fitted independently each interval and cannot be tracked as stable groups. Features can differ between intervals when growth is undefined. Definition and reporting changes still require source review. No forecasts or causal explanations are produced.")
notes.append("\n## Sources\nAnnual reports: " + ", ".join(sorted({r["source_url"] for r in reports["reports"] if 2016 <= r["year"] <= 2025})))
notes.append("\nState sources: " + ", ".join(sorted(categories.source_url.unique())))
notes.append("\nGDP: " + json.dumps(data.get("gdp_source", {}), ensure_ascii=False))
(folder / "analysis.md").write_text("\n\n".join(notes), encoding="utf-8")
print("Finished. Saved analysis.md beside this script.")
