"""IC3 report ingestion with page/line provenance and strict validation."""
from io import BytesIO
import hashlib
import math
from pathlib import Path
import re
from urllib.request import Request, urlopen

import pandas as pd
from pypdf import PdfReader

YEARS = (2021, 2022, 2023, 2024, 2025)
REPORTS = {year: f'https://www.ic3.gov/AnnualReport/Reports/{year}_IC3Report.pdf' for year in YEARS}
# Only spelling/format aliases. Changed substantive definitions are not merged.
ALIASES = {'businessemailcompromisebec': 'Business Email Compromise',
           'businessemailcompromise': 'Business Email Compromise'}
PAIR = re.compile(r"([A-Za-z][A-Za-z /&'’(),.\-]*?)\s+(\$?\s*\d[\d,]*)(?=\s+[A-Za-z]|$)")
REQUIRED = {'year', 'category', 'source_category', 'reported_count', 'count_unit', 'reported_loss_usd',
            'count_page', 'loss_page', 'count_evidence', 'loss_evidence', 'source_url', 'source_sha256'}

# These fragments were observed in the uploaded real run. Reject them; do not
# guess a full label or silently include footer numbers in the statistics.
INCOMPLETE_LABELS = {'Ic', 'Internet Crime Report', 'Business Email', 'Tech/Customer',
                     'Crimes Against', 'Government'}


def category_name(label):
    label = re.sub(r'\s+', ' ', label.replace('*', '')).strip(' -:')
    label = re.sub(r'\s*([/&])\s*', r'\1', label)
    key = re.sub('[^a-z0-9]', '', label.lower())
    # Reports change typography (e.g. INVESTMENT vs Investment). Preserve the
    # original in source_category, but do not treat capitalization as a new crime.
    return ALIASES.get(key, label.title())


def parse_pages(pages, year, url, checksum):
    counts, losses = {}, {}
    raw_names = {}
    for page_no, text in enumerate(pages, 1):
        compact = re.sub(r'\s+', ' ', text)
        # A contents page lists these same table titles and page numbers. Those
        # page references are not observations and must never enter either table.
        leaders = re.findall(r'\.{3,}\s*\d+', text)
        if (re.search(r'^\s*(?:table\s+of\s+)?contents\b', text, re.I | re.M)
                or len(leaders) >= 2):
            continue
        if not re.search(rf'\b{year}\s+Crime\s+Types?\b', compact, re.I):
            continue
        if re.search(r'crime types?.{0,35}(?:comparison|three.year)', compact, re.I):
            continue
        victim = bool(re.search(r'victim\s+count', compact, re.I))
        complaint = bool(re.search(r'(?:complaint\s+count|number\s+of\s+complaints)', compact, re.I))
        unit = 'reported_victims' if victim else 'reported_complaints' if complaint else None
        loss_page = bool(re.search(r'by\s+loss|loss\s+amount', compact, re.I))
        for line in text.splitlines():
            line = re.sub(r'\s+', ' ', line.replace('*', '')).strip()
            if re.search(r'\.{3,}', line):
                continue
            if re.search(r'internet crime complaint center|internet crime report|federal bureau|annual report|www\.|https?:|ic3\.gov', line, re.I):
                continue
            for match in PAIR.finditer(line):
                raw, value = match.groups()
                name = category_name(raw)
                if not name or name.lower() in {'total', 'totals', 'year', 'page'}:
                    continue
                number = int(value.replace('$', '').replace(',', '').replace(' ', ''))
                money = '$' in value or (loss_page and not unit)
                if not money and not unit:
                    continue
                target = losses if money else counts
                record = (number, page_no, line, None if money else unit)
                if name in target and target[name][0] != number:
                    raise ValueError(f'{year}: conflicting table entries for {name}; review PDF page {page_no}')
                target[name] = record
                raw_names.setdefault(name, raw.strip())
    shared = set(counts) & set(losses)
    if len(shared) < 10:
        raise ValueError(f'{year}: only {len(shared)} paired crime-category rows extracted. '
                         'The PDF layout needs review; analysis stopped rather than guessing.')
    rows = []
    for name in sorted(set(counts) | set(losses)):
        count, loss = counts.get(name), losses.get(name)
        rows.append({'year': year, 'category': name, 'source_category': raw_names[name],
                     'reported_count': count[0] if count else None, 'count_unit': count[3] if count else '',
                     'reported_loss_usd': loss[0] if loss else None,
                     'count_page': count[1] if count else None, 'loss_page': loss[1] if loss else None,
                     'count_evidence': count[2] if count else '', 'loss_evidence': loss[2] if loss else '',
                     'source_url': url, 'source_sha256': checksum})
    return rows


def read_report(year, input_dir):
    local = input_dir / f'{year}_IC3Report.pdf'
    url = REPORTS[year]
    if local.exists():
        data = local.read_bytes()
    else:
        request = Request(url, headers={'User-Agent': 'IC3Research andrew@johnson.vet'})
        with urlopen(request, timeout=60) as response:
            data = response.read()
    if not data.startswith(b'%PDF'):
        raise ValueError(f'{year}: response is not a PDF')
    pages = [page.extract_text(extraction_mode='layout') or '' for page in PdfReader(BytesIO(data)).pages]
    return parse_pages(pages, year, url, hashlib.sha256(data).hexdigest())


def validate(frame):
    if not REQUIRED <= set(frame):
        raise ValueError('Input is missing required provenance/numeric columns: ' + ', '.join(sorted(REQUIRED - set(frame))))
    frame = frame.copy()
    frame['category'] = frame['category'].map(category_name)
    broken = frame['category'].isin(INCOMPLETE_LABELS)
    broken |= frame['category'].str.endswith(('/', ' And'))
    if broken.any():
        labels = ', '.join(sorted(set(frame.loc[broken, 'category'])))
        raise ValueError('Incomplete category labels or report footers found: ' + labels
                         + '. Review the original PDF table and wrapped lines before analysis; '
                         'these labels must not be guessed or clustered.')
    years = pd.to_numeric(frame['year'], errors='raise')
    if not years.isin(YEARS).all():
        raise ValueError('Unexpected or fractional report year')
    frame['year'] = years.astype(int)
    if set(frame['year']) != set(YEARS):
        raise ValueError(f'Require all five years {YEARS}. Do not substitute a partial year or invent missing values.')
    if frame.duplicated(['year', 'category']).any():
        raise ValueError('Duplicate category/year rows; resolve them before analysis')
    for column in ['reported_count', 'reported_loss_usd']:
        frame[column] = pd.to_numeric(frame[column], errors='raise')
        if not frame[column].dropna().map(math.isfinite).all():
            raise ValueError('Nonfinite values are not valid observations')
        if (frame[column].dropna() < 0).any():
            raise ValueError('Negative count/loss values are not valid for these report tables')
    if ((frame['reported_count'] == 0) & (frame['reported_loss_usd'] > 0)).any():
        raise ValueError('Positive losses with zero source count require source review')
    count = frame['reported_count'].dropna()
    if ((count % 1) != 0).any():
        raise ValueError('Reported counts must be integers')
    valid_count = frame['reported_count'].notna()
    if not frame.loc[valid_count, 'count_unit'].isin(['reported_victims', 'reported_complaints']).all():
        raise ValueError('Keep the source count unit: reported_victims or reported_complaints')
    for numeric, page, evidence in [('reported_count', 'count_page', 'count_evidence'),
                                    ('reported_loss_usd', 'loss_page', 'loss_evidence')]:
        present = frame[numeric].notna()
        if (pd.to_numeric(frame.loc[present, page], errors='coerce').fillna(0) < 1).any():
            raise ValueError('Every numeric observation needs a report page')
        if frame.loc[present, evidence].fillna('').str.strip().eq('').any():
            raise ValueError('Every numeric observation needs its source-table line')
    if frame['source_url'].fillna('').str.strip().eq('').any() or frame['source_sha256'].fillna('').str.strip().eq('').any():
        raise ValueError('Each row needs source URL and report checksum')
    return frame.sort_values(['category', 'year']).reset_index(drop=True)


def load(input_dir):
    reviewed = input_dir / 'category_data.csv'
    if reviewed.exists():
        return validate(pd.read_csv(reviewed)), 'user-supplied source-audited CSV; source values still require review'
    rows = []
    for year in YEARS:
        print(f'Reading official IC3 {year} report...', flush=True)
        rows.extend(read_report(year, input_dir))
    return validate(pd.DataFrame(rows)), 'automatic extraction from official report PDFs; table lines retained for audit'
