> **Presentation qualification:** source notes differ: 2021–2022 allow multiple
> crime types per complaint, while 2024–2025 specify one. Treat five-year category
> growth as a comparison of reported amounts, not fully comparable incidence growth.
> Category totals include international complaints. The [Monday draft](../presentation_draft/README.md)
> uses 2024–2025 for its main comparison and retains the five-year view as background.

# Understand the evidence before expanding the project

## What we are studying now

**Research question:** How do reported complaint frequency and financial loss per
complaint differ across selected fraud categories, and what does that imply for
business fraud-prevention priorities?

**Working thesis:** Complaint volume alone can mislead prevention priorities.
Businesses should consider both frequency and financial severity, while accounting
for reporting gaps and the limits of national complaint statistics.

The professor's “fraud is number two in revenue generation” statement motivated
the project. These data cannot establish that ranking. Victim losses, offender
receipts, profit, and legitimate business revenue are different measurements.
Instead, this project can establish where large reported harm is concentrated,
how the reported measures changed, and why volume and money need separate analysis.
It cannot measure the fraud costs of the S&P 500 or allocate national harm to firms.

The full IC3 taxonomy also includes non-fraud cybercrimes. We focus the business
fraud argument on relevant categories rather than treating every cyberattack as fraud.

## The accounting model

**Reported total loss = reported complaints × reported loss per complaint.**

This is an identity using the same category, year, and source denominator. It is
not a causal model. The ratio includes all source-table complaints, not only
complaints reporting financial losses. It is neither a median nor a probability
that a business will be victimized, and a complaint need not equal one incident
or one unique person. Ratios do not expose the underlying loss distribution.

For example, BEC in 2025 has 24,768 complaints and $3,046,598,558 in reported loss:
$3,046,598,558 / 24,768 = **$123,005 per complaint**. This does not mean the typical
victim lost $123,005, or that every business faces that expected loss.

## Four findings we should be able to explain aloud

All percentages below compare **2024 with 2025**, whose source denominator is
complaints. Dollar values are nominal.

| Category | Complaint change | Loss per complaint change | Total loss change |
|---|---:|---:|---:|
| Investment | +52.3% | −13.6% | +31.6% |
| Business email compromise | +15.5% | −4.8% | +10.0% |
| Phishing/spoofing | −1.0% | +211.3% | +208.3% |
| Personal data breach | +4.0% | −13.0% | −9.5% |

Source: [interpretation_examples.csv](interpretation_examples.csv), calculated
from [metrics.csv](metrics.csv); source pages are retained in each category row.

**1. More reports need not mean more money lost.** Personal data breach complaints
rose while dollars fell. This is compatible with a lower loss ratio, a different
mix of cases, or different reporting; it does not prove controls improved.

**2. Fewer reports need not mean an improving outcome.** Phishing/spoofing is the
opposite pattern. A volume-only dashboard would miss the increase in reported
financial harm. A few large cases, different case mix, and reporting changes
are hypotheses; these aggregate tables do not distinguish them.

**3. Higher total loss need not mean greater severity per complaint.** Investment
losses rose even as loss per complaint declined. BEC shows the same direction.
Percent changes combine multiplicatively: for BEC, approximately
1.155 × 0.952 = 1.100. Adding +15.5% and −4.8% does not give the exact loss growth.

**4. Frequency and monetary rankings differ sharply.** In 2025:

| Category | Complaints | Reported loss | USD loss per complaint |
|---|---:|---:|---:|
| Business email compromise | 24,768 | $3.047 billion | $123,005 |
| Phishing/spoofing | 191,561 | $215.843 million | $1,127 |

Phishing/spoofing has 7.7 times as many complaints; BEC has 14.1 times the dollars.
The loss/complaint ratio is about 109 times greater for BEC. This suggests a reason
to examine payment-verification controls even when invoice/payment-diversion
reports are less numerous. The comparison is not a probability or expected loss
per transaction; business-specific exposure and intervention costs are absent.

The five-year investment loss increase—$1.456 billion to $8.649 billion, or 494%—
is a substantial reported trend. It is not evidence of AI causing 494% growth or
proof of the same change in unreported crime. Earlier count labels and some
category scopes differ, so the clean explanatory examples above use 2024–2025.

## What is new here?

The FBI published the underlying figures. We are not claiming a newly discovered
crime or the first demonstration of these patterns. Our contribution is a
reproducible synthesis: joining annual tables conservatively, checking extraction,
separating overlapping descriptors, and showing how volume and loss severity can
produce different business priorities. That is a defensible original class
analysis without a claim of novelty to the research literature.

The most interesting finding is the disagreement between frequency and dollar
signals, not merely that reported fraud can be expensive. A useful presentation
starts with the conflicting directions above, then explains their arithmetic.

## How to read the state findings

State totals locate complainants who supplied geographic information. They do
not locate offenders or business headquarters and are not population risk rates.
These are all reported internet-crime totals, not a state fraud-only subset.

California's 2021–2025 loss increase is about **$2.447 billion (+199%)**.
West Virginia's is about **$83.195 million (+880%)**. A high percentage increase
can come from a much smaller starting value. Thus, “fastest growth,” “largest
dollar increase,” and “highest risk” are different claims. We can calculate the
first two; we do not have an exposure denominator for the third.

National category totals and state totals are separate margins. We cannot infer
that investment fraud caused California's increase or that a state has an
AI-fraud concentration. That would require joint state-by-crime observations.

## Real-world context already in the source reports

These are documented examples from the study period, not a live review of 2026
headlines and not causal explanations fitted to our five-year data. The relevant
[PDF text excerpts](context/) are retained for review; the uploaded report
checksum is in `uploaded_source_manifest.json`. Narrative recovery figures below
are contextual evidence, not additional observations pooled into the main tables.

**AI and impersonation:** The supplied [2025 IC3 report, pp.39–40](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf#page=39)
describes synthetic profiles, personalized conversations, official-sounding
emails, and cloned voices used in deception. Its AI-related descriptor records
22,364 complaints and $893,346,472 in reported losses. This demonstrates reported
AI-associated harm, not the amount caused by AI or a comparable five-year AI trend.
It overlaps underlying crime types and must not be added to their totals.
The business mechanism is trust: convincing messages can induce transfers even
without a technical compromise. A plausible control is independent verification
using a known contact channel, rather than trusting the incoming message alone.
The dataset does not measure that control's effectiveness.

**Corporate consequences beyond money stolen:** [Coinbase's May 15, 2025 8-K](https://www.sec.gov/Archives/edgar/data/1679788/000167978825000094/coin-20250514.htm)
preliminarily estimated $180–$400 million in remediation and voluntary customer
reimbursements after its disclosed incident. The disclosure illustrates costs
outside a simple stolen-money total; it is not an IC3 observation, final realized
expense, an estimate for all companies, or evidence of AI involvement.

**Response can matter operationally:** The [2025 IC3 report, p.17](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf#page=17)
reports $679,013,183 frozen across 3,900 Financial Fraud Kill Chain incidents,
with $1,163,919,846 in attempted theft. The report describes coordination among
financial institutions and law enforcement and emphasizes immediate reporting.
Frozen funds are not automatically returned funds. These are selected program
cases, not all complaints, and do not establish a causal recovery rate for every
victim or bank. They do support studying the business process of detection,
escalation, transfer recall, and recovery as distinct outcomes.

## What we can propose now

A focused business pilot could combine independently verified payment-instruction
changes with a rapid fraud-escalation procedure. Track attempts, confirmed losses,
verification compliance, detection-to-bank-contact time, frozen versus returned
funds, false positives, and operating costs. Normalize against transaction count
or value if the business has those exposure measures. Do not judge success solely
by fewer complaints: better reporting can initially raise counts.

That proposal follows from the observed severity and documented payment/recovery
mechanisms. Effectiveness remains a question for a pilot with a suitable comparison
group, not a conclusion demonstrated by the IC3 tables.

## Where k-means fits

The selected k=3 (mean silhouette 0.456) describes one transformation of 26 crime
categories in 2025. Raw-versus-log adjusted Rand index is −0.034, so the assignments
change substantially with transformation. These clusters are an exploratory visual
aid, not proof of three natural fraud families, three levels of danger, or a
prevention solution. The frequency/severity findings stand without clustering.

## What to master before presenting

Be able to explain the denominator for every ratio; distinguish total loss from
loss/complaint; reproduce one annual change; explain the BEC/phishing comparison;
show why the state growth rankings differ; and state which claims require data
we do not have. Distinguish an observed pattern, a plausible mechanism, and a
measured intervention effect. Those are three different levels of evidence.

## Future work if time and access were unlimited

Population-adjusted state comparisons belong here, not in the current project
requirements. Other extensions include transaction/exposure denominators,
inflation adjustment, joint state-by-crime data, company-level loss/recovery and
control-cost panels, historical S&P membership, independent reporting surveys,
consistent AI descriptors over time, and controlled evaluations of prevention.
Each addresses a specific missing measurement; collecting more files alone will
not solve those identification problems.

For the current project, keep the dataset fixed and improve interpretation,
source verification, and communication before adding more data or models.
