import pytest
from app import app
from models import db

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client

def test_get_traffic_endpoint(client):
    res = client.get('/api/traffic')
    assert res.status_code == 200
    data = res.get_json()
    assert data['status'] == 'success'
    assert 'roads' in data['data']
    assert 'road1' in data['data']['roads']

def test_update_traffic_valid(client):
    res = client.post('/api/traffic/update', json={
        'road_id': 2,
        'vehicle_count': 7
    })
    assert res.status_code == 200
    data = res.get_json()
    assert data['status'] == 'success'
    assert data['data']['roads']['road2']['vehicles'] == 7
    assert data['data']['roads']['road2']['density'] == 'HIGH'

def test_update_traffic_negative_count_rejected(client):
    res = client.post('/api/traffic/update', json={
        'road_id': 1,
        'vehicle_count': -3
    })
    assert res.status_code == 400
    data = res.get_json()
    assert data['status'] == 'error'

def test_update_traffic_invalid_road_rejected(client):
    res = client.post('/api/traffic/update', json={
        'road_id': 9,
        'vehicle_count': 5
    })
    assert res.status_code == 400
    data = res.get_json()
    assert data['status'] == 'error'

def test_signals_endpoint(client):
    res = client.get('/api/signals')
    assert res.status_code == 200
    data = res.get_json()
    assert data['status'] == 'success'
    assert 'active_road_id' in data
    assert 'signal_state' in data

def test_iot_sensor_endpoint(client):
    res = client.post('/api/iot/sensor-data', json={
        'device_id': 'ESP32_TEST_UNIT',
        'road_id': 3,
        'vehicle_count': 11,
        'timestamp': '2026-08-20T16:00:00Z'
    })
    assert res.status_code == 201
    data = res.get_json()
    assert data['status'] == 'success'
    assert data['ingested']['road_id'] == 3
    assert data['ingested']['vehicle_count'] == 11

def test_reset_endpoint(client):
    res = client.post('/api/reset')
    assert res.status_code == 200
    data = res.get_json()
    assert data['status'] == 'success'
