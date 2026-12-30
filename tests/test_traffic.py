import pytest
from services.traffic_analyzer import TrafficAnalyzer
from services.signal_optimizer import SignalOptimizer

def test_density_classification():
    assert TrafficAnalyzer.classify_density(0) == 'LOW'
    assert TrafficAnalyzer.classify_density(2) == 'LOW'
    assert TrafficAnalyzer.classify_density(3) == 'MEDIUM'
    assert TrafficAnalyzer.classify_density(5) == 'MEDIUM'
    assert TrafficAnalyzer.classify_density(6) == 'HIGH'
    assert TrafficAnalyzer.classify_density(15) == 'HIGH'

def test_negative_count_raises_error():
    with pytest.raises(ValueError):
        TrafficAnalyzer.classify_density(-1)

    with pytest.raises(ValueError):
        TrafficAnalyzer.calculate_priority(-5)

def test_priority_calculation():
    # Priority = (count * 10) + density_bonus + (waiting_cycles * 5)
    # LOW bonus = 5
    p_low = TrafficAnalyzer.calculate_priority(2, 'LOW', waiting_cycles=0)
    assert p_low == (2 * 10) + 5 + 0  # 25

    # MEDIUM bonus = 15
    p_med = TrafficAnalyzer.calculate_priority(4, 'MEDIUM', waiting_cycles=1)
    assert p_med == (4 * 10) + 15 + (1 * 5)  # 60

    # HIGH bonus = 30
    p_high = TrafficAnalyzer.calculate_priority(8, 'HIGH', waiting_cycles=2)
    assert p_high == (8 * 10) + 30 + (2 * 5)  # 120

def test_green_time_allocation():
    assert TrafficAnalyzer.calculate_green_time('LOW') == 10
    assert TrafficAnalyzer.calculate_green_time('MEDIUM') == 20
    assert TrafficAnalyzer.calculate_green_time('HIGH') == 30

def test_signal_optimizer_highest_priority_selection():
    opt = SignalOptimizer()
    opt.update_road_vehicles(1, 2, save_db=False)  # Priority ~ 25
    opt.update_road_vehicles(2, 4, save_db=False)  # Priority ~ 55
    opt.update_road_vehicles(3, 10, save_db=False) # Priority ~ 130
    opt.update_road_vehicles(4, 1, save_db=False)  # Priority ~ 15

    next_road = opt.select_next_green_road()
    assert next_road == 3
