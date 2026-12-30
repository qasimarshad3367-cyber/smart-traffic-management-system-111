from config import Config
from services.traffic_analyzer import TrafficAnalyzer
from services.traffic_repository import TrafficRepository

STARTUP_VEHICLES = {1: 4, 2: 2, 3: 8, 4: 1}
RESET_VEHICLES = {1: 2, 2: 1, 3: 3, 4: 1}
STARTUP_GREEN_SECONDS = 20
RESET_GREEN_SECONDS = 10
FIRST_ROAD_ID = 1

class SignalOptimizer:
    """
    Manages the 4-road urban traffic junction state machine:
    - Maintains live counts, priority scores, and waiting time cycles.
    - Determines optimal signal allocation using dynamic green time & starvation prevention.
    - Executes state machine transitions: GREEN -> YELLOW (3s) -> RED -> NEXT ROAD (GREEN).
    """

    def __init__(self, repository=None):
        self.repository = repository or TrafficRepository()
        self._initialise(STARTUP_VEHICLES, STARTUP_GREEN_SECONDS)

    def _initialise(self, vehicle_counts: dict, green_seconds: int):
        self.roads = {
            road_id: {'id': road_id, 'name': Config.ROADS[road_id], 'vehicles': count, 'waiting_cycles': 0}
            for road_id, count in vehicle_counts.items()
        }
        self.active_road_id = FIRST_ROAD_ID
        self._set_phase('GREEN', green_seconds)
        self.recalculate_all()

    def _set_phase(self, state: str, seconds: int):
        self.signal_state = state
        self.remaining_time = seconds
        self.total_phase_duration = seconds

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
        self.repository.save_reading(self.roads[road_id], self.get_road_signal_status(road_id))

    def get_road_signal_status(self, road_id: int) -> str:
        if road_id == self.active_road_id:
            return self.signal_state
        return 'RED'

    def select_next_green_road(self) -> int:
        """
        Selects the highest priority road. The road that is currently active is
        skipped if the next best road has vehicles or has been waiting.
        """
        self.recalculate_all()
        ranked = sorted(
            self.roads.values(),
            key=lambda road: (road['priority'], road['waiting_cycles']),
            reverse=True
        )
        best = ranked[0]
        if best['id'] != self.active_road_id or len(ranked) == 1:
            return best['id']

        runner_up = ranked[1]
        has_demand = runner_up['vehicles'] > 0 or runner_up['waiting_cycles'] > 0
        return runner_up['id'] if has_demand else best['id']

    def tick(self, seconds: int = 1) -> dict:
        """
        Advances the timer state machine by `seconds` seconds.
        GREEN -> YELLOW (3s) -> RED -> NEXT ROAD GREEN
        """
        self.remaining_time -= seconds

        if self.remaining_time <= 0:
            if self.signal_state == 'GREEN':
                self._start_yellow()
            elif self.signal_state == 'YELLOW':
                self._start_next_green()

        return self.get_junction_state()

    def _start_yellow(self):
        self._set_phase('YELLOW', Config.YELLOW_DURATION)
        self.repository.save_signal_event(self.active_road_id, 'GREEN', 'YELLOW', Config.YELLOW_DURATION)

    def _start_next_green(self):
        previous_road_id = self.active_road_id
        self.repository.save_signal_event(previous_road_id, 'YELLOW', 'RED', 0)
        self._increase_waiting_cycles(previous_road_id)

        next_road_id = self.select_next_green_road()
        self.active_road_id = next_road_id
        self.roads[next_road_id]['waiting_cycles'] = 0
        self.recalculate_all()

        green_seconds = self.roads[next_road_id]['green_time']
        self._set_phase('GREEN', green_seconds)
        self.repository.save_signal_event(next_road_id, 'RED', 'GREEN', green_seconds)
        self.log_reading(next_road_id)

    def _increase_waiting_cycles(self, served_road_id: int):
        for road_id, road in self.roads.items():
            if road_id != served_road_id:
                road['waiting_cycles'] += 1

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
        self._initialise(RESET_VEHICLES, RESET_GREEN_SECONDS)
        for road_id in self.roads:
            self.log_reading(road_id)

# Singleton global instance of optimizer for in-memory live simulation
optimizer_instance = SignalOptimizer()
