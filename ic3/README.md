# IC3 crime and financial-loss analysis

A separate program from the EDGAR scanner. Run one file; no arguments or API key.

[Read the six-step program walkthrough](WALKTHROUGH.md). The terminal displays
each step and the k/silhouette comparison so you can follow the decision process.

## Start on Debian

From the repository folder:

```bash
git pull origin main
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-ic3.txt
python ic3_analysis.py
```

If Debian says the venv module is unavailable, install `python3-venv` with your
system package manager first. On Windows use a Python virtual environment and
the same requirements file and script.

## Current status: repaired and run on the five uploaded annual reports

The parser now reads each table column separately, joins wrapped labels and
split digits, pairs every count/loss, and separates overlapping descriptors.
[Corrected results and graphs](../analysis/ic3_2021_2025/README.md) supersede the
original Debian analysis. They cover 135 crime-category observations and ten
separate descriptor observations from the 2021–2025 annual reports.

The 26 latest-year categories were also checked against the independent
three-year comparison tables in the 2025 PDF. Seventeen tests cover source
layouts and calculation behavior. This is verification against the uploaded
report versions; it is not an independent audit of FBI collection/reporting.

Historical labels with changed scopes are not automatically joined. Earlier
victim counts are not stitched to later complaint counts. The loss graph uses
five-year series; the frequency graph uses the consistent 2023–2025 complaint
series. Elder-fraud and cryptocurrency supplements are not added to main totals.

## Source data

The intended window is five complete years: **2021–2025**. The program reads the
official annual PDFs at `https://www.ic3.gov/AnnualReport/Reports/YEAR_IC3Report.pdf`.
It does not silently replace an unavailable year with a partial year. Report URLs
and availability must be verified when network access is enabled.

PDFs are read in memory, not downloaded into a permanent application cache. If
you already downloaded an official report, place `2021_IC3Report.pdf` (and so on)
in `ic3/input/` and the program will use it. Source PDFs are ignored by Git.

The parser seeks current-year crime-type tables, pairs category counts and dollar
losses, and retains the page, source-table line, source URL, and report checksum.
It keeps “reported victims” and “reported complaints” distinct. Missing loss is
missing, not zero. Conflicting entries, missing years, and unreliable extraction
stop the analysis. Tables with fewer than twenty paired categories are rejected.

A manually source-checked `ic3/input/category_data.csv` can replace automatic
extraction. See the schema in `ic3_data.py`. Every number still requires a report
page and source-table line. The program cannot establish truth just because a
user-supplied CSV passes type checks.

## What it calculates

- Reported loss divided by source-table count, with zero denominators undefined.
- Annual percentage changes only for consecutive observed years and positive bases.
- Five-year CAGR using four intervals, with incomplete panels marked unavailable.
- Frequency/severity decomposition: the two contributions sum to the dollar change.
  This is an arithmetic identity, not causal inference.
- Highest/lowest 10 latest-year categories by **reported nominal dollar loss**.
- Highest 10 loss-per-count categories, separately from total-loss rankings.

“Best/worst” is not a safety ranking. Low financial loss can coexist with severe
nonfinancial harm, poor reporting, or few observed cases. Equal values are ties;
alphabetical display order does not establish meaningful differences. Categories
may overlap or change definitions. Do not sum them into an asserted IC3 total.
All dollar values are nominal; inflation-adjusted analysis is not yet included.

## K-means and silhouette

The observations are **latest-year crime categories**, not five annual totals.
Features are log1p(count) and log1p(loss/count), standardized. Total loss is not
included as a redundant third feature. Rows missing required numeric values or
with zero count are excluded and saved in a separate file.

The program tests k=2 through at most 8, with five seeds and 20 initializations
each. Highest mean silhouette selects the **best tested k**; this is not proof of
a universally optimal or naturally true grouping. It reports minimum group size,
seed agreement, and sensitivity to removing the log transform. Singleton groups,
weak separation, and transform sensitivity generate cautions. Cluster numbers
are labels, not grades from safest to most dangerous.

## Graphs and report

Open the newest folder inside `ic3_results/`. It contains:

1. Highest 10 financial losses — USD millions, zero-based bars.
2. Lowest 10 financial losses — USD millions, zero-based bars, separate scale.
3. Five-year loss trends — USD billions, nominal; comparable category panel.
4. Count trends — thousands of the explicitly named source count unit.
5. Loss per count — USD per source-table victim/complaint, not median victim loss.
6. Mean silhouette and seed standard deviation — score scale −1 to 1.
7. Cluster profiles — volume on a log axis, USD per count on a labeled symlog axis.

Each graph has PNG and SVG versions. `ANALYSIS.md` explains definitions, findings,
limitations, why frequency versus severity matters, real corporate illustrations,
and testable prevention proposals. Underlying CSVs, excluded rows, and method
settings accompany the report. If collection or validation fails, the program
writes `RUN_STATUS.md`; partial files are not a completed analysis.

## Real-world interpretation

This is reported crime/loss data—not every actual crime, company fraud spending,
or a direct estimate of stock-market effects. Corporate examples in the report
are explicitly separate from IC3 observations. Category growth can reflect more
activity, better reporting, changed definitions, inflation, or a changed mix of
large losses. Aggregate data cannot identify all these mechanisms.

Proposals such as independent payment verification, stronger account-change
controls, and faster recovery procedures are hypotheses to test—not effects
proven by k-means. Evaluate loss rates against a consistent exposure denominator,
false positives/customer friction, detection and recovery time, and control costs.
No claim about fraud's global revenue ranking is made.

## Tests

```bash
python -m unittest discover -s ic3/tests -v
```

Tests cover provenance parsing, invalid/missing data, units, zero bases,
decomposition arithmetic, clustering, silhouette selection, and all seven graph
outputs using synthetic data in temporary directories. They do not establish
the correctness of an unreviewed live PDF extraction.

## Troubleshooting five-year matching

Capitalization and spacing around slashes are normalized; original labels remain
in the source column. Substantively different category names are not merged.
Dollar-loss series and count series are checked separately. A change from a
victim-count label to a complaint-count label blocks that count comparison, not
an otherwise complete dollar-loss series. A missing count is not a missing loss.
If no consistent count series exists, the count chart explains the gap instead
of joining unlike units. No missing years are filled or interpolated.

`panel_audit.csv` lists each category's observed years, source-label variants,
units, and completeness for losses/counts separately. `source_year_audit.csv`
shows how many count/loss observations were extracted in each year. If there
are still no complete loss series, analysis stops and these files identify the
missing data for review. The rotated-text PDF warning alone does not establish
which values are missing; verify the source pages against normalized_data.csv.
