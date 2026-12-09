# Reported Internet-Crime Losses and State Economies

**Question:** Are reported internet-crime losses growing faster than state economic output, and where is that pattern most pronounced?

The study covers **50 states, 2016–2025**, using public FBI IC3 reports and BEA annual nominal state GDP accessed through FRED. The simulated audience is a financial-services fraud-risk conference: bank fraud directors, payment-risk managers, compliance leaders, and analytics professionals.

## Presentation and reading

- [PowerPoint presentation](Reported_Internet_Crime_Losses_and_State_Economies.pptx): 13 main slides plus 5 backup slides, with embedded speaker notes. Approximately 22 minutes of planned material; rehearse to check your pace.
- [Combined research reference PDF](Research_Reference.pdf): the submission write-up, defense guide, speaker notes, and computational appendix in one file. PDF bookmarks navigate the sections. Detailed tables use wide pages.
- [Submission write-up](writeup.md): the research narrative, findings, and sources.
- [Defense guide](defense_guide.md): statistical explanations, skeptical questions, and interpretation limits.
- [Speaker notes](speaker_notes.md): slide-by-slide speaking guide.
- [Detailed analysis](analysis.md): computational tables and sensitivity checks.

## Run the analysis

Open **fraud and state** in VS Code. Keep these files together:

```text
iC3Analysis.py
source_coverage.json
ic3_report_text.json
```

Install the packages once in your Python environment:

```powershell
python -m pip install pandas numpy scikit-learn threadpoolctl
```

Then run:

```powershell
python iC3Analysis.py
```

No arguments, API keys, or live requests are needed. The program writes `analysis.md` beside itself. It does not rebuild the presentation or prose documents automatically.

`source_coverage.json` contains 750 annual state-loss observations and 750 nominal GDP observations for 2011–2025, including source references. The analysis selects 2016–2025. `ic3_report_text.json` preserves 15 annual PDF text extractions and 500 state-year webpage reports for 2016–2025, along with source links and the collector's historical error log. Historical errors do not imply missing final state coverage. Population-source metadata are not population observations.

`iC3Data.py` is the earlier annual-source/GDP collector; it is not needed to run the supplied analysis and does not reproduce the later full state-webpage collection. The preserved JSON files are the input snapshots for this study. Do not rerun collection merely to read the presentation.

## What the comparison means

IC3 reports financial losses; GDP supplies economic scale. Combining them describes reported losses relative to annual economic output. It does **not** identify a causal effect on GDP, total unreported fraud, criminal revenue, company-specific losses, or a customer's probability of victimization.

- Annual state totals and state-webpage category snapshots do not consistently reconcile. They remain separate source series.
- Thirteen exact category labels appear throughout the period. Matching labels alone do not establish unchanged definitions.
- Selected categories are not an exhaustive fraud total; internet crime is broader than fraud.
- Undefined percentage changes are not assigned zero. Cluster assignments are exploratory and sensitive to extreme observations.
- DC, territories, foreign locations, and unknown locations are excluded from the 50-state comparisons.

The write-up and defense guide document these limitations and the additional rank, breadth, and cluster-sensitivity checks.

## Repository layout

All current files are in this working folder. Earlier EDGAR work and experiments remain in `nonWorkingDirectory`, outside the active project. Extra clones and untracked folders on a laptop are not removed by Git pull.

From your existing repository's terminal, update with:

```powershell
git pull --ff-only origin main
```

Git may ask you to commit or preserve local changes first; do not discard your local work merely to force a pull.
