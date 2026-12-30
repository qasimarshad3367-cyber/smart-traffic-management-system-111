import os
import secrets

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
    DEBUG = os.environ.get('FLASK_DEBUG') == '1'
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(BASE_DIR, 'instance', 'traffic.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Congestion thresholds (configurable rule-based algorithm)
    # LOW: 0 to 2 vehicles
    # MEDIUM: 3 to 5 vehicles
    # HIGH: 6+ vehicles
    DENSITY_THRESHOLDS = {
        'LOW': (0, 2),
        'MEDIUM': (3, 5),
        'HIGH': (6, float('inf'))
    }

    # Dynamic green light time allocation in seconds
    GREEN_TIME_ALLOCATION = {
        'LOW': 10,
        'MEDIUM': 20,
        'HIGH': 30
    }

    # Yellow signal transition duration in seconds
    YELLOW_DURATION = 3

    # Priority calculation weights
    VEHICLE_WEIGHT = 10
    WAITING_WEIGHT = 5
    DENSITY_BONUS = {
        'LOW': 5,
        'MEDIUM': 15,
        'HIGH': 30
    }

    # Road names and configuration
    ROADS = {
        1: "Road 1 (North)",
        2: "Road 2 (East)",
        3: "Road 3 (South)",
        4: "Road 4 (West)"
    }
