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
                         'source_category': f'SYNTHETIC category {chr(65+i)}',
                         'reported_count': n, 'count_unit': 'reported_victims',
                         'reported_loss_usd': round(n * severity), 'count_page': 1, 'loss_page': 1,
                         'count_evidence': 'SYNTHETIC test observation, not an IC3 finding',
                         'loss_evidence': 'SYNTHETIC test observation, not an IC3 finding',
                         'source_url': 'https://example.invalid/synthetic-only', 'source_sha256': '0' * 64})
    return pd.DataFrame(rows)


class IC3Tests(unittest.TestCase):
    def test_two_column_table_preserves_units_pages_and_evidence(self):
        lines = ['2025 Crime Types', 'By Victim Count By Loss Amount']
        for i in range(12):
            name = f'Test Type {chr(65+i)}'
            lines.append(f'{name} {100+i:,} {name} ${1000+i:,}')
        rows = parse_pages(['\n'.join(lines)], 2025, 'https://example.invalid/test', 'test-sha')
        self.assertEqual(len(rows), 12)
        self.assertEqual(rows[0]['reported_count'], 100)
        self.assertEqual(rows[0]['reported_loss_usd'], 1000)
        self.assertEqual(rows[0]['count_unit'], 'reported_victims')
        self.assertEqual(rows[0]['count_page'], 1)

    def test_bad_layout_stops_instead_of_fabricating_data(self):
        with self.assertRaises(ValueError):
            parse_pages(['2025 Crime Types No readable table'], 2025, 'url', 'hash')

    def test_contents_page_references_are_not_crime_observations(self):
        contents = ('CONTENTS\n2024 Crime Types By Victim Count ........ 10\n'
                    '2024 Crime Types By Loss Amount ........ 11\n'
                    'OVERALL STATE STATISTICS ........................ 15\n'
                    'OVERALL STATE STATISTICS ........................ 18')
        table = ['2024 Crime Types', 'By Victim Count By Loss Amount']
        for i in range(12):
            name = f'Test Type {chr(65+i)}'
            table.append(f'{name} {100+i:,} {name} ${1000+i:,}')
        rows = parse_pages(['Cover', contents, '\n'.join(table)], 2024, 'url', 'hash')
        self.assertEqual(len(rows), 12)
        self.assertTrue(all(r['count_page'] == 3 for r in rows))
        self.assertFalse(any('STATE STATISTICS' in r['category'] for r in rows))

    def test_real_conflicting_values_still_fail(self):
        table = ['2024 Crime Types', 'By Victim Count By Loss Amount']
        for i in range(12):
            name = f'Test Type {chr(65+i)}'
            table.append(f'{name} {100+i:,} {name} ${1000+i:,}')
        conflicting = '\n'.join(table).replace('Test Type A 100 ', 'Test Type A 999 ')
        with self.assertRaisesRegex(ValueError, 'conflicting table entries'):
            parse_pages(['\n'.join(table), conflicting], 2024, 'url', 'hash')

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
             patch('ic3_analysis.load', return_value=(validate(synthetic_data()), 'SYNTHETIC TEST ONLY')), \
             patch('builtins.print'):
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
             patch('builtins.print'):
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
             patch('ic3_analysis.load', return_value=(validate(frame), 'SYNTHETIC TEST ONLY')), \
             patch('builtins.print'):
            self.assertEqual(main(), 0)
            output = next((Path(folder) / 'ic3_results').iterdir())
            self.assertTrue((output / '03_loss_trends.png').exists())
            panels = pd.read_csv(output / 'panel_audit.csv')
            self.assertTrue(panels['complete_loss_panel'].all())
            self.assertFalse(panels['consistent_count_unit'].any())


if __name__ == '__main__':
    unittest.main()
