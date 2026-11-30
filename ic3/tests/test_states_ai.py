import json
import tempfile
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from ic3_ai import analyze_with_openai, save_research_json
from ic3_data import YEARS
from ic3_states import parse_state_pages, state_metrics, state_trends


class StateAndAITests(unittest.TestCase):
    def state_data(self):
        import pandas as pd
        rows = []
        folder = Path(__file__).parent / 'fixtures'
        for year in YEARS:
            pages = [p.read_text() for p in sorted(folder.glob(f'{year}_state_*.txt'),
                     key=lambda p: int(p.stem.split('_')[-1]))]
            rows.extend(parse_state_pages(pages, year, f'https://example.invalid/{year}', 'fixture'))
        return state_metrics(pd.DataFrame(rows))

    def test_five_real_tables_cover_states_dc_territories_without_subgroup_duplicates(self):
        data = self.state_data()
        self.assertEqual(len(data), 285)
        self.assertEqual(len(data[data.geography_type == 'state']), 250)
        self.assertTrue(data[data.geography_type != 'state'].loss_rank_among_50_states.isna().all())
        california = data.query('state == "California"').sort_values('year')
        self.assertEqual(california.reported_count.tolist(), [67095, 80766, 77271, 96265, 116414])
        self.assertEqual(california.reported_loss_usd.tolist(), [1227989139, 2012806866, 2159454513, 2539041635, 3674716305])
        self.assertEqual(len(state_trends(data)), 57)
        first = california.iloc[0]
        self.assertEqual(first.source_count_label, 'Victims')
        self.assertEqual(first.count_unit, 'reported_complaints')

    def test_missing_table_does_not_become_zero_observations(self):
        with self.assertRaises(ValueError):
            parse_state_pages(['No state table'], 2025, 'url', 'hash')

    def test_json_has_separate_margins_nulls_and_unique_evidence_ids(self):
        import pandas as pd
        states = self.state_data()
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            bundle = save_research_json(folder, pd.DataFrame([{'category': 'Example', 'year': 2025, 'amount': float('nan')}]),
                      pd.DataFrame(), states, pd.DataFrame(), pd.DataFrame([{'cluster': 1}, {'cluster': 2}]), {'selected_k': 2})
            decoded = json.loads((folder / 'research_data.json').read_text(), parse_constant=lambda s: self.fail(s))
            self.assertIsNone(decoded['crime_categories'][0]['amount'])
            self.assertEqual(len(decoded['state_observations']), 285)
            identifiers = [r['evidence_id'] for key, value in bundle.items() if isinstance(value, list)
                           for r in value if isinstance(r, dict) and 'evidence_id' in r]
            self.assertEqual(len(identifiers), len(set(identifiers)))

    def test_no_api_key_keeps_math_and_skips_external_call(self):
        with tempfile.TemporaryDirectory() as name, patch.dict('os.environ', {}, clear=True), \
             patch('ic3_ai.sys.stdin.isatty', return_value=False), patch('openai.OpenAI') as client:
            analyze_with_openai({}, Path(name))
            client.assert_not_called()
            self.assertTrue((Path(name) / 'AI_STATUS.md').exists())

    def test_headless_api_sends_numeric_evidence_and_saves_reviewable_draft(self):
        response = SimpleNamespace(status='completed', output_text='DRAFT: source evidence only.',
                                   model='test-model', id='test-response', usage=None)
        bundle = {'crime_categories': [{'evidence_id': 'crime:2025:Example', 'reported_loss_usd': 123,
                                       'count_evidence': 'long raw line'}],
                  'descriptors': [], 'state_observations': [], 'limitations': ['Not company losses']}
        with tempfile.TemporaryDirectory() as name, \
             patch.dict('os.environ', {'OPENAI_API_KEY': 'not-a-real-secret', 'OPENAI_MODEL': 'test-model'}, clear=True), \
             patch('openai.OpenAI') as client:
            client.return_value.responses.create.return_value = response
            analyze_with_openai(bundle, Path(name))
            request = client.return_value.responses.create.call_args.kwargs
            self.assertFalse(request['store'])
            self.assertIn('crime:2025:Example', request['input'])
            self.assertNotIn('long raw line', request['input'])
            self.assertIn('not their cross-tabulation', request['instructions'])
            self.assertIn('Do not select or broaden the research question', request['instructions'])
            self.assertIn('not a fraud-only state series', request['instructions'])
            self.assertNotIn('a proposed measurable prevention pilot', request['instructions'])
            self.assertTrue((Path(name) / 'AI_ANALYSIS_DRAFT.md').exists())
            self.assertNotIn('not-a-real-secret', ''.join(p.read_text() for p in Path(name).iterdir()))

    def test_api_error_does_not_echo_credentials_or_produce_a_fake_analysis(self):
        bundle = {'crime_categories': [], 'descriptors': [], 'state_observations': []}
        with tempfile.TemporaryDirectory() as name, \
             patch.dict('os.environ', {'OPENAI_API_KEY': 'not-a-real-secret'}, clear=True), \
             patch('openai.OpenAI', side_effect=RuntimeError('not-a-real-secret')):
            analyze_with_openai(bundle, Path(name))
            self.assertFalse((Path(name) / 'AI_ANALYSIS_DRAFT.md').exists())
            self.assertNotIn('not-a-real-secret', (Path(name) / 'AI_STATUS.md').read_text())


if __name__ == '__main__':
    unittest.main()
