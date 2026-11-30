# Monday advisor draft; possible Wednesday presentation

**Draft discussion: Monday, November 30, 2026. Possible presentation: Wednesday, December 2.**

[Open the eight-page PDF](MONDAY_REVIEW_DRAFT.pdf). Present pages 1–6; pages 7–8
are backup material. Read [speaking notes and likely questions](SPEAKING_NOTES.md)
before the meeting. Exact focal figures are in [core_evidence.csv](core_evidence.csv).

## One question and one main finding

**Question:** How did reported financial harm and complaint volume change in
selected IC3 fraud-related categories, and what do those differences imply for
business measurement?

**Main finding:** Complaint volume alone does not describe changes in reported
financial harm. Investment and BEC losses rose while loss per complaint fell;
phishing/spoofing losses rose sharply despite slightly fewer complaints.

This is a descriptive, data-first study. Technology is contextual evidence, not
a presumed cause. The project does not estimate national GDP effects, company
losses, causal effects, or fraud's rank among global revenue generators.

## Presentation sequence

1. Research question, main finding, and scope.
2. Source, program logic, validation, and measurement definitions.
3. 2025 cross-section: complaint volume and money rank differently.
4. 2024–2025 changes: frequency versus financial severity.
5. Documented context and business interpretation, separated from causal claims.
6. Conclusion and focused advisor discussion.
7. Backup: the five-year investment series and comparability limitation.
8. Backup: k-means method, result, and transformation sensitivity; state scope.

The three focal categories are purposively selected: investment connects to
financial harm, BEC to business payments, and phishing/spoofing provides a
high-volume contrast. They are not a representative sample or the full set of
fraud. Phishing can also facilitate crimes without directly causing loss in its
own complaint category.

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
