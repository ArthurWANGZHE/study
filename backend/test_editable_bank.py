import json
import pytest
from fastapi.testclient import TestClient
import backend.main as main
from backend.bank import parse_bank, replace_bank

DRAFT={'id':'user-001','chapterId':'ch07','type':'boolean','difficulty':2,'question':'ACK是否保证目标应用已经执行命令？','answers':['B'],'explanation':'链路确认和应用业务结果属于不同层级，需要分别验证。','optionExplanations':{'A':'链路层不保证业务执行。','B':'需要业务响应及执行证据。'}}

def test_unverified_alias_stays_a_review_draft():
    q=parse_bank([{**DRAFT,'verificationStatus':'unverified'}])['questions'][0]
    assert q['verificationStatus']=='needs_review'
    with pytest.raises(ValueError):
        parse_bank([{**DRAFT,'verificationStatus':'unknown-status'}])

def test_compact_file_and_three_types():
    q=parse_bank({'version':'1.1.0','questions':[DRAFT]})['questions'][0]
    assert q['correctAnswers']==['B'] and q['verificationStatus']=='needs_review'
    assert len(q['options'])==2
    with pytest.raises(ValueError):parse_bank([{**DRAFT,'type':'calculation'}])
    with pytest.raises(ValueError):parse_bank([DRAFT,DRAFT])

def test_file_add_delete_without_frontend_build_and_history_is_not_touched(tmp_path,monkeypatch):
    path=tmp_path/'question_bank.json'
    path.write_text(json.dumps({'version':'1.1.0','questions':[DRAFT]}),encoding='utf-8')
    monkeypatch.setattr(main,'BANK_FILE',path)
    client=TestClient(main.app)
    assert client.get('/api/health').json()['questions']==1
    second={**DRAFT,'id':'user-002'}
    path.write_text(json.dumps({'version':'1.1.0','questions':[DRAFT,second]}),encoding='utf-8')
    assert client.get('/api/health').json()['questions']==2
    response=client.put('/api/question-bank',json={'version':'1.1.0','questions':[second]})
    assert response.status_code==200 and response.json()['count']==1
    assert client.get('/api/questions/user-001').status_code==404
    assert client.get('/question_bank.json').headers['cache-control']=='no-store'
    assert path.with_name('question_bank.previous.json').is_file()

def test_bad_import_is_atomic_and_nonlocal_origins_are_rejected(tmp_path,monkeypatch):
    path=tmp_path/'question_bank.json'
    replace_bank(path,{'questions':[DRAFT]})
    original=path.read_bytes()
    with pytest.raises(ValueError):replace_bank(path,{'questions':[{**DRAFT,'answers':['Z']}]})
    assert path.read_bytes()==original
    monkeypatch.setattr(main,'BANK_FILE',path)
    client=TestClient(main.app)
    assert client.put('/api/question-bank',json={'questions':[DRAFT]},headers={'Origin':'https://unrelated.example'}).status_code==403
    for invalid in ({**DRAFT,'type':[]},{**DRAFT,'difficulty':True},{**DRAFT,'references':None},{**DRAFT,'references':[{'title':'bad','url':7}]}):
        assert client.put('/api/question-bank',json={'questions':[invalid]}).status_code==422
    assert path.read_bytes()==original
