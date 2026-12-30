# Smart Traffic Management System for Urban Congestion (IoT Domain)

> **Approved Academic Domain:** Internet of Things (IoT)  
> **Prototype Focus:** Software-First Interactive Control Center & Dynamic Signal Optimization Engine (Sprint-I Evaluation Ready)  
> **Team Name:** Insight Engineers  
> **Team Members:** Swasti Jain, Sanyam Kothari, Saksham Sharma  
> **Project Guide:** Ms. Rekha Dhivrani  

---

## 1. Project Overview & Problem Statement

Urban traffic congestion in modern cities causes severe travel delays, increased fuel consumption, elevated carbon emissions, emergency response impediments, and road capacity degradation. Traditional traffic signals rely on static pre-timed sequence timers that cannot adjust to dynamically fluctuating, asymmetric vehicle loads across intersecting roads.

The **Smart Traffic Management System** demonstrates an intelligent software prototype designed to monitor a four-road urban intersection, compute real-time traffic density, calculate priority scores with starvation avoidance, and dynamically optimize green light durations. While officially categorized in the **Internet of Things (IoT)** domain, this prototype is **software-first** to enable rapid college evaluation and demonstration without physical hardware dependencies.

---

## 2. Key Features

1. **Four-Road Junction Visualization**: Interactive visual dashboard displaying real-time traffic signal light states (RED, YELLOW, GREEN) for Road 1 (North), Road 2 (East), Road 3 (South), and Road 4 (West).
2. **Deterministic Rule-Based Congestion Classifier**: Classifies traffic into `LOW` (0–2), `MEDIUM` (3–5), and `HIGH` (6+) density levels using configurable threshold parameters.
3. **Dynamic Green-Light Duration Allocation**: Allocates 10s (`LOW`), 20s (`MEDIUM`), and 30s (`HIGH`) green signal times based on real-time traffic demand.
4. **Starvation Prevention Mechanism**: Gradually increases waiting road priority scores ($+5 \text{ points per skipped cycle}$) to prevent low-density roads from waiting indefinitely.
5. **Interactive Simulation Studio**: Web control panel providing `[+1]`, `[+5]`, `[+10]`, `[-]`, and `[Reset]` buttons for manual vehicle count injection per road.
6. **Chart.js Analytics Dashboard**: Real-time visualization of average vehicle volume per road, time-series traffic density trends, and congestion level distribution (LOW vs MEDIUM vs HIGH).
7. **SQLite Database Event Logging**: Automatic persistent logging of every traffic reading and signal state transition event.
8. **IoT-Ready API Telemetry Architecture**: Dedicated `POST /api/iot/sensor-data` HTTP endpoint prepared to ingest telemetry packets from ESP32 / Arduino IR sensor microcontrollers.
9. **College Evaluation Demo Mode**: Automated 2-minute demonstration scenario generator for live project presentations.

---

## 3. Technology Stack

- **Backend Framework**: Python 3.13 + Flask
- **Database Layer**: SQLite + Flask-SQLAlchemy ORM
- **Frontend UI**: HTML5 + Vanilla CSS3 (Custom Dark Smart-City Theme with Glassmorphism) + Vanilla JavaScript (ES6 AJAX Fetch)
- **Data Visualization**: Chart.js v4
- **Testing Suite**: Pytest

---

## 4. Project Folder Structure

```
FinalYearProject/
├── app.py                      # Main Flask web application & API routing
├── config.py                   # System threshold parameters, green timing & weights
├── requirements.txt            # Python dependencies (Flask, Flask-SQLAlchemy, pytest)
├── README.md                   # Complete documentation, API specs, Viva Q&A & Demo script
├── seed.py                     # Script to seed database with sample historical data
├── instance/
│   └── traffic.db              # SQLite database storage
├── models/
│   ├── __init__.py
│   └── traffic.py              # TrafficReading & SignalEvent SQLAlchemy models
├── services/
│   ├── __init__.py
│   ├── traffic_analyzer.py    # Density classification & priority algorithm logic
│   └── signal_optimizer.py    # Junction state machine, green allocation & starvation prevention
├── templates/
│   ├── base.html               # Master layout with sidebar navigation
│   ├── dashboard.html          # Main live 4-road visual junction dashboard
│   ├── simulation.html         # Interactive vehicle count control panel
│   ├── analytics.html          # Chart.js metrics & historical database log viewer
│   ├── architecture.html       # Visual system architecture & IoT integration spec
│   └── about.html              # Synopsis details, problem statement, scope & novelty
├── static/
│   ├── css/
│   │   └── style.css           # Custom dark theme, neon signal indicators & glassmorphic cards
│   └── js/
│       ├── dashboard.js        # Live polling & signal state timer tick logic
│       ├── simulation.js       # Vehicle count adjustment AJAX handlers
│       ├── analytics.js        # Chart.js initialization & dynamic updates
│       └── demo.js             # Automated evaluation demo scenario runner
└── tests/
    ├── test_traffic.py         # Unit tests for analyzer & priority formulas
    └── test_api.py             # Integration tests for Flask endpoints
```

---

## 5. Quick Installation & Running Instructions

### Prerequisites
- Python 3.9+ installed on your system.

### Step 1: Clone / Navigate to Workspace
```bash
cd FinalYearProject
```

### Step 2: Create & Activate Virtual Environment

**On macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**On Windows (Command Prompt / PowerShell):**
```cmd
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Seed Database with Initial Data
```bash
python seed.py
```

### Step 5: Run the Flask Web Application
```bash
python app.py
```

### Step 6: Access Dashboard
Open your web browser and navigate to:
```
http://127.0.0.1:5000
```

---

## 6. Algorithmic Formulation

### 1. Congestion Classification Algorithm
Configured in `config.py`:
- **LOW Density**: $0 \le \text{vehicle\_count} \le 2$
- **MEDIUM Density**: $3 \le \text{vehicle\_count} \le 5$
- **HIGH Density**: $\text{vehicle\_count} \ge 6$

### 2. Traffic Priority Score & Starvation Prevention Formula
$$\text{Priority Score} = (\text{Vehicle Count} \times 10) + \text{Density Bonus} + (\text{Waiting Cycles} \times 5)$$

Where:
- $\text{Density Bonus}$: $\text{LOW} = +5$, $\text{MEDIUM} = +15$, $\text{HIGH} = +30$
- $\text{Waiting Cycles}$: Incremented for non-green roads every time another road completes a green phase.

### 3. Dynamic Green-Light Allocation Rules
- `LOW` density $\rightarrow$ **10 seconds** green phase
- `MEDIUM` density $\rightarrow$ **20 seconds** green phase
- `HIGH` density $\rightarrow$ **30 seconds** green phase
- Transition sequence: `GREEN` $\rightarrow$ `YELLOW` (3 seconds) $\rightarrow$ `RED` $\rightarrow$ Next highest priority road `GREEN`.

---

## 7. REST API Documentation

### 1. `GET /api/traffic`
Returns real-time status of all 4 junction roads, active signal state, and countdown timer.

### 2. `POST /api/traffic/update`
Updates vehicle count for one or multiple roads.
- **Request Body (Single Road)**:
  ```json
  {
    "road_id": 3,
    "vehicle_count": 12
  }
  ```
- **Request Body (Bulk Update)**:
  ```json
  {
    "roads": { "1": 4, "2": 2, "3": 12, "4": 1 }
  }
  ```

### 3. `GET /api/signals`
Returns active green road ID, current phase state (`GREEN` / `YELLOW` / `RED`), and remaining phase duration.

### 4. `POST /api/signals/tick`
Advances the server-side signal timer by seconds (default 1).

### 5. `GET /api/analytics`
Returns aggregate statistics (average vehicles per road, maximum vehicle spikes, congestion level distribution counts, and recent database log history).

### 6. `POST /api/reset`
Resets the junction vehicle counts and state machine to default baseline values.

### 7. `POST /api/iot/sensor-data` (IoT Hardware Ingestion Endpoint)
Accepts telemetry payload from physical ESP32 microcontrollers.
- **Request Payload**:
  ```json
  {
    "device_id": "ESP32_JUNCTION_01",
    "road_id": 1,
    "vehicle_count": 8,
    "timestamp": "2026-08-20T16:00:00Z"
  }
  ```

---

## 8. Running Automated Tests

Run the unit and integration test suite using `pytest`:
```bash
pytest tests/ -v
```

Tests verify:
- Boundary conditions for density classification.
- Exception handling for negative vehicle counts.
- Priority score calculations & starvation bonus additions.
- Signal optimizer highest-priority selection logic.
- HTTP API endpoint success and error status codes.

---

## 9. Currently Implemented vs Future IoT Roadmap

### Currently Implemented (Sprint-I Prototype)
- Software simulation studio for manual and preset vehicle count input.
- Real-time 4-road visual signal state machine and countdown timer.
- Dynamic green light duration allocation algorithm.
- Starvation prevention priority calculation.
- SQLite database logging and Chart.js historical analytics.
- Hardware-ready `/api/iot/sensor-data` endpoint.

### Future Scope (Phase-II Implementation)
- ESP32 / Arduino physical microcontroller hardware integration.
- Infrared (IR) and Ultrasonic vehicle presence detection sensors.
- MQTT real-time message broker communication.
- Computer vision (YOLO) CCTV camera vehicle counting.
- Emergency vehicle priority override system.
- Machine learning predictive traffic volume modeling.

---

## 10. College Synopsis / Evaluation Deliverables

### A. 2-Minute Project Demonstration Script

1. **Introduction (0:00 – 0:30)**:
   > *"Respected Evaluators, we present the Smart Traffic Management System developed under the IoT domain by team Insight Engineers. Our system addresses urban congestion by replacing static fixed-time signals with dynamic density-based prioritization."*

2. **Dashboard & Visual Junction (0:30 – 1:00)**:
   > *"On the main Dashboard, you can see a 4-road urban intersection. Currently, Road 1 is active with a GREEN signal allocated based on its calculated priority score."*

3. **Live Traffic Spike Simulation (1:00 – 1:30)**:
   > *"We will now switch to the Simulation page and increase traffic on Road 3 to 15 vehicles. As we do this, the system automatically reclassifies Road 3 as HIGH congestion, recalculates its priority score to 180+, and allocates a 30-second green phase. Once the current cycle finishes, the signal visualizer smoothly shifts GREEN to Road 3."*

4. **Analytics & IoT Architecture (1:30 – 2:00)**:
   > *"The Analytics page shows historical traffic trends and congestion distributions powered by Chart.js and SQLite. Furthermore, our architecture features a dedicated `/api/iot/sensor-data` endpoint, making it ready to receive real ESP32 sensor telemetry in Phase-II."*

### B. Suggested Screenshots for Synopsis Report
1. **Screenshot 1: Main Dashboard** — Showing 4-road status cards, visual junction lights, and active signal timer.
2. **Screenshot 2: Simulation Studio** — Showing quick scenario presets and `[+1]`, `[+5]`, `[+10]` vehicle adjustment controls.
3. **Screenshot 3: Analytics Page** — Showing Chart.js bar chart (Average Vehicles), doughnut chart (Congestion Distribution), and line chart (Traffic Volume Timeline).
4. **Screenshot 4: System Architecture Page** — Showing current software simulation vs future ESP32 sensor integration flow diagram.

### C. Viva Voce Questions & Answers

**Q1: Why is this project approved in the IoT domain if physical sensors are not attached today?**  
*Answer:* The architecture is designed software-first to demonstrate the data processing, dynamic priority calculation, and signal decision layer. An explicit `/api/iot/sensor-data` endpoint is implemented to ingest standard JSON telemetry from ESP32 microcontrollers in Phase-II.

**Q2: How does your system prevent low-traffic roads from starving indefinitely?**  
*Answer:* We implement a starvation prevention formula: $\text{Priority} = (\text{Count} \times 10) + \text{Density Bonus} + (\text{Waiting Cycles} \times 5)$. Every time a non-green road is bypassed in a cycle, its `waiting_cycles` count increments, boosting its priority score until it receives green light allocation.

**Q3: What are your congestion classification thresholds?**  
*Answer:* 0 to 2 vehicles = `LOW` density (10s green time), 3 to 5 vehicles = `MEDIUM` density (20s green time), and 6+ vehicles = `HIGH` density (30s green time). These thresholds are configurable in `config.py`.

**Q4: What database is used and what is stored?**  
*Answer:* We use SQLite managed via Flask-SQLAlchemy. We store `traffic_readings` (road ID, vehicle count, density, priority score, signal status, green duration, timestamp) and `signal_events` (state transitions).

## Re-engineering Project
- Group members: Saad Sultan (32489), Qasim Arshad (33945)
- Original authors: Insight Engineers
