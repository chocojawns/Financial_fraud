# IC3 research

Only two active Python files. Open this repository folder in VS Code and run
commands from its terminal.

```text
iC3Data.py          Pull source coverage into source_coverage.json
iC3Analysis.py      Read that JSON into a DataFrame
nonworkingdir/     Previous scripts, reports, tests, and supporting files
```

## Install once

```bash
python -m pip install pandas pypdf
```

## Run

```bash
python iC3Data.py
python iC3Analysis.py
```

`iC3Data.py` writes **source_coverage.json directly in the working directory**.
`iC3Analysis.py` reads that exact file. No path prompts, output subfolders,
cache folders, arguments, or API key. The active scripts do not import anything
from `nonworkingdir`.

The collection step checks 2011–2025 IC3 reports and Census population source
files. It saves report status, source links/checksums, candidate table text, and
population-source validation. Download failures remain visible in the JSON.
The known 2021–2025 state layouts are checked for pairing; older layouts still
need review. A readable PDF is not proof of a complete numeric state table.

**Current analysis step: inspect the data.** Each DataFrame row represents an
annual report's coverage information. This JSON is not yet a fifteen-year table
of state losses. Population-adjusted calculations, pivots, clustering, and 10-K
follow-up have not been added to this simplified workflow.

If you already have `source_coverage.json`, put it here and run only
`python iC3Analysis.py`.

Everything from earlier versions is preserved under `nonworkingdir/` and in Git
history. It is reference material, not part of the active workflow.

Git keeps existing untracked files when pulling updates. If old local output
folders remain on your laptop, move them into `nonworkingdir/`; a fresh clone
has the clean layout above. Your `.venv` can remain as a hidden local environment.

## Presentation note: a missing match is not necessarily missing data

The 2011 report's PDF page 26 spells Oregon **“Orgeon.”** Our exact state-name
search detected 49 state names even though Oregon's row was present under that
spelling. This illustrates why automated coverage flags need source inspection.
When extracting records, preserve the original label and explicitly normalize
this spelling to Oregon; do not silently drop the state or treat its value as zero.

Page 26's heading and footnote also describe an average-loss measure with a
population adjustment. Its formula still needs verification before analytical use;
it must not be labeled total loss per 100,000 residents without that check.
