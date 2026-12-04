import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from ic3_data import YEARS, category_name, parse_pages, validate
from ic3_analysis import add_metrics, category_trends, cluster_categories, main


def synthetic_data():
    rows = []
    for i in range(24):
        base_count, base_severity = [(100, 10), (10000, 10), (1000, 10000)][i // 8]
        for year in YEARS:
            n = round(base_count * (1 + (i % 8) / 100) * 1.05 ** (year - YEARS[0]))
            severity = base_severity * 1.07 ** (year - YEARS[0])
            rows.append({'year': year, 'category': f'SYNTHETIC category {chr(65+i)}',
                         'record_type': 'crime_type', 'source_category': f'SYNTHETIC category {chr(65+i)}',
                         'reported_count': n, 'count_unit': 'reported_victims',
                         'reported_loss_usd': round(n * severity), 'count_page': 1, 'loss_page': 1,
                         'count_evidence': 'SYNTHETIC test observation, not an IC3 finding',
                         'loss_evidence': 'SYNTHETIC test observation, not an IC3 finding',
                         'source_url': 'https://example.invalid/synthetic-only', 'source_sha256': '0' * 64})
    return pd.DataFrame(rows)


def synthetic_states():
    from ic3_states import STATE_NAMES, OTHER_LOCATIONS, state_metrics
    rows = []
    for n, name in enumerate(STATE_NAMES + OTHER_LOCATIONS):
        for year in YEARS:
            rows.append({'year': year, 'state': name, 'geography_type': 'state' if name in STATE_NAMES else 'district' if name == 'District of Columbia' else 'territory',
                         'reported_count': 100 + n + year - 2021,
                         'reported_loss_usd': 10000 + n * 100 + (year - 2021) * 100,
                         'count_unit': 'reported_complaints', 'source_count_label': 'SYNTHETIC',
                         'count_page': 1, 'loss_page': 1, 'count_evidence': 'SYNTHETIC', 'loss_evidence': 'SYNTHETIC',
                         'source_url': 'https://example.invalid/synthetic', 'source_sha256': 'synthetic'})
    return state_metrics(pd.DataFrame(rows))


class IC3Tests(unittest.TestCase):
    def test_official_table_layouts_pair_every_row_and_separate_descriptors(self):
        from ic3_data import parse_pages
        folder = Path(__file__).parent / 'fixtures'
        expected = {2021: (30, 2), 2022: (27, 2), 2023: (26, 2), 2024: (26, 1), 2025: (26, 3)}
        anchors = {2021: ('Investment', 20561, 1455943193),
                   2022: ('Tech Support', 32538, 806551993),
                   2023: ('Extortion', 48223, 74821835),
                   2024: ('Business Email Compromise', 21442, 2770151146),
                   2025: ('Non-Payment/Non-Delivery', 56478, 503373587)}
        for year in YEARS:
            pages = [p.read_text() for p in sorted(folder.glob(f'{year}_page_*.txt'),
                      key=lambda p: int(p.stem.split('_')[-1]))]
            rows = parse_pages(pages, year, 'official-report-text-fixture', 'fixture')
            self.assertEqual(sum(r['record_type'] == 'crime_type' for r in rows), expected[year][0])
            self.assertEqual(sum(r['record_type'] == 'descriptor' for r in rows), expected[year][1])
            name, count, loss = anchors[year]
            row = next(r for r in rows if r['category'] == name)
            self.assertEqual((row['reported_count'], row['reported_loss_usd']), (count, loss))
            self.assertFalse(any(r['category'] in ('Ic', 'Internet Crime Report') for r in rows))

    def test_all_latest_year_values_match_independent_three_year_tables(self):
        import re
        folder = Path(__file__).parent / 'fixtures'
        pages = [p.read_text() for p in sorted(folder.glob('2025_page_*.txt'))]
        rows = parse_pages(pages, 2025, 'url', 'hash')
        actual = {r['category']: r for r in rows if r['record_type'] == 'crime_type'}
        for page, field in [(25, 'reported_count'), (26, 'reported_loss_usd')]:
            checked = set()
            for line in (folder / f'2025_comparison_{page}.txt').read_text().splitlines():
                match = re.match(r'^\s*([A-Za-z][A-Za-z /&-]+?)\s{2,}(\$?[\d,]+)\s+', line)
                if match:
                    name = category_name(match.group(1))
                    if name in actual:
                        value = int(match.group(2).replace('$', '').replace(',', ''))
                        self.assertEqual(actual[name][field], value, (name, field))
                        checked.add(name)
            self.assertEqual(checked, set(actual))

    def test_bad_layout_stops_instead_of_fabricating_data(self):
        with self.assertRaises(ValueError):
            parse_pages(['2025 Crime Types No readable table'], 2025, 'url', 'hash')

    def test_contents_page_references_are_not_crime_observations(self):
        folder = Path(__file__).parent / 'fixtures'
        pages = [p.read_text() for p in sorted(folder.glob('2024_page_*.txt'), key=lambda p: int(p.stem.split('_')[-1]))]
        contents = 'CONTENTS\n2024 Crime Types By Victim Count ........ 10'
        rows = parse_pages([contents] + pages, 2024, 'url', 'hash')
        self.assertTrue(all(r['count_page'] > 1 for r in rows))

    def test_real_conflicting_values_still_fail(self):
        folder = Path(__file__).parent / 'fixtures'
        pages = [p.read_text() for p in sorted(folder.glob('2024_page_*.txt'), key=lambda p: int(p.stem.split('_')[-1]))]
        conflict = pages[-1].replace('$6,570,639,864', '$6,570,639,865')
        with self.assertRaisesRegex(ValueError, 'conflicting table entries'):
            parse_pages(pages + [conflict], 2024, 'url', 'hash')

    def test_validation_rejects_duplicates_missing_years_and_nonfinite(self):
        data = synthetic_data()
        validate(data)
        with self.assertRaises(ValueError):
            validate(pd.concat([data, data.iloc[:1]]))
        with self.assertRaises(ValueError):
            validate(data[data.year != YEARS[-1]])
        data['reported_loss_usd'] = data['reported_loss_usd'].astype(float)
        data.loc[0, 'reported_loss_usd'] = np.inf
        with self.assertRaises(ValueError):
            validate(data)

    def test_real_run_label_fragments_and_footer_are_rejected(self):
        for label in ['Business Email', 'Internet Crime Report', 'Ipr/Copyright And', 'Non-Payment/']:
            data = synthetic_data()
            data.loc[0, 'category'] = label
            with self.assertRaisesRegex(ValueError, 'Incomplete category labels'):
                validate(data)

    def test_change_decomposition_sums_to_observed_change(self):
        data = add_metrics(synthetic_data())
        for category, group in data.groupby('category'):
            group = group.sort_values('year')
            observed = group['reported_loss_usd'].diff().iloc[1:].to_numpy()
            explained = (group['count_effect_usd'] + group['severity_effect_usd']).iloc[1:].to_numpy()
            np.testing.assert_allclose(observed, explained, rtol=1e-10, atol=1e-8)

    def test_zero_base_and_missing_year_do_not_become_growth(self):
        data = synthetic_data().iloc[:5].copy()
        data.loc[data.year == YEARS[0], 'reported_loss_usd'] = 0
        metrics = add_metrics(data)
        self.assertTrue(np.isnan(metrics.loc[metrics.year == YEARS[1], 'loss_yoy_percent'].iloc[0]))
        metrics = add_metrics(data[data.year != YEARS[1]])
        self.assertTrue(np.isnan(metrics.loc[metrics.year == YEARS[2], 'loss_yoy_percent'].iloc[0]))

    def test_unit_change_disables_count_growth_and_decomposition(self):
        data = synthetic_data().iloc[:5].copy()
        data.loc[data.year == YEARS[-1], 'count_unit'] = 'reported_complaints'
        metrics = add_metrics(data)
        row = metrics.iloc[-1]
        self.assertTrue(np.isnan(row['count_yoy_percent']))
        self.assertTrue(np.isnan(row['count_effect_usd']))
        self.assertFalse(category_trends(metrics).iloc[0]['consistent_count_unit'])
        self.assertTrue(category_trends(metrics).iloc[0]['complete_loss_panel'])
        self.assertFalse(np.isnan(category_trends(metrics).iloc[0]['nominal_loss_cagr_percent']))

    def test_typography_is_normalized_but_different_crime_scopes_are_not_merged(self):
        self.assertEqual(category_name('INVESTMENT'), category_name('Investment'))
        self.assertEqual(category_name('Non-Payment / Non-Delivery'), category_name('Non-Payment/Non-Delivery'))
        self.assertNotEqual(category_name('BEC/EAC'), category_name('Business Email Compromise'))
        frame = synthetic_data()
        frame.loc[frame.year >= 2024, 'category'] = frame.loc[frame.year >= 2024, 'category'].str.upper()
        frame.loc[frame.year >= 2024, 'source_category'] = frame.loc[frame.year >= 2024, 'source_category'].str.upper()
        normalized = validate(frame)
        panels = category_trends(add_metrics(normalized))
        self.assertEqual(len(panels), 24)
        self.assertTrue(panels['complete_loss_panel'].all())

    def test_missing_count_does_not_erase_a_complete_dollar_loss_series(self):
        frame = synthetic_data().iloc[:5].copy()
        frame.loc[frame.year == YEARS[1], 'reported_count'] = np.nan
        panel = category_trends(add_metrics(frame)).iloc[0]
        self.assertTrue(panel['complete_loss_panel'])
        self.assertFalse(panel['complete_count_panel'])
        self.assertFalse(np.isnan(panel['nominal_loss_cagr_percent']))

    def test_k_selection_is_highest_tested_silhouette_not_five_year_clustering(self):
        data = add_metrics(synthetic_data())
        latest = data[data.year == YEARS[-1]]
        labels, scores, profiles, method = cluster_categories(latest)
        expected = int(scores.sort_values(['mean_silhouette', 'k'], ascending=[False, True]).iloc[0]['k'])
        self.assertEqual(method['selected_k'], expected)
        self.assertEqual(method['selected_k'], 3)
        self.assertEqual(len(labels), 24)
        self.assertEqual(int(profiles['categories'].sum()), 24)
        self.assertEqual(len(method['features']), 2)

    def test_degenerate_features_do_not_force_clusters(self):
        data = add_metrics(synthetic_data())
        latest = data[data.year == YEARS[-1]].copy()
        latest['reported_count'] = 100
        latest['loss_per_reported_count_usd'] = 10
        with self.assertRaises(ValueError):
            cluster_categories(latest)

    def test_complete_workflow_creates_report_and_all_graphs_from_synthetic_fixture(self):
        with tempfile.TemporaryDirectory() as folder, \
             patch('ic3_analysis.ROOT', Path(folder)), \
             patch('ic3_analysis.load', return_value=(validate(synthetic_data()), synthetic_states(), 'SYNTHETIC TEST ONLY')), \
             patch('builtins.print'), patch('ic3_analysis.analyze_with_openai'):
            self.assertEqual(main(), 0)
            output = next((Path(folder) / 'ic3_results').iterdir())
            self.assertTrue((output / 'ANALYSIS.md').exists())
            self.assertEqual(len(list(output.glob('*.png'))), 7)
            self.assertEqual(len(list(output.glob('*.svg'))), 7)
            self.assertIn('SYNTHETIC TEST ONLY', (output / 'ANALYSIS.md').read_text())

    def test_blocker_produces_status_not_a_false_analysis(self):
        with tempfile.TemporaryDirectory() as folder, \
             patch('ic3_analysis.ROOT', Path(folder)), \
             patch('ic3_analysis.load', side_effect=ValueError('Source data unavailable')), \
             patch('builtins.print'), patch('ic3_analysis.analyze_with_openai'):
            self.assertEqual(main(), 1)
            output = next((Path(folder) / 'ic3_results').iterdir())
            self.assertTrue((output / 'RUN_STATUS.md').exists())
            self.assertFalse((output / 'ANALYSIS.md').exists())
            self.assertEqual(len(list(output.glob('*.png'))), 0)

    def test_workflow_keeps_loss_trends_when_count_units_change(self):
        frame = synthetic_data()
        frame.loc[frame.year >= 2024, 'category'] = frame.loc[frame.year >= 2024, 'category'].str.upper()
        frame.loc[frame.year >= 2024, 'count_unit'] = 'reported_complaints'
        with tempfile.TemporaryDirectory() as folder, \
             patch('ic3_analysis.ROOT', Path(folder)), \
             patch('ic3_analysis.load', return_value=(validate(frame), synthetic_states(), 'SYNTHETIC TEST ONLY')), \
             patch('builtins.print'), patch('ic3_analysis.analyze_with_openai'):
            self.assertEqual(main(), 0)
            output = next((Path(folder) / 'ic3_results').iterdir())
            self.assertTrue((output / '03_loss_trends.png').exists())
            panels = pd.read_csv(output / 'panel_audit.csv')
            self.assertTrue(panels['complete_loss_panel'].all())
            self.assertFalse(panels['consistent_count_unit'].any())


if __name__ == '__main__':
    unittest.main()
