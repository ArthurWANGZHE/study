"""Compare the original 500 records to their reproducible authoring sources.

Rebuilds only into an owned temporary directory, never the live question bank.
"""
import json
import runpy
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    scratch = ROOT / '.pytest_cache' / 'content-rebuild'
    scratch.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='original-', dir=scratch) as folder:
        destination = Path(folder).resolve()
        assert destination.is_relative_to(scratch.resolve())
        count = 0
        for name, entry in [('content_01_07.py', 'write_all'), ('content_08_14.py', 'write'), ('content_15_20.py', 'write')]:
            module = runpy.run_path(str(ROOT / 'scripts' / name))
            writer = module[entry]
            writer.__globals__['ROOT'] = destination
            writer()
        for expected_path in sorted((destination / 'data' / 'chapters').glob('ch*.json')):
            expected = json.loads(expected_path.read_text(encoding='utf-8'))
            actual = {q['id']: q for q in json.loads((ROOT / 'data' / 'chapters' / expected_path.name).read_text(encoding='utf-8'))}
            for question in expected:
                assert actual.get(question['id']) == question, f'Original record changed: {question["id"]}'
                count += 1
        assert count == 500, count
        print('PASS: all original 500 question records preserved, including IDs, answers, versions and references.')


if __name__ == '__main__':
    main()
