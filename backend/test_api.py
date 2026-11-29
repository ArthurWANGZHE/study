from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_health_and_catalog():
    status = client.get('/api/health').json()
    assert status['status'] == 'ok'
    assert status['questions'] >= 1
    assert all(q['type'] in {'single','multiple','boolean'} for q in client.get('/api/questions').json())
    questions = client.get('/api/questions?chapter=ch07&verified_only=true').json()
    assert len(questions) >= 25
    assert all(q['chapterId'] == 'ch07' and q['verificationStatus'] == 'verified' for q in questions)
    assert client.get('/api/questions/' + questions[0]['id']).json() == questions[0]
    assert client.get('/api/questions/missing').status_code == 404
    assert client.get('/api/missing').status_code == 404

def test_production_spa():
    response = client.get('/')
    assert response.status_code == 200
    assert 'AutoLab' in response.text
