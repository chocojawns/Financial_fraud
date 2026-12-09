# Presentation defense guide

## The objective and the scenario

This is a simulated briefing using public IC3 data at a national financial-services fraud-risk conference. The audience consists of bank fraud directors, payment-risk managers, compliance leaders, corporate treasury staff, and analytics professionals. You are adopting an analyst's perspective for class, not claiming FBI employment or access to confidential complaint records.

The objective is an accurate, understandable account of what the collected public data support. It is not to make every source agree, obtain a particular clustering result, establish a causal effect, or eliminate every possible audience question.

## The central argument, in thirty seconds

“IC3 records reported internet-crime complaints and losses. BEA state GDP measures economic output. I combined them to put reported losses into economic context, then compared states, years, and selected crime categories. The result identifies where reported harm changed faster than economic activity and where a financial institution might investigate its own exposure. It does not measure how much GDP crime destroyed or how likely a particular customer is to be victimized.”

Lead with actual dollar amounts and familiar growth rates. Introduce normalized comparisons only when comparing states of different economic size or evaluating whether loss growth exceeded economic growth. Do not make the audience learn a ratio before explaining the observation.

## What combining the datasets actually creates

The joined observation has a state, year, published reported loss, and nominal GDP. The derived measure is losses divided by GDP. It describes reported losses relative to annual economic output. It is not a newly observed quantity, independent evidence of causation, or a bank's expected loss rate. All its information comes from its inputs.

The business value is comparative scale. In 2025, raw loss dollars and GDP had a Spearman rank correlation of 0.966: larger economies generally ranked higher in reported loss dollars. After scaling, raw and normalized rankings had rank correlation only 0.207. Nevada moved from eighteenth in raw dollars to first relative to GDP; California moved from first to fifth. This demonstrates that the denominator changes the comparison. It does not establish that the normalized ranking is the correct measure of business exposure.

A bank choosing where to investigate should inspect raw dollars, growth, category patterns, and its own relevant exposure. State GDP does not measure payment volume, customer assets, customer counts, online activity, or the population eligible for a specific scam. Victim-reported location and location of economic production are not perfectly matched concepts. Explain this limitation before treating the ratio as a risk indicator.

## The clearest why-GDP example

In 2025 Nevada reported $302,235,247 in losses with nominal GDP of $281,376,700,000. Louisiana reported $105,440,238 with GDP of $342,321,200,000. The reported-loss amounts per $1 million of output were $1,074.13 and $308.02, respectively: approximately 3.5 times apart. Louisiana had the larger economy, yet Nevada had higher reported losses both in dollars and relative to output. This is the highest–lowest contrast across the 50 states that year, not a typical difference. The percentage shares are 0.1074% and 0.0308%, small relative to GDP. Do not imply a massive GDP effect, adjustment for population, or a 3.5-fold difference in individual risk. This example is on slide 5.

## Three additional checks and what they contribute

**Meaning check:** Compare raw and normalized ranks. The difference above shows that the economic denominator changes what is highlighted. It does not prove GDP normalization removes demographic or reporting differences.

**Breadth check:** In 2024–2025, reported annual losses grew faster than nominal GDP in 49 of the 50 states. For intervals ending in 2017–2025, the corresponding counts were 34, 44, 39, 34, 44, 47, 31, 42, and 49. This is stronger descriptive evidence of breadth than selecting only West Virginia and Rhode Island. These counts are not independent trials supporting a causal or population-inference significance test.

**Fragility check:** The original latest-year two-feature clustering selected k=3, with silhouette 0.554. Capping each feature at its fifth and ninety-fifth percentiles, refitting the scaler, and repeating k=2–6 selected k=2, with silhouette 0.464. Agreement between the partitions was only 0.403 by adjusted Rand index. Therefore, the clustering is sensitive to extreme observations. Keep it exploratory and do not sell it as stable business segmentation. This is a correction to overly strong interpretations, not a reason to conceal the result.

## The calculation you should be able to explain without notes

Arizona reported losses of $20,567,423 in 2016 and $59,366,635 in 2017. The change was $38,799,212. Dividing by the 2016 starting amount gives loss growth of 188.6%. Nominal GDP rose from $313,787,100,000 to $333,099,000,000, or 6.2%. Both increased, but reported losses grew much faster.

Optional normalization: reported losses per $1 million of output increased from $65.55 to $178.23. The percentage growth of that normalized value was 171.9%. It is not 188.6% minus 6.2%; the exact calculation divides the growth factors. It is also not losses of 171.9% of GDP. Expressed as shares of GDP, the levels were approximately 0.00655% and 0.01782%. Their difference was about 0.01127 percentage points, while their relative increase was 171.9%.

Use the same year's dollars in both numerator and denominator. Moving the displayed basis from per million to per billion multiplies both levels by 1,000 and leaves percentage growth unchanged. This is a units transformation, not an additional economic finding.

## Statistics: plain meaning, appropriate interpretation

**Median:** the middle of the sorted observations. For state changes in the annual loss/GDP ratio from 2024 to 2025, it was 41.7%. Half the states had changes below that point and half above. It is not GDP growth or the annualized decade trend.

**Mean:** the arithmetic average. The state-change mean was 47.9%; extreme increases pull it above the median. This is an unweighted state summary, not the combined 50-state result. The aggregate ratio grew 34.7% because it uses summed losses divided by summed GDP, not the mean of state changes.

**Quartiles:** Q1=20.7% and Q3=56.2% bracket the middle half of the observed state changes. Their difference, approximately 35.5 percentage points, is the interquartile range (IQR). It is not a confidence interval.

**Standard deviation:** the report uses the sample convention, dividing by n-1, and obtains 47.0 percentage points. It is a descriptive spread convention here. The observed 50 states are not a random sample of underlying crimes. A different denominator convention would slightly change the descriptive number, not the conclusion about skew and extremes.

**Skewness:** about 2.51 for that latest distribution. The long right tail makes a symmetric normal bell curve an inappropriate default. We show a histogram and boxplot rather than fitting an assumed normal distribution.

**Outlier:** an observation outside Q1 - 1.5×IQR or Q3 + 1.5×IQR. This flags West Virginia, Rhode Island, Vermont, and Wyoming. The rule marks unusual observed changes; it does not establish fraud risk, bad data, or a reason to delete a state.

**Percentage growth:** a comparison with a nonzero starting value. An increase from $1 million to $3 million is 200%; an increase from $100 million to $110 million is only 10% despite a larger dollar increase. Always retain starting dollars and dollar changes. A zero starting value makes ordinary percentage growth undefined; do not impute zero growth.

**K-means:** an exploratory distance-based partition after choosing and standardizing features. Standardization prevents raw numeric units from setting relative weights, but it does not remove outlier influence or make the chosen features substantively correct.

**Silhouette:** compares within-group proximity to separation from other groups. Higher is preferable among the tested designs; it is not accuracy against a correct answer. Testing k=2–6 does not discover an objectively true number of groups.

**Adjusted Rand index:** compares two group assignments while accounting for chance agreement. It helps assess seed repeatability or sensitivity to feature treatment. It does not establish causal, economic, or predictive validity.

**F1 versus F statistic:** F1 evaluates classification against independently known outcomes; our states have no verified true cluster memberships. An ANOVA F statistic on the same variables that constructed the clusters would not independently validate their separation. Neither is a missing badge required to make the descriptive analysis legitimate.

## Likely skeptical questions and direct answers

**Are you measuring all fraud?** No. The annual total covers reported internet crime, broader than fraud, while many fraud incidents are never reported to IC3. The selected categories are a subset of published labels, not an exhaustive fraud taxonomy.

**Did you just reproduce the annual report?** No. The added work joins state-year loss observations to economic scale, compares nine annual intervals, separates volume from dollars, checks cross-source consistency, and tests exploratory grouping. The inputs remain IC3's public figures, and added arithmetic does not create new underlying incidents.

**Does economic growth cause more fraud?** The study does not identify that causal relationship. Nor does rising loss while GDP rises establish that fraud had no effect. We have no counterfactual economy without crime.

**Does a loss/GDP ratio mean lost GDP?** No. A financial loss may involve transfers, cross-border flows, or costs outside the reported amount. GDP measures production, and this study has not traced those economic channels.

**Why nominal rather than real GDP?** Losses are current-dollar figures. Same-year nominal GDP preserves a consistent price basis for economic scaling. An inflation-adjusted dollar trend would require an explicit adjustment to losses as well. The study does not claim its raw long-run dollar series is inflation-free.

**Could an older population explain Florida's figures?** It could be relevant, but this analysis cannot establish the contribution. Testing age-specific risk would require age-specific losses and matching population or exposure denominators. Total population alone would not remove age composition effects.

**Can you predict next year?** Not defensibly from this analysis alone. The short series, reporting shifts, unusual events, and source differences require further work before forecasting. We do not extrapolate a recent jump as a stable growth rate.

**Are your 13 labels identical measures throughout the decade?** We verified exact label presence, not complete semantic stability. Definitions and counting rules can change. These are candidate comparisons with caveats; do not describe them as perfectly consistent fraud types.

**What happened to the missing categories?** They remain in preserved source text and all-category tables. We filter them from the strict long-period comparison. Matching recent categories can still be examined over a shorter period, which is why the three state examples include labels outside the intersection.

**Why did category sums not match annual totals?** Only 23/500 matched exactly. We have documented the discrepancies but have not established their cause. Therefore we keep annual totals and state-category snapshots separate, and do not force or invent an additive explanation.

**Were the large state changes confirmed incidents?** Not in this project. We identified changes in published category figures, not specific verified incident histories. A large value could involve a major event, reporting or classification changes, revisions, or other effects. We cannot choose among those explanations without evidence.

**Can an institution act on a state ranking?** It can use the ranking as an investigation lead, not a direct operational prescription. It must compare relevant internal disputes, reports, losses, payment exposure, and customer data before inferring its own risk or choosing an intervention.

**Why are most states in one category-growth cluster?** The chosen features and extreme percentages produce a solution with 48 states together and Delaware and Wyoming as singleton groups. This is useful mainly for flagging unusual profiles. It is not evidence of three broad natural business segments.

**Is the original GDP clustering robust?** It is repeatable under the stated seed/settings, but not robust to the tail-limiting sensitivity we tested. State that openly. Deterministic software output is not the same as a stable real-world grouping.

**Did technology or AI cause the increases?** That was an initial idea, not a demonstrated finding. The analysis does not estimate AI exposure or identify a causal technology effect. A descriptor reference does not establish causation.

**Is a reported total a mathematical lower bound on true economic harm?** Not a rigorous bound. Underreporting and omitted costs matter, but duplicates, adjustments, and measurement errors also matter. Say “incomplete reported measure,” not an error-free lower bound.

## Responding to interruptions without evasion

Answer the actual question in one sentence, then point to the relevant slide. For example: “No, the 41.7% figure is a change in the loss/GDP ratio for 2024–2025, not GDP growth; slide 10 shows the distribution.” Do not promise that an answer is on the next slide if it is not there.

Introduction: slide 1. Research question: slide 2. IC3 history and intake: slide 3. Reported measures: slide 4. GDP and nominal dollars: slide 5. Dataset scope: slide 6. Data preparation and comparability: slide 7. Units and calculation: slide 8. Overall trend: slide 9. Statistics: slide 10. Recent category examples: slide 11. Clustering: slide 12. Business interpretation: slide 13. Volume-versus-dollar comparison: appendix slide 14. Methodological questions: slide 15. Sources: slide 16. Detailed source checks: slide 17. Research progression: slide 18.

An acceptable expert answer is: “I checked that and the sources do not reconcile, so I have not used the category sum as an exact decomposition.” Another is: “That would need a matching exposure denominator we did not collect.” Knowledgeable restraint is stronger than supplying an unsupported explanation.

## Review disposition and stopping rule

Completed: coverage and duplicates; table structure; within-report count/loss label matching; exact-label intersection; annual/GDP calculations; descriptive distribution; aggregate versus unweighted distinction; category-source reconciliation; rank and breadth checks; cluster-tail sensitivity; source footnotes; consistent wording across deck, write-up, and notes.

Open and explicitly limiting the claims: semantic changes across the decade; explanations of source discrepancies; verification of individual incidents; representativeness of complaints; company-specific exposure; causal macroeconomic effects. These are not repaired by adding more formulas or optimizing for a preferred result.

The objective is satisfied when completed checks are reproducible and the open issues remain visible limits on the claims. Do not call unresolved sources validated truth. Stop expanding the dataset and models. The next human task is a timed rehearsal focused on meaning and defensible boundaries.

## Source pointers

IC3 history and complaint lifecycle: 2011 annual PDF, p. 7. Reporting and classification caveats: 2024 annual PDF p. 44 and 2025 annual PDF pp. 61–62. State examples: exact 2024/2025 state query URLs retained in the JSON and submission write-up. Arizona annual loss sources: 2016 PDF p. 22 and 2017 PDF p. 23. GDP: BEA annual nominal state NGSP series via FRED; source URLs, units, and hashes retained in source_coverage.json. Additional checks are reproducible through the updated iC3Analysis.py using both JSON inputs.
