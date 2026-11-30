# Speaking notes for Monday's advisor discussion

Monday, November 30: draft discussion. Wednesday, December 2: possible presentation.
Use the six core PDF pages for a roughly 6–8 minute explanation. The two appendix
pages are answers to questions, not extra stories to introduce unprompted.

## Opening: about 45 seconds

> I began with a broad question about fraud's economic importance. EDGAR did not
> give me a consistent company-level fraud-cost measure. I moved to IC3 because
> its annual reports provide explicit complaint counts and reported loss amounts.
> My question now is what changed in those measures, rather than assuming that
> technology or any other factor caused the change. The main result is that
> complaint volume can give a very different signal from financial harm.

Do not introduce the professor's revenue-ranking statement as a verified fact.
If asked, say it motivated the research but these data cannot test that ranking.

## Page 1: define the actual question

> I collected five annual reports, 2021 through 2025. For the clearest comparison
> I focus on 2024–2025 and three categories: investment, business email compromise,
> and phishing/spoofing as a high-volume comparator. These illustrate capital-related
> deception, business payment deception, and high-volume messages. They are a
> purposive exploratory selection, not a representative sample of all fraud.

The observational unit is a category-year aggregate. There are six core rows:
three categories in each of two years. Those rows summarize many complaints;
they are not six individual fraud events. The whole project retains 135 main
category-year observations across changing annual taxonomies.

## Page 2: explain the program in ordinary language

> The program reads the table text, keeps the full category name, pairs the count
> and dollar value by name, and retains the original PDF page, evidence line,
> URL, and checksum. It separates overlapping descriptors such as AI and crypto.
> Then Python calculates changes and loss per complaint. I checked the 12 focal
> count/loss values against a separate comparison table in the 2025 report.

A material source detail belongs in the presentation: early reports allow
multiple crime types per complaint, later reports specify one. That is why I do
not treat five-year category growth as a perfectly like-for-like incidence rate.
The notes establish different descriptions, not the precise effective date or
size of the effect. The 2024–2025 comparison reduces this particular concern;
it does not remove reporting bias or guarantee unchanged underlying coverage.

## Page 3: give one memorable comparison

> In 2025 BEC has 24,768 complaints and $3.047 billion in reported losses.
> Phishing/spoofing has 191,561 complaints and $215.843 million in reported losses.
> Phishing has about 7.7 times the complaints, but BEC has about 14.1 times the
> dollars. Therefore, ranking categories by complaint volume gives a different
> result from ranking them by financial harm.

Those are differently defined crime categories, so do not describe the ratios
as an individual attack's relative probability or causal effect. They compare
source-table aggregates. Phishing can also facilitate another crime; single
recorded crime type does not imply independent underlying mechanisms.

## Page 4: explain the result rather than reading percentages

> Investment losses rose by $2.078 billion from 2024 to 2025. Complaints rose 52.3%,
> while loss per complaint fell 13.6%. BEC shows the same directional pattern:
> more complaints, lower dollars per complaint, and higher total reported losses.
> Phishing/spoofing goes the other way: slightly fewer complaints, much more
> money reported lost. A count-only description would miss that difference.

The equation is an accounting identity, not a newly discovered law:

`total loss = complaint count × (total loss / complaint count)`

The empirical contribution is documenting the different directions and magnitudes.
A falling loss/complaint ratio could reflect a different case mix, many zero-loss
reports, or reporting changes. Aggregate tables cannot establish which one applies.
Do not describe every increase as worse controls or every decrease as better controls.

## Page 5: separate evidence levels

> There are three levels of evidence. First, our calculated patterns. Second,
> contemporary context documented in the reports. Third, hypotheses that the
> aggregate data cannot test. The 2025 report discusses AI-assisted deception;
> it does not prove AI caused the increase we measured. It also documents a
> process for freezing fraudulent transfers. That connects the study to business
> measurement: count, money lost, response time, money returned, and control costs
> are separate outcomes.

Avoid a technology thesis or a list of unrelated headlines. Use at most one
context example if time is short. These are events/documentation from the study
period, not a live review of November 2026 news. Freezing is not guaranteed recovery.

## Page 6: conclude and invite a specific scope decision

> My draft finding is that reported complaint volume alone is an incomplete
> measure of financial harm. This dataset supports a descriptive analysis of
> reported losses and category differences. It does not establish fraud's global
> revenue ranking or its effect on GDP or the S&P 500. For the final presentation,
> I propose keeping these three categories and the recent comparison as the core,
> with the five-year trend and clustering in backup material.

Ask the advisor whether this scope meets the assignment and whether the final
emphasis should be investment losses or frequency versus severity. Do not offer
another scan or another model as the default next step. Interpretation and source
checks are the work to finish first.

## Likely questions and direct answers

**Is this US-only data?**
No. The report-wide category tables include international complaints. The 2025
report p.24 explicitly includes almost $1.6 billion of international losses in
overall losses. US state tables are a separate geographic margin; we cannot use
them to create a US-only investment or BEC series without joint data.

**What exactly is a complaint?**
A report received by IC3, not necessarily a unique individual or a unique event.
Some complainants file more than once. The reporting and adjustment procedures
must be respected; these are not a census of all crime.

**Does $123,005 per BEC complaint mean the typical victim lost that much?**
No. It is total reported loss divided by every complaint in that category. We do
not have individual losses, their median, or the distribution of zero/large losses.

**What explains the increase?**
We can decompose the arithmetic into count and loss/complaint changes. The data
do not identify why those components changed. Source reports provide context;
reporting changes, case mix, and large losses remain alternative explanations.

**Why not use all five years for the main result?**
We retain them as background. Differences in classification notes, count labels,
and category scopes weaken a fully comparable five-year panel. The recent window
shares the stated single-type rule and complaint denominator. That is a deliberate
measurement choice, not an assertion that all other reporting issues disappeared.

**Why these three categories? Is that cherry-picking?**
It is an explicitly exploratory, purposive comparison with distinct business
interpretations, not a claim that these represent all fraud or the three largest
increases. We retain the full extracted dataset and disclose all exclusions.
The contrasts are descriptive and are not presented as a confirmatory hypothesis test.

**Are these inflation-adjusted?**
No. All dollar values are nominal. Inflation adjustment is future work; we do not
claim the changes equal growth in real economic harm.

**What does this say about the economy?**
It documents reported financial harm relevant to households and businesses.
It does not estimate the change in consumption, productive investment, GDP,
company profits, or stock prices. Stolen dollars are not automatically an equal
reduction in GDP; transfers, recovery, international flows, and resource costs matter.

**What does k-means add?**
It is exploratory profiling of 26 latest-year crime categories using frequency
and loss/complaint, not individual-event detection. k=3 has the highest tested mean
silhouette (0.456), but assignments change substantially with raw versus log scaling
(ARI −0.034). It is supporting methodology, not evidence of three natural fraud types.

**Why not run a regression or a significance test?**
There are only five annual observations per complete category and important
measurement differences. An unsupported causal model or inferential test would
not solve those problems. The current research question is descriptive.

**What is original here?**
The reproducible extraction, source checking, conservative comparisons, and
business interpretation constitute our analysis. We do not claim to be the first
researchers to recognize the frequency-versus-severity distinction.

**Was this produced by an LLM?**
Python performed the extraction and calculations. The optional API component is
separate; no live OpenAI interpretation was used as empirical evidence in this
draft. Text assistance does not replace checking numbers, source pages, and logic.

## Monday-to-Wednesday work plan

**Monday:** use this draft to agree on the question, acceptable descriptive scope,
and whether clustering is required. Record specific feedback rather than adding topics.

**Tuesday:** incorporate that feedback, verify every spoken number against
`core_evidence.csv`, and practice the six-page explanation. Keep methodology notes
and definitions ready for questions. Add no new data collection by default.

**Wednesday, if presenting:** present the six core pages. Use the two appendix
pages only if asked. Clearly distinguish findings from interpretation and future work.
