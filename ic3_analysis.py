"""IC3 crime-category research. Run without arguments or API keys."""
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

ROOT = Path(__file__).resolve().parent
SEEDS = [11, 23, 42, 67, 101]


def add_metrics(frame):
    data = frame.copy().sort_values(['category', 'year'])
    data['loss_per_reported_count_usd'] = data['reported_loss_usd'].div(data['reported_count'].where(data['reported_count'] > 0))
    data['loss_yoy_percent'] = np.nan
    data['count_yoy_percent'] = np.nan
    data['count_effect_usd'] = np.nan
    data['severity_effect_usd'] = np.nan
    for category, group in data.groupby('category'):
        previous = None
        for index, row in group.iterrows():
            if previous is not None and row['year'] == previous['year'] + 1:
                old_loss, old_count = previous['reported_loss_usd'], previous['reported_count']
                if pd.notna(old_loss) and old_loss > 0 and pd.notna(row['reported_loss_usd']):
                    data.loc[index, 'loss_yoy_percent'] = 100 * (row['reported_loss_usd'] / old_loss - 1)
                same_unit = row['count_unit'] == previous['count_unit']
                if same_unit and pd.notna(old_count) and old_count > 0 and pd.notna(row['reported_count']):
                    data.loc[index, 'count_yoy_percent'] = 100 * (row['reported_count'] / old_count - 1)
                old_severity = previous['loss_per_reported_count_usd']
                severity = row['loss_per_reported_count_usd']
                if same_unit and pd.notna(old_severity) and pd.notna(severity):
                    count = row['reported_count']
                    data.loc[index, 'count_effect_usd'] = (count - old_count) * (severity + old_severity) / 2
                    data.loc[index, 'severity_effect_usd'] = (severity - old_severity) * (count + old_count) / 2
            previous = row
    return data


def category_trends(data):
    rows = []
    for category, group in data.groupby('category'):
        group = group.sort_values('year')
        all_years = set(group['year']) == set(YEARS)
        loss_full = all_years and group['reported_loss_usd'].notna().all()
        count_full = all_years and group['reported_count'].notna().all()
        full = loss_full and count_full
        units = group.loc[group['reported_count'].notna(), 'count_unit'].dropna()
        same_unit = units.nunique() == 1
        first, last = group.iloc[0], group.iloc[-1]
        loss_cagr = (100 * ((last['reported_loss_usd'] / first['reported_loss_usd']) ** (1 / (YEARS[-1] - YEARS[0])) - 1)
                     if loss_full and first['reported_loss_usd'] > 0 else np.nan)
        count_cagr = (100 * ((last['reported_count'] / first['reported_count']) ** (1 / (YEARS[-1] - YEARS[0])) - 1)
                      if count_full and same_unit and first['reported_count'] > 0 else np.nan)
        rows.append({'category': category, 'observed_years': len(group), 'complete_numeric_panel': full,
                     'consistent_count_unit': same_unit, 'first_year': first['year'], 'last_year': last['year'],
                     'complete_loss_panel': loss_full, 'complete_count_panel': count_full,
                     'count_units': ' | '.join(sorted(set(units.astype(str)))),
                     'source_label_variants': ' | '.join(sorted(set(group.get('source_category', group['category']).dropna().astype(str)))),
                     'loss_years': ' | '.join(map(str, group.loc[group['reported_loss_usd'].notna(), 'year'])),
                     'count_years': ' | '.join(map(str, group.loc[group['reported_count'].notna(), 'year'])),
                     'first_loss_usd': first['reported_loss_usd'], 'last_loss_usd': last['reported_loss_usd'],
                     'nominal_loss_cagr_percent': loss_cagr, 'count_cagr_percent': count_cagr})
    return pd.DataFrame(rows)


@threadpool_limits.wrap(limits=1)
def cluster_categories(latest):
    eligible = latest.loc[(latest['reported_count'] > 0) & latest['reported_loss_usd'].notna()].copy()
    if len(eligible) < 10:
        raise ValueError('Need at least 10 category observations for exploratory clustering, not five annual totals.')
    if eligible['count_unit'].nunique() != 1:
        raise ValueError('Latest-year categories have incompatible count units')
    raw = eligible[['reported_count', 'loss_per_reported_count_usd']].to_numpy(float)
    transformed = StandardScaler().fit_transform(np.log1p(raw))
    unique = len(np.unique(transformed, axis=0))
    max_k = min(8, len(eligible) - 1, unique - 1)
    if max_k < 2:
        raise ValueError('Insufficient distinct observations for silhouette comparison')
    scores = []
    fitted = {}
    for k in range(2, max_k + 1):
        samples, labels_by_seed, minimum_sizes = [], [], []
        for seed in SEEDS:
            model = KMeans(n_clusters=k, n_init=20, random_state=seed).fit(transformed)
            labels = model.labels_
            if len(np.unique(labels)) != k:
                continue
            samples.append(silhouette_score(transformed, labels))
            labels_by_seed.append(labels)
            minimum_sizes.append(int(np.bincount(labels).min()))
            if seed == 42:
                fitted[k] = model
        if samples:
            scores.append({'k': k, 'mean_silhouette': float(np.mean(samples)),
                           'std_silhouette': float(np.std(samples)),
                           'minimum_cluster_size_across_seeds': min(minimum_sizes),
                           'mean_ari_against_first_seed': float(np.mean([adjusted_rand_score(labels_by_seed[0], x)
                                                                        for x in labels_by_seed]))})
    if not scores:
        raise ValueError('No valid silhouette candidates')
    scores = pd.DataFrame(scores).sort_values('k')
    winner = scores.sort_values(['mean_silhouette', 'k'], ascending=[False, True]).iloc[0]
    best_k = int(winner['k'])
    labels = fitted[best_k].labels_
    # Relabel by median severity so labels are stable for display, not risk grades.
    mapping = {old: new + 1 for new, old in enumerate(sorted(set(labels), key=lambda x: np.median(raw[labels == x, 1])))}
    eligible['cluster'] = [mapping[x] for x in labels]
    alternative = KMeans(n_clusters=best_k, n_init=50, random_state=42).fit_predict(StandardScaler().fit_transform(raw))
    sensitivity = {'selected_k': best_k, 'tested_k_min': 2, 'tested_k_max': max_k,
                   'selected_mean_silhouette': float(winner['mean_silhouette']),
                   'selected_min_cluster_size': int(winner['minimum_cluster_size_across_seeds']),
                   'raw_vs_log_adjusted_rand_index': float(adjusted_rand_score(labels, alternative)),
                   'features': ['log1p(reported_count)', 'log1p(reported_loss_usd / reported_count)'],
                   'scaling': 'StandardScaler on log1p features', 'seeds': SEEDS,
                   'note': 'Highest mean silhouette among tested k; exploratory, not proof of natural crime groups.'}
    profiles = eligible.groupby('cluster').agg(categories=('category', 'size'),
        median_count=('reported_count', 'median'), median_loss_per_count_usd=('loss_per_reported_count_usd', 'median'),
        median_total_loss_usd=('reported_loss_usd', 'median')).reset_index()
    volume_median = eligible['reported_count'].median()
    severity_median = eligible['loss_per_reported_count_usd'].median()
    profiles['volume_profile'] = np.where(profiles['median_count'] >= volume_median, 'higher', 'lower')
    profiles['severity_profile'] = np.where(profiles['median_loss_per_count_usd'] >= severity_median, 'higher', 'lower')
    profiles['category_examples'] = ['; '.join(eligible.loc[eligible.cluster == label, 'category'].head(5))
                                    for label in profiles['cluster']]
    return eligible, scores, profiles, sensitivity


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
        ax.invert_yaxis(); ax.set_xlabel('Reported losses (USD millions; nominal, not inflation adjusted)')
        ax.set_title(f'{int(latest.year.iloc[0])}: {title}', loc='left', fontweight='bold')
        ax.set_xlim(left=0); ax.grid(axis='x', alpha=.15)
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
    ax.set_xticks(YEARS); ax.set_xlabel('Report year'); ax.set_ylabel('Reported losses (USD billions; nominal)')
    ax.set_ylim(bottom=0); ax.set_title('Five-year loss trends: five largest comparable categories', loc='left')
    ax.legend(fontsize=8); ax.grid(alpha=.15); save(fig, '03_loss_trends')
    fig, ax = plt.subplots(figsize=(11, 6))
    count_panel = panels.loc[panels['complete_count_panel'] & panels['consistent_count_unit'], 'category']
    source_unit = clustered['count_unit'].iloc[0]
    count_names = latest[latest['category'].isin(count_panel) & (latest['count_unit'] == source_unit)].nlargest(5, 'reported_count')['category'].tolist()
    for name in count_names:
        group = data[data['category'] == name].sort_values('year')
        ax.plot(group['year'], group['reported_count'] / 1000, marker='o', label=name)
    unit = clustered['count_unit'].iloc[0].replace('_', ' ')
    ax.set_xticks(YEARS); ax.set_xlabel('Report year'); ax.set_ylabel(f'{unit.capitalize()} (thousands)')
    ax.set_ylim(bottom=0); ax.set_title('Frequency trends: complete series with consistent source count units', loc='left')
    if count_names:
        ax.legend(fontsize=8)
    else:
        ax.text(.5, .5, 'No comparable five-year count series.\nSource count units or coverage changed.\nLoss trends are analyzed separately.',
                ha='center', va='center', transform=ax.transAxes)
    ax.grid(alpha=.15); save(fig, '04_frequency_trends')
    values = latest.dropna(subset=['loss_per_reported_count_usd']).nlargest(10, 'loss_per_reported_count_usd')
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.barh(values['category'], values['loss_per_reported_count_usd'], color='#6b5a9a'); ax.invert_yaxis()
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f'${x:,.0f}'))
    ax.set_xlabel(f'Reported loss divided by {unit} (USD per source-table count)')
    ax.set_title('Highest reported loss per count — not the median victim loss', loc='left')
    save(fig, '05_loss_per_count')
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.errorbar(scores['k'], scores['mean_silhouette'], yerr=scores['std_silhouette'], marker='o', capsize=4)
    ax.axvline(selected_k, color='#ba573b', linestyle='--', label=f'Highest tested mean: k={selected_k}')
    ax.set_xticks(scores['k']); ax.set_ylim(-1, 1); ax.set_xlabel('Number of clusters (k)')
    ax.set_ylabel('Mean silhouette score (−1 to 1); error bars = seed SD')
    ax.set_title('Silhouette selection on standardized log features'); ax.legend()
    save(fig, '06_silhouette')
    fig, ax = plt.subplots(figsize=(11, 6))
    for label, group in clustered.groupby('cluster'):
        ax.scatter(group['reported_count'], group['loss_per_reported_count_usd'], s=65, label=f'Cluster {label}')
    for _, row in clustered.nlargest(8, 'reported_loss_usd').iterrows():
        ax.annotate(row['category'], (row['reported_count'], row['loss_per_reported_count_usd']),
                    xytext=(4, 4), textcoords='offset points', fontsize=8)
    ax.set_xscale('log'); ax.set_yscale('symlog', linthresh=1)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, pos: f'${x:,.0f}'))
    ax.set_xlabel(f'{unit.capitalize()} (log scale)')
    ax.set_ylabel('Reported USD loss per source count (symlog; linear from $0 to $1)')
    ax.set_title('Category profiles: volume versus financial severity'); ax.legend(); ax.grid(alpha=.15)
    save(fig, '07_clusters')


def write_report(folder, data, latest, trends, profiles, sensitivity, source_method):
    top = latest.nlargest(10, 'reported_loss_usd')
    bottom = latest.nsmallest(10, 'reported_loss_usd')
    def table(frame):
        def number(value, money=False):
            if pd.isna(value):
                return 'Not available'
            return f'${value:,.2f}' if money else f'{value:,.0f}'
        return '\n'.join(f'| {r.category} | {number(r.reported_count)} | {number(r.reported_loss_usd, True)} | '
                         f'{number(r.loss_per_reported_count_usd, True)} |' for r in frame.itertuples())
    full = trends[trends['complete_loss_panel']]
    leaders = full.sort_values('nominal_loss_cagr_percent', ascending=False).head(5)
    growth_text = '\n'.join(f'- **{r.category}:** nominal loss CAGR {r.nominal_loss_cagr_percent:.1f}%.'
                             for r in leaders.itertuples() if pd.notna(r.nominal_loss_cagr_percent))
    profile_table = '\n'.join(f'| {r.cluster} | {r.categories} | {r.median_count:,.1f} | '
                              f'${r.median_loss_per_count_usd:,.2f} | {r.volume_profile} volume / '
                              f'{r.severity_profile} severity | {r.category_examples} |'
                              for r in profiles.itertuples())
    warnings = []
    if sensitivity['selected_min_cluster_size'] < 2:
        warnings.append('The highest-scoring k produces a singleton in at least one seed. Inspect this before treating the grouping as meaningful.')
    if sensitivity['selected_mean_silhouette'] < .25:
        warnings.append('Silhouette separation is weak under a common heuristic; do not force a story from the clusters.')
    if sensitivity['raw_vs_log_adjusted_rand_index'] < .5:
        warnings.append('Cluster assignments change materially without the log transform. Feature choices matter.')
    report = f'''# IC3: reported crime frequency, financial severity, and category profiles

## Scope and provenance

Years: {YEARS[0]}–{YEARS[-1]}; latest cross-section: {YEARS[-1]}.
Source method: {source_method}. Each observation retains source URL, PDF page,
source-table line, and report checksum. Category names are preserved except
explicit formatting aliases. This is **IC3 crime-category data**, not a complete
measure of fraud, all victims, S&P 500 losses, or the criminal economy.

No category totals are presented as the IC3 overall total: categories/tags may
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

{chr(10).join('- ' + w for w in warnings) or '- No configured diagnostic warning triggered; human interpretation is still required.'}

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
and excluded rows accompany this report. Graphs have PNG and SVG copies. No LLM
or API key is used. For full definitions and caveats, read the original linked
IC3 annual report pages and notes before using these findings for a grade.
'''
    (folder / 'ANALYSIS.md').write_text(report, encoding='utf-8')


def main():
    folder = ROOT / 'ic3_results' / datetime.now().strftime('%Y-%m-%d_%H%M%S')
    folder.mkdir(parents=True, exist_ok=False)
    print('IC3 research: five complete years, category rankings, trends, k-means, and graphs.')
    print('No API key. Source tables are validated before analysis.')
    try:
        data, method = load(ROOT / 'ic3' / 'input')
        data.to_csv(folder / 'normalized_data.csv', index=False)
        data = add_metrics(data)
        trends = category_trends(data)
        trends.to_csv(folder / 'panel_audit.csv', index=False)
        source_audit = []
        for year, group in data.groupby('year'):
            source_audit.append({'year': year, 'category_rows': len(group),
                                 'rows_with_count': int(group['reported_count'].notna().sum()),
                                 'rows_with_loss': int(group['reported_loss_usd'].notna().sum()),
                                 'count_units': ' | '.join(sorted(set(group['count_unit'].dropna().astype(str))))})
        pd.DataFrame(source_audit).to_csv(folder / 'source_year_audit.csv', index=False)
        print('Complete five-year loss series:', int(trends['complete_loss_panel'].sum()))
        print('Comparable five-year count series:', int((trends['complete_count_panel'] & trends['consistent_count_unit']).sum()))
        latest = data[data['year'] == YEARS[-1]].copy()
        if latest['reported_loss_usd'].notna().sum() < 20:
            raise ValueError('Need at least 20 observed loss categories for distinct top/bottom 10 rankings')
        clustered, scores, profiles, sensitivity = cluster_categories(latest)
        data.to_csv(folder / 'metrics.csv', index=False)
        trends.to_csv(folder / 'category_trends.csv', index=False)
        latest.nlargest(10, 'reported_loss_usd').to_csv(folder / 'highest_10_reported_losses.csv', index=False)
        latest.nsmallest(10, 'reported_loss_usd').to_csv(folder / 'lowest_10_reported_losses.csv', index=False)
        latest.nlargest(10, 'loss_per_reported_count_usd').to_csv(folder / 'highest_10_loss_per_count.csv', index=False)
        clustered.to_csv(folder / 'cluster_assignments.csv', index=False)
        scores.to_csv(folder / 'silhouette_scores.csv', index=False)
        profiles.to_csv(folder / 'cluster_profiles.csv', index=False)
        latest[~latest['category'].isin(clustered['category'])].to_csv(folder / 'excluded_from_clustering.csv', index=False)
        (folder / 'method.json').write_text(json.dumps(sensitivity, indent=2) + '\n')
        plot_outputs(data, latest, clustered, scores, folder, sensitivity['selected_k'])
        write_report(folder, data, latest, trends, profiles, sensitivity, method)
        print('Best tested k:', sensitivity['selected_k'])
        print('Read:', folder / 'ANALYSIS.md')
        return 0
    except Exception as error:
        (folder / 'RUN_STATUS.md').write_text('# Analysis not completed\n\n'
            f'{type(error).__name__}: {error}\n\n'
            'No completed research findings or best-k conclusion are available. Do not '
            'interpret partial output as zero crime or complete data. Enable www.ic3.gov '
            'and ic3.gov if network policy blocks access. Report layout/definition errors '
            'require checking the source tables, not bypassing validation.\n', encoding='utf-8')
        print('Analysis stopped:', error)
        print('Status:', folder / 'RUN_STATUS.md')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
