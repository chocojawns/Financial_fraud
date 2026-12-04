> **Presentation qualification:** source notes differ: 2021–2022 allow multiple

> **Current stage: question-to-data alignment.** Existing reports and slides are
> exploratory drafts, not the settled study. Read the [alignment review](../../RESEARCH_ALIGNMENT.md)
> before expanding or interpreting the prototype as a final research argument.

> crime types per complaint, while 2024–2025 specify one. Treat five-year category
> growth as a comparison of reported amounts, not fully comparable incidence growth.
> Category totals include international complaints. The [Monday draft](../presentation_draft/README.md)
> uses 2024–2025 for its main comparison and retains the five-year view as background.

# Corrected IC3 analysis: 2021–2025

**Research question:** Which reported internet-crime categories combine large
financial losses with growing harm, and what does that suggest for business
prevention priorities?

**Working thesis:** Complaint volume alone is a poor guide to financial harm.
Businesses should evaluate both frequency and loss per report when prioritizing
payment-verification, impersonation detection, and fraud-response controls.
These data support prioritization research; they do not measure company exposure
or establish that proposed controls cause losses to fall.

This run replaces the malformed original Debian analysis. It uses the five
annual PDFs uploaded to the chat. There are **135 paired main-category rows**
plus **ten separate descriptor rows** over five years. All 26 latest-year main
categories also match the independent three-year tables (52 numeric checks).

## Findings worth presenting

| 2025 crime category | Reported complaints | Reported loss | USD loss per complaint |
|---|---:|---:|---:|
| Investment | 72,984 | $8.649 billion | $118,500 |
| Business email compromise | 24,768 | $3.047 billion | $123,005 |
| Tech/customer support | 47,794 | $2.135 billion | $44,664 |
| Personal data breach | 67,456 | $1.315 billion | $19,493 |
| Phishing/spoofing | 191,561 | $215.843 million | $1,127 |

Source: 2025 annual report, PDF pages 7–8; cross-check pages 25–26. Ratios divide
all reported loss by all source-table complaints, not just complaints with a
financial loss; they are not medians or business-specific averages.

**The practical contrast:** phishing/spoofing has about 7.7 times as many reports
as business email compromise, while BEC has about 14.1 times the reported dollars.
A volume-only prevention ranking would miss that financial severity difference.
This does not make phishing harmless or imply independent, mutually exclusive mechanisms.

## What changed over time?

- **Investment:** reported losses rose from $1.456 billion in 2021 to $8.649
  billion in 2025: **494.0%**, or **56.1% nominal annualized growth** over four
  intervals. Reporting, scope, and detection changes can affect this comparison.
- **Government impersonation:** $142.643 million in 2021 to $797.943 million in
  2025: **459.4%** nominal growth. The 2024–2025 increase was **96.7%**.
- **BEC:** $2.770 billion in 2024 to $3.047 billion in 2025: **10.0%** growth.
  Complaints rose **15.5%**, while loss per complaint declined. This is not a
  simple story in which every measure gets worse simultaneously.
- **Personal data breach:** 2025 reported losses declined **9.5%**, even as
  complaints rose **4.0%**. More reports do not automatically mean more dollars lost.
- **Phishing/spoofing:** 2024–2025 complaints declined about **1.0%**, but losses
  increased **208.3%**. Severity, reporting, or case mix requires investigation;
  the arithmetic alone cannot establish why.

Earlier table headings say victims, while later ones say complaints. We retain
that distinction: five-year loss series are shown, but the frequency graph uses
only the consistent 2023–2025 complaint period. Changed category scopes such as
BEC/EAC versus BEC, or Tech Support versus Tech/Customer Support, are not blindly
joined. There are 13 complete five-year loss series after conservative matching.
Matching labels still do not independently prove unchanged collection definitions.

![Five-year loss trends](03_loss_trends.png)
![Complaint trends within consistent units](04_frequency_trends.png)

## What k-means tells us—and its limits

For 26 main crime categories in 2025, log-scaled frequency and loss/complaint
were standardized. **k=3** had the highest mean silhouette among k=2–8:
**0.456**. Groups contain 6, 7, and 13 categories. This is exploratory separation,
not evidence of three natural fraud families.

**A material limitation:** raw-versus-log adjusted Rand index is **−0.034**.
Changing the transformation substantially changes assignments. Clusters should
illustrate a chosen analytical lens, not be the headline finding or an objective
ranking of crime danger. The published tables and rankings remain more directly
interpretable than cluster labels.

![Cluster profiles](07_clusters.png)

## Business actions to investigate

For BEC, pilot independent callbacks to known contact numbers and dual approval
for changed payment instructions. Measure attempted and confirmed diversion,
verified payment changes, dollars at risk, response time, and false positives.
For impersonation and investment deception, evaluate escalation of suspicious
transfers and verification through trusted channels. These are proposals, not
interventions whose effectiveness was measured by this dataset.

A practical next study would connect these priorities to a small company's own
attempts, losses, and control costs. IC3 cannot supply that company-level
exposure denominator. Public corporate disclosures can provide illustrative
cases, but must remain separate from the national complaint totals.

## What the evidence does not answer

- Whether fraud is the world's second-largest revenue generator. Reported victim
  loss is not criminal revenue, and this dataset cannot rank the global economy.
- S&P 500 company losses, sector fraud rates, prevention spending, or causal
  effects on stock prices.
- Whether AI caused any observed increase. The 2025 AI-related descriptor has
  no comparable five-year series here; it is not a separate crime total.
- Total societal cost, unreported incidents, remediation spending, or nonfinancial
  harm. The source specifically warns that ransomware losses omit major costs.

Cryptocurrency, AI-related, and other source descriptors are saved separately in
`descriptors.csv`; they overlap crime types. The elder and cryptocurrency
supplements are subgroup/context sources and have not been added to annual totals.

## Files and reproducibility

- [Full generated analysis, highest/lowest ten, all graphs](ANALYSIS.md)
- [Source observations and page/line provenance](normalized_data.csv)
- [Calculations and arithmetic decomposition](metrics.csv)
- [Category and year coverage](panel_audit.csv)
- [Silhouette scores](silhouette_scores.csv) and [method](method.json)
- [Uploaded source versions and checksums](uploaded_source_manifest.json)

Run `python ic3_analysis.py` from the repository. No arguments or API key.
Place the five annual PDFs in `ic3/input/` to use your local copies; otherwise the
program requests them from IC3. New runs go to `ic3_results/`. This published
analysis was run in the cloud using the supplied PDFs, not a new Debian scan.

## Added: all-state panel and OpenAI integration

[State findings and graphs](states/README.md) cover the same 2021–2025 years:
**250 state-year observations** plus **35 DC/territory observations**. The 50 states
are ranked separately. California, Texas, and Florida have the largest 2025
reported loss totals: $3.675 billion, $1.826 billion, and $1.596 billion.
These are totals, not population-adjusted measures of individual risk.

[research_data.json](research_data.json) contains the category data, descriptors,
state data, calculated trends, clustering diagnostics, and limitations. National
category and geographic margins remain separate: there is no state-by-crime table.
Geographic records include source pages, evidence lines, and report checksums.
US state totals need not equal the overall IC3 figures, which can include other
geographies and reports without usable location information.

The current program can send one request to OpenAI after calculation. It asks for
an evidence review grounded in the JSON, with evidence IDs, supported observations,
and unanswered questions. The current prompt no longer requests a prevention pilot. API commentary is saved as a draft
for human review. This published run used no API key and contains no live model
analysis; see [AI_STATUS.md](AI_STATUS.md). The API path was tested with mocks.

On Debian, activate your virtual environment, update requirements, then run:

```bash
git pull origin main
python -m pip install -r requirements-ic3.txt
python ic3_analysis.py
```

Enter your OpenAI API key at the hidden prompt, or set `OPENAI_API_KEY` in the
process environment for unattended operation. Press Enter at the prompt to skip.
No API key is saved or committed. API usage requires API billing. The optional
`OPENAI_MODEL` setting defaults to `gpt-5-mini`.


To analyze the existing combined JSON **without rescanning**, run:

```bash
python ic3_ai.py
```

This uses your latest local combined dataset, or the published combined JSON if
there is no local run. It saves a fresh AI output folder under `ic3_results/`.
The terminal requests the key with hidden input; headless runs use the environment.


[Study guide: what the numbers mean, business implications, and future work](STUDY_GUIDE.md).
