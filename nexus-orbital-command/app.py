import logging
import random
import time
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

# --- LOGGING CONFIGURATION ---
# Configured to log to a file for debugging and auditing engineer actions
logging.basicConfig(
    filename='game_logger.log',
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)

# --- GAME STATE ---
ship_systems = {
    "engine": {"status": "Nominal", "integrity": 100, "load": 40},
    "sensors": {"status": "Nominal", "integrity": 100, "load": 20},
    "batteries": {"status": "Nominal", "integrity": 100, "load": 15},
    "weapons": {"status": "Nominal", "integrity": 100, "load": 10},
    "comm": {"status": "Nominal", "integrity": 100, "load": 5},
    "life_support": {"status": "Nominal", "integrity": 100, "load": 50},
    "gravity": {"status": "Nominal", "integrity": 100, "load": 30}
}

game_stats = {
    "score": 0,
    "active_incidents": 0,
    "engineer_name": "Tony"
}

def log_event(message):
    """Helper to log events to the log file and console."""
    app.logger.info(message)

@app.route('/')
def index():
    """Renders the main command console interface."""
    return render_template('index.html')

@app.route('/api/status', methods=['GET'])
def get_status():
    """Returns current ship status and game stats."""
    return jsonify({"systems": ship_systems, "stats": game_stats})

@app.route('/api/repair', methods=['POST'])
def repair_system():
    """
    Handles repair requests. 
    Logic: Solving a problem adds 100 points. 
    Deducts 50 points if multiple problems were active.
    """
    data = request.json
    system_name = data.get('system')
    
    if system_name in ship_systems:
        if ship_systems[system_name]['status'] != "Nominal":
            # Scoring Logic
            if game_stats['active_incidents'] > 1:
                game_stats['score'] -= 50 # Penalty for backlog
                log_event(f"REPAIR: {system_name} fixed, but backlog penalty applied.")
            else:
                game_stats['score'] += 100
                log_event(f"REPAIR: {system_name} restored to Nominal.")
            
            ship_systems[system_name]['status'] = "Nominal"
            ship_systems[system_name]['integrity'] = 100
            game_stats['active_incidents'] = max(0, game_stats['active_incidents'] - 1)
            
            return jsonify({"message": f"{system_name.upper()} online.", "success": True})
    
    return jsonify({"success": False}), 400

@app.route('/api/incident', methods=['POST'])
def trigger_incident():
    """Randomly generates ship failures to simulate system degradation."""
    system = random.choice(list(ship_systems.keys()))
    if ship_systems[system]['status'] == "Nominal":
        ship_systems[system]['status'] = "CRITICAL"
        ship_systems[system]['integrity'] = random.randint(10, 40)
        game_stats['active_incidents'] += 1
        log_event(f"ALERT: {system.upper()} failure detected!")
        return jsonify({"system": system, "type": "FAILURE"})
    return jsonify({"type": "NONE"})

if __name__ == '__main__':
    log_event("Nexus Orbital Command Station initialized...")
    app.run(host='0.0.0.0', port=5000)