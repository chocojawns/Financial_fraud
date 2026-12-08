"""Collect state loss tables and annual GDP in source_coverage.json. Reuse existing reports."""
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


YEARS = range(2011, 2026)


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
    status = 'source_text_collected_loss_extraction_pending'
    paired = None
    return {'pdf_pages': len(pages), 'state_candidate_pages': [r['pdf_page'] for r in candidates],
            'largest_candidate_state_name_count': max([r['state_names_seen'] for r in candidates], default=0),
            'verified_paired_locations': paired, 'table_status': status,
            'candidate_page_text': candidates, 'methodology_notes': scope_notes}


# These total-victim-loss pages were checked in the supplied report text.
# Per-capita, average-loss, offender, age-only and crypto-only tables are excluded.
LOSS_PAGES = {2011:24, 2012:24, 2013:31, 2014:21, 2015:20, 2016:22, 2017:23,
              2018:22, 2019:22, 2020:24, 2021:27, 2022:26, 2023:25, 2024:21, 2025:29}


def extract_state_losses(reports):
    results = []
    if sorted(report['year'] for report in reports) != list(YEARS):
        raise ValueError('Need one report for each year 2011–2025')
    for report in reports:
        year = report['year']
        page = next(p for p in report['candidate_page_text'] if p['pdf_page'] == LOSS_PAGES[year])
        lines = page['text'].splitlines()
        header = next(i for i, line in enumerate(lines) if re.search(r'\bRank\b.*\bState\b', line))
        title = re.sub(r'\s+', ' ', ' '.join(lines[:header])).lower()
        if ('loss' not in title or re.search(r'average|per 100|subject|60\+|cryptocurrency', title)):
            raise ValueError(f'{year}: selected page is not a raw overall victim-loss table')
        body = []
        for line in lines[header + 1:]:
            if re.match(r'\s*(?:\*|Note:|Please see)', line, re.I):
                break
            body.append(line)
        # PDF column spacing varies by row. Split at each right-hand rank.
        right_rank = r'\d[,% ]*\s{2,}(\d\s*\d?\s+[A-Za-z])'
        starts = [match.start(1) for line in body if (match := re.search(right_rank, line))]
        if not starts:
            raise ValueError(f'{year}: cannot identify the two table columns')
        columns = [[], []]
        for line in body:
            if not line.strip():
                continue
            match = re.search(right_rank, line)
            if match:
                cut = match.start(1)
                columns[0].append(line[:cut])
                columns[1].append(line[cut:])
            else:
                indent = len(line) - len(line.lstrip())
                columns[1 if indent >= min(starts) else 0].append(line)
        records = []
        for column in columns:
            parsed = []
            for line in column:
                line = line.strip()
                match = re.fullmatch(r'(\d\s*\d?)\s+(.+?)\s+\$\s*([\d,. ]+?)(?:\s+[\d.]+%)?', line)
                if match:
                    rank, state, amount = match.groups()
                    parsed.append({'state':state, 'reported_loss_usd':float(re.sub(r'[,\s]', '', amount)),
                                   'source_text':line})
                elif parsed and re.fullmatch(r'[A-Za-z., ]+', line):
                    parsed[-1]['state'] += ' ' + line
                    parsed[-1]['source_text'] += ' | ' + line
                else:
                    raise ValueError(f'{year}: unreadable loss row: {line}')
            records.extend(parsed)
        for row in records:
            row['state'] = re.sub(r'\s+', ' ', row['state']).strip()
        states = [row for row in records if row['state'] in STATE_NAMES]
        if len(states) != 50 or {row['state'] for row in states} != set(STATE_NAMES):
            raise ValueError(f'{year}: need exactly one loss value for each of the 50 states')
        for row in states:
            row.update(year=year, source_pdf_page=page['pdf_page'], source_url=report['source_url'],
                       source_sha256=report['sha256'])
        results.extend(states)
    return sorted(results, key=lambda row: (row['year'], row['state']))


# FRED's NGSP family is BEA annual current-dollar state GDP, in millions of USD.
# Explicit state codes avoid relying on a website's numeric state order.
STATE_CODES = dict(pair.split(':') for pair in (
    'Alabama:AL|Alaska:AK|Arizona:AZ|Arkansas:AR|California:CA|Colorado:CO|Connecticut:CT|'
    'Delaware:DE|Florida:FL|Georgia:GA|Hawaii:HI|Idaho:ID|Illinois:IL|Indiana:IN|Iowa:IA|'
    'Kansas:KS|Kentucky:KY|Louisiana:LA|Maine:ME|Maryland:MD|Massachusetts:MA|Michigan:MI|'
    'Minnesota:MN|Mississippi:MS|Missouri:MO|Montana:MT|Nebraska:NE|Nevada:NV|'
    'New Hampshire:NH|New Jersey:NJ|New Mexico:NM|New York:NY|North Carolina:NC|'
    'North Dakota:ND|Ohio:OH|Oklahoma:OK|Oregon:OR|Pennsylvania:PA|Rhode Island:RI|'
    'South Carolina:SC|South Dakota:SD|Tennessee:TN|Texas:TX|Utah:UT|Vermont:VT|'
    'Virginia:VA|Washington:WA|West Virginia:WV|Wisconsin:WI|Wyoming:WY').split('|'))


def fetch_state_gdp():
    rows, sources = [], []
    names = list(STATE_CODES)
    # Five CSV requests of ten series each; no API key or individual-year requests.
    for start in range(0, 50, 10):
        states = names[start:start + 10]
        series = [STATE_CODES[state] + 'NGSP' for state in states]
        url = 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=' + ','.join(series)
        raw = fetch(url)
        source_hash = hashlib.sha256(raw).hexdigest()
        sources.append({'url':url, 'sha256':source_hash})
        table = csv.DictReader(StringIO(raw.decode('utf-8-sig')))
        headers = table.fieldnames or []
        date_column = 'observation_date' if 'observation_date' in headers else 'DATE'
        if date_column not in headers or not set(series).issubset(headers):
            raise ValueError('FRED CSV did not contain the requested annual GDP series')
        for observation in table:
            date = observation[date_column]
            year = int(date[:4])
            if year not in YEARS:
                continue
            if date[4:] != '-01-01':
                raise ValueError('Expected annual GDP observations, not quarterly data')
            for state, series_id in zip(states, series):
                value = observation[series_id].strip()
                if value in ('', '.'):
                    continue
                millions = float(value)
                if not (0 < millions < float('inf')):
                    raise ValueError('GDP must be a positive, finite current-dollar amount')
                rows.append({'year':year, 'state':state, 'gdp_current_usd':millions * 1_000_000,
                             'source_value_millions_usd':millions, 'series_id':series_id,
                             'source_url':url, 'source_sha256':source_hash})
    if len({(row['year'], row['state']) for row in rows}) != len(rows):
        raise ValueError('Duplicate state/year GDP observations')
    complete_years = [year for year in YEARS if {r['state'] for r in rows if r['year'] == year} == set(STATE_NAMES)]
    return rows, {'status':'downloaded', 'provider':'FRED, original source BEA',
                  'units':'nominal/current USD; source millions multiplied by 1,000,000',
                  'complete_years':complete_years, 'sources':sources}


def finish_data(inventory, output):
    inventory['state_losses'] = extract_state_losses(inventory['ic3_reports'])
    inventory['state_loss_definition'] = {
        'measure':'overall reported IC3 victim losses; not fraud-only or business-only',
        'units':'nominal USD; raw totals, not per-capita or average loss',
        'coverage':'50 states per year; DC, territories and unknown locations excluded',
        'comparability':'Published amounts; reporting, classification and adjustment rules vary across years.'}
    print('Verified 750 state/year loss records. No population division was applied.')
    if inventory.get('state_gdp'):
        print('Keeping GDP observations already in this JSON.')
    else:
        try:
            print('Fetching state GDP: five FRED CSV requests...')
            inventory['state_gdp'], inventory['gdp_source'] = fetch_state_gdp()
        except (HTTPError, URLError, TimeoutError, ValueError) as error:
            inventory['gdp_source'] = {'status':'not_available', 'error':str(error)}
            print('GDP was not retrieved:', error)
    inventory['stage'] = 'state_losses_extracted_gdp_join_pending'
    output.write_text(json.dumps(inventory, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    years = inventory.get('gdp_source', {}).get('complete_years', [])
    print('Saved source_coverage.json. Complete 50-state GDP years:', years)
    return 0 if years else 1


def main():
    output = Path('source_coverage.json')
    if output.exists():
        inventory = json.loads(output.read_text(encoding='utf-8'))
        if sorted(r['year'] for r in inventory.get('ic3_reports', [])) != list(YEARS):
            raise ValueError('Existing JSON does not contain all 15 report years; keep it and inspect coverage first')
        print('Using the reports already collected in source_coverage.json.')
        return finish_data(inventory, output)
    inventory = {'target_years': list(YEARS), 'ic3_reports': [], 'population_sources': [],
                 'stage': 'collecting_report_text'}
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
    output.write_text(json.dumps(inventory, indent=2) + '\n', encoding='utf-8')
    if any(r.get('source_status') != 'readable_pdf' for r in inventory['ic3_reports']):
        print('Saved incomplete coverage. Review failed sources before extracting losses.')
        return 1
    return finish_data(inventory, output)


if __name__ == '__main__':
    raise SystemExit(main())
