import json
from pathlib import Path
import pytest
import pandas as pd
from fastapi.testclient import TestClient
from src.api.main import app
ROOT=Path(__file__).resolve().parents[1]
FIX=json.loads((ROOT/'tests/inference_fixture.json').read_text(encoding='utf-8'))
@pytest.fixture(scope='module')
def client():
    import time
    start=time.perf_counter()
    with TestClient(app) as c:
        print('Carga e startup (s):',time.perf_counter()-start)
        yield c

def test_features(client):
    svc=client.app.state.service
    pd.testing.assert_frame_equal(svc.features(FIX['case']),pd.DataFrame([FIX['expected']],columns=svc.contract['features']))
def test_health(client):
    assert client.get('/health').json()['model_loaded'] is True
    assert client.get('/model/info').json()['model_id']==client.app.state.service.metadata['model_id']
def test_predict(client):
    r=client.post('/predict',json=FIX['case']); assert r.status_code==200
    out=r.json(); assert out['eligible'] and 0<=out['risk_score']<=1
    assert set(out)==set(client.app.state.service.contract['output_fields']) and out['reason'] is None
    assert out==client.app.state.service.predict(FIX['case'])
def test_invalid(client):
    assert client.post('/predict',json={}).status_code==422
    assert client.post('/predict',json=dict(FIX['case'],lng=181)).status_code==422
    assert client.post('/predict',json=dict(FIX['case'],time_window_end='1900-01-01T00:00:00')).status_code==422
def test_ineligible(client):
    from datetime import datetime,timedelta
    case=dict(FIX['case']); case['accept_time']=(datetime.fromisoformat(case['time_window_end'])+timedelta(seconds=1)).isoformat()
    out=client.post('/predict',json=case).json(); assert out['eligible'] is False and out['risk_score'] is None
@pytest.mark.parametrize('score',[0.0,0.5,1.0])
def test_score(client,monkeypatch,score):
    import numpy as np
    svc=client.app.state.service
    values=[0.,0.]; values[svc.positive]=score; values[1-svc.positive]=1-score
    monkeypatch.setattr(svc.model,'predict_proba',lambda x:np.array([values]))
    assert svc.predict(FIX['case'])['risk_score']==score

def test_category_type(client):
    assert client.post('/predict',json=dict(FIX['case'],region_id='1')).status_code==422

def test_zero_window(client):
    case=dict(FIX['case'],time_window_end=FIX['case']['time_window_start'])
    assert client.post('/predict',json=case).json()['eligible'] is True

def test_timezone(client):
    assert client.post('/predict',json=dict(FIX['case'],accept_time=FIX['case']['accept_time']+'+08:00')).status_code==422

def test_latency(client):
    import time
    svc=client.app.state.service
    start=time.perf_counter()
    for _ in range(20): svc.predict(FIX['case'])
    print('Inferência média (s):',(time.perf_counter()-start)/20)
