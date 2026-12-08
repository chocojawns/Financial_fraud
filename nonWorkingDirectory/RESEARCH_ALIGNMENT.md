# Research alignment review — complete this before expanding the analysis

## What went wrong

The project question changed repeatedly while the extraction, calculations,
report template, LLM prompt, and slide deck were not consistently realigned.
A working program and correct arithmetic do not establish a coherent study.
The original EDGAR work is discovery evidence; the IC3 program is currently an
exploratory prototype, not a finished implementation of a settled research question.

## The actual research progression

1. **Interest:** fraud and business/economic significance.
2. **EDGAR discovery:** find fraud discussions in 8-K/10-K disclosures.
3. **Measurement problem:** many documents and keyword matches did not produce
   consistent company-level fraud-loss observations. Repeated warnings were not
   separate events. This is more precise than saying the document sample was small.
4. **IC3 pivot:** obtain numerical complaint/loss observations across years and geography.
5. **Question-to-data check — current stage:** establish exactly what the tables
   measure before deciding what to calculate or claim.
6. **Calculations:** include only measures needed to answer the settled question.
7. **Interpretation:** distinguish an observed change, an accounting explanation,
   source-supported event context, and a cause the data cannot identify.
8. **Presentation:** communicate those results in the same order. The existing
   slides are a provisional draft, not a reason to preserve an unsupported claim.

## What each dataset supports

| Data | Supports | Does not support |
|---|---|---|
| EDGAR keyword matches | Finding company disclosures for review | A standardized count of fraud events or annual fraud costs |
| IC3 national category tables | Reported counts and losses by crime category/year | State-by-crime allocations, company/industry loss rankings, US-only category totals |
| IC3 overall state tables | Location-specific reported internet-crime counts and losses over time | Fraud-only state totals, offender locations, industry exposure rates |
| Annual-report narratives | Dated context explicitly documented by the source | Proving that a contemporaneous event caused a statistical change |

The decisive scope issue is that **overall state tables include internet-crime
categories beyond fraud**. They cannot be relabeled fraud-only. National fraud
categories and state totals are separate tables; combining their totals does
not recover a state-by-fraud-category dataset.

Following the proposed state-level progression would support a question such as:
“How did reported internet-crime losses change across US states from 2021–2025,
and where were the largest dollar and percentage changes?” That is a proposed
scope, not a silent replacement for a fraud-specific question. A fraud-only study
must instead use suitable category-level observations or obtain a verified
fraud-specific geographic breakdown. This choice precedes a final rewrite.

## Audit findings

- The state extraction contains 250 state-year observations plus 35 DC/territory
  observations. Rankings correctly separate the 50 states.
- Recomputed state loss/complaint, annual count/loss changes, and four-interval
  loss CAGR agree with saved outputs to floating-point precision. This checks
  arithmetic, not the source collection process or the relevance of each metric.
- The program generates national rankings/clustering as core output, while state
  output is supplementary. This does not match a state-centered study.
- The deterministic report still contains prototype prevention/pilot material.
  That template needs revision after the main question is settled; it is not the
  approved storyline.
- The LLM prompt still requested a prevention pilot despite the stated direction.
  That concrete mismatch has been corrected: the prompt now reviews evidence,
  respects table scope, and does not choose a thesis, forecast, invent causes,
  or force a prevention project. This is cleanup, not adoption of a new question.
- The current combined JSON contains numbers and limitations, not a verified
  year-by-year event chronology. The LLM cannot derive historical explanations
  from numbers alone or substitute general knowledge for cited event evidence.

## How to work systematically from here

**Stage 1 — Question and data.** One question, unit of observation, period, outcome,
and included records. Finish by stating precisely what each table measures.

**Stage 2 — Source validation.** Check coverage, definitions, changed reporting
rules, units, duplicates, and numeric extraction. Do not rescan by default.

**Stage 3 — Necessary math.** For a state-change question, begin with annual loss
levels, absolute dollar changes, and percentage changes with starting amounts.
Use complaints as supporting context. Add loss/complaint, CAGR, clustering, or
rankings only when a specific part of the question requires them.

**Stage 4 — Interpretation.** What changed? What arithmetic describes that change?
What dated evidence supplies context? What remains unexplained? “Where it is going”
means describing observed direction unless a defensible forecasting study is
separately specified. Five annual observations do not automatically justify one.

**Stage 5 — Presentation.** Question → source/measurement → calculation → finding
→ documented interpretation → limits. No unrelated business-type mapping,
prevention pitch, AI explanation, or GDP claim should be inserted to make it novel.

The LLM is a writing/review assistant after the analysis is specified. It must not
choose the question or add conclusions that the data do not support. Correct
Python arithmetic and a constrained prompt are necessary but insufficient;
human interpretation and source checking remain required.

**Current boundary:** no new scan, dataset, model, or additional slide storyline
is needed until the question-to-data match is resolved.


## December 4 extension request

The user requested matched population, a fifteen-year history where available,
and 10-K follow-up for companies in states with large observed increases.
Target years are 2011–2025. This authorizes a source-coverage extension; it does
not establish that complete comparable state tables exist for all fifteen years.

[The historical coverage stage](ic3/history/README.md) is implemented first.
Normalized rates and company selection depend on verifying those sources. The
headquarters/complainant-location mismatch and lack of business-victim indicators
remain explicit limits: a filing cannot be treated as the cause of a state increase.
