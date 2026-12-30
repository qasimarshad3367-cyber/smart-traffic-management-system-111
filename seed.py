from app import app
from models import db
from models.traffic import TrafficReading, SignalEvent
from services.traffic_analyzer import TrafficAnalyzer
from datetime import datetime, timedelta, timezone
import random

def seed_database():
    with app.app_context():
        print("Recreating database tables...")
        db.drop_all()
        db.create_all()

        print("Seeding sample traffic data across recent hours...")
        roads = {
            1: "Road 1 (North)",
            2: "Road 2 (East)",
            3: "Road 3 (South)",
            4: "Road 4 (West)"
        }

        # Preset realistic sequence as specified in prompt:
        # Road 1: 2, 4, 7, 9, 12, 8
        # Road 2: 1, 3, 4, 2, 5
        # Road 3: 5, 7, 9, 11, 6
        # Road 4: 1, 2, 3, 4
        sample_sequences = {
            1: [2, 4, 7, 9, 12, 8, 5, 3, 10, 6],
            2: [1, 3, 4, 2, 5, 3, 6, 2, 4, 1],
            3: [5, 7, 9, 11, 6, 8, 12, 10, 7, 4],
            4: [1, 2, 3, 4, 2, 1, 5, 3, 2, 4]
        }

        now = datetime.now(timezone.utc)

        readings_count = 0
        for step in range(10):
            time_offset = timedelta(minutes=(10 - step) * 5)
            timestamp = now - time_offset

            for r_id in [1, 2, 3, 4]:
                counts = sample_sequences[r_id]
                v_count = counts[step % len(counts)]
                density = TrafficAnalyzer.classify_density(v_count)
                priority = TrafficAnalyzer.calculate_priority(v_count, density, waiting_cycles=random.randint(0, 2))
                green_time = TrafficAnalyzer.calculate_green_time(density)
                sig = 'GREEN' if r_id == 1 and step % 4 == 0 else 'RED'

                reading = TrafficReading(
                    road_id=r_id,
                    road_name=roads[r_id],
                    vehicle_count=v_count,
                    density_level=density,
                    priority_score=priority,
                    signal_state=sig,
                    green_time=green_time,
                    timestamp=timestamp
                )
                db.session.add(reading)
                readings_count += 1

        # Seed sample signal events
        events_data = [
            (1, 'RED', 'GREEN', 30),
            (1, 'GREEN', 'YELLOW', 3),
            (1, 'YELLOW', 'RED', 0),
            (3, 'RED', 'GREEN', 30),
            (3, 'GREEN', 'YELLOW', 3),
            (3, 'YELLOW', 'RED', 0),
            (2, 'RED', 'GREEN', 20),
        ]

        for idx, (r_id, prev_s, new_s, dur) in enumerate(events_data):
            event_time = now - timedelta(minutes=(len(events_data) - idx) * 3)
            event = SignalEvent(
                road_id=r_id,
                previous_state=prev_s,
                new_state=new_s,
                duration=dur,
                timestamp=event_time
            )
            db.session.add(event)

        db.session.commit()
        print(f"Successfully seeded {readings_count} traffic readings and {len(events_data)} signal events!")

if __name__ == '__main__':
    seed_database()
