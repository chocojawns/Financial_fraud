"""IC3 categories and states. Run without arguments; OpenAI commentary is optional."""
import json
import os
from datetime import datetime
from pathlib import Path
import tempfile

os.environ.setdefault('MPLCONFIGDIR', str(Path(tempfile.gettempdir()) / 'ic3-matplotlib'))
os.environ.setdefault('XDG_CACHE_HOME', str(Path(tempfile.gettempdir()) / 'ic3-font-config'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from ic3_data import YEARS, load
from ic3_states import save_state_outputs
from ic3_ai import save_research_json, analyze_with_openai

ROOT = Path(__file__).resolve().parent
SEEDS = [11, 23, 42, 67, 101]


# STEP 2: Calculate the measurements we want to study.
def add_metrics(frame):
    data = frame.copy().sort_values(["category", "year"])

    # A missing or zero count cannot be used as a denominator.
    valid_counts = data["reported_count"].where(data["reported_count"] > 0)
    data["loss_per_reported_count_usd"] = data["reported_loss_usd"] / valid_counts

    data["loss_yoy_percent"] = np.nan
    data["count_yoy_percent"] = np.nan
    data["count_effect_usd"] = np.nan
    data["severity_effect_usd"] = np.nan

    for category, category_data in data.groupby("category"):
        previous = None

        for row_number, current in category_data.iterrows():
            if previous is None:
                previous = current
                continue

            # Do not calculate an annual change across a missing year.
            consecutive_years = current["year"] == previous["year"] + 1
            if not consecutive_years:
                previous = current
                continue

            old_loss = previous["reported_loss_usd"]
            new_loss = current["reported_loss_usd"]
            old_count = previous["reported_count"]
            new_count = current["reported_count"]
            same_unit = current["count_unit"] == previous["count_unit"]

            if pd.notna(old_loss) and old_loss > 0 and pd.notna(new_loss):
                loss_change_percent = (new_loss / old_loss - 1) * 100
                data.loc[row_number, "loss_yoy_percent"] = loss_change_percent

            if same_unit and pd.notna(old_count) and old_count > 0 and pd.notna(new_count):
                count_change_percent = (new_count / old_count - 1) * 100
                data.loc[row_number, "count_yoy_percent"] = count_change_percent

            old_severity = previous["loss_per_reported_count_usd"]
            new_severity = current["loss_per_reported_count_usd"]

            # Split the dollar change into frequency and severity contributions.
            # This is an arithmetic explanation, not proof of a cause.
            if same_unit and pd.notna(old_severity) and pd.notna(new_severity):
                change_in_count = new_count - old_count
                change_in_severity = new_severity - old_severity
                average_count = (new_count + old_count) / 2
                average_severity = (new_severity + old_severity) / 2

                data.loc[row_number, "count_effect_usd"] = change_in_count * average_severity
                data.loc[row_number, "severity_effect_usd"] = change_in_severity * average_count

            previous = current

    return data


def category_trends(data):
    rows = []
    number_of_intervals = YEARS[-1] - YEARS[0]

    for category, category_data in data.groupby("category"):
        category_data = category_data.sort_values("year")
        all_years_present = set(category_data["year"]) == set(YEARS)
        losses_complete = all_years_present and category_data["reported_loss_usd"].notna().all()
        counts_complete = all_years_present and category_data["reported_count"].notna().all()

        observed_counts = category_data[category_data["reported_count"].notna()]
        units = observed_counts["count_unit"].dropna()
        same_count_unit = units.nunique() == 1
        first = category_data.iloc[0]
        last = category_data.iloc[-1]

        loss_cagr = np.nan
        if losses_complete and first["reported_loss_usd"] > 0:
            loss_ratio = last["reported_loss_usd"] / first["reported_loss_usd"]
            loss_cagr = (loss_ratio ** (1 / number_of_intervals) - 1) * 100

        count_cagr = np.nan
        if counts_complete and same_count_unit and first["reported_count"] > 0:
            count_ratio = last["reported_count"] / first["reported_count"]
            count_cagr = (count_ratio ** (1 / number_of_intervals) - 1) * 100

        labels = category_data.get("source_category", category_data["category"]).dropna()
        loss_years = category_data.loc[category_data["reported_loss_usd"].notna(), "year"]
        count_years = category_data.loc[category_data["reported_count"].notna(), "year"]

        rows.append({
            "category": category,
            "observed_years": len(category_data),
            "complete_numeric_panel": losses_complete and counts_complete,
            "consistent_count_unit": same_count_unit,
            "first_year": first["year"],
            "last_year": last["year"],
            "complete_loss_panel": losses_complete,
            "complete_count_panel": counts_complete,
            "count_units": " | ".join(sorted(set(units.astype(str)))),
            "source_label_variants": " | ".join(sorted(set(labels.astype(str)))),
            "loss_years": " | ".join(map(str, loss_years)),
            "count_years": " | ".join(map(str, count_years)),
            "first_loss_usd": first["reported_loss_usd"],
            "last_loss_usd": last["reported_loss_usd"],
            "nominal_loss_cagr_percent": loss_cagr,
            "count_cagr_percent": count_cagr,
        })

    return pd.DataFrame(rows)


# STEP 4: Group latest-year categories by reporting volume and financial severity.
def cluster_categories(latest):
    enough_count = latest["reported_count"] > 0
    loss_available = latest["reported_loss_usd"].notna()
    eligible = latest[enough_count & loss_available].copy()

    if len(eligible) < 10:
        raise ValueError("Need at least 10 crime categories for exploratory clustering")
    if eligible["count_unit"].nunique() != 1:
        raise ValueError("Latest-year categories have incompatible count units")

    # Two features. Total loss is not added because count × severity already gives loss.
    raw_features = eligible[["reported_count", "loss_per_reported_count_usd"]].to_numpy(float)
    log_features = np.log1p(raw_features)
    scaled_features = StandardScaler().fit_transform(log_features)

    unique_points = len(np.unique(scaled_features, axis=0))
    largest_k = min(8, len(eligible) - 1, unique_points - 1)
    if largest_k < 2:
        raise ValueError("Insufficient distinct observations for silhouette comparison")

    score_rows = []
    saved_models = {}

    for k in range(2, largest_k + 1):
        silhouette_scores = []
        seed_labels = []
        smallest_groups = []

        # Repeat with five fixed seeds to check whether the result is stable.
        for seed in SEEDS:
            model = KMeans(n_clusters=k, n_init=20, random_state=seed)
            # This only limits CPU threads; it does not change the math.
            with threadpool_limits(limits=1):
                model.fit(scaled_features)
            labels = model.labels_

            if len(np.unique(labels)) != k:
                continue

            silhouette_scores.append(silhouette_score(scaled_features, labels))
            seed_labels.append(labels)
            smallest_groups.append(int(np.bincount(labels).min()))
            if seed == 42:
                saved_models[k] = model

        if not silhouette_scores:
            continue

        agreement_scores = []
        for labels in seed_labels:
            agreement_scores.append(adjusted_rand_score(seed_labels[0], labels))

        score_rows.append({
            "k": k,
            "mean_silhouette": float(np.mean(silhouette_scores)),
            "std_silhouette": float(np.std(silhouette_scores)),
            "minimum_cluster_size_across_seeds": min(smallest_groups),
            "mean_ari_against_first_seed": float(np.mean(agreement_scores)),
        })

    if not score_rows:
        raise ValueError("No valid silhouette candidates")

    scores = pd.DataFrame(score_rows).sort_values("k")
    # Higher silhouette is better. Break an exact tie in favor of fewer clusters.
    ordered_scores = scores.sort_values(["mean_silhouette", "k"], ascending=[False, True])
    winning_row = ordered_scores.iloc[0]
    best_k = int(winning_row["k"])
    labels = saved_models[best_k].labels_

    # Give clusters reproducible display labels, ordered by median severity.
    cluster_medians = []
    for old_label in sorted(set(labels)):
        median = np.median(raw_features[labels == old_label, 1])
        cluster_medians.append((median, old_label))
    cluster_medians.sort()

    label_map = {}
    for new_label, pair in enumerate(cluster_medians, start=1):
        old_label = pair[1]
        label_map[old_label] = new_label
    eligible["cluster"] = [label_map[label] for label in labels]

    # Check whether removing the log transform substantially changes assignments.
    unlogged_features = StandardScaler().fit_transform(raw_features)
    alternative_model = KMeans(n_clusters=best_k, n_init=50, random_state=42)
    with threadpool_limits(limits=1):
        alternative_labels = alternative_model.fit_predict(unlogged_features)

    sensitivity = {
        "selected_k": best_k,
        "tested_k_min": 2,
        "tested_k_max": largest_k,
        "selected_mean_silhouette": float(winning_row["mean_silhouette"]),
        "selected_min_cluster_size": int(winning_row["minimum_cluster_size_across_seeds"]),
        "raw_vs_log_adjusted_rand_index": float(adjusted_rand_score(labels, alternative_labels)),
        "features": ["log1p(reported_count)", "log1p(reported_loss_usd / reported_count)"],
        "scaling": "StandardScaler on log1p features",
        "seeds": SEEDS,
        "note": "Highest mean silhouette among tested k; exploratory, not proof of natural crime groups.",
    }

    profile_rows = []
    for cluster_number, group in eligible.groupby("cluster"):
        profile_rows.append({
            "cluster": cluster_number,
            "categories": len(group),
            "median_count": group["reported_count"].median(),
            "median_loss_per_count_usd": group["loss_per_reported_count_usd"].median(),
            "median_total_loss_usd": group["reported_loss_usd"].median(),
        })
    profiles = pd.DataFrame(profile_rows)
    overall_count = eligible["reported_count"].median()
    overall_severity = eligible["loss_per_reported_count_usd"].median()

    volume_labels = []
    severity_labels = []
    category_examples = []
    for row in profiles.itertuples():
        volume_labels.append("higher" if row.median_count >= overall_count else "lower")
        severity_labels.append("higher" if row.median_loss_per_count_usd >= overall_severity else "lower")
        example_names = eligible.loc[eligible["cluster"] == row.cluster, "category"].head(5)
        category_examples.append("; ".join(example_names))

    profiles["volume_profile"] = volume_labels
    profiles["severity_profile"] = severity_labels
    profiles["category_examples"] = category_examples
    return eligible, scores, profiles, sensitivity


# STEP 5: Draw graphs, with units written on every axis.
def plot_outputs(data, latest, clustered, scores, folder, selected_k):
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
    def save(fig, name):
        fig.tight_layout()
        fig.savefig(folder / (name + '.png'), dpi=180, bbox_inches='tight')
        fig.savefig(folder / (name + '.svg'), bbox_inches='tight')
        plt.close(fig)
    for ascending, name, title in [(False, '01_highest_reported_losses', '10 highest reported financial-loss categories'),
                                    (True, '02_lowest_reported_losses', '10 lowest reported financial-loss categories — not “safest”')]:
        values = latest.dropna(subset=['reported_loss_usd']).sort_values(['reported_loss_usd', 'category'], ascending=[ascending, True]).head(10)
        fig, ax = plt.subplots(figsize=(11, 6))
        ax.barh(values['category'], values['reported_loss_usd'] / 1e6, color='#276e9e' if ascending else '#ba573b')
        ax.invert_yaxis()
        ax.set_xlabel('Reported losses (USD millions; nominal, not inflation adjusted)')
        ax.set_title(f'{int(latest.year.iloc[0])}: {title}', loc='left', fontweight='bold')
        ax.set_xlim(left=0)
        ax.grid(axis='x', alpha=.15)
        save(fig, name)
    panels = category_trends(data)
    full = panels.loc[panels['complete_loss_panel'], 'category']
    names = latest[latest['category'].isin(full)].nlargest(5, 'reported_loss_usd')['category'].tolist()
    if not names:
        raise ValueError('No complete five-year LOSS series after label normalization. '
                         'Review panel_audit.csv for missing years/values; no data were filled or invented.')
    fig, ax = plt.subplots(figsize=(11, 6))
    for name in names:
        group = data[data['category'] == name].sort_values('year')
        ax.plot(group['year'], group['reported_loss_usd'] / 1e9, marker='o', label=name)
    ax.set_xticks(YEARS)
    ax.set_xlabel('Report year')
    ax.set_ylabel('Reported losses (USD billions; nominal)')
    ax.set_ylim(bottom=0)
    ax.set_title('Five-year loss trends: five largest comparable categories', loc='left')
    ax.legend(fontsize=8)
    ax.grid(alpha=.15)
    save(fig, '03_loss_trends')
    fig, ax = plt.subplots(figsize=(11, 6))
    # Count headings change from victims to complaints. Plot only the latest
    # uninterrupted unit block instead of joining unlike denominators.
    source_unit = clustered['count_unit'].iloc[0]
    count_data = data[data['count_unit'] == source_unit]
    count_years = sorted(count_data['year'].unique())
    comparable = []
    for name, group in count_data.groupby('category'):
        if set(group['year']) == set(count_years) and group['reported_count'].notna().all():
            comparable.append(name)
    count_names = latest[latest['category'].isin(comparable)].nlargest(5, 'reported_count')['category'].tolist()
    for name in count_names:
        group = count_data[count_data['category'] == name].sort_values('year')
        ax.plot(group['year'], group['reported_count'] / 1000, marker='o', label=name)
    unit = source_unit.replace('_', ' ')
    ax.set_xticks(count_years)
    ax.set_xlabel('Report year; earlier victim-count years excluded')
    ax.set_ylabel(f'{unit.capitalize()} (thousands)')
    ax.set_ylim(bottom=0)
    ax.set_title('Frequency trends within the latest consistent source count unit', loc='left')
    if count_names:
        ax.legend(fontsize=8)
    ax.grid(alpha=.15)
    save(fig, '04_frequency_trends')
    values = latest.dropna(subset=['loss_per_reported_count_usd']).nlargest(10, 'loss_per_reported_count_usd')
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.barh(values['category'], values['loss_per_reported_count_usd'], color='#6b5a9a')
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f'${x:,.0f}'))
    ax.set_xlabel(f'Reported loss divided by {unit} (USD per source-table count)')
    ax.set_title('Highest reported loss per count — not the median victim loss', loc='left')
    save(fig, '05_loss_per_count')
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.errorbar(scores['k'], scores['mean_silhouette'], yerr=scores['std_silhouette'], marker='o', capsize=4)
    ax.axvline(selected_k, color='#ba573b', linestyle='--', label=f'Highest tested mean: k={selected_k}')
    ax.set_xticks(scores['k'])
    ax.set_ylim(-1, 1)
    ax.set_xlabel('Number of clusters (k)')
    ax.set_ylabel('Mean silhouette score (−1 to 1); error bars = seed SD')
    ax.set_title('Silhouette selection on standardized log features')
    ax.legend()
    save(fig, '06_silhouette')
    fig, ax = plt.subplots(figsize=(11, 6))
    for label, group in clustered.groupby('cluster'):
        ax.scatter(group['reported_count'], group['loss_per_reported_count_usd'], s=65, label=f'Cluster {label}')
    for _, row in clustered.nlargest(4, 'reported_loss_usd').iterrows():
        ax.annotate(row['category'], (row['reported_count'], row['loss_per_reported_count_usd']),
                    xytext=(4, 4), textcoords='offset points', fontsize=8)
    ax.set_xscale('log')
    positive_losses = clustered['loss_per_reported_count_usd'].gt(0).all()
    if positive_losses:
        ax.set_yscale('log')
        ax.set_ylim(clustered['loss_per_reported_count_usd'].min() * .7,
                    clustered['loss_per_reported_count_usd'].max() * 2.5)
    else:
        ax.set_yscale('symlog', linthresh=1)
        ax.set_ylim(0, clustered['loss_per_reported_count_usd'].max() * 2.5)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f'{x:,.0f}'))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, pos: f'${x:,.0f}'))
    ax.set_xlabel(f'{unit.capitalize()} (log scale)')
    severity_scale = 'log scale' if positive_losses else 'symlog; linear from $0 to $1'
    ax.set_ylabel(f'Reported USD loss per source count ({severity_scale})')
    ax.set_title('Category profiles: volume versus financial severity')
    ax.legend()
    ax.grid(alpha=.15)
    save(fig, '07_clusters')


def write_report(folder, data, latest, trends, profiles, sensitivity, source_method):
    top = latest.nlargest(10, 'reported_loss_usd')
    bottom = latest.nsmallest(10, 'reported_loss_usd')
    def number(value, money=False):
        if pd.isna(value):
            return "Not available"
        if money:
            return f"${value:,.2f}"
        return f"{value:,.0f}"

    def table(frame):
        lines = []
        for row in frame.itertuples():
            lines.append(
                f"| {row.category} | {number(row.reported_count)} | "
                f"{number(row.reported_loss_usd, True)} | "
                f"{number(row.loss_per_reported_count_usd, True)} |"
            )
        return "\n".join(lines)

    full = trends[trends["complete_loss_panel"]]
    leaders = full.sort_values("nominal_loss_cagr_percent", ascending=False).head(5)
    growth_lines = []
    for row in leaders.itertuples():
        if pd.notna(row.nominal_loss_cagr_percent):
            growth_lines.append(f"- **{row.category}:** nominal loss CAGR {row.nominal_loss_cagr_percent:.1f}%.")
    growth_text = "\n".join(growth_lines)

    profile_lines = []
    for row in profiles.itertuples():
        profile_lines.append(
            f"| {row.cluster} | {row.categories} | {row.median_count:,.1f} | "
            f"${row.median_loss_per_count_usd:,.2f} | {row.volume_profile} volume / "
            f"{row.severity_profile} severity | {row.category_examples} |"
        )
    profile_table = "\n".join(profile_lines)
    warnings = []
    if sensitivity['selected_min_cluster_size'] < 2:
        warnings.append('The highest-scoring k produces a singleton in at least one seed. Inspect this before treating the grouping as meaningful.')
    if sensitivity['selected_mean_silhouette'] < .25:
        warnings.append('Silhouette separation is weak under a common heuristic; do not force a story from the clusters.')
    if sensitivity['raw_vs_log_adjusted_rand_index'] < .5:
        warnings.append('Cluster assignments change materially without the log transform. Feature choices matter.')
    warning_lines = []
    for warning in warnings:
        warning_lines.append("- " + warning)
    if not warning_lines:
        warning_lines.append("- No configured diagnostic warning triggered; human interpretation is still required.")
    warning_text = "\n".join(warning_lines)

    report = f'''# IC3: reported crime frequency, financial severity, and category profiles

## Scope and provenance

Years: {YEARS[0]}–{YEARS[-1]}; latest cross-section: {YEARS[-1]}.
Source method: {source_method}. Each observation retains source URL, PDF page,
source-table line, and report checksum. Category names are preserved except
explicit formatting aliases. This is **IC3 crime-category data**, not a complete
measure of fraud, all victims, S&P 500 losses, or the criminal economy.

Technology descriptors are saved separately in `descriptors.csv` and excluded
from crime-type rankings and k-means. No category totals are presented as the IC3 overall total: categories/tags may
not be additive. Missing values are not zero. The program stops on missing years,
conflicting extraction, inadequate table coverage, or incompatible clustering units.

## Top and bottom 10 — an explicit definition

“Worst” here means **highest reported nominal financial losses** in the latest
year. “Best” is replaced with **lowest reported financial losses**. Low reported
loss does not establish low prevalence, low nonfinancial harm, or safety.
Reporting/detection differences can affect both rankings. These are descriptive
ranks, not significance tests or proof that a category is intrinsically riskier.

### Highest reported losses

| Category | Source count | Reported loss, USD | Loss per source count, USD |
|---|---:|---:|---:|
{table(top)}

### Lowest reported losses

| Category | Source count | Reported loss, USD | Loss per source count, USD |
|---|---:|---:|---:|
{table(bottom)}

![Highest losses](01_highest_reported_losses.png)
![Lowest losses](02_lowest_reported_losses.png)

## Why a category ranks high: frequency versus severity

Loss = count × (loss/count). A large total can result from many reports, high
financial loss per reported count, or both. The average ratio is **not the median
loss** and is not the mean among only people who reported losing money. Preserve
whether the source denominator says victims or complaints; they are not interchangeable.

For consecutive, comparable category-years, `metrics.csv` separates the change
in losses into a count contribution and severity contribution using symmetric
averages. Their sum equals the observed dollar change. This is an arithmetic
explanation, **not evidence of a cause**. No growth is calculated from a zero base
or across a missing year. CAGR uses the four intervals between five annual observations.

{growth_text}

All dollar trends are **nominal**, not inflation adjusted. A future real-dollar
analysis must use a documented price index and base year. Name matching alone
does not prove category definitions remained constant; review report footnotes.

![Loss trends](03_loss_trends.png)
![Count trends](04_frequency_trends.png)
![Loss severity](05_loss_per_count.png)

## K-means and the best tested k

Clustering uses latest-year **categories**, not just five annual observations.
Features: log1p(source count) and log1p(loss/source count), then StandardScaler.
Total loss is not added as a third feature because it is determined by those two.
K-means uses 20 initializations for each of five seeds. The selected k is
**{sensitivity['selected_k']}**, with mean silhouette **{sensitivity['selected_mean_silhouette']:.3f}**,
the highest among tested k={sensitivity['tested_k_min']}–{sensitivity['tested_k_max']}.
This is not proof of a globally optimal k or natural crime families. Cluster IDs
are display labels, not an ordering from best to worst.
Silhouette cannot evaluate k=1, so the best of k=2–8 does not establish that
separate groups exist. Weak separation or instability can argue against using
clusters as a substantive conclusion.

Raw-versus-log adjusted Rand index: {sensitivity['raw_vs_log_adjusted_rand_index']:.3f}.
Seed diagnostics and group sizes are in `silhouette_scores.csv`; real-unit
medians are in `cluster_profiles.csv`. These do not establish causal mechanisms.

| Cluster | Categories | Median source count | Median USD loss/count | Relative profile | Example categories |
|---|---:|---:|---:|---|---|
{profile_table}

Higher/lower means relative to the latest-year median category, not absolute risk.
For high-volume profiles, scalable verification and reporting processes may be
worth testing. For high-financial-severity profiles, independent checks and dual
authorization for high-value transfers may be priorities. These are proposals,
not measured effects. Low monetary profiles can still involve severe nonfinancial harm.

{warning_text}

![Silhouette scores](06_silhouette.png)
![Cluster profiles](07_clusters.png)

## What this matters for in the real world

A high-volume/lower-loss profile suggests scalable verification and reporting
controls; a lower-volume/high-severity profile suggests strong checks before
large transfers. These are proposed operational interpretations, not findings
that a particular intervention will work. Use category mechanisms and verified
case evidence before choosing a control.

- **Business email compromise:** payment-instruction deception can divert business
  funds. Proposed controls include independent callbacks using known contact
  details and dual approval for changed payment instructions. Evaluate the share
  of verified changes, attempted/confirmed diversion, and response time—not fewer
  complaints as the sole success metric.
- **Investment fraud:** high claimed returns and deceptive investment arrangements
  can cause large individual losses. Independent registration checks and review
  of transfer requests are possible interventions. Evaluate verified prevented
  losses, false positives, and access/customer costs in a pilot.
- **High-volume impersonation/phishing:** strong authentication and easy reporting
  can address many attempts. More reports after a reporting improvement can mean
  better detection, not worsening harm.

An external corporate example is [Coinbase's May 2025 SEC disclosure](https://www.sec.gov/Archives/edgar/data/1679788/000167978825000094/coin-20250514.htm),
which preliminarily estimated $180–$400 million of remediation and voluntary
customer reimbursements after an incident. This is **not an IC3 observation** and
is not assigned to an IC3 crime category here. It illustrates costs beyond money
stolen and the distinction between an estimate, reimbursement, and realized loss.

The public can face direct losses, business disruption, and costs of prevention
and response. This dataset does not measure S&P 500 returns, market-wide valuation
changes, or causal effects on markets. Those would require dated events and
separate financial-market data. Reported losses are not criminal revenue.

## Proposed solution and how to test it

Use the volume/severity profile to choose a narrow, measurable control pilot.
Define the intervention and a comparison group; track realized loss per transaction
or another matched exposure denominator, verification compliance, detection,
false positives, and recovery time. Check for displacement into other methods.
Two corporate illustrations show why reported crime losses are not all business
costs. Coinbase's [May 2025 SEC filing](https://www.sec.gov/Archives/edgar/data/1679788/000167978825000094/coin-20250514.htm)
disclosed a preliminary $180–$400 million remediation/customer-reimbursement
estimate. Fifth Third's [July 2024 SEC filing](https://www.sec.gov/Archives/edgar/data/35527/000003552724000186/fitb-20240709.htm)
disclosed separate $15 million and $5 million civil penalties in consumer-financial
matters, without the specified admissions. Those are different accounting/legal
measures, not observations added to IC3 totals or proof of BEC specifically.
They illustrate possible operational, legal and customer impacts; this dataset
does not estimate their effect on stock prices or market returns.

This study can prioritize that pilot, but cannot claim it reduces fraud before
the intervention is evaluated. Clustering itself is not a fraud-prevention solution.

## Presentation plan

1. Define reported count, reported loss, loss/count, source population, and missingness.
2. Show five-year trends and the frequency/severity decomposition.
3. Show highest and lowest financial-loss categories with reporting limitations.
4. Explain feature scaling, show silhouette scores, then describe the cluster profiles.
5. Connect one verified mechanism/example to a testable prevention proposal.
6. State what the data cannot establish. Do not claim the “second-largest revenue” ranking.

## Reproducibility

`normalized_data.csv` includes source evidence; `metrics.csv` includes calculations;
`category_trends.csv`, rankings, cluster assignments, seed diagnostics, sensitivity,
and excluded rows accompany this report. Graphs have PNG and SVG copies.
State tables, metrics, rankings and three additional graphs are in `states/`.
`research_data.json` combines categories, descriptors, states, calculated metrics,
clustering diagnostics, and limitations. State and category margins cannot reveal
state-by-crime patterns. State totals are not population risk rates.
If supplied with an OpenAI key, the program also saves `AI_ANALYSIS_DRAFT.md`;
that optional interpretation requires human review and does not compute the math. For full definitions and caveats, read the original linked
IC3 annual report pages and notes before using these findings for a grade.
'''
    (folder / 'ANALYSIS.md').write_text(report, encoding='utf-8')


def save_audit_tables(data, trends, folder):
    trends.to_csv(folder / "panel_audit.csv", index=False)
    rows = []
    for year, group in data.groupby("year"):
        units = sorted(set(group["count_unit"].dropna().astype(str)))
        rows.append({
            "year": year,
            "category_rows": len(group),
            "rows_with_count": int(group["reported_count"].notna().sum()),
            "rows_with_loss": int(group["reported_loss_usd"].notna().sum()),
            "count_units": " | ".join(units),
        })
    pd.DataFrame(rows).to_csv(folder / "source_year_audit.csv", index=False)


def save_results(data, trends, latest, clustered, scores, profiles, method, folder):
    # These are the same tables used by the graphs and report.
    data.to_csv(folder / "metrics.csv", index=False)
    trends.to_csv(folder / "category_trends.csv", index=False)
    latest.nlargest(10, "reported_loss_usd").to_csv(folder / "highest_10_reported_losses.csv", index=False)
    latest.nsmallest(10, "reported_loss_usd").to_csv(folder / "lowest_10_reported_losses.csv", index=False)
    latest.nlargest(10, "loss_per_reported_count_usd").to_csv(folder / "highest_10_loss_per_count.csv", index=False)
    clustered.to_csv(folder / "cluster_assignments.csv", index=False)
    scores.to_csv(folder / "silhouette_scores.csv", index=False)
    profiles.to_csv(folder / "cluster_profiles.csv", index=False)

    excluded = latest[~latest["category"].isin(clustered["category"])]
    excluded.to_csv(folder / "excluded_from_clustering.csv", index=False)
    (folder / "method.json").write_text(json.dumps(method, indent=2) + "\n")


def main():
    folder = ROOT / "ic3_results" / datetime.now().strftime("%Y-%m-%d_%H%M%S")
    folder.mkdir(parents=True, exist_ok=False)

    try:
        # 1. Read the five reports and check the source data.
        print("Step 1 of 6: Read and check the IC3 data.")
        data, states, source_method = load(ROOT / "ic3" / "input")
        descriptors = pd.DataFrame()
        # Technology descriptors overlap crime types; never rank or cluster together.
        if "record_type" in data:
            descriptors = data[data["record_type"] == "descriptor"].copy()
            descriptors.to_csv(folder / "descriptors.csv", index=False)
            data = data[data["record_type"] == "crime_type"].copy()
        data.to_csv(folder / "normalized_data.csv", index=False)

        # 2. Calculate yearly changes, loss per count, and five-year growth.
        print("Step 2 of 6: Calculate trends and check which years are comparable.")
        data = add_metrics(data)
        trends = category_trends(data)
        save_audit_tables(data, trends, folder)
        print("Complete five-year loss series:", int(trends["complete_loss_panel"].sum()))

        # 3. Select the latest year for rankings and clustering.
        print("Step 3 of 6: Compare the latest year's crime categories.")
        latest = data[data["year"] == YEARS[-1]].copy()
        if latest["reported_loss_usd"].notna().sum() < 20:
            raise ValueError("Need at least 20 observed loss categories for distinct top/bottom 10 rankings")

        # 4. Test several k values and select the highest mean silhouette.
        print("Step 4 of 6: Test k-means and compare silhouette scores.")
        clustered, scores, profiles, method = cluster_categories(latest)
        print(scores[["k", "mean_silhouette"]].to_string(index=False))
        print("Best tested k:", method["selected_k"])

        # 5. Save the calculation tables and draw the graphs.
        print("Step 5 of 6: Save tables and draw graphs.")
        save_results(data, trends, latest, clustered, scores, profiles, method, folder)
        plot_outputs(data, latest, clustered, scores, folder, method["selected_k"])
        save_state_outputs(states, folder / "states")
        bundle = save_research_json(folder, data, descriptors, states, trends, profiles, method)

        # 6. Explain the results and their limitations.
        print("Step 6 of 6: Write the analysis report.")
        write_report(folder, data, latest, trends, profiles, method, source_method)
        analyze_with_openai(bundle, folder)
        print("Read:", folder / "ANALYSIS.md")
        print("Combined data:", folder / "research_data.json")
        return 0

    except Exception as error:
        message = (
            "# Analysis not completed\n\n"
            + type(error).__name__ + ": " + str(error) + "\n\n"
            + "No completed research findings or best-k conclusion are available. "
            + "Do not interpret partial output as zero crime or complete data. "
            + "If network access is blocked, enable www.ic3.gov and ic3.gov. "
            + "If data checks fail, review normalized_data.csv, panel_audit.csv, "
            + "and the original report tables. Missing values are not filled in.\n"
        )
        (folder / "RUN_STATUS.md").write_text(message, encoding="utf-8")
        print("Analysis stopped:", error)
        print("Status:", folder / "RUN_STATUS.md")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
