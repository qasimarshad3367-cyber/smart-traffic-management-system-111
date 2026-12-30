from config import Config

class TrafficAnalyzer:
    """
    Service responsible for traffic data processing:
    1. Density classification (LOW, MEDIUM, HIGH)
    2. Priority score calculation (with starvation avoidance bonus)
    3. Dynamic green light allocation
    """

    @staticmethod
    def classify_density(vehicle_count: int) -> str:
        """
        Classifies traffic density based on configurable thresholds:
        - LOW: 0 - 2 vehicles
        - MEDIUM: 3 - 5 vehicles
        - HIGH: 6+ vehicles
        """
        if vehicle_count < 0:
            raise ValueError("Vehicle count cannot be negative.")

        thresholds = Config.DENSITY_THRESHOLDS
        if vehicle_count <= thresholds['LOW'][1]:
            return 'LOW'
        elif vehicle_count <= thresholds['MEDIUM'][1]:
            return 'MEDIUM'
        else:
            return 'HIGH'

    @staticmethod
    def calculate_priority(vehicle_count: int, density_level: str = None, waiting_cycles: int = 0) -> int:
        """
        Calculates a deterministic priority score:
        Priority = (Vehicle Count * 10) + Density Bonus + (Waiting Cycles * 5)

        Density Bonuses:
        - LOW: +5
        - MEDIUM: +15
        - HIGH: +30
        """
        if vehicle_count < 0:
            raise ValueError("Vehicle count cannot be negative.")

        if not density_level:
            density_level = TrafficAnalyzer.classify_density(vehicle_count)

        vehicle_weight = Config.VEHICLE_WEIGHT
        waiting_weight = Config.WAITING_WEIGHT
        density_bonus = Config.DENSITY_BONUS.get(density_level, 5)

        priority = (vehicle_count * vehicle_weight) + density_bonus + (waiting_cycles * waiting_weight)
        return priority

    @staticmethod
    def calculate_green_time(density_level: str) -> int:
        """
        Allocates dynamic green signal duration based on density:
        - LOW: 10 seconds
        - MEDIUM: 20 seconds
        - HIGH: 30 seconds
        """
        return Config.GREEN_TIME_ALLOCATION.get(density_level, 10)
