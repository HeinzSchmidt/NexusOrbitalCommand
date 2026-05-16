/**
 * Main Game Controller for Nexus Orbital Command.
 * Handles UI updates, API polling, and system repairs.
 */

async function updateStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        
        renderSystems(data.systems);
        document.getElementById('score-display').innerText = `SCORE: ${String(data.stats.score).padStart(5, '0')}`;
    } catch (err) {
        console.error("Link Failure: ", err);
    }
}

/**
 * Dynamically builds the system status list.
 * @param {Object} systems - The system data from the server.
 */
function renderSystems(systems) {
    const container = document.getElementById('system-list');
    container.innerHTML = '';

    for (const [name, info] of Object.entries(systems)) {
        const div = document.createElement('div');
        div.className = `system-card ${info.status === 'CRITICAL' ? 'critical' : ''}`;
        div.innerHTML = `
            <span>${name}</span>
            <span>${info.integrity}%</span>
            ${info.status === 'CRITICAL' ? `<button onclick="repair('${name}')">FIX</button>` : ''}
        `;
        container.appendChild(div);
    }
}

/**
 * Sends a repair command to the backend.
 * @param {string} systemName - The key of the system to repair.
 */
async function repair(systemName) {
    writeToConsole(`Initiating recalibration for ${systemName}...`);
    const response = await fetch('/api/repair', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({system: systemName})
    });
    const result = await response.json();
    if(result.success) {
        writeToConsole(`> ${result.message}`);
        updateStatus();
    }
}

/**
 * Appends messages to the HUD console.
 * @param {string} msg - Text to display.
 */
function writeToConsole(msg) {
    const log = document.getElementById('console-log');
    log.innerHTML += `<div>> ${new Date().toLocaleTimeString()}: ${msg}</div>`;
    log.scrollTop = log.scrollHeight;
}

/**
 * Randomly trigger incidents from the client-side heartbeat.
 */
async function triggerIncident() {
    const response = await fetch('/api/incident', {method: 'POST'});
    const data = await response.json();
    if(data.type === 'FAILURE') {
        writeToConsole(`CRITICAL ALERT: ${data.system} failure!`);
    }
}

// Initial Boot
setInterval(updateStatus, 2000);
setInterval(triggerIncident, 8000);
updateStatus();