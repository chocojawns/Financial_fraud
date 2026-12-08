"""Build the meeting figures and PDF from the existing, source-checked CSVs."""
from pathlib import Path
import os
os.environ.setdefault('MPLCONFIGDIR', '/tmp/ic3-presentation-mpl')
os.environ.setdefault('XDG_CACHE_HOME', '/tmp/ic3-presentation-cache')
from xml.sax.saxutils import escape
import re
import json
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / 'analysis' / 'ic3_2021_2025'
FOCUS = ['Investment', 'Business Email Compromise', 'Phishing/Spoofing']
DISPLAY_NAMES = {'Investment': 'Investment fraud', 'Business Email Compromise': 'Business email compromise', 'Phishing/Spoofing': 'Phishing/spoofing'}
metrics = pd.read_csv(SOURCE / 'metrics.csv')
latest = metrics[metrics.year == 2025].set_index('category').loc[FOCUS]
prior = metrics[metrics.year == 2024].set_index('category').loc[FOCUS]

# Check every core figure against a second table in the supplied 2025 PDF.
for page, field in [(25, 'reported_count'), (26, 'reported_loss_usd')]:
    text = (ROOT / 'ic3/tests/fixtures' / f'2025_comparison_{page}.txt').read_text()
    for name in FOCUS:
        source_name = 'BEC' if name == 'Business Email Compromise' else name
        match = re.search(r'^\s*' + re.escape(source_name) + r'\s+(\$?[\d,]+)\s+(\$?[\d,]+)', text, re.M)
        assert match, (page, name)
        assert int(match.group(1).replace('$', '').replace(',', '')) == int(latest.loc[name, field])
        assert int(match.group(2).replace('$', '').replace(',', '')) == int(prior.loc[name, field])

comparison = latest[['reported_count', 'reported_loss_usd', 'loss_per_reported_count_usd',
                     'count_yoy_percent', 'loss_yoy_percent', 'count_page', 'loss_page',
                     'source_url', 'source_sha256']].copy()
comparison['reported_count_2024'] = prior.reported_count
comparison['reported_loss_2024_usd'] = prior.reported_loss_usd
comparison['loss_per_complaint_2024_usd'] = prior.loss_per_reported_count_usd
comparison['loss_per_complaint_change_percent'] = 100 * (
    latest.loss_per_reported_count_usd / prior.loss_per_reported_count_usd - 1)
comparison['loss_change_usd'] = latest.reported_loss_usd - prior.reported_loss_usd
for name in FOCUS:
    count_ratio = latest.loc[name, 'reported_count'] / prior.loc[name, 'reported_count']
    severity_ratio = latest.loc[name, 'loss_per_reported_count_usd'] / prior.loc[name, 'loss_per_reported_count_usd']
    assert abs(count_ratio * severity_ratio - latest.loc[name, 'reported_loss_usd'] / prior.loc[name, 'reported_loss_usd']) < 1e-10
comparison['display_label'] = [DISPLAY_NAMES[name] for name in comparison.index]
comparison.to_csv(HERE / 'core_evidence.csv')

plt.rcParams.update({'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False})
labels = ['Investment fraud', 'Business email\ncompromise', 'Phishing /\nspoofing']
fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
for ax, field, divisor, unit in [(axes[0], 'reported_count', 1000, 'Reported complaints (thousands)'),
                                 (axes[1], 'reported_loss_usd', 1e9, 'Reported losses (USD billions; nominal)')]:
    values = latest[field] / divisor
    bars = ax.barh(labels, values, color=['#225c85', '#cb682b', '#558b6e'])
    ax.invert_yaxis()
    ax.set_xlabel(unit)
    ax.set_xlim(0, values.max() * 1.22)
    for bar, value in zip(bars, values):
        ax.text(value + values.max() * .025, bar.get_y() + bar.get_height()/2, f'{value:,.2f}' if divisor == 1e9 else f'{value:,.1f}', va='center')
    ax.grid(axis='x', alpha=.15)
fig.suptitle('2025: complaint volume and reported financial harm rank differently', fontsize=14)
fig.tight_layout()
for ext in ('png', 'svg'):
    fig.savefig(HERE / ('01_frequency_and_loss.' + ext), dpi=180, bbox_inches='tight')
plt.close(fig)

investment = metrics[metrics.category == 'Investment'].sort_values('year')
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(investment.year, investment.reported_loss_usd / 1e9, marker='o', color='#225c85', linewidth=2)
for row in investment.itertuples():
    ax.annotate(f'${row.reported_loss_usd / 1e9:.2f}B', (row.year, row.reported_loss_usd / 1e9), xytext=(0, 12), textcoords='offset points', ha='center')
ax.set_xticks(investment.year)
ax.set_ylim(0, 10)
ax.set_ylabel('Reported losses (USD billions; nominal)')
ax.set_xlabel('Annual report year; reporting/classification descriptions changed')
ax.set_title('Investment fraud: rising reported dollar amounts, with comparability limits')
ax.grid(alpha=.15)
fig.tight_layout()
for ext in ('png', 'svg'):
    fig.savefig(HERE / ('02_investment_background.' + ext), dpi=180, bbox_inches='tight')
plt.close(fig)

# Embed the bundled fonts so the PDF renders consistently across machines.
font_folder = Path(matplotlib.get_data_path()) / 'fonts' / 'ttf'
for name, filename in [('DeckSans','DejaVuSans.ttf'), ('DeckSansBold','DejaVuSans-Bold.ttf'),
                       ('DeckSansItalic','DejaVuSans-Oblique.ttf'), ('DeckSansBoldItalic','DejaVuSans-BoldOblique.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(font_folder / filename)))
pdfmetrics.registerFontFamily('DeckSans', normal='DeckSans', bold='DeckSansBold', italic='DeckSansItalic', boldItalic='DeckSansBoldItalic')
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='SlideTitle', fontName='DeckSansBold', fontSize=23, leading=27, textColor=colors.HexColor('#173c57'), spaceAfter=14))
styles.add(ParagraphStyle(name='BodySlide', fontName='DeckSans', fontSize=13, leading=19, spaceAfter=12))
styles.add(ParagraphStyle(name='SmallSlide', fontName='DeckSans', fontSize=9, leading=12, textColor=colors.HexColor('#4e5960'), spaceAfter=6))
styles.add(ParagraphStyle(name='TableSlide', fontName='DeckSans', fontSize=11, leading=14))

def para(text, small=False):
    return Paragraph(text.replace('&', '&amp;'), styles['SmallSlide' if small else 'BodySlide'])

def grid(rows, widths):
    wrapped = [[Paragraph(escape(str(cell)), styles['TableSlide']) for cell in row] for row in rows]
    table = Table(wrapped, colWidths=widths, hAlign='LEFT')
    table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e5edf3')),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),10),('TOPPADDING',(0,0),(-1,-1),8),('LINEBELOW',(0,0),(-1,-1),.4,colors.HexColor('#cbd5dc'))]))
    return table

slides = []
slides.append(('Fraud reported to the FBI: losses and business exposure', [
    para('<b>Monday, November 30, 2026 — advisor draft; possible presentation Wednesday, December 2</b>'),
    para('<b>Question:</b> What do FBI-collected fraud complaints show about reported financial losses, and which business activities and types of businesses are exposed to these fraud methods?'),
    para('<b>Source:</b> the FBI Internet Crime Complaint Center (IC3). Five annual reports, 2021–2025; main comparison 2024–2025.'),
    para('<b>Focus:</b> investment fraud, business email compromise (BEC), and phishing/spoofing. Financial patterns come from the tables; business examples come from the fraud mechanisms.'),
    para('<b>Industry question:</b> these tables do not identify which industries lose the most. Crime type is not an industry classification. We can explain exposure pathways without inventing an industry ranking.'),
    para('Amounts are reported victim losses, not a complete measure of business costs. Category totals include individual and international complainants.', True)]))
slides.append(('What these fraud labels and numbers mean', [
    para('<b>Investment fraud:</b> deceptive investment offers based on false information. Investors are the direct victims; the category does not mean legitimate companies making investments.'),
    para('<b>Business email compromise:</b> deceptive communications that induce unauthorized payments. The FBI definition covers businesses and individuals dealing with suppliers or wire transfers.'),
    para('<b>Phishing/spoofing:</b> messages or calls impersonating a legitimate company to obtain personal, financial, or login information. This can facilitate fraud; not every complaint reports money lost.'),
    para('<b>Measurement:</b> complaints, reported nominal USD losses, loss/complaint, and annual changes. Loss/complaint is not median loss or a probability of victimization.'),
    para('<b>Program:</b> pair table values by category; keep pages and hashes; separate overlapping descriptors; calculate in Python. Twelve focal figures match a second source table.'),
    para('Definitions: 2025 pp.59–60; core tables pp.7–8 and comparison pp.25–26. Classification notes differ across the five years, so the main annual comparison is 2024–2025.', True)]))
slides.append(('Finding 1: the volume ranking misses monetary severity', [
    Image(str(HERE/'01_frequency_and_loss.png'), width=710, height=297),
    para('<b>Phishing/spoofing has 7.7× as many complaints as BEC; BEC has 14.1× the reported dollars.</b>'),
    para('This is a comparison of reported category aggregates—not a business victimization probability or an intervention effectiveness estimate.', True),
    para('Sources: 2025 IC3 report pp.7–8; cross-check pp.25–26. Exact numbers: core_evidence.csv.', True)]))
change_rows = [['2024–2025 change', 'Complaints', 'USD loss / complaint', 'Total reported loss']]
for name in FOCUS:
    r = comparison.loc[name]
    change_rows.append([DISPLAY_NAMES[name], f'{r.count_yoy_percent:+.1f}%', f'{r.loss_per_complaint_change_percent:+.1f}%', f'{r.loss_yoy_percent:+.1f}%'])
slides.append(('Finding 2: rising losses do not always mean rising severity', [
    grid(change_rows,[220,130,180,180]), Spacer(1,16),
    para('<b>Investment fraud:</b> more complaints, lower loss/complaint, higher total loss. Reported losses rose by $2.078 billion.'),
    para('<b>Phishing/spoofing:</b> slightly fewer complaints, much higher loss/complaint and total loss.'),
    para('<b>Accounting identity:</b> total loss = complaint count × loss/complaint. The identity explains the arithmetic; it does not identify causes.'),
    para('Changes can reflect case mix, large losses, detection, reporting, or actual harm. These aggregate data cannot separate those explanations.', True)]))
business_rows = [
    ['Fraud method', 'Exposed business activity', 'Illustrative business types'],
    ['BEC / payment deception', 'Supplier payments and changed bank instructions', 'Wholesalers, construction firms, professional-service firms'],
    ['Investment fraud', 'Investment offers and customer relationships', 'Brokerages, investment platforms, financial advisers'],
    ['Phishing / spoofing', 'Customer logins, employee credentials and brand identity', 'Banks, online retailers, payment services; any business with online accounts'],
]
slides.append(('Which business activities are exposed?', [
    grid(business_rows,[170,245,295]), Spacer(1,12),
    para('<b>Direct impact:</b> a business can lose funds through a diverted payment. Customers can instead be the direct victims, while a legitimate firm is impersonated or involved in the payment process.'),
    para('<b>Potential indirect impacts:</b> investigation time, customer support, reimbursement, disruption, and loss of trust. These are business-impact channels; this dataset does not quantify them.'),
    para('This is an illustrative mechanism-based mapping, not an observed industry ranking. It does not assign the category loss totals to these businesses. Source definitions: 2025 IC3 report pp.59–60.', True)]))
slides.append(('What we found — and what business ranking would require', [
    para('<b>Finding:</b> complaint counts and financial losses provide different signals. BEC has much fewer complaints than phishing/spoofing but much greater reported dollar loss. Investment fraud losses rise even as loss per complaint falls.'),
    para('<b>Business meaning:</b> payment handling, investment relationships, and account access create distinct exposure pathways. Reported category totals identify harms worth examining, not losses attributable to a particular industry.'),
    para('<b>Which businesses are affected most?</b> We cannot rank industries from these tables. That requires victim industry, business versus individual status, industry-specific loss data, and exposure denominators.'),
    para('<b>Defensible conclusion:</b> FBI complaints document substantial reported financial harm and illuminate business exposure. They do not establish total corporate costs, company-level S&P 500 losses, or fraud revenue.'),
    para('Keep the draft focused on reported harm, business mechanisms, and explicit evidence limits. Industry rankings, population adjustment, full-cost estimates, and causal explanations remain future work.', True)]))
slides.append(('Appendix A: five-year background needs a qualification', [
    Image(str(HERE/'02_investment_background.png'), width=710, height=320),
    para('Annual reported investment-fraud losses rise from $1.456B to $8.649B: +494% nominal. This is a comparison of published amounts, not a clean estimate of growth in underlying fraud incidence.', True),
    para('Early reports permit multiple crime types per complaint; later reports specify one. The notes do not quantify the effect of this difference. We do not assume a precise policy-change date or adjust away an unknown effect.', True)]))
method=json.loads((SOURCE/'method.json').read_text())
slides.append(('Appendix B: clustering is exploratory supporting work', [
    para('<b>Observations:</b> 26 main crime categories in 2025—not five annual observations and not individual incidents. Some categories are not fraud.'),
    para('<b>Features:</b> log1p(complaints), log1p(loss/complaint), then StandardScaler. Test k=2–8 with 20 initializations and five seeds.'),
    para(f'<b>Result:</b> best tested k={method["selected_k"]}; mean silhouette {method["selected_mean_silhouette"]:.3f}; group sizes 6, 7, 13.'),
    para(f'<b>Material limitation:</b> raw-versus-log adjusted Rand index {method["raw_vs_log_adjusted_rand_index"]:.3f}. Transformation changes assignments substantially. This does not identify three natural fraud types.'),
    para('State results remain descriptive location totals. They are not population risk rates or state-by-crime data. Neither clustering nor state rankings is needed to support the core conclusion.'),
    para('Reproducibility: analysis/ic3_2021_2025/method.json, silhouette_scores.csv, cluster_assignments.csv; state tables in states/.', True)]))

story=[]
for index,(title,body) in enumerate(slides):
    if index: story.append(PageBreak())
    story.append(Paragraph(escape(title),styles['SlideTitle']))
    story.extend(body)

def footer(canvas,doc):
    canvas.setFont('DeckSans',8)
    canvas.setFillColor(colors.HexColor('#596772'))
    canvas.drawString(38,17,'FBI IC3 fraud analysis | reported losses and business exposure')
    canvas.drawRightString(803,17,str(doc.page))

SimpleDocTemplate(str(HERE/'MONDAY_REVIEW_DRAFT.pdf'),pagesize=landscape(A4),leftMargin=38,rightMargin=38,topMargin=28,bottomMargin=32).build(story,onFirstPage=footer,onLaterPages=footer)
print('Built PDF, two source-based figures, and core_evidence.csv. Core source checks passed.')

# Matplotlib SVG paths need no trailing spaces; keep generated diffs clean.
for path in HERE.glob("*.svg"):
    path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n")
