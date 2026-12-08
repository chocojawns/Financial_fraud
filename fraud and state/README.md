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

## Current stage

The JSON contains report/source coverage and candidate table text, not a verified
15-year state-loss dataset. The analysis currently loads its `ic3_reports` section
into a DataFrame: one row is an annual report's coverage record. We are checking
what each table measures before adding calculations.

Research direction: reported fraud losses relative to state economic output.
Victim losses, offender data, complaint shares, population rates, and conditional
averages must remain distinct. Overall internet-crime totals cannot automatically
be relabeled fraud-only. A loss/GDP comparison is not an estimate of GDP destroyed.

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
