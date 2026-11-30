> **Presentation qualification:** source notes differ: 2021–2022 allow multiple
> crime types per complaint, while 2024–2025 specify one. Treat five-year category
> growth as a comparison of reported amounts, not fully comparable incidence growth.
> Category totals include international complaints. The [Monday draft](../presentation_draft/README.md)
> uses 2024–2025 for its main comparison and retains the five-year view as background.

# IC3: reported crime frequency, financial severity, and category profiles

## Scope and provenance

Years: 2021–2025; latest cross-section: 2025.
Source method: extraction from annual report PDFs; table lines retained for audit. Each observation retains source URL, PDF page,
source-table line, and report checksum. Category names are preserved except
explicit formatting aliases. This is **IC3 crime-category data**, not a complete
measure of fraud, all victims, S&P 500 losses, or the criminal economy.

Technology descriptors are saved separately in `descriptors.csv` and excluded
from crime-type rankings and k-means. No category totals are presented as the IC3 overall total: categories/tags may
not be additive. Missing values are not zero. The program stops on missing years,
conflicting extraction, inadequate table coverage, or incompatible clustering units.

## Top and bottom 10 — an explicit definition

“Worst” here means **highest reported nominal financial losses** in the latest
year. “Best” is replaced with **lowest reported financial losses**. Low reported
loss does not establish low prevalence, low nonfinancial harm, or safety.
Reporting/detection differences can affect both rankings. These are descriptive
ranks, not significance tests or proof that a category is intrinsically riskier.

### Highest reported losses

| Category | Source count | Reported loss, USD | Loss per source count, USD |
|---|---:|---:|---:|
| Investment | 72,984 | $8,648,617,756.00 | $118,500.19 |
| Business Email Compromise | 24,768 | $3,046,598,558.00 | $123,005.43 |
| Tech/Customer Support | 47,794 | $2,134,675,818.00 | $44,664.10 |
| Personal Data Breach | 67,456 | $1,314,923,988.00 | $19,493.06 |
| Confidence/Romance | 23,159 | $929,287,469.00 | $40,126.41 |
| Government Impersonation | 32,424 | $797,943,193.00 | $24,609.65 |
| Other | 20,031 | $512,146,819.00 | $25,567.71 |
| Non-Payment/Non-Delivery | 56,478 | $503,373,587.00 | $8,912.74 |
| Data Breach | 3,963 | $435,240,992.00 | $109,826.14 |
| Employment | 24,688 | $362,934,762.00 | $14,700.86 |

### Lowest reported losses

| Category | Source count | Reported loss, USD | Loss per source count, USD |
|---|---:|---:|---:|
| Charity | 662 | $7,907,609.00 | $11,945.03 |
| Threats Of Violence | 4,826 | $9,509,532.00 | $1,970.48 |
| Botnet | 715 | $13,859,049.00 | $19,383.29 |
| Sim Swap | 971 | $17,366,758.00 | $17,885.44 |
| Malware | 893 | $19,370,572.00 | $21,691.57 |
| Overpayment | 2,194 | $22,898,075.00 | $10,436.68 |
| Ipr/Copyright And Counterfeit | 2,386 | $26,667,006.00 | $11,176.45 |
| Harassment/Stalking | 21,557 | $27,707,167.00 | $1,285.30 |
| Ransomware | 3,611 | $32,320,105.00 | $8,950.46 |
| Extortion | 89,129 | $122,499,133.00 | $1,374.40 |

![Highest losses](01_highest_reported_losses.png)
![Lowest losses](02_lowest_reported_losses.png)

## Why a category ranks high: frequency versus severity

Loss = count × (loss/count). A large total can result from many reports, high
financial loss per reported count, or both. The average ratio is **not the median
loss** and is not the mean among only people who reported losing money. Preserve
whether the source denominator says victims or complaints; they are not interchangeable.

For consecutive, comparable category-years, `metrics.csv` separates the change
in losses into a count contribution and severity contribution using symmetric
averages. Their sum equals the observed dollar change. This is an arithmetic
explanation, **not evidence of a cause**. No growth is calculated from a zero base
or across a missing year. CAGR uses the four intervals between five annual observations.

- **Employment:** nominal loss CAGR 66.5%.
- **Other:** nominal loss CAGR 61.2%.
- **Investment:** nominal loss CAGR 56.1%.
- **Government Impersonation:** nominal loss CAGR 53.8%.
- **Lottery/Sweepstakes/Inheritance:** nominal loss CAGR 28.5%.

All dollar trends are **nominal**, not inflation adjusted. A future real-dollar
analysis must use a documented price index and base year. Name matching alone
does not prove category definitions remained constant; review report footnotes.

![Loss trends](03_loss_trends.png)
![Count trends](04_frequency_trends.png)
![Loss severity](05_loss_per_count.png)

## K-means and the best tested k

Clustering uses latest-year **categories**, not just five annual observations.
Features: log1p(source count) and log1p(loss/source count), then StandardScaler.
Total loss is not added as a third feature because it is determined by those two.
K-means uses 20 initializations for each of five seeds. The selected k is
**3**, with mean silhouette **0.456**,
the highest among tested k=2–8.
This is not proof of a globally optimal k or natural crime families. Cluster IDs
are display labels, not an ordering from best to worst.
Silhouette cannot evaluate k=1, so the best of k=2–8 does not establish that
separate groups exist. Weak separation or instability can argue against using
clusters as a substantive conclusion.

Raw-versus-log adjusted Rand index: -0.034.
Seed diagnostics and group sizes are in `silhouette_scores.csv`; real-unit
medians are in `cluster_profiles.csv`. These do not establish causal mechanisms.

| Cluster | Categories | Median source count | Median USD loss/count | Relative profile | Example categories |
|---|---:|---:|---:|---|---|
| 1 | 6 | 44,076.5 | $1,672.44 | higher volume / lower severity | Extortion; Harassment/Stalking; Identity Theft; Non-Payment/Non-Delivery; Phishing/Spoofing |
| 2 | 7 | 971.0 | $11,945.03 | lower volume / lower severity | Botnet; Charity; Ipr/Copyright And Counterfeit; Malware; Overpayment |
| 3 | 13 | 23,159.0 | $25,567.71 | higher volume / higher severity | Advanced Fee; Business Email Compromise; Confidence/Romance; Credit Card/Check Fraud; Data Breach |

Higher/lower means relative to the latest-year median category, not absolute risk.
For high-volume profiles, scalable verification and reporting processes may be
worth testing. For high-financial-severity profiles, independent checks and dual
authorization for high-value transfers may be priorities. These are proposals,
not measured effects. Low monetary profiles can still involve severe nonfinancial harm.

- Cluster assignments change materially without the log transform. Feature choices matter.

![Silhouette scores](06_silhouette.png)
![Cluster profiles](07_clusters.png)

## What this matters for in the real world

A high-volume/lower-loss profile suggests scalable verification and reporting
controls; a lower-volume/high-severity profile suggests strong checks before
large transfers. These are proposed operational interpretations, not findings
that a particular intervention will work. Use category mechanisms and verified
case evidence before choosing a control.

- **Business email compromise:** payment-instruction deception can divert business
  funds. Proposed controls include independent callbacks using known contact
  details and dual approval for changed payment instructions. Evaluate the share
  of verified changes, attempted/confirmed diversion, and response time—not fewer
  complaints as the sole success metric.
- **Investment fraud:** high claimed returns and deceptive investment arrangements
  can cause large individual losses. Independent registration checks and review
  of transfer requests are possible interventions. Evaluate verified prevented
  losses, false positives, and access/customer costs in a pilot.
- **High-volume impersonation/phishing:** strong authentication and easy reporting
  can address many attempts. More reports after a reporting improvement can mean
  better detection, not worsening harm.

An external corporate example is [Coinbase's May 2025 SEC disclosure](https://www.sec.gov/Archives/edgar/data/1679788/000167978825000094/coin-20250514.htm),
which preliminarily estimated $180–$400 million of remediation and voluntary
customer reimbursements after an incident. This is **not an IC3 observation** and
is not assigned to an IC3 crime category here. It illustrates costs beyond money
stolen and the distinction between an estimate, reimbursement, and realized loss.

The public can face direct losses, business disruption, and costs of prevention
and response. This dataset does not measure S&P 500 returns, market-wide valuation
changes, or causal effects on markets. Those would require dated events and
separate financial-market data. Reported losses are not criminal revenue.

## Proposed solution and how to test it

Use the volume/severity profile to choose a narrow, measurable control pilot.
Define the intervention and a comparison group; track realized loss per transaction
or another matched exposure denominator, verification compliance, detection,
false positives, and recovery time. Check for displacement into other methods.
Two corporate illustrations show why reported crime losses are not all business
costs. Coinbase's [May 2025 SEC filing](https://www.sec.gov/Archives/edgar/data/1679788/000167978825000094/coin-20250514.htm)
disclosed a preliminary $180–$400 million remediation/customer-reimbursement
estimate. Fifth Third's [July 2024 SEC filing](https://www.sec.gov/Archives/edgar/data/35527/000003552724000186/fitb-20240709.htm)
disclosed separate $15 million and $5 million civil penalties in consumer-financial
matters, without the specified admissions. Those are different accounting/legal
measures, not observations added to IC3 totals or proof of BEC specifically.
They illustrate possible operational, legal and customer impacts; this dataset
does not estimate their effect on stock prices or market returns.

This study can prioritize that pilot, but cannot claim it reduces fraud before
the intervention is evaluated. Clustering itself is not a fraud-prevention solution.

## Presentation plan

1. Define reported count, reported loss, loss/count, source population, and missingness.
2. Show five-year trends and the frequency/severity decomposition.
3. Show highest and lowest financial-loss categories with reporting limitations.
4. Explain feature scaling, show silhouette scores, then describe the cluster profiles.
5. Connect one verified mechanism/example to a testable prevention proposal.
6. State what the data cannot establish. Do not claim the “second-largest revenue” ranking.

## Reproducibility

`normalized_data.csv` includes source evidence; `metrics.csv` includes calculations;
`category_trends.csv`, rankings, cluster assignments, seed diagnostics, sensitivity,
and excluded rows accompany this report. Graphs have PNG and SVG copies.
State tables, metrics, rankings and three additional graphs are in `states/`.
`research_data.json` combines categories, descriptors, states, calculated metrics,
clustering diagnostics, and limitations. State and category margins cannot reveal
state-by-crime patterns. State totals are not population risk rates.
If supplied with an OpenAI key, the program also saves `AI_ANALYSIS_DRAFT.md`;
that optional interpretation requires human review and does not compute the math. For full definitions and caveats, read the original linked
IC3 annual report pages and notes before using these findings for a grade.
