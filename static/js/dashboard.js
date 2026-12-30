/* ===================================================================
   DASHBOARD & JUNCTION SIGNAL STATE MACHINE CONTROLLER
   =================================================================== */

let pollInterval = null;
let tickInterval = null;

document.addEventListener('DOMContentLoaded', () => {
  fetchDashboardData();

  // Poll junction state every 1.5s
  pollInterval = setInterval(fetchDashboardData, 1500);

  // Tick timer every 1s
  tickInterval = setInterval(tickSignalTimer, 1000);
});

async function fetchDashboardData() {
  try {
    const res = await fetch('/api/traffic');
    if (!res.ok) return;
    const json = await res.json();
    if (json.status === 'success') {
      updateDashboardUI(json.data);
    }
  } catch (err) {
    console.error('Error fetching dashboard traffic state:', err);
  }
}

async function tickSignalTimer() {
  try {
    const res = await fetch('/api/signals/tick', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ seconds: 1 })
    });
    if (!res.ok) return;
    const json = await res.json();
    if (json.status === 'success') {
      updateDashboardUI(json.data);
    }
  } catch (err) {
    console.error('Error ticking signal timer:', err);
  }
}

function updateDashboardUI(data) {
  const roads = data.roads;
  const activeRoadId = data.active_road_id;
  const activeState = data.signal_state;
  const remainingTime = data.remaining_time;

  // 1. Update 4 Road Cards & Traffic Light Visualizers
  for (let id = 1; id <= 4; id++) {
    const roadKey = `road${id}`;
    if (!roads[roadKey]) continue;

    const r = roads[roadKey];

    // Vehicle Count
    const valVehicles = document.getElementById(`val-vehicles-${id}`);
    if (valVehicles) valVehicles.innerText = r.vehicles;

    // Priority Score
    const valPriority = document.getElementById(`val-priority-${id}`);
    if (valPriority) valPriority.innerText = r.priority;

    // Green Time
    const valGreen = document.getElementById(`val-greentime-${id}`);
    if (valGreen) valGreen.innerText = `${r.green_time} sec`;

    // Density Badge
    const densityBadge = document.getElementById(`badge-density-${id}`);
    if (densityBadge) {
      densityBadge.className = `badge badge-${r.density.toLowerCase()}`;
      densityBadge.innerText = r.density;
    }

    // Signal Badge on Card
    const signalBadge = document.getElementById(`badge-signal-${id}`);
    if (signalBadge) {
      signalBadge.className = `badge badge-signal-${r.signal.toLowerCase()}`;
      signalBadge.innerText = r.signal;
    }

    // Card Active Border Class
    const cardEl = document.getElementById(`card-road-${id}`);
    if (cardEl) {
      if (id === activeRoadId && activeState === 'GREEN') {
        cardEl.classList.add('active-green');
      } else {
        cardEl.classList.remove('active-green');
      }
    }

    // 2. Update Visual Junction Lights
    const redLight = document.getElementById(`tl-${id}-red`);
    const yellowLight = document.getElementById(`tl-${id}-yellow`);
    const greenLight = document.getElementById(`tl-${id}-green`);

    if (redLight && yellowLight && greenLight) {
      redLight.classList.remove('active');
      yellowLight.classList.remove('active');
      greenLight.classList.remove('active');

      if (id === activeRoadId) {
        if (activeState === 'GREEN') greenLight.classList.add('active');
        else if (activeState === 'YELLOW') yellowLight.classList.add('active');
        else redLight.classList.add('active');
      } else {
        redLight.classList.add('active');
      }
    }
  }

  // 3. Update Timer Widget
  const activeRoadDisplay = document.getElementById('active-road-display');
  if (activeRoadDisplay) activeRoadDisplay.innerText = data.active_road_name;

  const stateBadge = document.getElementById('active-state-badge');
  if (stateBadge) {
    stateBadge.className = `badge badge-signal-${activeState.toLowerCase()}`;
    stateBadge.innerText = `STATE: ${activeState}`;
  }

  const timerDisplay = document.getElementById('timer-count-display');
  if (timerDisplay) {
    timerDisplay.innerText = remainingTime;
    if (activeState === 'YELLOW') {
      timerDisplay.classList.add('yellow-phase');
    } else {
      timerDisplay.classList.remove('yellow-phase');
    }
  }
}
