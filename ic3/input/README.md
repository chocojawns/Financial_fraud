# Optional source files

Normally the program reads the official IC3 PDFs online. To use local originals,
place `2021_IC3Report.pdf` through `2025_IC3Report.pdf` here.

Alternatively supply a source-checked `category_data.csv` with these columns:

```text
year,category,record_type,source_category,reported_count,count_unit,reported_loss_usd,count_page,loss_page,count_evidence,loss_evidence,source_url,source_sha256
```

Use `crime_type` or `descriptor` for `record_type`. Descriptors are saved
separately and excluded from crime-category rankings and clustering.

Use `reported_victims` or `reported_complaints` exactly as the report defines the
count. Leave unavailable amounts blank. Keep each PDF's actual page and table
line as evidence. Never invent values or replace missing data with zero.

Local source files are ignored by Git. The analysis exports normalized observations
with provenance; review them before presenting conclusions.
