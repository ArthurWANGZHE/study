"""Independent numerical checks for authored chapter 01–07 calculation questions.

This module does NOT evaluate the stored calculationFormula or echo numericAnswer.
Inputs are independently transcribed from each problem statement, with unit
conversion here. IDs are stable and must be reviewed if a statement is changed.
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CHECKS = {
    'ch01-014': (1280 * 720 * 12 * 30 / 1_000_000, '1280*720*12*30/1e6 Mbit/s'),
    'ch01-015': (sum([20, 8, 12, 5]), 'sum of four serial stage delays, ms'),
    'ch01-016': (8 * 3 - (8 * .5 + 4), 'old eight cable runs minus aggregation wiring, m'),
    'ch02-014': (4 * 1920 * 1080 * 2 * 3, 'four streams * pixels * bytes/pixel * buffers, byte'),
    'ch02-015': (4_000_000 / 800_000_000 * 1000, 'bytes / bytes per second * 1000, ms'),
    'ch02-016': ((2 / 10 + 3 / 20) * 100, 'sum of execution/period, percent'),
    'ch03-014': (12 / 120, 'Ohmic current, ampere'),
    'ch03-015': (0.4 ** 2 * 10, 'I^2 R, watt'),
    'ch03-016': (10_000 * 100e-12 * 1e6, 'RC time constant in microseconds'),
    'ch04-014': (2 * 72, 'milliampere * hour, mAh'),
    'ch04-015': (8 * 15, 'watt * second, joule'),
    'ch04-016': (list(range(5, 100, 5))[4 - 1], 'fourth sample at 5-ms grid, ms'),
    'ch05-014': ((14 - 250) % (1 << 8), '8-bit modular elapsed ticks'),
    'ch05-015': (10 - (4 + 2 + 1.5), 'deadline minus response components, ms'),
    'ch05-016': (len(range(10, 3601, 10)) * 256, 'one leak per ten seconds over hour, byte'),
    'ch06-014': (int('2A', 16), 'base-16 conversion'),
    'ch06-015': (1234 / 10 - 40, 'decimal scaling followed by offset'),
    'ch06-016': (1000 * 60 * 8 / 1000, 'application bytes per frame only, kbit/s'),
    'ch07-014': (80_000_000 / 8 / 20 / 1000, 'fclock / prescaler / TQ-per-bit, kbit/s'),
    'ch07-015': ((1 + 15) / sum([1, 15, 4]) * 100, 'sample location divided by bit duration, percent'),
    'ch07-016': (1000 * 130 / 500_000 * 100, 'occupied bits divided by capacity, percent'),
}

BASE_IDS = {f'ch{c:02}-{i:03}' for c in range(1, 8) for i in range(1, 26)}
CHECKED_IDS = {'ch01-014', 'ch02-015', 'ch04-015', 'ch04-014', 'ch03-016', 'ch07-014', 'ch05-015', 'ch01-016', 'ch06-014', 'ch01-015', 'ch06-016', 'ch04-016', 'ch02-014', 'ch07-016', 'ch05-016', 'ch03-015', 'ch07-015', 'ch03-014', 'ch02-016', 'ch06-015', 'ch05-014'}

def main():
    indexed = {}
    for ch in range(1, 8):
        data = json.loads((ROOT / f'data/chapters/ch{ch:02}.json').read_text(encoding='utf-8'))
        data = [q for q in data if q['id'] in BASE_IDS]
        assert len(data) == 25
        for q in data:
            assert q['id'] not in indexed
            indexed[q['id']] = q
            assert q['explanation'] and q['question'] and q['references']
            if q['options']:
                ids = {x['id'] for x in q['options']}
                assert set(q['correctAnswers']) <= ids
                assert set(q['optionExplanations']) == ids
    calculations = {q['id'] for q in indexed.values() if q['type'] == 'calculation'}
    assert calculations == set(CHECKS), (calculations - set(CHECKS), set(CHECKS) - calculations)
    for qid, (expected, derivation) in CHECKS.items():
        q = indexed[qid]
        assert math.isclose(q['numericAnswer'], expected, abs_tol=1e-6), (qid, q['numericAnswer'], expected)
        assert abs(float(q['correctAnswers'][0]) - expected) < 1e-6
        print(f'{qid}: {expected:g} OK ({derivation})')
    # Independent protocol/data vectors relevant to authored non-calculation cases.
    assert int.from_bytes(bytes.fromhex('34 12'), 'little', signed=False) == 4660
    assert int.from_bytes(bytes.fromhex('9C FF'), 'little', signed=True) == -100
    fd_dlc_lengths = list(range(9)) + [12, 16, 20, 24, 32, 48, 64]
    assert fd_dlc_lengths[9] == 12 and fd_dlc_lengths[15] == 64
    print('PASS: 175 records, 21 independent numerical checks, signed/unsigned little-endian and CAN FD DLC vectors.')

if __name__ == '__main__':
    main()
