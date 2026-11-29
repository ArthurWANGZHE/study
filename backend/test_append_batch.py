import json
import pytest
from scripts.append_question_batch import append_batches


def row(identity):
    return {'id':identity,'chapterId':'ch07','type':'boolean','difficulty':2,
      'question':'链路层确认是否必然代表指定业务执行成功？','answers':['B'],
      'explanation':'链路层确认只对应相应链路层语义，业务结果需要独立应用证据。',
      'optionExplanations':{'A':'不能把局部确认扩展为端到端执行保证。','B':'应核对实际业务响应和执行状态。'},
      'verificationStatus':'needs_review','personalAuthorField':'keep this field'}


def files(tmp_path,additions):
    source=tmp_path/'question_bank.json';batch=tmp_path/'batch.json'
    source.write_text(json.dumps({'version':'1.1.0','questions':[row('existing')]}),encoding='utf-8')
    batch.write_text(json.dumps(additions),encoding='utf-8')
    return source,batch


def test_dry_run_has_no_side_effects(tmp_path):
    source,batch=files(tmp_path,[row('new')]);before=source.read_bytes()
    result=append_batches(source,[batch])
    assert result['added']==1 and not result['applied']
    assert source.read_bytes()==before and not (tmp_path/'backups').exists()


def test_append_keeps_all_existing_fields_and_exact_recovery_copy(tmp_path):
    source,batch=files(tmp_path,[row('new')]);before=source.read_bytes()
    result=append_batches(source,[batch],apply=True,version='1.2.0')
    current=json.loads(source.read_text(encoding='utf-8'))
    assert current['questions'][0]==row('existing')
    assert current['questions'][1]==row('new')
    assert current['version']=='1.2.0' and result['preservedExisting']==1
    from pathlib import Path
    assert Path(result['backup']).read_bytes()==before
    assert append_batches(source,[batch],apply=True)['added']==0


def test_collision_or_invalid_batch_cannot_overwrite_user_content(tmp_path):
    source,batch=files(tmp_path,[{**row('existing'),'question':'A different question'}]);before=source.read_bytes()
    with pytest.raises(ValueError,match='Refusing to overwrite'):
        append_batches(source,[batch],apply=True)
    assert source.read_bytes()==before
    batch.write_text(json.dumps([{**row('new'),'answers':['not-an-option']}]),encoding='utf-8')
    with pytest.raises(ValueError):append_batches(source,[batch],apply=True)
    assert source.read_bytes()==before


def test_duplicate_staged_ids_are_rejected(tmp_path):
    source,batch=files(tmp_path,[row('new'),row('new')])
    with pytest.raises(ValueError):append_batches(source,[batch],apply=True)
