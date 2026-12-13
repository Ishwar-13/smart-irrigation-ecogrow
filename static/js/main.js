let envChart = null;

// Initialize Dashboard
document.addEventListener("DOMContentLoaded", () => {
    initChart();
    fetchData();
    fetchSchedules();
    // Poll data every 5 seconds
    setInterval(fetchData, 5000);
});

async function fetchData() {
    try {
        const res = await fetch('/api/dashboard/data');
        const data = await res.json();
        
        // Update KPIs
        if(data.latest) {
            document.getElementById('val-temp').innerText = data.latest.temperature !== undefined ? data.latest.temperature.toFixed(1) : '--';
            document.getElementById('val-hum').innerText = data.latest.humidity !== undefined ? data.latest.humidity.toFixed(1) : '--';
            document.getElementById('val-soil').innerText = data.latest.soil_moisture !== undefined ? data.latest.soil_moisture.toFixed(1) : '--';
        }

        // Update Chart
        if(data.history && data.history.length > 0) {
            updateChart(data.history);
        }

        // Update Pump state UI
        if(data.pump_state) {
            updatePumpUI(data.pump_state);
        }
    } catch (e) {
        console.error("Error fetching data:", e);
    }
}

function updatePumpUI(state) {
    const isManual = state.mode === 'manual';
    
    // Update buttons
    document.getElementById('btn-manual').className = isManual ? 'mode-btn active' : 'mode-btn';
    document.getElementById('btn-auto').className = !isManual ? 'mode-btn active' : 'mode-btn';
    
    // Update messaging
    const msg = document.getElementById('mode-msg');
    const toggle = document.getElementById('pump-switch');
    
    if (isManual) {
        msg.innerText = "Manual Mode is Active";
        toggle.disabled = false;
    } else {
        msg.innerText = "Auto Mode is Active (Toggle Disabled)";
        toggle.disabled = true;
    }
    
    // Update toggle state
    toggle.checked = state.is_on === 1;
    
    // Update badges and text
    const badge = document.getElementById('pump-badge');
    const text = document.getElementById('pump-state-text');
    
    if(state.is_on === 1) {
        badge.className = 'badge badge-on';
        badge.innerText = 'ON';
        text.innerText = 'Pump is Flowing...💧';
        text.style.color = 'var(--success)';
    } else {
        badge.className = 'badge badge-off';
        badge.innerText = 'OFF';
        text.innerText = 'Pump is Stopped';
        text.style.color = 'var(--text-strong)';
    }
}

async function setMode(mode) {
    try {
        const res = await fetch('/api/pump', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ mode: mode })
        });
        const data = await res.json();
        updatePumpUI(data.state);
    } catch(e) {
        console.error(e);
    }
}

async function togglePump() {
    const isBoxChecked = document.getElementById('pump-switch').checked;
    try {
        const res = await fetch('/api/pump', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ is_on: isBoxChecked ? 1 : 0 })
        });
        const data = await res.json();
        updatePumpUI(data.state);
    } catch(e) {
        console.error(e);
        // revert on failure
        document.getElementById('pump-switch').checked = !isBoxChecked;
    }
}

// Chart.js Configuration
function initChart() {
    const ctx = document.getElementById('envChart').getContext('2d');
    Chart.defaults.color = '#c5c6c7';
    Chart.defaults.font.family = 'Inter';

    envChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Soil Moisture (%)',
                    data: [],
                    borderColor: '#66fcf1',
                    backgroundColor: 'rgba(102, 252, 241, 0.1)',
                    tension: 0.4,
                    fill: true
                },
                {
                    label: 'Temp (°C)',
                    data: [],
                    borderColor: '#ff4c4c',
                    backgroundColor: 'rgba(255, 76, 76, 0.1)',
                    tension: 0.4,
                    fill: true
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'top' }
            },
            scales: {
                y: { beginAtZero: true, grid: { color: 'rgba(255,255,255,0.05)' } },
                x: { grid: { color: 'rgba(255,255,255,0.05)' } }
            }
        }
    });
}

function updateChart(history) {
    // History is descending, we want ascending for chart
    const ascHistory = [...history].reverse();
    
    const labels = ascHistory.map(h => {
        const d = new Date(h.timestamp + 'Z'); // parse as UTC if from DB
        return d.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
    });
    
    const soilData = ascHistory.map(h => h.soil_moisture);
    const tempData = ascHistory.map(h => h.temperature);
    
    envChart.data.labels = labels;
    envChart.data.datasets[0].data = soilData;
    envChart.data.datasets[1].data = tempData;
    envChart.update('none'); // Update without full animation for smoother polling
}

// Scheduling system
async function fetchSchedules() {
    try {
        const res = await fetch('/api/schedules');
        const data = await res.json();
        
        const tbody = document.getElementById('schedule-tbody');
        tbody.innerHTML = '';
        
        data.forEach(sch => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>#${sch.id}</td>
                <td>${sch.start_time}</td>
                <td>${sch.duration_minutes} min</td>
                <td><span class="badge badge-on">Active</span></td>
                <td><button class="btn-delete" onclick="deleteSchedule(${sch.id})"><i class="fa-solid fa-trash"></i></button></td>
            `;
            tbody.appendChild(tr);
        });
    } catch(e) {
        console.error(e);
    }
}

async function saveSchedule() {
    const time = document.getElementById('sch-time').value;
    const dur = document.getElementById('sch-duration').value;
    
    if(!time || !dur) { alert("Please fill all fields"); return; }
    
    try {
        await fetch('/api/schedules', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({start_time: time, duration_minutes: dur})
        });
        closeScheduleModal();
        fetchSchedules();
    } catch(e) { console.error(e); }
}

async function deleteSchedule(id) {
    if(confirm("Delete this schedule?")) {
        try {
            await fetch(`/api/schedules/${id}`, { method: 'DELETE' });
            fetchSchedules();
        } catch(e) { console.error(e); }
    }
}

function openScheduleModal() { document.getElementById('scheduleModal').style.display = 'block'; }
function closeScheduleModal() { document.getElementById('scheduleModal').style.display = 'none'; }

// Theme Toggle
function toggleTheme() {
    const body = document.body;
    body.classList.toggle('light-mode');
    
    const icon = document.getElementById('theme-icon');
    const text = document.getElementById('theme-text');
    
    if(body.classList.contains('light-mode')) {
        icon.className = 'fa-solid fa-sun';
        text.innerText = 'Light Mode';
        Chart.defaults.color = '#4a4e69';
    } else {
        icon.className = 'fa-solid fa-moon';
        text.innerText = 'Dark Mode';
        Chart.defaults.color = '#c5c6c7';
    }
    if(envChart) envChart.update();
}
