# Validation status

Sixteen IC3 tests pass, including the calculation/graph workflow on explicitly
synthetic data and regression checks that reject malformed labels observed in
the uploaded Debian run. Synthetic tests establish software behavior, not the
accuracy of extraction from official PDF layouts.

The real Debian run `2026-11-29_220244` was reviewed. It contains 158 rows, including
16 known incomplete-label/footer rows. Counts and losses are also separated for
some categories. Its rankings, trends, and clusters require regeneration after
source verification. See the [audit](../analysis/ic3_debian_review/README.md).

The new validation guard prevents known corrupt labels from entering analysis;
it does not repair wrapped tables or establish historical category comparability.
The five original 2021–2025 PDFs are still required for that work. The cloud's
current network permissions prevent direct retrieval from IC3.
