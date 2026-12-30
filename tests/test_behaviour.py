import pytest

from app import app
from services.signal_optimizer import optimizer_instance


@pytest.fixture
def client():
    with app.app_context():
        optimizer_instance.reset_junction()
        yield app.test_client()


def test_reset_starts_road_one_green_for_ten_seconds(client):
    data = client.get('/api/signals').get_json()
    assert (data['active_road_id'], data['signal_state'], data['remaining_time']) == (1, 'GREEN', 10)


def test_green_changes_to_yellow(client):
    data = client.post('/api/signals/tick', json={'seconds': 10}).get_json()['data']
    assert (data['signal_state'], data['remaining_time']) == ('YELLOW', 3)


def test_yellow_changes_to_busiest_road(client):
    client.post('/api/signals/tick', json={'seconds': 10})
    data = client.post('/api/signals/tick', json={'seconds': 3}).get_json()['data']
    assert (data['active_road_id'], data['signal_state']) == (3, 'GREEN')


def test_waiting_cycles_increase_for_other_roads(client):
    client.post('/api/signals/tick', json={'seconds': 10})
    roads = client.post('/api/signals/tick', json={'seconds': 3}).get_json()['data']['roads']
    assert [roads[f'road{i}']['waiting_cycles'] for i in (1, 2, 3, 4)] == [0, 1, 0, 1]


def test_bulk_update(client):
    response = client.post('/api/traffic/update', json={'roads': {'1': 7, '2': 4}})
    roads = response.get_json()['data']['roads']
    assert (roads['road1']['density'], roads['road2']['density']) == ('HIGH', 'MEDIUM')


@pytest.mark.parametrize('payload,message', [
    ({'road_id': 9, 'vehicle_count': 1}, 'Invalid road ID. Must be 1, 2, 3, or 4.'),
    ({'road_id': 1, 'vehicle_count': -1}, 'Vehicle count cannot be negative.'),
    ({}, 'Invalid payload format. Provide road_id and vehicle_count.'),
])
def test_update_errors(client, payload, message):
    response = client.post('/api/traffic/update', json=payload)
    assert (response.status_code, response.get_json()['message']) == (400, message)


def test_sensor_missing_fields(client):
    assert client.post('/api/iot/sensor-data', json={}).status_code == 400


def test_analytics_has_all_parts(client):
    data = client.get('/api/analytics').get_json()
    assert set(data) == {'status', 'averages', 'max_vehicles', 'congestion_counts', 'recent_logs', 'signal_events'}
    assert len(data['averages']) == 4
