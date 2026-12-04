# Fifteen-year extension: 2011–2025

The target is 15 complete years, not the partial 2026 calendar year. This is an
extension of the existing dataset, not a claim that older formats already work.

## One workflow, explicit checks between stages

1. **Check source coverage.** `python history_coverage.py` reads local originals
   in `ic3/input/` or retrieves annual PDFs and two Census CSV sources. It writes
   a coverage matrix, PDF checksums, candidate state-table text and method notes.
2. **Validate the old tables.** Verify complete state counts and losses and any
   changes in definitions. Missing years must stay missing, not become zeros.
3. **Join matched annual population.** Calculate complaints and reported losses
   per 100,000 residents. Keep raw totals and population source/vintage. These
   remain reported internet-crime measures, not fraud-only or business-only data.
4. **Identify large observed increases.** Rank rate changes alongside absolute
   dollar changes and starting values. Do not call a large percentage change a
   statistically significant spike. Define the selection rule before follow-up.
5. **Target company disclosures.** For a limited initial pilot, identify companies
   headquartered in selected states and retrieve 10-Ks around the relevant year.
   Verify historical headquarters in that year's filing, distinguish filing date
   from fiscal period, and flag any current-index/historical-selection bias.
6. **Review event evidence.** Save exact quotes, dates, source URLs and any amounts.
   Separate repeated risk warnings, actual incidents, estimates, losses and costs.
   A 10-K is a supplementary case lead, not a link to an IC3 complaint.

## What the company follow-up can and cannot establish

A company disclosure can document an incident or financial consequence for that
company. Current headquarters do not establish historical headquarters or the
location of customers and victims. Nationwide firms can affect many states.
A state increase cannot distinguish business victims from individuals, and
finding a company disclosure does not establish that it drove the IC3 increase.
No company amount is automatically subtracted from or added to an IC3 total.

## Current prerequisite

The cloud currently blocks `www.ic3.gov` and `www2.census.gov`; the five previously
uploaded 2021–2025 reports are available locally. The new audit can run on your
Debian machine using its existing Internet access, or the cloud's network settings
can allow those source domains. No API key is needed. The proposed Census URLs
and their schemas must be verified; they are not yet a completed population join.

The older 2011–2020 PDFs and the two population CSVs can alternatively be placed
in `ic3/input/`. The coverage script prints its output folder. Source files are
read in memory and are not saved as a permanent download cache.

Stages 2–6 depend on the source audit. They are specified here, not falsely
represented as a completed fifteen-year scanner.
