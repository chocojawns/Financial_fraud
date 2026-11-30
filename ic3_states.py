"""Read the overall complainant-location tables, not offender or subgroup tables."""
import re
import pandas as pd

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


def state_metrics(frame):
    data = frame.copy().sort_values(['state', 'year'])
    if data.duplicated(['state', 'year']).any():
        raise ValueError('Duplicate state/year observations')
    for year, group in data.groupby('year'):
        if set(group['state']) != set(STATE_NAMES + OTHER_LOCATIONS):
            raise ValueError(f'{year}: state coverage is incomplete')
    for column in ['reported_count', 'reported_loss_usd']:
        data[column] = pd.to_numeric(data[column], errors='raise')
        if not data[column].map(lambda value: pd.notna(value) and 0 <= value < float('inf')).all():
            raise ValueError('State counts/losses must be finite and nonnegative')
    data['loss_per_reported_count_usd'] = data['reported_loss_usd'] / data['reported_count'].where(data['reported_count'] > 0)
    for column, result in [('reported_count', 'count_yoy_percent'), ('reported_loss_usd', 'loss_yoy_percent')]:
        prior = data.groupby('state')[column].shift(1)
        adjacent = data['year'] - data.groupby('state')['year'].shift(1) == 1
        data[result] = ((data[column] / prior.where(prior > 0) - 1) * 100).where(adjacent)
    data['loss_rank_among_50_states'] = data.loc[data.geography_type == 'state'].groupby('year')['reported_loss_usd'].rank(ascending=False, method='min')
    return data


def state_trends(data):
    rows = []
    for name, group in data.groupby('state'):
        group = group.sort_values('year')
        if set(group.year) != set(range(2021, 2026)):
            raise ValueError(f'{name}: need all five years for state trends')
        first, last = group.iloc[0], group.iloc[-1]
        initial = first.reported_loss_usd
        rows.append({'state': name, 'geography_type': last.geography_type,
                     'first_year': int(first.year), 'last_year': int(last.year),
                     'first_loss_usd': int(initial), 'last_loss_usd': int(last.reported_loss_usd),
                     'loss_change_usd': int(last.reported_loss_usd - initial),
                     'loss_change_percent': (last.reported_loss_usd / initial - 1) * 100 if initial > 0 else None,
                     'nominal_loss_cagr_percent': ((last.reported_loss_usd / initial) ** .25 - 1) * 100 if initial > 0 else None})
    return pd.DataFrame(rows)


def save_state_outputs(data, folder):
    import matplotlib.pyplot as plt
    folder.mkdir(exist_ok=True)
    data.to_csv(folder / 'state_metrics.csv', index=False)
    trends = state_trends(data)
    trends.to_csv(folder / 'state_trends.csv', index=False)
    states = data[data.geography_type == 'state']
    latest = states[states.year == states.year.max()]
    for highest, filename in [(True, 'highest_10_state_losses'), (False, 'lowest_10_state_losses')]:
        ranked = latest.sort_values(['reported_loss_usd', 'state'], ascending=[not highest, True]).head(10)
        ranked.to_csv(folder / (filename + '.csv'), index=False)
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.barh(ranked.state, ranked.reported_loss_usd / 1e6, color='#276e9e')
        ax.invert_yaxis()
        ax.set_xlabel('Reported loss (USD millions; nominal)')
        ax.set_title(f'{int(latest.year.max())}: {"highest" if highest else "lowest"} state loss totals — not risk rates')
        ax.grid(axis='x', alpha=.15)
        fig.tight_layout()
        for extension in ('png', 'svg'):
            fig.savefig(folder / (filename + '.' + extension), dpi=180)
        plt.close(fig)
    fig, ax = plt.subplots(figsize=(10, 6))
    for state in latest.nlargest(5, 'reported_loss_usd').state:
        group = states[states.state == state].sort_values('year')
        ax.plot(group.year, group.reported_loss_usd / 1e9, marker='o', label=state)
    ax.set_xticks(sorted(data.year.unique()))
    ax.set_ylim(bottom=0)
    ax.set_ylabel('Reported loss (USD billions; nominal)')
    ax.set_xlabel('Report year; complainant location, not business headquarters')
    ax.set_title('Five-year loss trends: five largest latest-year state totals')
    ax.legend()
    ax.grid(alpha=.15)
    fig.tight_layout()
    for extension in ('png', 'svg'):
        fig.savefig(folder / ('state_loss_trends.' + extension), dpi=180)
    plt.close(fig)
    highest = latest.nlargest(10, 'reported_loss_usd')
    lowest = latest.nsmallest(10, 'reported_loss_usd')
    def table(frame):
        lines = ['| State | Complaints | Reported nominal loss | USD loss/complaint |',
                 '|---|---:|---:|---:|']
        for row in frame.itertuples():
            lines.append(f'| {row.state} | {row.reported_count:,} | ${row.reported_loss_usd:,.0f} | ${row.loss_per_reported_count_usd:,.0f} |')
        return '\n'.join(lines)
    report = f'''# State-level reported internet-crime harm, 2021–2025

There are 250 observations for the 50 states, plus 35 for DC and territories.
Rankings and plots compare the 50 states only. Figures locate complainants who
provided state information; they do not locate offenders or company headquarters.
These are overall reported internet-crime figures, not a fraud-only subset.

## Highest latest-year reported loss totals

{table(highest)}

## Lowest latest-year reported loss totals

{table(lowest)}

Low totals do not establish safety. Population and reporting differences matter;
loss per complaint is not loss per resident or an exposure-adjusted risk rate.
State and national crime-category tables are separate margins: they cannot tell
us which crime types drove a particular state's increase. A state-by-crime table
would be needed for that question.

![Highest state totals](highest_10_state_losses.png)
![Lowest state totals](lowest_10_state_losses.png)
![Five-year state trends](state_loss_trends.png)

`state_metrics.csv` retains source pages, table lines, original count headings,
annual changes, and loss/complaint. `state_trends.csv` reports total nominal loss
change and CAGR over four intervals. The 2021–22 state footnotes define their
Victims counts as numbers of complaints; we preserve the heading and document
that basis for using complaints as the state denominator across all five years.
Category counts retain their separate original unit handling.
'''
    (folder / 'README.md').write_text(report, encoding='utf-8')
    return trends
