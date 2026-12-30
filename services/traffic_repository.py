"""Data access for traffic readings and signal events (Repository pattern)."""
import logging
from datetime import datetime, timezone

from models import db
from models.traffic import TrafficReading, SignalEvent

logger = logging.getLogger(__name__)


class TrafficRepository:
    def save_reading(self, road: dict, signal_state: str):
        self._save(lambda: TrafficReading(
            road_id=road['id'],
            road_name=road['name'],
            vehicle_count=road['vehicles'],
            density_level=road['density'],
            priority_score=road['priority'],
            signal_state=signal_state,
            green_time=road['green_time'],
            timestamp=datetime.now(timezone.utc)
        ))

    def save_signal_event(self, road_id: int, previous_state: str, new_state: str, duration: int):
        self._save(lambda: SignalEvent(
            road_id=road_id,
            previous_state=previous_state,
            new_state=new_state,
            duration=duration,
            timestamp=datetime.now(timezone.utc)
        ))

    def readings_newest_first(self) -> list:
        return TrafficReading.query.order_by(TrafficReading.timestamp.desc()).all()

    def recent_signal_events(self, limit: int) -> list:
        return SignalEvent.query.order_by(SignalEvent.timestamp.desc()).limit(limit).all()

    def _save(self, build_record):
        try:
            db.session.add(build_record())
            db.session.commit()
        except Exception:
            db.session.rollback()
            logger.exception("Could not save traffic data")
