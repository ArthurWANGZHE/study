"""Stable-ID batch merging shared by repeatable content authoring scripts."""
import json
import os
import tempfile
import time
from pathlib import Path


def merge_batch(path: Path, batch: list[dict]) -> list[dict]:
    """Upsert only the author's batch, keep other batches, then replace atomically."""
    path = Path(path)
    incoming = {row['id']: row for row in batch}
    if len(incoming) != len(batch):
        raise ValueError('Duplicate question ID in authoring batch')
    existing = json.loads(path.read_text(encoding='utf-8')) if path.exists() else []
    merged = {row['id']: row for row in existing}
    merged.update(incoming)
    rows = sorted(merged.values(), key=lambda row: row['id'])
    if any(row['chapterId'] != path.stem for row in rows):
        raise ValueError('Chapter/file association mismatch')
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=path.name+'.', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(descriptor, 'w', encoding='utf-8') as stream:
            json.dump(rows, stream, ensure_ascii=False, indent=2)
            stream.write('\n')
        # Windows file watchers/virus scanners may briefly deny replacement of
        # a just-read file. Retry the atomic operation without truncating it.
        for attempt in range(6):
            try:
                os.replace(temporary, path)
                break
            except PermissionError:
                if attempt == 5:
                    raise
                time.sleep(0.025 * 2**attempt)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return rows
