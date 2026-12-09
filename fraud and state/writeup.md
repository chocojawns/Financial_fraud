# Reported Internet-Crime Losses and State Economies
## Reported internet-crime losses, economic context, and business investigation

### Research question and main finding
How did reported internet-crime losses change across the 50 U.S. states from 2016–2025, and which patterns warrant closer investigation by financial institutions?

The study finds that published reported losses increased much faster than nominal state economic output, while recent state patterns differed by reported crime category. These are descriptive findings about public reports. They do not estimate all fraud, criminal revenue, business-only losses, or a causal reduction in gross domestic product (GDP). The original claim that fraud ranks second in revenue generation was not established and is not a premise of the analysis.

### 1. Why the source matters
The FBI's Internet Crime Complaint Center (IC3) was established on May 8, 2000 as the Internet Fraud Complaint Center and renamed three years later to reflect a broader internet-crime scope. The 2011 annual report, PDF page 7, describes its origins and complaint lifecycle. Complaints provide information that analysts can review, connect, and refer to investigators. An annual report is a public summary rather than the underlying complaint database.

Consequently, these figures measure what was reported, recorded, and published. They are not a census of all crime. The 2025 Appendix C states that classifications and adjusted losses can evolve; location depends on information supplied; complaint counts are not counts of unique filers; and repeated complaints are possible. Some loss categories omit substantial economic costs. Its ransomware note, for example, excludes estimated lost business, time, wages, equipment, and third-party remediation costs. No uniform relationship between reported direct losses and total social cost can be assumed.

The project initially explored fraud and cybersecurity disclosures in SEC EDGAR filings. Keyword frequency and company narrative did not provide a standardized company-level fraud-cost measure for the research question. The project therefore moved to repeated public state observations. This change narrowed the question to what the data can measure rather than treating words in filings as incident counts.

### 2. Dataset and scope
The collected corpus includes 15 annual PDF reports for 2011–2025 and 500 general state reports for 2016–2025: 50 states in each of ten years. The main analysis uses 2016–2025, which supplies nine consecutive annual intervals. District of Columbia, territories, foreign and unknown locations are excluded from the 50-state aggregates. The 2015 annual PDF contains state appendices, but incorporating them would require another extraction layout. The study stops at complete 2016–2025 webpage coverage instead of extending a partially validated parser.

Two source files have separate roles. source_coverage.json contains extracted annual state-loss totals, references, and BEA state GDP data accessed through FRED. ic3_report_text.json preserves annual PDF text and state-webpage snapshots with source links and titles. General state victim-location tables are used; alleged-perpetrator or subject-location tables are not substituted. Cryptocurrency and AI descriptors are excluded from category sums because they can overlap crime types. Specialized elder and cryptocurrency reports are not added to general annual totals.

State GDP originates with the Bureau of Economic Analysis and is distributed through FRED's annual nominal NGSP series. Source values in millions of dollars are multiplied by one million before joining on state and year. Nominal GDP and reported losses are both in current dollars. This permits same-year economic scaling, but long-run dollar increases remain influenced by price changes. GDP measures production, not the money available for crime and not the net cost of crime.

### 3. Validation and unresolved discrepancies
The collector verified returned state titles, preserved source URLs, checkpointed completed records, and avoided duplicate state/year observations. A dropdown initially displayed California while the returned report remained Alabama; checking the report title prevented saving that mismatch. The final corpus has all 500 expected state/year records. Every report's victim-count and victim-loss tables could be parsed, with matching category labels between the tables.

Matching labels were not equivalent to complete source reconciliation. Only 23 of 500 category sums exactly matched the annual state-loss totals. The 2025 sum across all state-webpage crime categories was $18,774,779,516, compared with $18,776,601,256 in annual state totals, a difference of $1,821,740. Earlier discrepancies were larger. Oregon's 2024 category sum was $586,250,124 versus an annual state total of $144,160,344. The cause has not been established. Possible explanations must be investigated rather than selected for convenience.

The sources are also not interchangeable with report-wide tables. For example, summed 2024 state-webpage Tech Support counts are 38,437, while the 2024 annual report's complaint table lists 36,002. Therefore state-category results below describe the saved webpage snapshots, not verified national report-wide totals. Annual totals remain the input for overall state-loss and GDP comparisons. No exact category attribution to annual total changes is claimed.

### 4. Comparable labels and calculation choices
Thirteen labels occur in every state's victim tables throughout 2016–2025: Advanced Fee; Employment; Extortion; Government Impersonation; IPR/Copyright and Counterfeit; Identity Theft; Investment; No Lead Value; Non-payment/Non-Delivery; Other; Personal Data Breach; Ransomware; and Tech Support. Forty-four other distinct labels occur only in some years. States within the same year share a category set, but the category set changes across years.

The intersection provides a candidate long-term comparison set, not a proof of unchanged definitions. Other and No Lead Value are broad reporting buckets rather than distinct fraud schemes. A subtotal of selected labels must not be called total fraud. Recent comparisons can examine additional matching labels, such as BEC, without assuming they are equivalent to differently named older categories. The 2024 and 2025 appendices specify one crime type per complaint; earlier classification practices require caution. Missing categories are not assigned zero.

For a consecutive interval, dollar change equals the later value minus the earlier value. Percentage change equals that difference divided by the earlier value, multiplied by 100. A zero starting value makes percentage growth undefined, even when the dollar change is meaningful. The program leaves it missing. It sorts within state and category and checks consecutive years so it does not compare unrelated states or skip a missing year silently.

For optional economic scaling, reported losses are divided by nominal GDP. Multiplying by one million expresses dollars of reported losses per million dollars of annual economic output. Changing a display from per million to per billion changes only the displayed level, not the percentage growth of that ratio. The exact ratio-growth formula is [(1 + loss growth)/(1 + GDP growth) - 1] × 100, with growth rates entered as decimals. This is not simply subtracting growth percentages.

### 5. Findings: start with dollars, then add context
The practical reason to use GDP is comparing losses across differently sized economies. In 2025, Nevada reported $302,235,247 in losses with nominal GDP of $281,376,700,000; Louisiana reported $105,440,238 with GDP of $342,321,200,000. Per $1 million of output, reported losses were $1,074.13 in Nevada and $308.02 in Louisiana, approximately a 3.5-fold contrast. These are the highest and lowest GDP-scaled loss shares among the 50 states in that year, not a typical difference or a victimization-risk ratio. The corresponding shares were 0.1074% and 0.0308% of output. Their small absolute size must not be recast as proof of large GDP damage. Population composition, business exposure, and reporting behavior are not controlled by GDP normalization.

Across the 50 states, published annual losses rose from $1,098,987,405 in 2016 to $18,776,601,256 in 2025. Combined nominal GDP rose from $18.57 trillion to $30.50 trillion, approximately 64.3%. The reported-loss-to-GDP ratio became about 10.4 times its starting level. These observations describe published nominal figures; they do not prove a tenfold increase in underlying fraud incidence or severity independent of reporting changes. Nominal GDP fell in 2020, so it would be incorrect to claim output rose every year.

From 2024 to 2025, reported annual state losses increased approximately 41.5%, versus nominal GDP growth of 5.1%. The aggregate loss/GDP ratio rose 34.7%. This aggregate uses summed losses divided by summed GDP, not an unweighted average of state ratios. Reported annual losses were approximately 0.0616% of combined GDP in 2025. That small share should prevent exaggerated claims of measured macroeconomic damage, while not minimizing concentrated individual losses or costs absent from IC3.

Arizona illustrates the units clearly. Reported losses increased from $20.57 million in 2016 to $59.37 million in 2017, or 188.6%. GDP increased from $313.79 billion to $333.10 billion, or 6.2%. On a fixed scale of one million dollars of output, reported losses rose from about $66 to $178. That comparison is why the loss/GDP ratio increased 171.9%. It does not mean GDP grew 171.9%, losses equaled that share of GDP, or a business loses $178 per million of revenue.

### 6. Statistical distribution and unusual states
For 2024–2025 changes in each state's annual loss/GDP ratio, the median was 41.7% and the unweighted mean was 47.9%. The first and third quartiles were 20.7% and 56.2%, respectively. The middle half of states therefore fell between those quartiles. The sample-convention standard deviation was 47.0 percentage points and skewness was about 2.51, showing a right-skewed distribution rather than justifying a normal bell curve.

Using observations below Q1 - 1.5×IQR or above Q3 + 1.5×IQR flagged Rhode Island, Vermont, West Virginia, and Wyoming. This is an exploratory rule, not proof of data error or a probabilistic risk classification. West Virginia's ratio increased 264.0%, Rhode Island's 187.6%, and Wyoming's fell 41.8%. Negative growth does not imply negative losses. In Wyoming, annual reported losses fell about 40.6% while GDP increased about 2.0%. The median 41.7% is specific to that one interval; it is not an annualized decade trend or GDP growth.

### 7. Category snapshots explain what to investigate
Across saved 50-state webpages, Investment losses rose from $5.51 billion in 2024 to $7.72 billion in 2025, approximately 40.2%; category counts grew 41.9%. Tech Support losses rose from $1.25 billion to $2.13 billion, approximately 70.3%, while counts grew only 29.8%. The latter shows why volume and financial harm should be inspected separately. Loss divided by the category count is not necessarily average loss among confirmed loss-bearing victims, because some counted complaints may report no financial loss. These snapshot results remain subject to the source discrepancies described above.

Three recent examples provide a focused path from aggregate patterns to specific reported categories. West Virginia's BEC losses rose from $7,880,225 to $56,102,157. Rhode Island's Credit Card/Check Fraud losses rose from $250,201 to $30,022,231. Wyoming's Data Breach losses fell from $21,710,254 to $1,270,841. These observations are leads for source and incident investigation, not established explanations of annual overall changes. Neither individual incidents nor business-versus-household shares were identified. Differences may reflect a few large cases, broader changes, reporting behavior, revisions, or classification, but this study cannot distinguish them.

### 8. Clustering: useful exploration, limited confirmation
The latest overall-profile clustering uses standardized annual loss/GDP levels and their preceding-year growth. Testing k=2 through k=6 selected k=3 by silhouette score, approximately 0.554. One group contains 42 states, one contains West Virginia and Rhode Island, and one contains Arizona, California, Florida, Hawaii, Nevada, and New Jersey. These groups distinguish a high reported level from rapid growth. They are not ordered risk grades.

A different analysis clusters states by percentage changes in shared-category losses separately for each interval. For 2024–2025, three features were omitted because percentage change was undefined for at least one state: IPR/Copyright and Counterfeit, No Lead Value, and Ransomware. Missing growth was not replaced by zero. With the remaining ten features, the strongest tested solution was three clusters with silhouette about 0.48, consisting of 48 states together and Delaware and Wyoming separately. Singleton groups and extreme percentage changes make this principally an outlier result, not strong business segmentation.

The updated program reports minimum cluster size and fixed-k agreement across alternative random seeds using adjusted Rand index. This checks initialization repeatability, not stability under new data or alternative feature designs. Cluster numbers are refitted each interval and cannot be treated as permanent trajectories; usable feature sets can also differ. F1 classification scores are inappropriate without independently correct class labels. An ANOVA F test on the same features used to construct clusters would not provide independent validation. No forecasts or causal significance claims are made.

### 9. Business relevance and stopping point
A financial institution's risk and analytics team could use the state/category signals to prioritize investigation, then compare them with its own payment disputes, customer complaints, reimbursements, and business-payment exposure. A West Virginia BEC increase suggests a question for business-payment review; it does not show that the bank's own customers experienced that increase, that all BEC victims were businesses, or that a specific budget response is warranted. Public external data establish context, while internal evidence must establish operational exposure.

The study stops after complete 2016–2025 state coverage, reproducible extraction, explicit source discrepancy checks, descriptive changes, and exploratory grouping. More collection is not a substitute for resolving interpretation. Further work should first review definitions and source revisions, resolve anomalous observations, and obtain incident-level or internal exposure data. Demographic comparisons would need matching age-specific denominators; statewide population alone would not establish age-adjusted risk. No claim about AI causing changes, state policy effectiveness, or the causal economic cost of crime is supported here.

The contribution beyond repeating an annual report is a reproducible cross-year, cross-state comparison linked to economic scale, with separate views of volume, reported dollars, source consistency, and unusual profiles. The defensible conclusion is that reported financial harm and economic growth can move differently, and that selected state/category patterns identify focused questions for businesses to investigate. It is not a measurement of fraud's effect on GDP.

### 10. Additional robustness and business-meaning checks
The combined loss/GDP measure is a derived scale indicator, not an independently observed measure of damage. Its incremental use can be checked. In 2025, the rank correlation between raw state losses and GDP was approximately 0.966: larger economies generally occupied higher raw-loss ranks. The rank correlation between raw-loss rankings and GDP-scaled-loss rankings was only about 0.207. For example, Nevada moved from eighteenth in raw loss dollars to first after scaling, while California moved from first to fifth. These observations show that the choice of business question and denominator changes the comparison. They do not prove GDP is the appropriate exposure denominator for any particular institution or that a normalized ranking is a victimization-risk ranking.

A breadth check found losses grew faster than GDP in 49 of 50 states in 2024–2025. Across the nine annual intervals ending in 2017 through 2025, the counts were 34, 44, 39, 34, 44, 47, 31, 42, and 49, respectively. Thus the latest published pattern is geographically broad, not solely an artifact of averaging extreme increases. The counts are descriptive observations, not independent Bernoulli trials for a significance test.

A sensitivity check of the latest overall two-feature clustering capped each feature at its fifth and ninety-fifth percentiles, then refitted StandardScaler and k=2–6 K-means using random_state=42 and n_init=10. The best tested k changed from three to two, with the latter silhouette approximately 0.464. Adjusted Rand agreement between the two partitions was approximately 0.403. The sensitivity result limits any claim of stable state segmentation; the original labels are retained only as an exploratory organization of the unmodified data. These three checks address meaning, breadth, and fragility, rather than adding statistical tests without a decision purpose.

### Primary sources and reproducibility
1. FBI IC3, 2011 annual report, PDF p. 7 (history and complaint lifecycle): https://www.ic3.gov/AnnualReport/Reports/2011_IC3Report.pdf
2. FBI IC3, annual PDFs for 2016–2025: https://www.ic3.gov/AnnualReport/Reports/ — source page numbers for extracted annual state losses are retained in source_coverage.json.
3. FBI IC3, 2024 annual report, PDF pp. 9–10 (report-wide counts and losses), p. 44 (methodology): https://www.ic3.gov/AnnualReport/Reports/2024_IC3Report.pdf
4. FBI IC3, 2025 annual report, PDF pp. 61–62 (descriptors and methodological limitations): https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf
5. State case snapshots: West Virginia 2024/2025, Rhode Island 2024/2025, Wyoming 2024/2025. Exact query URLs are listed below.
6. BEA annual state nominal GDP, distributed through FRED; example Arizona: https://fred.stlouisfed.org/series/AZNGSP . Source series, units, download URLs, and hashes are retained in source_coverage.json.
7. Local analysis: iC3Analysis.py with source_coverage.json and ic3_report_text.json. No API key or live request is required for analysis. Code and preserved sources support reproducibility, not independent verification of underlying complaint records.

2025 West Virginia: https://www.ic3.gov/AnnualReport/Reports/2025State/?s=55

2025 Rhode Island: https://www.ic3.gov/AnnualReport/Reports/2025State/?s=44

2025 Wyoming: https://www.ic3.gov/AnnualReport/Reports/2025State/?s=57

2024 West Virginia: https://www.ic3.gov/AnnualReport/Reports/2024State/?s=55

2024 Rhode Island: https://www.ic3.gov/AnnualReport/Reports/2024State/?s=44

2024 Wyoming: https://www.ic3.gov/AnnualReport/Reports/2024State/?s=57
