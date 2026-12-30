from config import Config
from services.traffic_analyzer import TrafficAnalyzer
from models.traffic import TrafficReading, SignalEvent
from models import db
from datetime import datetime, timezone

class SignalOptimizer:
    """
    Manages the 4-road urban traffic junction state machine:
    - Maintains live counts, priority scores, and waiting time cycles.
    - Determines optimal signal allocation using dynamic green time & starvation prevention.
    - Executes state machine transitions: GREEN -> YELLOW (3s) -> RED -> NEXT ROAD (GREEN).
    """

    def __init__(self):
        self.roads = {
            1: {'id': 1, 'name': Config.ROADS[1], 'vehicles': 4, 'waiting_cycles': 0},
            2: {'id': 2, 'name': Config.ROADS[2], 'vehicles': 2, 'waiting_cycles': 0},
            3: {'id': 3, 'name': Config.ROADS[3], 'vehicles': 8, 'waiting_cycles': 0},
            4: {'id': 4, 'name': Config.ROADS[4], 'vehicles': 1, 'waiting_cycles': 0}
        }
        self.active_road_id = 1
        self.signal_state = 'GREEN'  # GREEN, YELLOW, RED
        self.remaining_time = 20
        self.total_phase_duration = 20
        self.recalculate_all()

    def recalculate_road(self, road_id: int):
        road = self.roads[road_id]
        density = TrafficAnalyzer.classify_density(road['vehicles'])
        priority = TrafficAnalyzer.calculate_priority(road['vehicles'], density, road['waiting_cycles'])
        green_time = TrafficAnalyzer.calculate_green_time(density)

        road['density'] = density
        road['priority'] = priority
        road['green_time'] = green_time

    def recalculate_all(self):
        for road_id in self.roads:
            self.recalculate_road(road_id)

    def update_road_vehicles(self, road_id: int, count: int, save_db: bool = True):
        if road_id not in self.roads:
            raise ValueError(f"Invalid road_id: {road_id}. Must be 1, 2, 3, or 4.")
        if count < 0:
            raise ValueError("Vehicle count cannot be negative.")

        self.roads[road_id]['vehicles'] = count
        self.recalculate_road(road_id)

        if save_db:
            self.log_reading(road_id)

    def log_reading(self, road_id: int):
        try:
            road = self.roads[road_id]
            sig_status = self.get_road_signal_status(road_id)
            reading = TrafficReading(
                road_id=road_id,
                road_name=road['name'],
                vehicle_count=road['vehicles'],
                density_level=road['density'],
                priority_score=road['priority'],
                signal_state=sig_status,
                green_time=road['green_time'],
                timestamp=datetime.now(timezone.utc)
            )
            db.session.add(reading)
            db.session.commit()
        except Exception as e:
            db.session.rollback()

    def get_road_signal_status(self, road_id: int) -> str:
        if road_id == self.active_road_id:
            return self.signal_state
        return 'RED'

    def select_next_green_road(self) -> int:
        """
        Selects the next road to receive green signal based on highest priority score.
        If current road has highest priority but just finished, prioritize other waiting high-priority roads if available.
        """
        self.recalculate_all()
        # Find candidates (excluding current road if possible, unless all others have 0 priority)
        candidates = sorted(
            self.roads.values(),
            key=lambda r: (r['priority'], r['waiting_cycles']),
            reverse=True
        )

        best_road = candidates[0]
        # If best road is currently active road and there are other roads with vehicles waiting, pick top candidate among other roads
        if best_road['id'] == self.active_road_id and len(candidates) > 1:
            other_candidates = [c for c in candidates if c['id'] != self.active_road_id]
            if other_candidates and (other_candidates[0]['vehicles'] > 0 or other_candidates[0]['waiting_cycles'] > 0):
                best_road = other_candidates[0]

        return best_road['id']

    def tick(self, seconds: int = 1) -> dict:
        """
        Advances the timer state machine by `seconds` seconds.
        GREEN -> YELLOW (3s) -> RED -> NEXT ROAD GREEN
        """
        self.remaining_time -= seconds

        if self.remaining_time <= 0:
            if self.signal_state == 'GREEN':
                # Transition to YELLOW
                prev_road = self.active_road_id
                self.signal_state = 'YELLOW'
                self.remaining_time = Config.YELLOW_DURATION
                self.total_phase_duration = Config.YELLOW_DURATION
                self._log_signal_event(prev_road, 'GREEN', 'YELLOW', Config.YELLOW_DURATION)

            elif self.signal_state == 'YELLOW':
                # Transition to RED & Select Next Green Road
                prev_road = self.active_road_id
                self._log_signal_event(prev_road, 'YELLOW', 'RED', 0)

                # Increment waiting cycles for roads that did NOT get green
                for r_id in self.roads:
                    if r_id != prev_road:
                        self.roads[r_id]['waiting_cycles'] += 1

                # Select next green road
                next_road_id = self.select_next_green_road()
                self.active_road_id = next_road_id
                self.roads[next_road_id]['waiting_cycles'] = 0  # Reset wait cycles on getting green
                self.recalculate_all()

                new_green_time = self.roads[next_road_id]['green_time']
                self.signal_state = 'GREEN'
                self.remaining_time = new_green_time
                self.total_phase_duration = new_green_time

                self._log_signal_event(next_road_id, 'RED', 'GREEN', new_green_time)
                self.log_reading(next_road_id)

        return self.get_junction_state()

    def _log_signal_event(self, road_id: int, prev_state: str, new_state: str, duration: int):
        try:
            event = SignalEvent(
                road_id=road_id,
                previous_state=prev_state,
                new_state=new_state,
                duration=duration,
                timestamp=datetime.now(timezone.utc)
            )
            db.session.add(event)
            db.session.commit()
        except Exception:
            db.session.rollback()


    def get_junction_state(self) -> dict:
        self.recalculate_all()
        road_data = {}
        for r_id, r in self.roads.items():
            sig = self.get_road_signal_status(r_id)
            road_data[f"road{r_id}"] = {
                'road_id': r_id,
                'name': r['name'],
                'vehicles': r['vehicles'],
                'density': r['density'],
                'priority': r['priority'],
                'signal': sig,
                'green_time': r['green_time'],
                'waiting_cycles': r['waiting_cycles']
            }

        return {
            'active_road_id': self.active_road_id,
            'active_road_name': self.roads[self.active_road_id]['name'],
            'signal_state': self.signal_state,
            'remaining_time': max(0, self.remaining_time),
            'total_phase_duration': self.total_phase_duration,
            'roads': road_data
        }

    def reset_junction(self):
        self.roads = {
            1: {'id': 1, 'name': Config.ROADS[1], 'vehicles': 2, 'waiting_cycles': 0},
            2: {'id': 2, 'name': Config.ROADS[2], 'vehicles': 1, 'waiting_cycles': 0},
            3: {'id': 3, 'name': Config.ROADS[3], 'vehicles': 3, 'waiting_cycles': 0},
            4: {'id': 4, 'name': Config.ROADS[4], 'vehicles': 1, 'waiting_cycles': 0}
        }
        self.active_road_id = 1
        self.signal_state = 'GREEN'
        self.remaining_time = 10
        self.total_phase_duration = 10
        self.recalculate_all()
        for r_id in self.roads:
            self.log_reading(r_id)

# Singleton global instance of optimizer for in-memory live simulation
optimizer_instance = SignalOptimizer()
