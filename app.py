from flask import Flask, render_template, request, jsonify
from config import Config
from models import db
from models.traffic import TrafficReading, SignalEvent
from services.signal_optimizer import optimizer_instance
from services.traffic_analyzer import TrafficAnalyzer
from datetime import datetime, timedelta, timezone
import os

app = Flask(__name__)
app.config.from_object(Config)

# Ensure instance directory exists for SQLite
os.makedirs(os.path.join(app.config['BASE_DIR'], 'instance'), exist_ok=True)
db.init_app(app)

with app.app_context():
    db.create_all()
    # Log initial seed readings if DB is empty
    if TrafficReading.query.count() == 0:
        optimizer_instance.reset_junction()

# -------------------------------------------------------------------
# FRONTEND PAGE ROUTES
# -------------------------------------------------------------------

@app.route('/')
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html', active_page='dashboard')

@app.route('/simulation')
def simulation():
    return render_template('simulation.html', active_page='simulation')

@app.route('/analytics')
def analytics():
    return render_template('analytics.html', active_page='analytics')

@app.route('/architecture')
def architecture():
    return render_template('architecture.html', active_page='architecture')

@app.route('/about')
def about():
    return render_template('about.html', active_page='about')

# -------------------------------------------------------------------
# REST API ENDPOINTS
# -------------------------------------------------------------------

@app.route('/api/traffic', methods=['GET'])
def get_traffic():
    """Get current state of all 4 junction roads and active traffic signal."""
    return jsonify({
        'status': 'success',
        'data': optimizer_instance.get_junction_state()
    })

@app.route('/api/traffic/update', methods=['POST'])
def update_traffic():
    """
    Update vehicle count for a specific road or multiple roads.
    JSON payload:
      Single road: {"road_id": 1, "vehicle_count": 12}
      Bulk roads: {"roads": {"1": 12, "2": 4, "3": 8, "4": 1}}
    """
    data = request.get_json() or {}

    try:
        if 'roads' in data and isinstance(data['roads'], dict):
            for r_str, count in data['roads'].items():
                r_id = int(r_str)
                cnt = int(count)
                optimizer_instance.update_road_vehicles(r_id, cnt, save_db=True)
        elif 'road_id' in data and 'vehicle_count' in data:
            road_id = int(data['road_id'])
            vehicle_count = int(data['vehicle_count'])
            if vehicle_count < 0:
                return jsonify({'status': 'error', 'message': 'Vehicle count cannot be negative.'}), 400
            if road_id not in [1, 2, 3, 4]:
                return jsonify({'status': 'error', 'message': 'Invalid road ID. Must be 1, 2, 3, or 4.'}), 400
            optimizer_instance.update_road_vehicles(road_id, vehicle_count, save_db=True)
        else:
            return jsonify({'status': 'error', 'message': 'Invalid payload format. Provide road_id and vehicle_count.'}), 400

        return jsonify({
            'status': 'success',
            'message': 'Traffic data updated successfully.',
            'data': optimizer_instance.get_junction_state()
        })

    except ValueError as ve:
        return jsonify({'status': 'error', 'message': str(ve)}), 400
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'Server error: {str(e)}'}), 500


@app.route('/api/signals', methods=['GET'])
def get_signals():
    """Get current signal state and remaining timer."""
    state = optimizer_instance.get_junction_state()
    return jsonify({
        'status': 'success',
        'active_road_id': state['active_road_id'],
        'active_road_name': state['active_road_name'],
        'signal_state': state['signal_state'],
        'remaining_time': state['remaining_time'],
        'total_phase_duration': state['total_phase_duration']
    })


@app.route('/api/signals/tick', methods=['POST'])
def tick_signal():
    """Advances state machine by seconds (default 1)."""
    data = request.get_json() or {}
    seconds = int(data.get('seconds', 1))
    updated_state = optimizer_instance.tick(seconds)
    return jsonify({
        'status': 'success',
        'data': updated_state
    })


@app.route('/api/analytics', methods=['GET'])
def get_analytics():
    """Fetch database analytics: averages, max, congestion distribution, and recent logs."""
    try:
        readings = TrafficReading.query.order_by(TrafficReading.timestamp.desc()).all()

        # Compute summary per road
        road_stats = {r_id: {'total_count': 0, 'readings_count': 0, 'max_count': 0, 'name': Config.ROADS[r_id]} for r_id in [1, 2, 3, 4]}
        congestion_counts = {'LOW': 0, 'MEDIUM': 0, 'HIGH': 0}

        for r in readings:
            r_id = r.road_id
            if r_id in road_stats:
                road_stats[r_id]['total_count'] += r.vehicle_count
                road_stats[r_id]['readings_count'] += 1
                if r.vehicle_count > road_stats[r_id]['max_count']:
                    road_stats[r_id]['max_count'] = r.vehicle_count

            if r.density_level in congestion_counts:
                congestion_counts[r.density_level] += 1

        averages = {}
        max_vehicles = {}
        for r_id, stats in road_stats.items():
            cnt = stats['readings_count']
            avg = round(stats['total_count'] / cnt, 1) if cnt > 0 else 0.0
            averages[stats['name']] = avg
            max_vehicles[stats['name']] = stats['max_count']

        # Get recent 30 readings for timeline line chart
        recent_logs = [r.to_dict() for r in readings[:30]]

        # Signal event metrics
        signal_events = SignalEvent.query.order_by(SignalEvent.timestamp.desc()).limit(20).all()
        signal_logs = [e.to_dict() for e in signal_events]

        return jsonify({
            'status': 'success',
            'averages': averages,
            'max_vehicles': max_vehicles,
            'congestion_counts': congestion_counts,
            'recent_logs': recent_logs,
            'signal_events': signal_logs
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/reset', methods=['POST'])
def reset_traffic():
    """Reset junction data and simulation state."""
    optimizer_instance.reset_junction()
    return jsonify({
        'status': 'success',
        'message': 'Junction reset to baseline state.',
        'data': optimizer_instance.get_junction_state()
    })


@app.route('/api/iot/sensor-data', methods=['POST'])
def iot_sensor_data():
    """
    IoT Hardware Ready Endpoint:
    Accepts real/simulated sensor readings from ESP32 / Arduino / IR Sensor Microcontrollers.

    Expected JSON Payload:
    {
      "device_id": "ESP32_JUNCTION_01",
      "road_id": 1,
      "vehicle_count": 8,
      "timestamp": "2026-08-20T16:00:00Z"
    }
    """
    data = request.get_json() or {}

    device_id = data.get('device_id', 'UNKNOWN_DEVICE')
    road_id = data.get('road_id')
    vehicle_count = data.get('vehicle_count')

    if road_id is None or vehicle_count is None:
        return jsonify({
            'status': 'error',
            'message': 'Missing required fields: road_id and vehicle_count'
        }), 400

    try:
        road_id = int(road_id)
        vehicle_count = int(vehicle_count)
        if road_id not in [1, 2, 3, 4]:
            return jsonify({'status': 'error', 'message': 'Invalid road_id'}), 400
        if vehicle_count < 0:
            return jsonify({'status': 'error', 'message': 'Vehicle count cannot be negative'}), 400

        # Process exactly like standard traffic input
        optimizer_instance.update_road_vehicles(road_id, vehicle_count, save_db=True)

        return jsonify({
            'status': 'success',
            'message': f'Sensor data ingested from device {device_id} for Road {road_id}.',
            'ingested': {
                'device_id': device_id,
                'road_id': road_id,
                'vehicle_count': vehicle_count,
                'processed_at': datetime.now(timezone.utc).isoformat()
            },
            'junction_state': optimizer_instance.get_junction_state()
        }), 201

    except ValueError:
        return jsonify({'status': 'error', 'message': 'Invalid integer for road_id or vehicle_count'}), 400
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
