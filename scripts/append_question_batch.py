"""Validate and append authored batches without overwriting any existing question.

By default this is a dry run. Pass --apply only after inspecting the batch report.
"""
import argparse
import hashlib
import json
import os
import sys
import tempfile
import time
import uuid
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from backend.bank import parse_bank


def append_batches(source, batches, *, apply=False, version=None):
    source=Path(source).resolve()
    original=source.read_bytes()
    payload=json.loads(original.decode('utf-8-sig'))
    if not isinstance(payload,dict) or not isinstance(payload.get('questions'),list):
        raise ValueError('Authoritative bank must contain a questions array')
    before=payload['questions']
    existing={q['id']:q for q in before}
    if len(existing)!=len(before):raise ValueError('Existing bank has duplicate IDs')
    incoming=[]
    for batch in batches:
        data=json.loads(Path(batch).read_text(encoding='utf-8-sig'))
        rows=data['questions'] if isinstance(data,dict) else data
        parse_bank({'version':version or payload.get('version','1.1.0'),'questions':rows})
        incoming.extend(rows)
    seen=set();additions=[]
    for q in incoming:
        identity=q['id']
        if identity in seen:raise ValueError('Duplicate staged ID: '+identity)
        seen.add(identity)
        if identity in existing:
            if existing[identity]!=q:raise ValueError('Refusing to overwrite existing ID: '+identity)
        else:additions.append(q)
    combined={**payload,'questions':before+additions}
    if version is not None:combined['version']=version
    parse_bank(combined)
    # Explicitly prove that no existing record or list position has been changed.
    assert combined['questions'][:len(before)]==before
    result={'before':len(before),'added':len(additions),'after':len(combined['questions']),
            'preservedExisting':len(before),'sourceSha256':hashlib.sha256(original).hexdigest(),
            'addedIds':[q['id'] for q in additions],'applied':False}
    if not apply:return result
    encoded=json.dumps(combined,ensure_ascii=False,indent=2,allow_nan=False).encode('utf-8')+b'\n'
    if original.startswith(b'\xef\xbb\xbf'):encoded=b'\xef\xbb\xbf'+encoded
    descriptor,temporary=tempfile.mkstemp(prefix='question-append-',suffix='.tmp',dir=source.parent)
    try:
        with os.fdopen(descriptor,'wb') as stream:stream.write(encoded)
        if source.read_bytes()!=original:raise ValueError('Bank changed during validation; rerun to preserve the latest user edits')
        folder=source.parent/'backups';folder.mkdir(exist_ok=True)
        backup=folder/f'question_bank.before-append-{uuid.uuid4().hex[:12]}.json'
        with backup.open('xb') as stream:stream.write(original)
        # Recheck immediately before replacement; never write a stale user snapshot.
        if source.read_bytes()!=original:raise ValueError('Bank changed during backup; rerun the append')
        for attempt in range(6):
            try:os.replace(temporary,source);break
            except PermissionError:
                if attempt==5:raise
                time.sleep(.025*2**attempt)
        result.update(applied=True,backup=str(backup),resultSha256=hashlib.sha256(encoded).hexdigest())
    finally:
        if os.path.exists(temporary):os.unlink(temporary)
    return result


if __name__=='__main__':
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('batches',nargs='+',type=Path)
    parser.add_argument('--source',type=Path,default=ROOT/'question_bank.json')
    parser.add_argument('--version')
    parser.add_argument('--apply',action='store_true')
    args=parser.parse_args()
    print(json.dumps(append_batches(args.source,args.batches,apply=args.apply,version=args.version),ensure_ascii=False,indent=2))
