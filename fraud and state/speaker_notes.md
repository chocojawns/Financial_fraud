# Speaker notes: Reported Internet-Crime Losses and State Economies

Main slides 1–13: approximately 22 minutes including chart explanations and pauses. Appendix slides 14–18 are optional. Rehearse with a timer; these are prompts, not a guaranteed word-for-word 22-minute script.

Opening research question: How did reported internet-crime losses change across states from 2016–2025, and which patterns warrant closer business investigation?

## Slide 1: Reported Internet-Crime Losses and State Economies

Suggested time: 0.5 minutes

Introduce yourself as Andy J. and name the presentation. This is a classroom simulation using public reports, not a claim of FBI employment. Tell the audience the next slide states the research question before explaining the sources. Do not begin by promising to measure an impact on GDP. The aim is to compare reported harm with economic scale and identify investigation leads for a financial institution. Rehearsal reminder: Classroom simulation using public data; no claim of FBI employment or confidential access.

Source: Study scope; IC3 annual and state reports; BEA/FRED

## Slide 2: Research question: losses versus economic growth

Suggested time: 1 minutes

State the question before discussing software. Are reported internet-crime losses growing faster than state economic output, and where is that pattern most pronounced? We compare changes over time, places of different economic size, and selected reported categories. IC3 supplies reported losses and complaint-level counts. BEA GDP, accessed through FRED, supplies economic output. The combination provides comparative context, not a causal estimate of economic damage. The question is not whether fraud makes GDP fall. Both series can increase while losses grow faster. We also do not begin by expecting a parallel relationship and treating the result as confirmation. We calculate it and examine the actual pattern. A business audience can use unusual external patterns to decide where to compare its own evidence, not to infer its losses directly. Rehearsal reminder: The comparison describes reported losses relative to output; it does not identify a causal impact on GDP.

Source: Study question; public IC3 data joined to BEA nominal GDP via FRED

## Slide 3: IC3 turns public complaints into investigative information

Suggested time: 2 minutes

The history is documented in the 2011 report, PDF page 7. The center was established on May 8, 2000 through a partnership involving the FBI, the National White Collar Crime Center, and the Bureau of Justice Assistance. Three years later its name changed to reflect a broader internet-crime scope. Our 2016 starting point is therefore an analytical choice based on collected state-detail coverage, not the beginning of IC3. A complainant submits information; analysts can review and enrich records; related complaints can support referrals and investigations. The annual report is a public summary, not the underlying database. A newer report can have more breakdowns without implying that older underlying records were discarded. Explain that the program collects published reports, not a public complaint-record API. This background matters because the way a measurement is produced determines what it can support. Consider the path of one report. A person submits an account of what happened, with whatever loss and location information they can provide. That submission may help analysts connect a pattern, but it is not equivalent to a court finding or a fully measured economic transaction. Public summaries are one output of an investigative system, rather than observations designed as a representative survey. Rehearsal reminder: IC3 accepts suspected internet-crime reports, broader than fraud alone; a complaint is not a court finding.

Source: IC3 2011 Annual Report, PDF p. 7

## Slide 4: Three things a complaint can tell us

Suggested time: 2 minutes

A count in a state table is not automatically a count of unique people. Appendix C in the 2025 report says complaint counts represent complaints, not the number of individual filers; some people file more than once. State location is based on supplied information. We consistently use victim-location tables, not subject-location tables, because subjects are alleged perpetrators. Cryptocurrency and AI can be descriptors layered onto a crime type, so adding descriptor totals to category totals would double count. Appendix C also says classification and adjusted loss can evolve through analysis or investigation. Underreporting and incomplete location data mean we cannot estimate the chance a resident will experience crime. The older-to-newer classification rules need separate review. We do not assume a category kept exactly the same meaning merely because its label remained unchanged. These are measurement limits, not reasons to abandon useful descriptive analysis. For example, a complaint about an investment scheme involving cryptocurrency and an older complainant can appear in a crime-type summary, a cryptocurrency summary, and an age summary. Those are three views of potentially the same report. Summing them would make the amount look larger without adding an additional incident. We preserve the views and choose one measured dimension at a time. Rehearsal reminder: Counts are complaint-level measures, not necessarily unique people; victim location differs from subject location.

Source: IC3 2025, PDF pp. 61–62; IC3 2024, PDF p. 44

## Slide 5: Why GDP? Compare losses across different-sized economies

Suggested time: 2 minutes

GDP is gross domestic product: the value of goods and services produced, not a company's revenue and not a bank balance. The state GDP data originate with the Bureau of Economic Analysis and are distributed through FRED. Our source series are annual nominal GDP in millions of dollars; the program converts them to dollars before matching IC3 losses. Nominal means prices as recorded for that year. Using current-dollar losses with current-dollar GDP provides a consistent same-year scale comparison. Comparing current-dollar losses to real, inflation-adjusted GDP without adjustment would mix price bases. FRED GDP does not tell us how much fraud occurred, while IC3 does not measure the size of the state economy. Together they let us ask whether reported harm is becoming larger relative to economic activity. They still do not tell us what GDP would have been without crime. A loss can also be a transfer rather than a dollar-for-dollar reduction in production. Imagine two states with the same reported loss dollars but very different economic size. The raw loss answers how many dollars were reported. Economic normalization answers how large that figure is compared with output. Neither result replaces the other. Likewise, population normalization would answer a different question and would not automatically correct for age, income, business activity, or the propensity to report. Real GDP is not inaccurate. It answers a different inflation-adjusted question. We did not mix it with unadjusted loss dollars. GDP is a measure of production, not a complete assessment of economic health. Rehearsal reminder: Real GDP is not inaccurate; it answers an inflation-adjusted question. Both sides need a consistent price basis. Use the example the presenter found clearest: Nevada reported $302,235,247 in losses with GDP of $281,376,700,000, while Louisiana reported $105,440,238 with GDP of $342,321,200,000. Dividing losses by GDP and multiplying by one million gives $1,074.13 versus $308.02 per million dollars of annual output. Nevada's GDP-scaled share was 3.487 times Louisiana's, rounded to 3.5 times. Louisiana had the larger economy, but Nevada reported nearly three times the dollars and a still larger relative share. These are the highest and lowest among the 50 states in 2025, explicitly a full-range example rather than a typical contrast. GDP changes the comparative question from most dollars to dollars relative to economic size. It does not adjust for population, estimate victimization probabilities, or measure GDP destroyed. The percentages are only 0.1074% and 0.0308% of output; do not describe the figures as proof of a massive macroeconomic effect.

Source: IC3 2025 annual state totals; BEA/FRED NVNGSP and LANGSP

## Slide 6: 50 states. Ten years. One repeatable comparison.

Suggested time: 2 minutes

This slide defines the observation window without turning the talk into a software demonstration. There are 50 states, ten annual observations per state, and nine consecutive changes between 2016 and 2025. The 500 general state reports provide victim counts and reported dollar losses by crime type. The annual report state totals are a separate source series paired with GDP. Thirteen labels appear in every state and year, giving a candidate long-period category comparison. We do not sum the subsets and call them all fraud. Recent matching categories can be examined separately even if an older label differs. Explain the two analytical views: overall reported losses compared with economic output, and category-specific changes within states. We chose a complete 2016–2025 window and stopped collecting rather than expanding the scope indefinitely. Detailed source checks are in the appendix, including the fact that state webpage category sums do not consistently reconcile with annual state totals. That is why the two series are not presented as a perfectly additive breakdown. Rehearsal reminder: Collection used published PDFs and state webpages; the study makes no blanket claim that IC3 has no API. The full study includes 50 states times nine annual intervals, or 450 state-level changes. For each year the ratio is losses divided by that year’s nominal GDP; the change is calculated between consecutive ratios. It is not percentage loss growth divided by GDP. The detailed outlier illustration shown later uses only the 50 changes from 2024 to 2025.

Source: 50-state IC3 annual/state sources, 2016–2025; matching nominal GDP

## Slide 7: How I prepared comparable state-year observations

Suggested time: 1 minutes

Yes, the source reports differ in structure and in what they publish. Distinguish three issues: document format, available detail, and numeric comparability. Different formats do not automatically mean incorrect data. We extracted annual PDF tables and general state webpages into a common state-year-category structure while preserving the original text and URLs. We checked returned state titles, duplicate state/year keys, expected coverage, units, and the match between count and loss category labels. We used victim location, excluded territories from the 50-state comparison, and kept descriptors separate from crime types. Thirteen labels appeared throughout, but exact spelling does not establish unchanged definitions. Missing categories and zero starting losses were not assigned zero growth. Most importantly, category sums did not consistently reconcile with annual state totals, so we kept these series separate rather than claiming to repair the source. The Oregon spelling example came from a 2011 per-capita page, outside the main 2016–2025 study window. We did not silently correct a dollar value on the basis of a name search. A brief preparation explanation belongs here; the detailed discrepancies remain in the appendix. Rehearsal reminder: Changing layouts do not prove wrong values. Shared category labels do not guarantee unchanged definitions.

Source: Retained annual PDF text, state webpages, source references, and validation results

## Slide 8: Arizona: losses nearly tripled while GDP grew 6%

Suggested time: 2 minutes

Walk through the actual dollars before any ratio. Arizona reported about 21 million dollars in 2016 and 59 million in 2017, an increase of roughly 39 million. Its economy also grew, by about six percent. These facts are compatible: reported losses simply rose much faster than economic output. If a normalized comparison helps, use the same yardstick of one million dollars of output: about 66 dollars of reported loss became about 178 dollars. We are not claiming a hypothetical business loses 178 dollars per million of revenue. The denominator is state output. Changing the display from per million to per billion does not change the percentage growth of the ratio. Nor do we subtract 6.2 from 188.6 to obtain the exact ratio growth; the exact calculation divides the two growth factors. Ask the audience to distinguish a change in dollar loss, a change in economic output, and a change in their ratio. To interpret a percentage, always name the starting amount and the time interval. An increase from one to three million is 200 percent, while an increase from one hundred to one hundred ten million is only ten percent despite a larger dollar increase. That is why the program keeps dollar changes next to percentages. A category with zero earlier loss has no defined ordinary percentage increase, not an infinite score we should put into K-means. Rehearsal reminder: Loss growth, GDP growth, and growth in their ratio are different measures; the exact ratio change is not subtraction.

Source: IC3 2016, PDF p. 22; IC3 2017, PDF p. 23; FRED AZNGSP

## Slide 9: Reported losses rose faster than economic output

Suggested time: 2 minutes

The graph uses two panels so dollars lost and economic output retain their own units. Both y-axes start at zero; do not compare the slopes visually as if they had the same unit. Read the numbers: the 50-state annual loss total rose from 1.10 billion in 2016 to 18.78 billion in 2025. Combined nominal GDP rose from 18.57 trillion to 30.50 trillion, about 64 percent. The normalized reported-loss measure became about 10.4 times its starting level. That is descriptive of published observations, not an estimate that true fraud incidence multiplied tenfold. Nominal GDP fell in 2020; it did not grow every single year. For the latest interval, reported losses grew 41.5 percent and nominal GDP 5.1 percent. The reported losses remain small relative to GDP, about 0.0616 percent in 2025, but this is neither all economic costs nor evidence that concentrated household or business harm is unimportant. The gap between the two series is a reason to investigate measurement and loss patterns, not a shortcut to attributing an economic cause. More reporting, changing classifications, larger events, and real changes in criminal activity could all affect the loss series. The graph does not identify their contributions. We would need additional evidence before connecting a particular year to a news event or a technological development. An additional breadth check found reported losses grew faster than nominal GDP in 49 of 50 states from 2024 to 2025. This does not depend on taking an unweighted average or selecting the two most extreme states. It remains a comparison of published reported losses, not an inference about unreported crime. Rehearsal reminder: Both rose overall, but losses grew faster. Upward trends alone do not establish a causal or parallel relationship.

Source: IC3 annual 50-state totals; BEA/FRED, annual nominal GDP

## Slide 10: 2024–2025: losses outpaced GDP in 49 states

Suggested time: 2 minutes

The histogram counts states, with horizontal positions showing changes in their reported-loss-to-GDP ratios. It is not a chart of GDP growth itself. The median is 41.7 percent: half the states lie below and half above. The mean is 47.9 percent, pulled upward by a few large increases. These are unweighted state summaries, different from the growth of the combined national ratio. The first quartile is 20.7 and the third is 56.2 percent, so the middle half spans that range. The standard deviation is 47.0 percentage points, describing dispersion rather than uncertainty around a causal estimate. We used the familiar sample convention for that calculation; the states are not a random sample of hidden crime. The 1.5-times-IQR rule flags West Virginia, Rhode Island, Vermont, and Wyoming. Being flagged means unusual within these observations, not false data. Do not impose a normal bell curve on this visibly skewed distribution. Give quartiles an everyday reading: imagine sorting the fifty state changes from smallest to largest. The median marks the middle. The quartiles bracket roughly the central half. The interquartile range measures the distance between those boundaries. It is not a confidence interval, and being outside its outlier fences does not mean a state's observation is impossible. A right tail explains why mean and median tell different stories. Rehearsal reminder: 41.7% is the median change in the loss/GDP ratio for 2024–2025 only — not GDP or decade annual growth.

Source: 50 states; annual IC3 losses / BEA GDP; IQR rule

## Slide 11: State changes point to different reported crime types

Suggested time: 2 minutes

Here the unit is actual dollars, and each panel uses the same millions-of-dollars label. West Virginia's BEC losses increased from 7.88 to 56.10 million dollars. BEC refers to business email compromise, including payment-related deception; it does not make every victim a company. Rhode Island's Credit Card/Check Fraud figure increased from about 250 thousand to 30.02 million dollars. Wyoming's Data Breach figure fell from 21.71 to 1.27 million. These observations identify categories to investigate. They do not establish whether a single event, more reports, reclassification, revisions, or a broad change in underlying activity produced the difference. All three categories lie outside the strict decade-long label intersection, illustrating why long-run comparability and recent state investigations should be separate views. These recent matching labels can be inspected without pretending they match all earlier definitions. Do not compute their share of the annual increase while source totals remain unreconciled. For a bank, a change in BEC-related reporting might prompt questions about business-payment complaints, whereas a change in a consumer scam category might prompt questions about customer support cases. These are hypotheses for follow-up. The public report does not provide the bank's customer base, the share of payments exposed, or the number of confirmed events behind an unusually large loss. Without those denominators, rank is not probability. Rehearsal reminder: State-category snapshots do not fully reconcile with annual totals; these are observations, not proven event causes.

Source: 2024 and 2025 state webpages; source URLs in write-up

## Slide 12: High loss levels and fast growth are different patterns

Suggested time: 2 minutes

This plot uses two features: the latest reported-loss level relative to GDP and its preceding-year growth. Standardization prevents different numeric scales from dominating distance. We tested two through six clusters, using a fixed seed and multiple starts. Three groups had the strongest tested silhouette, around 0.554. One contains 42 states, another West Virginia and Rhode Island, and another six high-level states: Arizona, California, Florida, Hawaii, Nevada, and New Jersey. Cluster numbers have no rank meaning. Category-growth clustering asks a different question, based on separate shared categories. For 2024 to 2025 it chose three groups, but 48 states were together while Delaware and Wyoming stood alone. That is mainly an outlier result, not three equally meaningful business segments. Undefined growth caused three categories to be omitted for that interval, not filled with zero. F1 is not appropriate because no independently correct group labels exist. Repeat-seed agreement checks initialization sensitivity, not real-world truth. K-means measures distance after we choose the variables and their scaling. A different choice of category features or treatment of extreme changes can produce a different grouping. Repeating random seeds tests one sensitivity, not all of them. The singleton result tells us to examine individual observations before naming business segments. The model helps organize questions; it does not make a group economically meaningful simply by producing a label. A further sensitivity check capped each of the two original features at its fifth and ninety-fifth percentiles and refitted the scaling and models. The highest-scoring tested k changed from three to two; partition agreement was only about 0.403 by adjusted Rand index. That is evidence the grouping depends on extreme observations. The original group memberships remain a descriptive result, not a stable segmentation or an operational risk rating. Rehearsal reminder: Groups depend on features and extremes; they are exploratory profiles, not stable risk ratings.

Source: Standardized K-means; tested k=2–6; overall vs category clusters separated

## Slide 13: Use the public signal to ask a business question

Suggested time: 1.5 minutes

Finish with a decision process rather than a prevention slogan. A bank's risk and analytics team could use the West Virginia BEC signal to ask whether its own business-payment disputes or customer reports show a similar pattern. If internal evidence aligns, that can justify a more focused assessment of the process; if not, the bank should not assume its own exposure changed. The same principle applies to rising Tech Support losses: in our 50-state snapshots, losses rose 70.3 percent while reported counts rose 29.8 percent. Financial harm can move differently from volume. The external figures are provisional snapshot observations, not a business-only loss account. We stop after complete state coverage, reproducible calculations, source checks, and exploratory groups. Further causal claims would require incident-level timing, reporting-consistency work, demographic or exposure denominators, and internal business data. The answer is not that GDP measures fraud. The answer is that combining data gives scale and a disciplined way to decide what to investigate next. The stopping rule is part of the conclusion: we have a complete chosen observation window, a reproducible analysis, known source limitations, and a focused business use. We should not keep collecting new dimensions just to make the study sound larger. The most valuable next work would resolve definitions and anomalous snapshots, then connect external signals to measured internal exposure. That is a disciplined boundary between evidence, interpretation, and action. Rehearsal reminder: External signals need internal customer/payment evidence before inferring a bank’s exposure or choosing a response.

Source: IC3 state snapshots; source checks; proposed business workflow

## Slide 14: Appendix: reported volume versus dollars

Appendix: use for questions

Use only if asked or if time remains. Investment losses rose 40.2 percent, with counts up 41.9 percent. Tech Support losses rose 70.3 percent with counts up 29.8 percent. Explain that state-webpage sums do not match report-wide or annual state totals perfectly. For example, the summed 2024 state Tech Support count is 38,437 while the 2024 annual report lists 36,002 for its report-wide table. We have not resolved that discrepancy; do not describe the sources as interchangeable or the webpage sums as verified national totals. This panel is descriptive of the saved source snapshot. A loss-per-count calculation is also not the average loss among confirmed financial-loss victims, because the count can include reports with no dollar loss.

Source: Saved 2024/2025 general state webpages; annual 2024 pp. 9–10

## Slide 15: Appendix: questions you should be ready for

Appendix: use for questions

If asked about an F score, clarify whether the question concerns F1 classification accuracy or an ANOVA F statistic. F1 requires verified labels. An ANOVA performed on the same variables used to construct groups is circular evidence of separation, not independent confirmation. Silhouette measures within-group versus between-group separation for the chosen features. Fixed-k seed stability measures repeatability of clustering. Neither proves natural groups or predicts an outcome. Explain that selecting k among two through six is a limited search, not proof of an objectively true k. If asked why the report includes Other or No Lead Value, say they are retained as shared labels but are broad buckets, so the study does not call their subtotal pure fraud. If asked whether low losses mean low risk, explain underreporting, demographics, economic exposure, and very large isolated events. Explain why we do not fill undefined percentage growth with zero.

Source: Methodology and interpretation limits

## Slide 16: Appendix: sources and reproducibility

Appendix: use for questions

Primary sources are retained in the two JSON files. Cite PDF page numbers, which may differ from printed page labels. The general state webpages use a state selector whose actual option values are saved in the fetched URLs. The annual overall figures and state-webpage category figures are treated as separate snapshots. The write-up includes the three state case URLs and annual-report links. No live news claim, AI-causation claim, company-specific loss estimate, or S&P 500 sector-wide total is asserted. For reproducing the project, place the analysis script alongside source_coverage.json and ic3_report_text.json. The script reads local files and does not need an API key. Use the write-up as the submission and the longer computational analysis as supporting evidence, not as polished prose.

Source: Primary-source inventory in the submission write-up

## Slide 17: Appendix: source checks and discrepancies

Appendix: use for questions

Explain the program in ordinary steps. It saves report text and source links, verifies the requested state in the returned title, extracts victim counts and losses, and checks duplicates and category labels. The state selector initially returned Alabama despite selecting California; a validation check prevented false records. The corrected collector read the actual GET field and saved each completed state. This is a practical example of why successful downloads are not sufficient validation. All 500 reports are present. However, only 23 category sums exactly match annual state totals. We therefore use annual totals for the overall economic-scale comparison and state webpages for category-specific observations. We have not established why the discrepancies exist. The 13 shared labels are a candidate long comparison set, including broad buckets such as Other and No Lead Value. The 2015 PDF has state appendices, but we stop at 2016 rather than introduce an unfinished second extraction method. A source mismatch is a substantive finding about the measurement pipeline. We do not solve it by deleting inconvenient rows, forcing totals to agree, or selecting the larger amount. The preservation of original text and links allows another analyst to inspect the same discrepancy. Completeness means the expected reports are present; consistency and accuracy require separate checks. Those are different qualities of a dataset.

Source: Uploaded report corpus; program reconciliation; 2015 appendix inspection

## Slide 18: Appendix: how the research question developed

Appendix: use for questions

Describe the project's progression as a series of measurement decisions. We first explored company filings to find discussion of fraud and cybersecurity. Keyword frequency was not an event count, and repeated risk language could dominate results. Public filings also did not give this project a standardized fraud-cost account across companies. That made them a poor foundation for the intended quantitative comparison. IC3 state reports offered repeated numeric measures across places and years. We narrowed from an unsupported question about fraud revenue or a causal state-economic effect to descriptive reported-loss patterns. This is a stronger scope, not a claim that IC3 covers every form of fraud. The dataset contains both fraud and other internet-crime categories. Separate the business motivation from what the measurements actually say. The refined question is how reported losses change and which state and category patterns warrant investigation. A useful research question needs an observable unit. The unit here is a state and year, or a state, year, and category. A company's filing paragraph is a different unit. Moving between them without redefining the question would create a misleading story. Explain that changing the source also required changing the claim, rather than treating a state-level pattern as evidence about S&P 500 companies.

Source: Project research progression; original claim not established