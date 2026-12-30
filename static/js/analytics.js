/* ===================================================================
   ANALYTICS & CHART.JS VISUALIZATION CONTROLLER
   =================================================================== */

let chartAvg = null;
let chartPie = null;
let chartTimeline = null;

document.addEventListener('DOMContentLoaded', () => {
  loadAnalyticsData();
});

async function loadAnalyticsData() {
  try {
    const res = await fetch('/api/analytics');
    if (!res.ok) return;
    const json = await res.json();

    if (json.status === 'success') {
      updateSummaryCards(json);
      renderAvgChart(json.averages);
      renderCongestionPie(json.congestion_counts);
      renderTimelineChart(json.recent_logs);
      renderLogsTable(json.recent_logs);
    }
  } catch (err) {
    console.error('Error loading analytics data:', err);
  }
}

function updateSummaryCards(data) {
  const logs = data.recent_logs || [];
  const counts = data.congestion_counts || { LOW: 0, MEDIUM: 0, HIGH: 0 };

  const totalElem = document.getElementById('stat-total-readings');
  if (totalElem) totalElem.innerText = logs.length;

  const highElem = document.getElementById('stat-high-events');
  if (highElem) highElem.innerText = counts.HIGH || 0;

  const medElem = document.getElementById('stat-medium-events');
  if (medElem) medElem.innerText = counts.MEDIUM || 0;

  const lowElem = document.getElementById('stat-low-events');
  if (lowElem) lowElem.innerText = counts.LOW || 0;
}

function renderAvgChart(averages) {
  const ctx = document.getElementById('chart-avg-vehicles');
  if (!ctx) return;

  if (chartAvg) chartAvg.destroy();

  const labels = Object.keys(averages);
  const dataValues = Object.values(averages);

  chartAvg = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{
        label: 'Average Vehicles',
        data: dataValues,
        backgroundColor: [
          'rgba(59, 130, 246, 0.7)',
          'rgba(6, 182, 212, 0.7)',
          'rgba(168, 85, 247, 0.7)',
          'rgba(245, 158, 11, 0.7)'
        ],
        borderColor: [
          '#3b82f6',
          '#06b6d4',
          '#a855f7',
          '#f59e0b'
        ],
        borderWidth: 1.5,
        borderRadius: 6
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false }
      },
      scales: {
        y: {
          beginAtZero: true,
          grid: { color: 'rgba(255, 255, 255, 0.06)' },
          ticks: { color: '#9ca3af' }
        },
        x: {
          grid: { display: false },
          ticks: { color: '#9ca3af' }
        }
      }
    }
  });
}

function renderCongestionPie(congestionCounts) {
  const ctx = document.getElementById('chart-congestion-pie');
  if (!ctx) return;

  if (chartPie) chartPie.destroy();

  chartPie = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['LOW (0-2)', 'MEDIUM (3-5)', 'HIGH (6+)'],
      datasets: [{
        data: [
          congestionCounts.LOW || 0,
          congestionCounts.MEDIUM || 0,
          congestionCounts.HIGH || 0
        ],
        backgroundColor: [
          'rgba(16, 185, 129, 0.8)',
          'rgba(245, 158, 11, 0.8)',
          'rgba(239, 68, 68, 0.8)'
        ],
        borderColor: '#0b0f19',
        borderWidth: 3
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'right',
          labels: { color: '#f3f4f6', font: { family: 'Inter', size: 12 } }
        }
      }
    }
  });
}

function renderTimelineChart(logs) {
  const ctx = document.getElementById('chart-traffic-timeline');
  if (!ctx) return;

  if (chartTimeline) chartTimeline.destroy();

  // Reverse logs to show chronological order left-to-right
  const sortedLogs = [...logs].reverse();
  const labels = sortedLogs.map(l => {
    const d = new Date(l.timestamp);
    return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
  });

  const r1Data = sortedLogs.filter(l => l.road_id === 1).map(l => l.vehicle_count);
  const r2Data = sortedLogs.filter(l => l.road_id === 2).map(l => l.vehicle_count);
  const r3Data = sortedLogs.filter(l => l.road_id === 3).map(l => l.vehicle_count);
  const r4Data = sortedLogs.filter(l => l.road_id === 4).map(l => l.vehicle_count);

  chartTimeline = new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels.slice(0, 15),
      datasets: [
        { label: 'Road 1 (North)', data: r1Data, borderColor: '#3b82f6', tension: 0.3, fill: false },
        { label: 'Road 2 (East)', data: r2Data, borderColor: '#06b6d4', tension: 0.3, fill: false },
        { label: 'Road 3 (South)', data: r3Data, borderColor: '#ef4444', tension: 0.3, fill: false },
        { label: 'Road 4 (West)', data: r4Data, borderColor: '#f59e0b', tension: 0.3, fill: false }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { labels: { color: '#f3f4f6' } }
      },
      scales: {
        y: {
          beginAtZero: true,
          grid: { color: 'rgba(255, 255, 255, 0.06)' },
          ticks: { color: '#9ca3af' }
        },
        x: {
          grid: { color: 'rgba(255, 255, 255, 0.06)' },
          ticks: { color: '#9ca3af' }
        }
      }
    }
  });
}

function renderLogsTable(logs) {
  const tbody = document.getElementById('logs-table-body');
  if (!tbody) return;

  if (!logs || logs.length === 0) {
    tbody.innerHTML = '<tr><td colspan="8" style="text-align: center; color: var(--text-muted);">No records found in database.</td></tr>';
    return;
  }

  let html = '';
  logs.forEach(l => {
    const formattedTime = new Date(l.timestamp).toLocaleString();
    const densityBadgeClass = `badge badge-${l.density_level.toLowerCase()}`;
    const signalBadgeClass = `badge badge-signal-${l.signal_state.toLowerCase()}`;

    html += `
      <tr>
        <td>#${l.id}</td>
        <td><strong>${l.road_name}</strong></td>
        <td style="font-family: var(--font-mono);">${l.vehicle_count}</td>
        <td><span class="${densityBadgeClass}">${l.density_level}</span></td>
        <td style="font-family: var(--font-mono);">${l.priority_score}</td>
        <td><span class="${signalBadgeClass}">${l.signal_state}</span></td>
        <td>${l.green_time}s</td>
        <td style="font-size: 0.8rem; color: var(--text-muted);">${formattedTime}</td>
      </tr>
    `;
  });

  tbody.innerHTML = html;
}
