# Validation status

Seventeen IC3 tests cover calculation behavior and actual source-table layouts.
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
