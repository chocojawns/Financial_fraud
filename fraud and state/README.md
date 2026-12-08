# Fraud and state economies

This is the working folder. Open **fraud and state** in VS Code and use its terminal.
Keep the scripts, JSON, and current project outputs together here.

```text
fraud and state/
    README.md
    iC3Data.py
    iC3Analysis.py
    source_coverage.json     Your collected data; put the existing file here
    analysis.md              Write-up, when we produce it
    presentation             When ready
    graph images             When generated

nonWorkingDirectory/         All previous work; outside the working folder
```

Only README.md and the two Python scripts are committed in this working folder
so far. No empty JSON, presentation, or write-up has been manufactured.

## Run in the VS Code terminal

Install the two required packages once:

```powershell
python -m pip install pandas pypdf
```

If you already collected the data, move your existing `source_coverage.json` into
this folder and run:

```powershell
python iC3Analysis.py
```

To collect again only when needed:

```powershell
python iC3Data.py
```

The data script writes `source_coverage.json` directly into the current working
folder. The analysis script reads that file directly. No path prompt, extra
output folders, cache folder, arguments, or API key. Neither script imports
anything from the archive. A separate AI program is not being added now.

## Current data stage

The supplied `source_coverage.json` now includes **750 state-year loss records**:
50 states for 2011–2025. `state_losses` contains raw nominal USD totals, source
pages, exact table-row text and report checksums. Counts, percentages, per-capita
rates, average-loss tables, offender amounts, age subsets and crypto subsets are
not mixed into these loss values. DC, territories and unknown locations are excluded.
The original `ic3_reports` source inventory is retained separately.

All 250 figures for 2021–2025 match the previously checked state dataset exactly.
Older rows were extracted from the inspected total-victim-loss pages; wrapped
names and the 2012 cent amounts are preserved. These checks establish extraction
coverage, not a census of crime or an unchanged reporting process across years.

**These are overall reported internet-crime losses, not fraud-only or business-only
losses.** The study must use that accurate scope unless a fraud-specific geographic
breakdown is obtained. The earlier Census files were validated, but their actual
population values were not saved by the original coverage audit. No population
division has been applied to the raw loss records.

## Retrieve only the missing GDP

With the supplied JSON in this folder, run:

```powershell
python iC3Data.py
```

It reuses the collected reports and requests annual current-dollar GDP through
five FRED CSV downloads (ten state series per request). No API key is needed.
The original provider is BEA. The fixed NGSP series family uses millions of
current dollars; the collector converts to USD and keeps the source values,
series identifiers, links and checksums. Missing years stay missing. It prints
the years with all 50 state GDP observations.

The cloud could not retrieve live FRED data. The downloader was checked with
mocked CSV responses, including units and missing-year handling. **No real GDP
values or loss/GDP results are included yet.** A successful laptop retrieval and
source-unit check are required before calculating the economic comparison.

Run `python iC3Analysis.py` to inspect the 750 loss records. It prints GDP coverage
but does not yet calculate ratios. Keep the distinction between a reported
loss/GDP scale measure and an effect of fraud on GDP.

## Keep the data on GitHub

The working JSON is no longer ignored. From this working folder, after it exists:

```powershell
git add source_coverage.json
git commit -m "Add collected IC3 source data"
git push origin main
```

## Presentation note

The 2011 report's PDF page 26 spells Oregon **Orgeon**. Our name search detected
49 states even though Oregon's row was present. Preserve the original label and
normalize this spelling explicitly when extracting data; do not assume the value
is missing or zero. The same page's average-loss formula still needs verification
before using it as a total-loss or per-capita measure.

## Old folders on your laptop

GitHub contains one working folder and one archive. Git cannot remove separate
clones or untracked output folders already on your laptop. Keep those intact
until their useful data have been moved; open only this working folder in VS Code.
