/* ===================================================================
   COLLEGE EVALUATION DEMO MODE SCRIPT
   =================================================================== */

let autoDemoTimer = null;
let currentScenarioIdx = 0;

const demoScenarios = [
  { name: 'Scenario 1: Heavy Traffic on Road 1', counts: [14, 2, 3, 1] },
  { name: 'Scenario 2: Rush Hour Spike on Road 3', counts: [3, 1, 18, 4] },
  { name: 'Scenario 3: Moderate Balanced Traffic', counts: [4, 4, 5, 3] },
  { name: 'Scenario 4: Bottleneck Shift to Road 2', counts: [2, 12, 4, 2] }
];

document.addEventListener('DOMContentLoaded', () => {
  const btnStart = document.getElementById('btn-demo-start');
  const btnS1 = document.getElementById('btn-scenario-1');
  const btnS2 = document.getElementById('btn-scenario-2');
  const btnS3 = document.getElementById('btn-scenario-3');
  const btnReset = document.getElementById('btn-demo-reset');

  if (btnStart) btnStart.addEventListener('click', toggleAutoDemo);
  if (btnS1) btnS1.addEventListener('click', () => triggerDemoScenario(0));
  if (btnS2) btnS2.addEventListener('click', () => triggerDemoScenario(1));
  if (btnS3) btnS3.addEventListener('click', () => triggerDemoScenario(2));
  if (btnReset) btnReset.addEventListener('click', resetDemoState);
});

async function triggerDemoScenario(index) {
  const scenario = demoScenarios[index];
  if (!scenario) return;

  const payload = {
    roads: {
      "1": scenario.counts[0],
      "2": scenario.counts[1],
      "3": scenario.counts[2],
      "4": scenario.counts[3]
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
      showToast(`Demo Triggered: ${scenario.name}`, 'success');
      if (typeof fetchDashboardData === 'function') fetchDashboardData();
    }
  } catch (err) {
    showToast('Failed to trigger demo scenario', 'error');
  }
}

function toggleAutoDemo() {
  const btnStart = document.getElementById('btn-demo-start');

  if (autoDemoTimer) {
    clearInterval(autoDemoTimer);
    autoDemoTimer = null;
    if (btnStart) {
      btnStart.innerHTML = '<i class="fa-solid fa-play"></i> Auto Demo Scenario';
      btnStart.classList.remove('btn-danger');
      btnStart.classList.add('btn-primary');
    }
    showToast('Automated Demo sequence paused', 'info');
  } else {
    currentScenarioIdx = 0;
    triggerDemoScenario(currentScenarioIdx);

    autoDemoTimer = setInterval(() => {
      currentScenarioIdx = (currentScenarioIdx + 1) % demoScenarios.length;
      triggerDemoScenario(currentScenarioIdx);
    }, 6000);

    if (btnStart) {
      btnStart.innerHTML = '<i class="fa-solid fa-pause"></i> Pause Auto Demo';
      btnStart.classList.remove('btn-primary');
      btnStart.classList.add('btn-danger');
    }
    showToast('Automated 2-Minute Demo sequence started!', 'success');
  }
}

async function resetDemoState() {
  if (autoDemoTimer) {
    clearInterval(autoDemoTimer);
    autoDemoTimer = null;
    const btnStart = document.getElementById('btn-demo-start');
    if (btnStart) {
      btnStart.innerHTML = '<i class="fa-solid fa-play"></i> Auto Demo Scenario';
      btnStart.classList.remove('btn-danger');
      btnStart.classList.add('btn-primary');
    }
  }

  try {
    const res = await fetch('/api/reset', { method: 'POST' });
    const json = await res.json();
    if (res.ok && json.status === 'success') {
      showToast('Junction reset to initial state', 'info');
      if (typeof fetchDashboardData === 'function') fetchDashboardData();
    }
  } catch (err) {
    showToast('Error resetting junction', 'error');
  }
}
