"""Stage 1 only: check 2011–2025 IC3 and Census source coverage. No arguments."""
import csv
from datetime import datetime
import hashlib
from io import BytesIO, StringIO
import json
from pathlib import Path
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from pypdf import PdfReader
from pypdf.errors import PyPdfError
from ic3_states import STATE_NAMES

ROOT = Path(__file__).resolve().parent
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
    local = ROOT / 'ic3' / 'input' / filename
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
        from ic3_states import parse_state_pages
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
    folder = ROOT / 'ic3_results' / ('history_audit_' + datetime.now().strftime('%Y-%m-%d_%H%M%S'))
    folder.mkdir(parents=True)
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
    (folder / 'source_coverage.json').write_text(json.dumps(inventory, indent=2) + '\n', encoding='utf-8')
    fields = ['year', 'source_status', 'table_status', 'pdf_pages', 'verified_paired_locations', 'state_candidate_pages', 'source_url', 'error']
    with (folder / 'source_coverage.csv').open('w', newline='', encoding='utf-8-sig') as output:
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        for row in inventory['ic3_reports']:
            writer.writerow({key: row.get(key, '') for key in fields})
    readable = sum(r['source_status'] == 'readable_pdf' for r in inventory['ic3_reports'])
    population_ok = sum(r['source_status'] == 'validated_population_csv' for r in inventory['population_sources'])
    (folder / 'README.md').write_text(f'''# Historical source audit — not an analysis

Target: 2011–2025 (15 complete years). Readable IC3 PDFs: {readable}/15.
Validated Census source files: {population_ok}/2.

The JSON retains candidate table text and methodology notes for review. Seeing
state names does not establish that all 50 state counts/losses were extracted.
Only the previously checked 2021–2025 layout is tested for numeric pairing.
A download error means unverified access/URL, not that IC3 has no report that year.

Next: review older state tables and source definitions, then implement and verify
any additional layouts before computing a 15-year series. Population estimates
must match each state/year. The two proposed Census vintages use different
census bases; review the 2019–2020 seam before interpreting changes in rates.
No state increase, company event, causal explanation, or forecast is inferred here.
''', encoding='utf-8')
    print('Coverage audit:', folder)
    return 0 if readable == 15 and population_ok == 2 else 1


if __name__ == '__main__':
    raise SystemExit(main())
