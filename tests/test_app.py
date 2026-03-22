import pytest
import json
from flask import Flask
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app import app as flask_app

@pytest.fixture
def client():
    flask_app.config['TESTING'] = True
    with flask_app.test_client() as client:
        yield client

def test_api_symptoms(client):
    resp = client.get('/api/symptoms')
    assert resp.status_code == 200
    data = resp.get_json()
    assert 'symptoms' in data
    assert isinstance(data['symptoms'], list)
    assert 'fever' in data['symptoms']

def test_predict_valid(client):
    payload = {'symptoms': ['fever', 'cough']}
    resp = client.post('/predict', data=json.dumps(payload), content_type='application/json')
    assert resp.status_code == 200
    data = resp.get_json()
    assert 'disease' in data
    assert 'confidence' in data
    assert 'medicines' in data
    assert data['disease'] in ['Flu', 'Common Cold', 'COVID-19', 'Gastroenteritis']

def test_predict_empty(client):
    payload = {'symptoms': []}
    resp = client.post('/predict', data=json.dumps(payload), content_type='application/json')
    assert resp.status_code == 400
    data = resp.get_json()
    assert 'error' in data

def test_predict_missing_model(monkeypatch, client):
    monkeypatch.setattr('app.model', None)
    payload = {'symptoms': ['fever']}
    resp = client.post('/predict', data=json.dumps(payload), content_type='application/json')
    assert resp.status_code == 500
    data = resp.get_json()
    assert 'error' in data
