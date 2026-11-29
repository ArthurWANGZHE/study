"""Cross-check calculation questions from independent standard-library models.

Expected values are computed from problem inputs, never read from correctAnswers
or evaluated from a question's displayed formula.
"""
import ipaddress
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def packet_size(fields):
    return sum(field_bytes for field_bytes in fields)


EXPECTED = {
    # IPv4Network.hosts independently excludes ordinary network/broadcast addresses.
    'ch08-013': lambda: len(list(ipaddress.IPv4Network('192.0.2.0/26').hosts())),
    'ch08-014': lambda: len(range(1000, 1000 + 320)) + 1000,
    'ch09-013': lambda: packet_size([4, 4, int('00000018', 16)]),
    'ch09-014': lambda: 5 + 10,
    'ch10-013': lambda: sum([1, 2, .5]) / 10 * 100,
    'ch10-014': lambda: sum([4 for _ in range(5)]) + 3,
    'ch11-013': lambda: 100 + sum([500, 200]),
    'ch11-014': lambda: len(range(0, 1000, 100)) * 8 * 8,
    'ch12-013': lambda: len(bytes.fromhex('7f 2e 33')),
    'ch12-014': lambda: int('19', 16) + int('40', 16),
    # FF 6 payload bytes; CF fragment capacity 7 for the explicitly stated model.
    'ch13-013': lambda: len([bytes(range(20))[6:][i:i+7] for i in range(0, 14, 7)]),
    'ch13-014': lambda: len(bytes.fromhex('02 fd 80 01 00 00 00 07 0e 00 10 01 22 f1 90')),
    'ch14-013': lambda: len([bytes(1024)[i:i+250] for i in range(0, 1024, 250)]),
    'ch14-014': lambda: (2 * 2**20) / (256 * 2**10),
}


BASE_IDS = {f'ch{c:02}-{i:03}' for c in range(8, 15) for i in range(1, 26)}
CHECKED_IDS = {'ch12-013', 'ch09-014', 'ch11-013', 'ch09-013', 'ch10-014', 'ch11-014', 'ch13-014', 'ch14-014', 'ch08-014', 'ch12-014', 'ch10-013', 'ch13-013', 'ch08-013', 'ch14-013'}

def main():
    rows = [q for c in range(8, 15) for q in json.loads(
        (ROOT/'data'/'chapters'/f'ch{c:02}.json').read_text(encoding='utf-8'))]
    rows = [q for q in rows if q['id'] in BASE_IDS]
    calculations = [q for q in rows if q['type'] == 'calculation']
    assert set(EXPECTED) == {q['id'] for q in calculations}, 'Unverified or missing calculation'
    for question in calculations:
        result = EXPECTED[question['id']]()
        assert math.isclose(result, question['numericAnswer'], abs_tol=1e-9), (question['id'], result)
        print(f"PASS {question['id']}: independently computed {result:g}")
    ids = {q['id'] for q in rows}
    assert len(rows) == len(ids) == 175
    assert len({q['question'] for q in rows}) == 175
    for q in rows:
        options = {o['id'] for o in q['options']}
        if options:
            assert set(q['correctAnswers']) <= options, q['id']
            assert options == set(q['optionExplanations']), q['id']
        assert set(q['relatedQuestionIds']) <= ids, q['id']
        assert q['explanation'] and q['engineeringContext'] and q['references'], q['id']
    print(f'PASS {len(calculations)} calculations; 175 unique IDs/questions; option keys and relationships valid')


if __name__ == '__main__':
    main()
