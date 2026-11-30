# Monday advisor draft; possible Wednesday presentation

> **Current stage: question-to-data alignment.** Existing reports and slides are
> exploratory drafts, not the settled study. Read the [alignment review](../../RESEARCH_ALIGNMENT.md)
> before expanding or interpreting the prototype as a final research argument.


**Draft discussion: Monday, November 30, 2026. Possible presentation: Wednesday, December 2.**

[Open the eight-page PDF](MONDAY_REVIEW_DRAFT.pdf). Present pages 1–6; pages 7–8
are backup material. Read [speaking notes and likely questions](SPEAKING_NOTES.md)
before the meeting. Exact focal figures are in [core_evidence.csv](core_evidence.csv).

## What this analysis is about

**Title:** Fraud reported to the FBI: losses and business exposure.

**Question:** What do FBI-collected fraud complaints show about reported financial
losses, and which business activities and types of businesses are exposed to these
fraud methods?

The source is the FBI Internet Crime Complaint Center (IC3). The main examples
are **investment fraud**, **business email compromise**, and **phishing/spoofing**.
Investment fraud is a scam category, not a company or ordinary investment activity.
The raw source table calls it Investment; display labels clarify that meaning.

**What we found:** complaint volume and reported dollars can give different
signals. Business impacts need to be discussed through the affected process:
supplier payments, investment relationships, or customer/employee account access.
Direct victim losses and possible indirect operating costs are different measures.
The published amounts do not capture all business costs and do not all belong to
business victims. BEC itself includes individuals as well as businesses.

**Can we identify which businesses are affected most?** Not quantitatively from
these tables. They classify crime methods, not industries or victim firms. The
[business exposure map](business_exposure_map.csv) gives illustrative business
types and plausible impact channels; it is not an observed industry ranking.
The investment-fraud amount is not a loss total for legitimate investment firms.
Ranking industries would require industry-specific victim/loss observations and
an exposure denominator such as firms, transactions, or payments at risk.

## Presentation sequence

1. FBI-collected fraud reports, business relevance, and the research question.
2. Clear fraud definitions and what the program measures.
3. 2025 comparison: complaint volume and reported dollars rank differently.
4. 2024–2025 changes in complaints, loss/complaint, and total losses.
5. Business activity/exposure map; direct versus possible indirect impacts.
6. Defensible business conclusions and the data needed for an industry ranking.
7. Backup: five-year investment-fraud series and comparability limits.
8. Backup: exploratory k-means and state scope.

The three focal categories are purposively selected illustrations, not a
representative sample or a ranking of every fraud type. Phishing/spoofing can
facilitate fraud without a financial loss appearing in its own complaint category.
AI is not the assumed explanation or the main story. No new scan is required.

## Why the main comparison uses 2024–2025

The five reports are all retained, but their methodological notes differ.
2021–2022 allow multiple crime types per complaint; 2024–2025 specify one.
2023 says analysts apply a crime type but does not establish the exact effective
date or quantitative effect of a rule change. Early table count headings and
some category names also change. Therefore, the five-year graph is background,
not a claim of fully comparable incidence growth. The recent comparison shares
count units and the stated single-crime-type rule, although reporting and case
mix can still change.

## Source and arithmetic checks

The build script verifies 12 core count/loss values against the independent
2025 comparison tables: three categories × two years × two measurements. It also
checks the frequency × severity identity for all three year-to-year changes.
It reads existing CSVs, not an API; no new scan, API key, or LLM is needed.

Narrative source notes are retained in [source_notes](source_notes/). Relevant
PDF page indices are 2021 p.33, 2022 p.32, 2023 p.33, 2024 p.44, and 2025 pp.24,62.
The last report explicitly includes international complaints in overall losses;
category totals must not be described as US-only losses.

The full dataset was verified against the user-supplied PDF versions. Hashes
are recorded in [the source manifest](../ic3_2021_2025/uploaded_source_manifest.json).
The optional OpenAI commentary has not been used as a source of empirical results.

## Rebuild only the presentation

Requires the research dependencies plus `reportlab` for PDF export:

```bash
python -m pip install reportlab
python analysis/presentation_draft/build_draft.py
```

The scanner's requirements are unchanged. Rebuilding does not contact IC3 or OpenAI.
