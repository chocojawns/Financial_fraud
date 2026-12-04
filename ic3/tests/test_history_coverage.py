import csv
from io import StringIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from history_coverage import inspect_population, read_source
from ic3_states import STATE_NAMES


def population_fixture():
    rows = [{'SUMLEV': '040', 'NAME': name, 'POPESTIMATE2021': '1000000',
             'POPESTIMATE2022': '1010000'} for name in STATE_NAMES]
    return rows


def encode(rows):
    stream = StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


class HistoryCoverageTests(unittest.TestCase):
    def test_population_schema_requires_every_state_and_year(self):
        self.assertEqual(inspect_population(encode(population_fixture()), [2021, 2022])['state_rows'], 50)
        with self.assertRaisesRegex(ValueError, 'columns'):
            inspect_population(encode(population_fixture()), [2021, 2023])
        with self.assertRaisesRegex(ValueError, 'each of the 50 states once'):
            inspect_population(encode(population_fixture()[:-1]), [2021, 2022])

    def test_population_duplicates_and_nonpositive_values_fail(self):
        rows = population_fixture()
        rows[-1] = rows[0].copy()
        with self.assertRaises(ValueError):
            inspect_population(encode(rows), [2021, 2022])
        rows = population_fixture()
        rows[0]['POPESTIMATE2021'] = '0'
        with self.assertRaisesRegex(ValueError, 'Invalid population'):
            inspect_population(encode(rows), [2021, 2022])

    def test_local_sources_remain_usable_after_network_block(self):
        with tempfile.TemporaryDirectory() as name, patch('history_coverage.ROOT', Path(name)), patch('history_coverage.fetch') as fetch:
            local = Path(name) / 'ic3/input'
            local.mkdir(parents=True)
            (local / 'test.pdf').write_bytes(b'%PDF test bytes')
            data, origin = read_source('test.pdf', 'https://example.invalid', True)
            self.assertEqual(data, b'%PDF test bytes')
            self.assertIn('local', origin)
            with self.assertRaises(RuntimeError):
                read_source('missing.pdf', 'https://example.invalid', True)
            fetch.assert_not_called()


if __name__ == '__main__':
    unittest.main()
