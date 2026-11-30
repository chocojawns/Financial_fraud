# Speaking notes for Monday's advisor discussion

Monday, November 30: draft discussion. Wednesday, December 2: possible presentation.
Use the six core PDF pages for a roughly 6–8 minute explanation. The two appendix
pages are answers to questions, not extra stories to introduce unprompted.

## Opening: about 45 seconds

> This is an analysis of fraud complaints collected by the FBI's Internet Crime
> Complaint Center. I want to explain the reported financial harm, how it changes,
> and how the fraud methods connect to business activities. I focus on investment
> fraud, business email compromise, and phishing/spoofing. The figures measure
> reported victim losses; my business examples explain exposure rather than
> claiming those dollar totals belong to specific industries.

The project began with fraud's economic importance. The revenue-ranking claim
is not a verified finding and is not the current research question.

## Page 1: define the scope

> Investment fraud means deceptive investment offers, not a company called
> Investment or a legitimate firm's investing activity. BEC concerns payment
> deception. Phishing/spoofing concerns impersonation and requests for personal,
> financial or login information. These are fraud methods, not industries.

We retain 2021–2025 reports and use 2024–2025 for the principal comparison. The
three examples are purposive, not a representative sample of all fraud.

## Page 2: explain source and measurement

> Python pairs category counts and reported losses, preserves PDF pages and
> checksums, separates overlapping descriptors, and calculates changes. The
> twelve focal count/loss values match a separate source table. Loss per complaint
> is total reported loss divided by all category complaints, not median loss,
> loss per transaction, or an individual business's probability of being defrauded.

Direct and indirect impact must stay separate. A firm may lose money directly,
or a customer may be the victim while a firm's brand or payment process is used.
Investigation time, reimbursement, disruption and trust effects are possible
business-cost channels; these tables do not quantify them.

Early reports permit multiple crime types per complaint; later ones specify one.
The recent comparison reduces that concern but does not remove reporting bias.

## Page 3: explain the financial contrast

> In 2025 BEC has 24,768 complaints and $3.047 billion in reported losses.
> Phishing/spoofing has 191,561 complaints and $215.843 million in losses.
> Phishing has about 7.7 times as many complaints, but BEC has about 14.1 times
> the dollars. Counting complaints alone misses this difference in financial harm.

Do not call the BEC total corporate losses: the definition includes individuals.
Do not call the investment-fraud total losses sustained by legitimate investment
companies. These comparisons describe category aggregates, not industries.

## Page 4: distinguish frequency from loss severity

> Investment-fraud complaints rose 52.3% from 2024 to 2025, while loss per complaint
> fell 13.6%; total reported losses rose 31.6%, or about $2.078 billion. BEC shows
> the same directions. Phishing/spoofing shows a different pattern: complaints
> fell slightly while losses rose sharply.

The identity is total loss = complaint count × loss/complaint. It explains the
arithmetic, not causes. We have no case-level distribution to distinguish large
outliers, changing case mix, reporting changes, or other explanations.

## Page 5: connect methods to business types carefully

> BEC exposes payment processes, including supplier payments and changes to bank
> details. Wholesalers, construction firms and professional-service firms are
> examples of businesses using those processes. Investment fraud directly harms
> investors and can involve impersonation of legitimate financial brands.
> Phishing/spoofing exposes account access and brand identity across many businesses.

The examples are our mechanism-based illustrations, grounded in the FBI's
fraud definitions. They are not observed sector victim counts or loss rankings.
The source definitions are retained in the 2025 PDF excerpts, pp.59–60.

## Page 6: state the conclusion and the remaining question

> FBI complaints document substantial reported financial harm, and financial
> severity can differ sharply from complaint volume. The methods show how payment,
> investment and account activities can expose businesses or their customers.
> To say which industries are affected most, we would need victim industry and
> industry-specific losses, plus a denominator for comparing exposure fairly.

For Monday, ask whether this business-exposure framing and descriptive scope are
appropriate. Keep industry ranking as an explicit unanswered question rather
than inferring it from category names. Population adjustment, additional models,
and company-level cost panels remain future work.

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

**Which industries are affected most?**
We cannot rank them from this extract. It contains crime categories, not victim
industry records. We can map the mechanisms to business activities and offer
illustrative examples, but must not assign category totals to industries.

**Does investment fraud mean losses suffered by investment companies?**
No. It means deception that induces investors to act on false information.
Investors are direct victims; legitimate financial firms can be impersonated or
face indirect consequences. The national category total is not an industry loss.

**Are reported losses the full cost to a business?**
No. Lost funds are distinct from investigation, disruption, reimbursement and
other costs. The current tables do not measure the complete cost stack.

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
