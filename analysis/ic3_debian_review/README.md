> Superseded: the supplied PDFs enabled extraction repair. See the [corrected results](../ic3_2021_2025/README.md). This audit documents the original run.

# IC3 Debian results: source-data review

**Status: the program completed, but the input extraction is not yet fit for
research conclusions. Do not present the posted rankings or clusters as verified
IC3 findings.** The original uploaded files are preserved unchanged.

Reviewed run: `ic3_results/2026-11-29_220244`, uploaded in the Debian-results commit.
It contains 158 category/year rows and 63 distinct parsed labels. The calculations
and graphs ran, but several source-data defects affect interpretation.

## What was observed

1. **Wrapped category labels were truncated.** Examples include `Business Email`,
   `Tech/Customer`, `Crimes Against`, `IPR/Copyright and`, and `Non-Payment/`.
   A partial label cannot automatically be treated as a different crime category.
2. **Counts and losses can be separated into different records.** In 2024 the
   `Business Email` record contains count 21,442 with no loss, while a separate
   `Business Email Compromise` record contains a loss figure but no count. The
   original PDF is needed to confirm the row/category association before joining.
3. **Report footers entered the numeric data.** Source lines `2021 INTERNET CRIME
   REPORT 23` and `2023 INTERNET CRIME REPORT 21` were interpreted as dollar
   observations. The 2024 line `9 2 0 24 IC 3 AN NUA L R EP ORT` became count 3
   for a category `Ic`. These are page/footer artifacts, not crime data.
4. **The source-table count label changes.** Earlier years were extracted as
   reported victims; later years as reported complaints. Whether these represent
   equivalent underlying definitions must be checked in the report notes. The
   program must not silently join them as a continuous frequency series.
5. **Technology tags may overlap crime types.** Cryptocurrency and AI-related
   entries require review of the table's structure and notes. They may be
   cross-cutting classifications rather than disjoint crime types. Do not add
   or cluster them alongside underlying crimes without resolving that distinction.

`rows_requiring_source_review.csv` contains known fragment/footer rows. This is
not an exhaustive inventory of every possible extraction or taxonomy issue.

## What happened to k-means?

The uncorrected run selected k=3 with mean silhouette about 0.466. Seed assignments
were stable for that setup, but raw-versus-log adjusted Rand index was about
−0.020, indicating substantial transformation sensitivity. More importantly,
clustering incomplete/mispaired category rows is not a validated research result.
All ranks, growth calculations, and clusters must be regenerated after source repair.

## Required next step

Obtain the five original IC3 annual-report PDFs for 2021–2025. The running cloud
still lacks IC3 access; they can be attached to the chat or the saved network
domain settings can be applied. The downloaded reports were previously read in
memory, so the uploaded CSVs do not contain enough context to reconstruct every
wrapped row safely.

Then:

1. Verify actual main-category tables, supplemental technology tags, and footnotes.
2. Repair line wrapping or use table coordinates rather than assuming one line is one label.
3. Pair each count and loss against the original full category label and source page.
4. Resolve historical category aliases only where the report definitions support it.
5. Compare selected values against the source tables and check the complete panel.
6. Rerun math, rankings, k-means, and graphs. Interpret reported harm, not all crime
   or effects on S&P 500 returns.

A protective validation check now rejects known truncated labels and footers. It
intentionally stops rather than guessing the missing words. This is not a claim
that the full PDF-parser repair is already complete.
