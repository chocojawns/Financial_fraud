# Validation status

Twenty-three IC3 tests cover calculation behavior and actual source-table layouts.
The program was run successfully on the five user-uploaded 2021–2025 annual PDFs.

- All count/loss rows pair: 30/27/26/26/26 crime types by year; 2/2/2/1/3 descriptors.
- Text fixtures retain the ten actual source-table pages. Tests cover wrapped
  labels, spaced digits, exclusion of footers, descriptor separation, and count units.
- Every 2025 main-category count and dollar value matches the separate three-year
  comparison tables on PDF pages 25–26 (26 categories, 52 numeric checks).
- Anchors from all five years test known difficult rows, including the split
  2022 Tech Support dollar amount and wrapped 2025 Non-Payment/Non-Delivery label.
- The 2025 loss table and output graphs were also inspected visually.
- Other tests cover missing values/years, duplicates, growth denominators,
  arithmetic decomposition, clustering, and the complete report workflow.

[Corrected results](../analysis/ic3_2021_2025/README.md) supersede the malformed
original Debian run. Original files remain intact. Source verification refers to
the supplied PDF versions and retained hashes, not independent validation of
underreporting, collection methods, or causal explanations.


State and OpenAI extension:

- The full five-PDF run extracts 285 paired location-years: 250 state-years and
  35 DC/territory-years. Each year covers ranks 1–57 exactly in both source tables.
- Ten additional real state-table fixtures check all-year coverage, source labels,
  California count/loss anchors, exclusion of territories from state ranks, and
  failure on missing tables. Published page references come from the full PDFs.
- The run produces a combined JSON, state annual metrics, five-year growth/CAGR,
  top/bottom ten state totals, a readable state report, and three additional plots.
- Mock API tests verify numeric-evidence transmission, `store=False`, draft saving,
  missing-key behavior, error isolation, and that credentials are not written.
- The cloud has no OpenAI key. A real API response has not been obtained or
  fact-checked. The published AI status explicitly reports this skipped step.
