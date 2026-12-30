"""Summary figures for the analytics page."""
from config import Config

RECENT_READINGS_LIMIT = 30
RECENT_EVENTS_LIMIT = 20


def build_analytics(repository) -> dict:
    readings = repository.readings_newest_first()
    counts_by_road = _group_counts_by_road(readings)

    averages = {}
    max_vehicles = {}
    for road_id, counts in counts_by_road.items():
        name = Config.ROADS[road_id]
        averages[name] = round(sum(counts) / len(counts), 1) if counts else 0.0
        max_vehicles[name] = max(counts, default=0)

    events = repository.recent_signal_events(RECENT_EVENTS_LIMIT)
    return {
        'averages': averages,
        'max_vehicles': max_vehicles,
        'congestion_counts': _count_congestion(readings),
        'recent_logs': [reading.to_dict() for reading in readings[:RECENT_READINGS_LIMIT]],
        'signal_events': [event.to_dict() for event in events]
    }


def _group_counts_by_road(readings) -> dict:
    counts_by_road = {road_id: [] for road_id in Config.ROADS}
    for reading in readings:
        if reading.road_id in counts_by_road:
            counts_by_road[reading.road_id].append(reading.vehicle_count)
    return counts_by_road


def _count_congestion(readings) -> dict:
    congestion = {level: 0 for level in Config.DENSITY_THRESHOLDS}
    for reading in readings:
        if reading.density_level in congestion:
            congestion[reading.density_level] += 1
    return congestion
