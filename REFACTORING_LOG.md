# Refactoring Log

Tests: 22 passed on the original code and 22 passed after refactoring.

| # | Technique | Change |
|---|---|---|
| 1 | Replace magic numbers | Road IDs and default vehicle/timer values |
| 2 | Extract method | error_response() in app.py |
| 3 | Remove duplicated code | One setup method for startup and reset |
| 4 | Extract class | TrafficRepository from SignalOptimizer |
| 5 | Extract method | Analytics helper functions |
| 6 | Extract method | tick() split into smaller methods |
| 7 | Remove unused code | Unused imports and variables |
| 8 | Simplify conditional | select_next_green_road() |
| 9 | Move method | Analytics logic to analytics_service.py |
| 10 | Rename | r_str, r_id, cnt to clear names |

## Error response
Before:
```python
return jsonify({'status': 'error', 'message': msg}), 400
```
After:
```python
return error_response(msg, 400)
```

## Road ID check
Before:
```python
if road_id not in [1, 2, 3, 4]:
```
After:
```python
if road_id not in Config.ROADS:
```

## Rename
Before:
```python
cnt = int(count)
```
After:
```python
vehicle_count = int(count)
```

## Extract class
Before:
```python
db.session.add(reading)
db.session.commit()
```
After:
```python
self.repository.save_reading(road, status)
```

## Split tick()
Before:
```python
if self.signal_state == 'GREEN':
    (about 10 lines of steps)
```
After:
```python
if self.signal_state == 'GREEN':
    self._start_yellow()
```

## Configuration changes
The hard-coded secret key is removed and debug mode is now off unless FLASK_DEBUG=1.

## Left open
CSRF warning: the JSON API is also used by sensor devices, so adding CSRF tokens would break its clients. The application has no login. This should be revisited before public deployment.
