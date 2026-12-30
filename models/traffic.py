from datetime import datetime, timezone
from models import db

class TrafficReading(db.Model):
    __tablename__ = 'traffic_readings'

    id = db.Column(db.Integer, primary_key=True)
    road_id = db.Column(db.Integer, nullable=False)
    road_name = db.Column(db.String(50), nullable=False)
    vehicle_count = db.Column(db.Integer, nullable=False, default=0)
    density_level = db.Column(db.String(20), nullable=False, default='LOW')
    priority_score = db.Column(db.Integer, nullable=False, default=0)
    signal_state = db.Column(db.String(20), nullable=False, default='RED')
    green_time = db.Column(db.Integer, nullable=False, default=10)
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'road_id': self.road_id,
            'road_name': self.road_name,
            'vehicle_count': self.vehicle_count,
            'density_level': self.density_level,
            'priority_score': self.priority_score,
            'signal_state': self.signal_state,
            'green_time': self.green_time,
            'timestamp': self.timestamp.isoformat()
        }


class SignalEvent(db.Model):
    __tablename__ = 'signal_events'

    id = db.Column(db.Integer, primary_key=True)
    road_id = db.Column(db.Integer, nullable=False)
    previous_state = db.Column(db.String(20), nullable=False)
    new_state = db.Column(db.String(20), nullable=False)
    duration = db.Column(db.Integer, nullable=False)
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)


    def to_dict(self):
        return {
            'id': self.id,
            'road_id': self.road_id,
            'previous_state': self.previous_state,
            'new_state': self.new_state,
            'duration': self.duration,
            'timestamp': self.timestamp.isoformat()
        }
