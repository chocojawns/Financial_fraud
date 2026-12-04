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
           'businessemailcompromise': 'Business Email Compromise',
           'bec': 'Business Email Compromise',
           'iprcopyrightcounterfeit': 'Ipr/Copyright And Counterfeit'}
REQUIRED = {'year', 'category', 'record_type', 'source_category', 'reported_count', 'count_unit', 'reported_loss_usd',
            'count_page', 'loss_page', 'count_evidence', 'loss_evidence', 'source_url', 'source_sha256'}

# These fragments were observed in the uploaded real run. Reject them; do not
# guess a full label or silently include footer numbers in the statistics.
INCOMPLETE_LABELS = {'Ic', 'Internet Crime Report', 'Business Email', 'Tech/Customer',
                     'Crimes Against', 'Government'}


def category_name(label):
    label = re.sub(r'\s+', ' ', label.replace('*', '')).strip(' -:')
    label = re.sub(r'\s*([/&-])\s*', r'\1', label)
    key = re.sub('[^a-z0-9]', '', label.lower())
    # Reports change typography (e.g. INVESTMENT vs Investment). Preserve the
    # original in source_category, but do not treat capitalization as a new crime.
    return ALIASES.get(key, label.title())


def table_column(lines):
    """Read one column, joining label wraps before or after its number."""
    records = []
    pending = []
    for line in lines:
        line = line.strip().replace('*', '')
        if not line:
            continue
        match = re.fullmatch(r'(.*?)\s*(\$?[\d][\d, ]*)', line)
        if match:
            label, number = match.groups()
            label = ' '.join(pending + [label]).strip()
            if not label:
                raise ValueError('Number without a category label: ' + line)
            records.append([label, int(re.sub(r'[$,\s]', '', number)),
                            ' | '.join(pending + [line])])
            pending = []
        elif line.endswith('/'):
            # A label can wrap before its value (2025 Non-Payment/Non-Delivery).
            pending.append(line)
        elif records:
            # The next row has a number; a numberless line continues this label.
            records[-1][0] += ' ' + line
            records[-1][2] += ' | ' + line
        else:
            pending.append(line)
    if pending:
        raise ValueError('Unpaired category label: ' + ' '.join(pending))
    return records


def parse_pages(pages, year, url, checksum):
    counts, losses, raw_names = {}, {}, {}
    for page_no, text in enumerate(pages, 1):
        # Some PDFs insert a space inside the year, e.g. '202 4'.
        year_pattern = r'\s*'.join(str(year))
        text = re.sub(year_pattern + r'(?=\s+Crime Types)', str(year), text, flags=re.I)
        compact = re.sub(r'\s+', ' ', text)
        if not re.search(rf'\b{year}\s+Crime\s+Types?\b', compact, re.I):
            continue
        if re.search(r'contents|\.{3,}|comparison', compact, re.I):
            continue
        lines = text.splitlines()
        headers = [(n, list(re.finditer(r'Crime\s+Type\b', line, re.I)))
                   for n, line in enumerate(lines)]
        headers = [(n, matches) for n, matches in headers if len(matches) == 2]
        if len(headers) != 1:
            raise ValueError(f'{year}: expected one two-column table header on page {page_no}')
        header_no, matches = headers[0]
        # Centered header text is not the column boundary. Locate actual rows.
        right_starts = []
        for line in lines[header_no + 1:]:
            match = re.search(r'\d\s{2,}([A-Za-z])', line)
            if match:
                right_starts.append(match.start(1))
        if not right_starts:
            raise ValueError(f'{year}: cannot locate right table column on page {page_no}')
        boundary = min(right_starts)
        money = bool(re.search(r'By\s+(?:Victim|Complaint)\s+Loss', compact, re.I))
        unit = 'reported_victims' if re.search(r'By\s+Victim\s+Count', compact, re.I) else 'reported_complaints'
        sections = {'crime_type': [], 'descriptor': []}
        section = 'crime_type'
        for line in lines[header_no + 1:]:
            if re.match(r'\s*Descriptors?\b', line, re.I):
                section = 'descriptor'
                continue
            if re.match(r'\s*(?:\*|Please see|These descriptors)', line, re.I):
                break
            sections[section].append(line)
        for kind, body in sections.items():
            for start, end in [(0, boundary), (boundary, None)]:
                for raw, value, evidence in table_column([line[start:end] for line in body]):
                    name = category_name(raw)
                    key = (kind, name)
                    target = losses if money else counts
                    if key in target and target[key][0] != value:
                        raise ValueError(f'{year}: conflicting table entries for {name}; review PDF page {page_no}')
                    target[key] = (value, page_no, evidence, unit)
                    raw_names.setdefault(key, raw)
    shared = set(counts) & set(losses)
    if len(shared) < 20 or set(counts) != set(losses):
        missing = sorted(set(counts) ^ set(losses))
        raise ValueError(f'{year}: incomplete count/loss pairing ({len(shared)} pairs); review {missing}')
    rows = []
    for key in sorted(shared):
        kind, name = key
        count, loss = counts[key], losses[key]
        rows.append({'year': year, 'category': name, 'record_type': kind,
                     'source_category': raw_names[key],
                     'reported_count': count[0], 'count_unit': count[3],
                     'reported_loss_usd': loss[0], 'count_page': count[1], 'loss_page': loss[1],
                     'count_evidence': count[2], 'loss_evidence': loss[2],
                     'source_url': url, 'source_sha256': checksum})
    return rows


def read_report(year, input_dir, include_states=False):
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
    checksum = hashlib.sha256(data).hexdigest()
    categories = parse_pages(pages, year, url, checksum)
    if include_states:
        from ic3_states import parse_state_pages
        return categories, parse_state_pages(pages, year, url, checksum)
    return categories


def validate(frame):
    if not REQUIRED <= set(frame):
        raise ValueError('Input is missing required provenance/numeric columns: ' + ', '.join(sorted(REQUIRED - set(frame))))
    frame = frame.copy()
    if not frame['record_type'].isin(['crime_type', 'descriptor']).all():
        raise ValueError('Each row must distinguish crime_type from overlapping descriptor')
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
    # Read each PDF once. Both category and geography tables share its checksum.
    rows, states = [], []
    for year in YEARS:
        print(f'Reading official IC3 {year} report...', flush=True)
        categories, state_rows = read_report(year, input_dir, include_states=True)
        rows.extend(categories)
        states.extend(state_rows)
    reviewed = input_dir / 'category_data.csv'
    if reviewed.exists():
        categories = validate(pd.read_csv(reviewed))
        method = 'user-supplied source-audited category CSV; state tables from annual PDFs'
    else:
        categories = validate(pd.DataFrame(rows))
        method = 'extraction from annual report PDFs; table lines retained for audit'
    from ic3_states import state_metrics
    return categories, state_metrics(pd.DataFrame(states)), method
