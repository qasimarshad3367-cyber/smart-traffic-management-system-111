/* ===================================================================
   SIMULATION STUDIO CONTROLLER
   =================================================================== */

document.addEventListener('DOMContentLoaded', () => {
  fetchSimulationState();
});

async function fetchSimulationState() {
  try {
    const res = await fetch('/api/traffic');
    if (!res.ok) return;
    const json = await res.json();
    if (json.status === 'success') {
      updateSimulationUI(json.data.roads);
    }
  } catch (err) {
    console.error('Error fetching simulation state:', err);
  }
}

async function setCount(roadId, newCount) {
  if (newCount < 0) newCount = 0;

  try {
    const res = await fetch('/api/traffic/update', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ road_id: roadId, vehicle_count: newCount })
    });
    const json = await res.json();
    if (res.ok && json.status === 'success') {
      updateSimulationUI(json.data.roads);
      showToast(`Road ${roadId} vehicle count set to ${newCount}`, 'success');
    } else {
      showToast(json.message || 'Error updating vehicle count', 'error');
    }
  } catch (err) {
    showToast('Network error updating simulation', 'error');
  }
}

function adjustCount(roadId, delta) {
  const currentElem = document.getElementById(`sim-count-${roadId}`);
  let currentVal = parseInt(currentElem ? currentElem.innerText : 0) || 0;
  let target = currentVal + delta;
  if (target < 0) target = 0;
  setCount(roadId, target);
}

async function applyPreset(countsArray) {
  if (!Array.isArray(countsArray) || countsArray.length !== 4) return;

  const payload = {
    roads: {
      "1": countsArray[0],
      "2": countsArray[1],
      "3": countsArray[2],
      "4": countsArray[3]
    }
  };

  try {
    const res = await fetch('/api/traffic/update', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const json = await res.json();
    if (res.ok && json.status === 'success') {
      updateSimulationUI(json.data.roads);
      showToast(`Preset scenario applied: [${countsArray.join(', ')}]`, 'success');
    }
  } catch (err) {
    showToast('Failed to apply preset scenario', 'error');
  }
}

function updateSimulationUI(roads) {
  for (let id = 1; id <= 4; id++) {
    const r = roads[`road${id}`];
    if (!r) continue;

    const countDisplay = document.getElementById(`sim-count-${id}`);
    if (countDisplay) countDisplay.innerText = r.vehicles;

    const inputField = document.getElementById(`input-count-${id}`);
    if (inputField) inputField.value = r.vehicles;

    const priorityDisplay = document.getElementById(`sim-priority-${id}`);
    if (priorityDisplay) priorityDisplay.innerText = r.priority;

    const greenDisplay = document.getElementById(`sim-greentime-${id}`);
    if (greenDisplay) greenDisplay.innerText = `${r.green_time} sec`;

    const badge = document.getElementById(`sim-badge-${id}`);
    if (badge) {
      badge.className = `badge badge-${r.density.toLowerCase()}`;
      badge.innerText = r.density;
    }
  }
}
