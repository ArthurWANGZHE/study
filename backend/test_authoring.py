"""Regression tests for preserving later batches when original content is rebuilt."""
import json
import pytest
from scripts.bank_io import merge_batch


def test_merging_base_batch_keeps_expansion_ids_and_updates_only_owned_rows(tmp_path):
    path = tmp_path / 'ch01.json'
    base = {'id': 'ch01-001', 'chapterId': 'ch01', 'title': 'original'}
    later = {'id': 'ch01-026', 'chapterId': 'ch01', 'title': 'new concept'}
    merge_batch(path, [later])
    merge_batch(path, [base])
    result = merge_batch(path, [{**base, 'title': 'corrected original'}])
    assert len(result) == 2
    assert result[0]['title'] == 'corrected original'
    assert result[1] == later
    assert json.loads(path.read_text(encoding='utf-8')) == result


def test_invalid_author_batch_leaves_existing_data_unchanged(tmp_path):
    path = tmp_path / 'ch01.json'
    row = {'id': 'ch01-001', 'chapterId': 'ch01'}
    merge_batch(path, [row])
    original = path.read_bytes()
    with pytest.raises(ValueError):
        merge_batch(path, [row, row])
    with pytest.raises(ValueError):
        merge_batch(path, [{'id': 'ch02-001', 'chapterId': 'ch02'}])
    assert path.read_bytes() == original
