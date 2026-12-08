"""Pull 2011–2025 source coverage into source_coverage.json. No arguments or API key."""
import csv
import hashlib
from io import BytesIO, StringIO
import json
from pathlib import Path
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from pypdf import PdfReader
from pypdf.errors import PyPdfError
STATE_NAMES = '''Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming'''.split('|')
OTHER_LOCATIONS = ['District of Columbia', 'Puerto Rico', 'Virgin Islands, U.S.',
                   'U.S. Minor Outlying Islands', 'Guam', 'Northern Mariana Islands', 'American Samoa']


def parse_state_pages(pages, year, url, checksum):
    counts, losses = {}, {}
    for page_number, text in enumerate(pages, 1):
        compact = re.sub(r'\s+', ' ', text)
        # Exact overall table titles prevent accidental use of age, crypto,
        # subject/offender earnings, top-ten summaries, and per-capita tables.
        count_table = bool(re.search(r'\b(?:Victim per State|Complaints (?:per|by) State|States by Complaint Count)\b', compact, re.I))
        loss_table = bool(re.search(r'\b(?:Total Victim Losses by State|Losses by State|States by Complaint Loss)\b', compact, re.I))
        if not (count_table or loss_table):
            continue
        if re.search(r'60\+|cryptocurrency|17/Younger|subject|100K|contents|\.{3,}', compact, re.I):
            continue
        if not (year == 2025 or 'overall state' in compact.lower()):
            continue
        header_number = next((n for n, line in enumerate(text.splitlines())
                              if re.search(r'Rank\s+State', line, re.I)), None)
        if header_number is None:
            continue  # Caption-only map/summary; full rank tables must still cover all locations.
        lines = text.splitlines()[header_number + 1:]
        starts = []
        for line in lines:
            match = re.search(r'\d\s{2,}(\d\s*\d?\s+[A-Za-z])', line)
            if match:
                starts.append(match.start(1))
        if not starts:
            raise ValueError(f'{year}: cannot locate second state column on page {page_number}')
        boundary = min(starts)
        body = []
        for line in lines:
            if re.match(r'\s*(?:\*|Please see)', line, re.I):
                break
            body.append(line)
        # Rank marks the next record, so wrapped territory names can be joined.
        for left, right in [(0, boundary), (boundary, None)]:
            records = []
            for line in body:
                line = line[left:right].strip()
                if not line:
                    continue
                match = re.fullmatch(r'(\d\s*\d?)\s+(.+?)\s+(\$?\s*[\d][\d, ]*)', line)
                if match:
                    rank, name, value = match.groups()
                    records.append([int(rank.replace(' ', '')), name,
                                    int(re.sub(r'[$,\s]', '', value)), line])
                elif records and not re.search(r'\d', line):
                    records[-1][1] += ' ' + line
                    records[-1][3] += ' | ' + line
                else:
                    raise ValueError(f'{year}: unreadable state row on page {page_number}: {line}')
            target = losses if loss_table else counts
            for rank, name, value, evidence in records:
                name = re.sub(r'\s+', ' ', name)
                if name.startswith(('United States Minor', 'U.S. Minor')):
                    name = 'U.S. Minor Outlying Islands'
                if name not in STATE_NAMES + OTHER_LOCATIONS:
                    raise ValueError(f'{year}: unknown geography {name}; review PDF page {page_number}')
                if name in target:
                    raise ValueError(f'{year}: duplicate state table entry for {name}')
                target[name] = (value, page_number, evidence, rank)
    expected = set(STATE_NAMES + OTHER_LOCATIONS)
    if set(counts) != expected or set(losses) != expected:
        raise ValueError(f'{year}: need all 50 states, DC, and six territories in both tables; '
                         f'missing counts {sorted(expected - set(counts))}; missing losses {sorted(expected - set(losses))}')
    for target in (counts, losses):
        if sorted(row[3] for row in target.values()) != list(range(1, 58)):
            raise ValueError(f'{year}: state ranks must cover 1–57 exactly')
    rows = []
    for state in sorted(expected):
        count, loss = counts[state], losses[state]
        rows.append({'year': year, 'state': state,
                     'geography_type': 'state' if state in STATE_NAMES else 'district' if state == 'District of Columbia' else 'territory',
                     'reported_count': count[0], 'reported_loss_usd': loss[0],
                     # 2021–22 footnotes explicitly define these as numbers of
                     # complaints despite the displayed heading "Victims".
                     'count_unit': 'reported_complaints',
                     'source_count_label': 'Victims' if year <= 2022 else 'Complaints',
                     'count_page': count[1], 'loss_page': loss[1],
                     'count_evidence': count[2], 'loss_evidence': loss[2],
                     'source_url': url, 'source_sha256': checksum})
    return rows

YEARS = range(2011, 2026)
POPULATION_SOURCES = [
    ('nst-est2019-alldata.csv', 2019, list(range(2011, 2020)),
     'https://www2.census.gov/programs-surveys/popest/datasets/2010-2019/national/totals/nst-est2019-alldata.csv'),
    ('NST-EST2025-ALLDATA.csv', 2025, list(range(2020, 2026)),
     'https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/state/totals/NST-EST2025-ALLDATA.csv'),
]


def fetch(url):
    request = Request(url, headers={'User-Agent': 'FraudResearch andrew@johnson.vet'})
    with urlopen(request, timeout=30) as response:
        return response.read()


def blocked(error):
    return 'CONNECT tunnel failed' in str(error) or 'Tunnel connection failed' in str(error)


def read_source(filename, url, network_blocked=False):
    local = Path(filename)
    if local.exists():
        return local.read_bytes(), 'local PDF/CSV supplied by user'
    if network_blocked:
        raise RuntimeError('Destination blocked earlier; no further requests attempted')
    return fetch(url), 'downloaded from source URL'


def inspect_report(data, year):
    if not data.startswith(b'%PDF'):
        raise ValueError('Response is not a PDF')
    pages = [page.extract_text(extraction_mode='layout') or '' for page in PdfReader(BytesIO(data)).pages]
    candidates, scope_notes = [], []
    for number, text in enumerate(pages, 1):
        found = [name for name in STATE_NAMES if re.search(r'\b' + re.escape(name) + r'\b', text, re.I)]
        if 'state' in text.lower() and len(found) >= 5 and re.search(r'loss|victim|complaint|count', text, re.I):
            candidates.append({'pdf_page': number, 'state_names_seen': len(found), 'text': text})
        if re.search(r'one crime type|multiple crime types|additional information about ic3 data', text, re.I):
            scope_notes.append({'pdf_page': number, 'text': text})
    status = 'needs_table_review'
    paired = None
    if year >= 2021:
        # Previously verified formats only. Do not claim an old format works.
        try:
            paired = len(parse_state_pages(pages, year, 'coverage-check', 'coverage-check'))
            status = 'known_layout_pairs_57_locations'
        except ValueError:
            status = 'known_layout_needs_review'
    return {'pdf_pages': len(pages), 'state_candidate_pages': [r['pdf_page'] for r in candidates],
            'largest_candidate_state_name_count': max([r['state_names_seen'] for r in candidates], default=0),
            'verified_paired_locations': paired, 'table_status': status,
            'candidate_page_text': candidates, 'methodology_notes': scope_notes}


def inspect_population(data, years):
    try:
        text = data.decode('utf-8-sig')
    except UnicodeDecodeError:
        text = data.decode('cp1252')
    rows = list(csv.DictReader(StringIO(text)))
    if not rows or 'NAME' not in rows[0] or 'SUMLEV' not in rows[0]:
        raise ValueError('Not the expected Census state/national population CSV')
    missing_columns = [f'POPESTIMATE{year}' for year in years if f'POPESTIMATE{year}' not in rows[0]]
    if missing_columns:
        raise ValueError('Missing population estimate columns: ' + ', '.join(missing_columns))
    states = [row for row in rows if str(row['SUMLEV']).lstrip('0') == '40' and row['NAME'] in STATE_NAMES]
    if len(states) != 50 or {r['NAME'] for r in states} != set(STATE_NAMES):
        raise ValueError('Population CSV must contain each of the 50 states once')
    for row in states:
        for year in years:
            value = float(row[f'POPESTIMATE{year}'])
            if not (0 < value < float('inf')) or not value.is_integer():
                raise ValueError(f'Invalid population: {row["NAME"]} {year}')
    return {'state_rows': 50, 'covered_years': years, 'population_columns': [f'POPESTIMATE{year}' for year in years]}


def main():
    output = Path('source_coverage.json')
    inventory = {'target_years': list(YEARS), 'ic3_reports': [], 'population_sources': [],
                 'stage': 'source_coverage_only_not_a_15_year_analysis'}
    network_blocked = False
    for year in YEARS:
        print(f'Checking IC3 {year}...', flush=True)
        url = f'https://www.ic3.gov/AnnualReport/Reports/{year}_IC3Report.pdf'
        row = {'year': year, 'source_url': url}
        try:
            data, origin = read_source(f'{year}_IC3Report.pdf', url, network_blocked)
            row.update(origin=origin, sha256=hashlib.sha256(data).hexdigest(), **inspect_report(data, year))
            row['source_status'] = 'readable_pdf'
        except (HTTPError, URLError, TimeoutError, RuntimeError, ValueError, PyPdfError) as error:
            if blocked(error):
                network_blocked = True
            row.update(source_status='not_verified', error_type=type(error).__name__, error=str(error))
        inventory['ic3_reports'].append(row)
    network_blocked = False  # Census is a different host; test it independently.
    for filename, vintage, years, url in POPULATION_SOURCES:
        print(f'Checking Census vintage {vintage}...', flush=True)
        row = {'filename': filename, 'vintage': vintage, 'target_years': years, 'source_url': url}
        try:
            data, origin = read_source(filename, url, network_blocked)
            row.update(origin=origin, sha256=hashlib.sha256(data).hexdigest(), **inspect_population(data, years))
            row['source_status'] = 'validated_population_csv'
        except (HTTPError, URLError, TimeoutError, RuntimeError, ValueError, PyPdfError) as error:
            if blocked(error):
                network_blocked = True
            row.update(source_status='not_verified', error_type=type(error).__name__, error=str(error))
        inventory['population_sources'].append(row)
    output.write_text(json.dumps(inventory, indent=2) + '\n', encoding='utf-8')
    readable = sum(r['source_status'] == 'readable_pdf' for r in inventory['ic3_reports'])
    population_ok = sum(r['source_status'] == 'validated_population_csv' for r in inventory['population_sources'])
    print(f'Readable IC3 reports: {readable}/15. Population CSVs checked: {population_ok}/2.')
    print('Saved source_coverage.json in the working directory.')
    print('This is source coverage and table text, not calculated fraud-loss observations.')
    return 0 if readable == 15 and population_ok == 2 else 1


if __name__ == '__main__':
    raise SystemExit(main())
