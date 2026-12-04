import unittest
from collections import Counter

from generate_data import generate


class DatasetTest(unittest.TestCase):
    def test_input_contract(self):
        rows = generate(1800000000000)
        unique = {}
        for row in rows:
            self.assertEqual(row, unique.setdefault(row['event_id'], row))
            self.assertEqual(set(row), {
                'event_id', 'vehicle_id', 'event_time', 'speed',
                'engine_temperature', 'alarm',
            })
        self.assertEqual(len(unique), 27200)
        self.assertEqual(len(rows) - len(unique), 272)
        counts = Counter(row['vehicle_id'] for row in unique.values())
        self.assertEqual(counts.pop('test-001'), 20000)
        self.assertEqual(set(counts.values()), {360})
        self.assertEqual(sum(row['alarm'] for row in unique.values()), 28)
        self.assertTrue(any(a['event_time'] > b['event_time'] for a, b in zip(rows, rows[1:])))
        self.assertLess(len({(r['vehicle_id'], r['event_time']) for r in unique.values()}), len(unique))
        self.assertEqual(rows, generate(1800000000000))


if __name__ == '__main__':
    unittest.main()
