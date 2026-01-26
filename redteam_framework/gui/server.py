#!/usr/bin/env python3
"""
RED TEAM FRAMEWORK - GUI BACKEND
Flask-based REST API and WebSocket server for the web GUI.

Author: Red Team Framework
Classification: Professional Use Only
"""

import asyncio
import json
import os
import sys
import time
import threading
from datetime import datetime
from functools import wraps
from typing import Dict, List, Any, Optional

# Add parent to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from flask import Flask, request, jsonify, send_from_directory, render_template_string
from flask_cors import CORS
from flask_socketio import SocketIO, emit

from redteam_framework.core.logger import logger
from redteam_framework.core.config import DEFAULT_CONFIG

# Import framework modules
try:
    from redteam_framework.modules.scanning import NetworkScanner, ScanConfig, ScanType
    SCANNING_AVAILABLE = True
except ImportError as e:
    logger.warning(f"Scanning module not available: {e}")
    SCANNING_AVAILABLE = False

try:
    from redteam_framework.modules.exploitation import ExploitationEngine, ExploitConfig
    EXPLOITATION_AVAILABLE = True
except ImportError as e:
    logger.warning(f"Exploitation module not available: {e}")
    EXPLOITATION_AVAILABLE = False

try:
    from redteam_framework.modules.c2 import C2Server, AgentBuilder
    C2_AVAILABLE = True
except ImportError as e:
    logger.warning(f"C2 module not available: {e}")
    C2_AVAILABLE = False


# Initialize Flask app
app = Flask(__name__, static_folder='static', template_folder='templates')
app.config['SECRET_KEY'] = os.urandom(24).hex()
CORS(app, resources={r"/api/*": {"origins": "*"}})
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Global state
state = {
    'scans': {},
    'scan_results': {},
    'exploits': {},
    'c2_server': None,
    'config': DEFAULT_CONFIG.copy()
}


# ==================== UTILITY FUNCTIONS ====================

def async_task(f):
    """Decorator to run async functions in background thread."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        def run():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                result = loop.run_until_complete(f(*args, **kwargs))
                return result
            finally:
                loop.close()
        thread = threading.Thread(target=run)
        thread.start()
        return {'status': 'started', 'thread_id': thread.ident}
    return wrapper


def emit_update(event: str, data: Dict):
    """Emit update to all connected WebSocket clients."""
    socketio.emit(event, data, broadcast=True)


# ==================== API ROUTES ====================

@app.route('/')
def index():
    """Serve the main dashboard."""
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/api/status')
def api_status():
    """Get framework status."""
    return jsonify({
        'status': 'online',
        'timestamp': time.time(),
        'modules': {
            'scanning': SCANNING_AVAILABLE,
            'exploitation': EXPLOITATION_AVAILABLE,
            'c2': C2_AVAILABLE
        },
        'active_scans': len([s for s in state['scans'].values() if s.get('status') == 'running']),
        'total_hosts': sum(len(r.get('hosts', [])) for r in state['scan_results'].values())
    })


# ==================== SCANNING API ====================

@app.route('/api/scans', methods=['GET', 'POST'])
def api_scans():
    """List scans or start a new scan."""
    if request.method == 'GET':
        return jsonify(list(state['scans'].values()))
    
    if not SCANNING_AVAILABLE:
        return jsonify({'error': 'Scanning module not available'}), 503
    
    data = request.get_json()
    target = data.get('target', '')
    scan_type = data.get('scan_type', 'normal')
    ports = data.get('ports', 'common')
    
    if not target:
        return jsonify({'error': 'Target required'}), 400
    
    # Create scan job
    scan_id = f"scan_{int(time.time())}_{os.urandom(4).hex()}"
    scan_job = {
        'id': scan_id,
        'target': target,
        'scan_type': scan_type,
        'ports': ports,
        'status': 'pending',
        'created_at': time.time(),
        'progress': 0
    }
    state['scans'][scan_id] = scan_job
    
    # Start scan in background
    threading.Thread(target=run_scan, args=(scan_id, target, scan_type, ports)).start()
    
    return jsonify(scan_job), 201


def run_scan(scan_id: str, target: str, scan_type: str, ports: str):
    """Run a scan in background thread."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        state['scans'][scan_id]['status'] = 'running'
        emit_update('scan_update', state['scans'][scan_id])
        
        # Create scanner
        config = ScanConfig(
            scan_type=ScanType(scan_type),
            discovery_methods=['arp', 'icmp', 'tcp_syn']
        )
        scanner = NetworkScanner(config=config)
        
        # Run discovery
        state['scans'][scan_id]['progress'] = 10
        emit_update('scan_update', state['scans'][scan_id])
        
        devices = loop.run_until_complete(scanner.discover_devices(target))
        
        state['scans'][scan_id]['progress'] = 30
        emit_update('scan_update', state['scans'][scan_id])
        
        # Port scan each device
        for i, device in enumerate(devices):
            ip = device.get('ip')
            port_result = loop.run_until_complete(scanner.scan_ports(ip, profile=ports))
            device['port_scan'] = port_result
            device['open_ports'] = port_result.get('open_ports', [])
            device['services'] = port_result.get('services', {})
            
            progress = 30 + int((i + 1) / len(devices) * 50)
            state['scans'][scan_id]['progress'] = progress
            emit_update('scan_update', state['scans'][scan_id])
        
        # Vulnerability assessment
        state['scans'][scan_id]['progress'] = 80
        emit_update('scan_update', state['scans'][scan_id])
        
        for device in devices:
            vulns = loop.run_until_complete(scanner.assess_vulnerabilities(device))
            device['vulnerabilities'] = vulns
        
        # Complete
        state['scans'][scan_id]['status'] = 'completed'
        state['scans'][scan_id]['progress'] = 100
        state['scans'][scan_id]['completed_at'] = time.time()
        state['scan_results'][scan_id] = {
            'hosts': devices,
            'total_hosts': len(devices),
            'total_ports': sum(len(d.get('open_ports', [])) for d in devices),
            'total_vulns': sum(len(d.get('vulnerabilities', [])) for d in devices)
        }
        
        emit_update('scan_complete', {
            'scan_id': scan_id,
            'result': state['scan_results'][scan_id]
        })
        
    except Exception as e:
        logger.error(f"Scan error: {e}")
        state['scans'][scan_id]['status'] = 'failed'
        state['scans'][scan_id]['error'] = str(e)
        emit_update('scan_error', {'scan_id': scan_id, 'error': str(e)})
    
    finally:
        loop.close()


@app.route('/api/scans/<scan_id>')
def api_scan_detail(scan_id: str):
    """Get scan details."""
    if scan_id not in state['scans']:
        return jsonify({'error': 'Scan not found'}), 404
    
    result = {
        **state['scans'][scan_id],
        'results': state['scan_results'].get(scan_id, {})
    }
    return jsonify(result)


@app.route('/api/scans/<scan_id>/stop', methods=['POST'])
def api_scan_stop(scan_id: str):
    """Stop a running scan."""
    if scan_id not in state['scans']:
        return jsonify({'error': 'Scan not found'}), 404
    
    state['scans'][scan_id]['status'] = 'stopped'
    emit_update('scan_update', state['scans'][scan_id])
    return jsonify({'status': 'stopped'})


# ==================== EXPLOITATION API ====================

@app.route('/api/exploits/modules')
def api_exploit_modules():
    """List available exploit modules."""
    if not EXPLOITATION_AVAILABLE:
        return jsonify({'error': 'Exploitation module not available'}), 503
    
    engine = ExploitationEngine()
    return jsonify(engine.list_modules())


@app.route('/api/exploits/run', methods=['POST'])
def api_exploit_run():
    """Run exploitation against a target."""
    if not EXPLOITATION_AVAILABLE:
        return jsonify({'error': 'Exploitation module not available'}), 503
    
    data = request.get_json()
    target = data.get('target', '')
    ports = data.get('ports', [])
    modules = data.get('modules', [])
    
    if not target:
        return jsonify({'error': 'Target required'}), 400
    
    # Create exploit job
    exploit_id = f"exploit_{int(time.time())}_{os.urandom(4).hex()}"
    exploit_job = {
        'id': exploit_id,
        'target': target,
        'ports': ports,
        'status': 'pending',
        'created_at': time.time()
    }
    state['exploits'][exploit_id] = exploit_job
    
    # Start exploitation in background
    threading.Thread(target=run_exploit, args=(exploit_id, target, ports, modules)).start()
    
    return jsonify(exploit_job), 201


def run_exploit(exploit_id: str, target: str, ports: List[int], modules: List[str]):
    """Run exploitation in background thread."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        state['exploits'][exploit_id]['status'] = 'running'
        emit_update('exploit_update', state['exploits'][exploit_id])
        
        engine = ExploitationEngine()
        
        device = {
            'ip': target,
            'open_ports': ports or [22, 21, 80, 443, 3306, 6379]
        }
        
        results = loop.run_until_complete(engine.exploit_host(target, device['open_ports']))
        
        state['exploits'][exploit_id]['status'] = 'completed'
        state['exploits'][exploit_id]['results'] = [r.to_dict() for r in results]
        state['exploits'][exploit_id]['successful'] = len([r for r in results if r.success])
        
        emit_update('exploit_complete', state['exploits'][exploit_id])
        
    except Exception as e:
        logger.error(f"Exploit error: {e}")
        state['exploits'][exploit_id]['status'] = 'failed'
        state['exploits'][exploit_id]['error'] = str(e)
        emit_update('exploit_error', {'exploit_id': exploit_id, 'error': str(e)})
    
    finally:
        loop.close()


@app.route('/api/exploits/<exploit_id>')
def api_exploit_detail(exploit_id: str):
    """Get exploit job details."""
    if exploit_id not in state['exploits']:
        return jsonify({'error': 'Exploit job not found'}), 404
    return jsonify(state['exploits'][exploit_id])


# ==================== C2 API ====================

@app.route('/api/c2/status')
def api_c2_status():
    """Get C2 server status."""
    if state['c2_server']:
        agents = state['c2_server'].list_agents()
        return jsonify({
            'running': True,
            'agents': len(agents),
            'active_agents': len([a for a in agents if a.is_alive()])
        })
    return jsonify({'running': False, 'agents': 0})


@app.route('/api/c2/start', methods=['POST'])
def api_c2_start():
    """Start the C2 server."""
    if not C2_AVAILABLE:
        return jsonify({'error': 'C2 module not available'}), 503
    
    if state['c2_server']:
        return jsonify({'error': 'C2 server already running'}), 400
    
    data = request.get_json() or {}
    config = {
        'listen_host': data.get('host', '0.0.0.0'),
        'listen_port': data.get('port', 8888),
        'enable_websocket': True
    }
    
    # Start C2 in background
    def start_c2():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        server = C2Server(config)
        state['c2_server'] = server
        loop.run_until_complete(server.start_server())
    
    threading.Thread(target=start_c2, daemon=True).start()
    
    return jsonify({'status': 'starting', 'port': config['listen_port']})


@app.route('/api/c2/agents')
def api_c2_agents():
    """List C2 agents."""
    if not state['c2_server']:
        return jsonify([])
    
    agents = state['c2_server'].list_agents()
    return jsonify([a.to_dict() for a in agents])


@app.route('/api/c2/agents/<agent_id>/task', methods=['POST'])
def api_c2_task(agent_id: str):
    """Create a task for an agent."""
    if not state['c2_server']:
        return jsonify({'error': 'C2 server not running'}), 503
    
    data = request.get_json()
    command = data.get('command', '')
    args = data.get('args', [])
    
    if not command:
        return jsonify({'error': 'Command required'}), 400
    
    task = state['c2_server'].create_task(agent_id, command, args)
    return jsonify(task.to_dict())


@app.route('/api/c2/build', methods=['POST'])
def api_c2_build():
    """Build an agent."""
    if not C2_AVAILABLE:
        return jsonify({'error': 'C2 module not available'}), 503
    
    data = request.get_json()
    platform = data.get('platform', 'python')
    c2_url = data.get('c2_url', 'http://127.0.0.1:8888')
    sleep = data.get('sleep', 60)
    jitter = data.get('jitter', 0.2)
    
    code, agent_id = AgentBuilder.build(platform, c2_url, sleep, jitter)
    
    return jsonify({
        'agent_id': agent_id,
        'platform': platform,
        'code': code
    })


# ==================== WEBSOCKET EVENTS ====================

@socketio.on('connect')
def ws_connect():
    """Handle WebSocket connection."""
    logger.info(f"WebSocket client connected")
    emit('connected', {'status': 'ok'})


@socketio.on('disconnect')
def ws_disconnect():
    """Handle WebSocket disconnection."""
    logger.info("WebSocket client disconnected")


@socketio.on('subscribe')
def ws_subscribe(data):
    """Subscribe to specific event types."""
    event_type = data.get('type', 'all')
    logger.info(f"Client subscribed to: {event_type}")
    emit('subscribed', {'type': event_type})


# ==================== MAIN ====================

def run_server(host: str = '0.0.0.0', port: int = 5000, debug: bool = False):
    """Run the GUI server."""
    logger.info(f"Starting GUI server on {host}:{port}")
    socketio.run(app, host=host, port=port, debug=debug, use_reloader=False)


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Red Team Framework GUI Server')
    parser.add_argument('--host', default='0.0.0.0', help='Host to bind to')
    parser.add_argument('--port', type=int, default=5000, help='Port to listen on')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    
    args = parser.parse_args()
    run_server(args.host, args.port, args.debug)
