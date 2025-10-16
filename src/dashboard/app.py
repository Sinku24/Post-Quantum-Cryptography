"""
Real-Time Performance Monitoring Dashboard
Web-based dashboard for live benchmark monitoring and visualization.
"""

from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import json
import time
import threading
from pathlib import Path
from datetime import datetime
from typing import Dict, List
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

app = Flask(__name__)
app.config['SECRET_KEY'] = 'pqc-benchmark-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*")

# Global state
benchmark_state = {
    'running': False,
    'current_algorithm': None,
    'progress': 0,
    'total_algorithms': 0,
    'results': [],
    'start_time': None,
    'system_info': {}
}


@app.route('/')
def index():
    """Main dashboard page."""
    return render_template('dashboard.html')


@app.route('/api/status')
def get_status():
    """Get current benchmark status."""
    return jsonify(benchmark_state)


@app.route('/api/results')
def get_results():
    """Get all benchmark results."""
    return jsonify({
        'results': benchmark_state['results'],
        'count': len(benchmark_state['results'])
    })


@app.route('/api/start', methods=['POST'])
def start_benchmark():
    """Start benchmark run."""
    if benchmark_state['running']:
        return jsonify({'error': 'Benchmark already running'}), 400
    
    config = request.json
    iterations = config.get('iterations', 1000)
    algorithms = config.get('algorithms', ['all'])
    
    # Start benchmark in background thread
    thread = threading.Thread(target=run_benchmark_async, args=(iterations, algorithms))
    thread.daemon = True
    thread.start()
    
    return jsonify({'status': 'started', 'iterations': iterations})


@app.route('/api/stop', methods=['POST'])
def stop_benchmark():
    """Stop running benchmark."""
    benchmark_state['running'] = False
    return jsonify({'status': 'stopped'})


def run_benchmark_async(iterations: int, algorithms: List[str]):
    """Run benchmark asynchronously and emit progress updates."""
    benchmark_state['running'] = True
    benchmark_state['progress'] = 0
    benchmark_state['results'] = []
    benchmark_state['start_time'] = datetime.now().isoformat()
    
    # Simulate benchmark (in production, call actual benchmark functions)
    test_algorithms = [
        'ML-KEM-512', 'ML-KEM-768', 'ML-KEM-1024',
        'ML-DSA-44', 'ML-DSA-65', 'ML-DSA-87',
        'RSA-2048', 'RSA-3072', 'ECDSA-P256', 'ECDSA-P384'
    ]
    
    benchmark_state['total_algorithms'] = len(test_algorithms)
    
    for i, alg in enumerate(test_algorithms):
        if not benchmark_state['running']:
            break
        
        benchmark_state['current_algorithm'] = alg
        benchmark_state['progress'] = int((i / len(test_algorithms)) * 100)
        
        # Emit progress update
        socketio.emit('progress', {
            'algorithm': alg,
            'progress': benchmark_state['progress'],
            'current': i + 1,
            'total': len(test_algorithms)
        })
        
        # Simulate benchmark execution
        result = simulate_algorithm_benchmark(alg, iterations)
        benchmark_state['results'].append(result)
        
        # Emit result update
        socketio.emit('result', result)
        
        time.sleep(0.5)  # Simulate work
    
    benchmark_state['running'] = False
    benchmark_state['progress'] = 100
    
    # Emit completion
    socketio.emit('complete', {
        'total_results': len(benchmark_state['results']),
        'duration': (datetime.now() - datetime.fromisoformat(benchmark_state['start_time'])).total_seconds()
    })


def simulate_algorithm_benchmark(algorithm: str, iterations: int) -> Dict:
    """Simulate benchmark for demonstration purposes."""
    import random
    
    # Generate realistic-looking data
    base_times = {
        'ML-KEM-512': {'keygen': 50, 'encap': 70, 'decap': 80},
        'ML-KEM-768': {'keygen': 80, 'encap': 100, 'decap': 110},
        'ML-KEM-1024': {'keygen': 120, 'encap': 150, 'decap': 160},
        'ML-DSA-44': {'keygen': 100, 'sign': 200, 'verify': 150},
        'ML-DSA-65': {'keygen': 150, 'sign': 300, 'verify': 200},
        'ML-DSA-87': {'keygen': 200, 'sign': 400, 'verify': 250},
        'RSA-2048': {'keygen': 50000, 'encrypt': 100, 'decrypt': 5000},
        'RSA-3072': {'keygen': 150000, 'encrypt': 150, 'decrypt': 15000},
        'ECDSA-P256': {'keygen': 200, 'sign': 300, 'verify': 500},
        'ECDSA-P384': {'keygen': 400, 'sign': 600, 'verify': 1000},
    }
    
    times = base_times.get(algorithm, {'keygen': 100, 'op1': 100, 'op2': 100})
    
    # Add random variation
    result = {
        'algorithm': algorithm,
        'timestamp': datetime.now().isoformat(),
        'iterations': iterations,
    }
    
    for op, base_time in times.items():
        result[f'{op}_median_us'] = base_time * random.uniform(0.9, 1.1)
        result[f'{op}_mean_us'] = base_time * random.uniform(0.95, 1.15)
        result[f'{op}_std_us'] = base_time * random.uniform(0.05, 0.15)
    
    return result


@socketio.on('connect')
def handle_connect():
    """Handle client connection."""
    emit('status', benchmark_state)
    print('Client connected')


@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection."""
    print('Client disconnected')


def create_dashboard_html():
    """Create HTML template for dashboard."""
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PQC Benchmark Dashboard</title>
    <script src="https://cdn.socket.io/4.5.4/socket.io.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        .header p {
            font-size: 1.1em;
            opacity: 0.9;
        }
        .controls {
            padding: 30px;
            background: #f8f9fa;
            border-bottom: 2px solid #e9ecef;
            display: flex;
            gap: 20px;
            align-items: center;
            flex-wrap: wrap;
        }
        .btn {
            padding: 12px 30px;
            border: none;
            border-radius: 8px;
            font-size: 1em;
            cursor: pointer;
            transition: all 0.3s;
            font-weight: 600;
        }
        .btn-primary {
            background: #667eea;
            color: white;
        }
        .btn-primary:hover {
            background: #5568d3;
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }
        .btn-danger {
            background: #dc3545;
            color: white;
        }
        .btn-danger:hover {
            background: #c82333;
        }
        .btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        .status {
            padding: 30px;
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
        }
        .stat-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }
        .stat-card h3 {
            font-size: 0.9em;
            opacity: 0.9;
            margin-bottom: 10px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .stat-card .value {
            font-size: 2em;
            font-weight: bold;
        }
        .progress-container {
            padding: 30px;
        }
        .progress-bar {
            width: 100%;
            height: 30px;
            background: #e9ecef;
            border-radius: 15px;
            overflow: hidden;
            position: relative;
        }
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            transition: width 0.3s;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
        }
        .results {
            padding: 30px;
        }
        .chart-container {
            position: relative;
            height: 400px;
            margin-top: 20px;
        }
        .results-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        .results-table th,
        .results-table td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #e9ecef;
        }
        .results-table th {
            background: #f8f9fa;
            font-weight: 600;
            color: #667eea;
        }
        .results-table tr:hover {
            background: #f8f9fa;
        }
        .status-indicator {
            display: inline-block;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            margin-right: 8px;
        }
        .status-running { background: #28a745; animation: pulse 1.5s infinite; }
        .status-idle { background: #6c757d; }
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔐 PQC Benchmark Dashboard</h1>
            <p>Real-time Performance Monitoring for Post-Quantum Cryptography</p>
        </div>
        
        <div class="controls">
            <button id="startBtn" class="btn btn-primary" onclick="startBenchmark()">
                ▶️ Start Benchmark
            </button>
            <button id="stopBtn" class="btn btn-danger" onclick="stopBenchmark()" disabled>
                ⏹️ Stop
            </button>
            <label>
                Iterations:
                <input type="number" id="iterations" value="1000" min="100" max="10000" step="100"
                       style="padding: 10px; border-radius: 5px; border: 1px solid #ddd; margin-left: 10px;">
            </label>
        </div>
        
        <div class="status">
            <div class="stat-card">
                <h3>Status</h3>
                <div class="value">
                    <span class="status-indicator status-idle" id="statusIndicator"></span>
                    <span id="statusText">Idle</span>
                </div>
            </div>
            <div class="stat-card">
                <h3>Current Algorithm</h3>
                <div class="value" id="currentAlgorithm">-</div>
            </div>
            <div class="stat-card">
                <h3>Progress</h3>
                <div class="value" id="progressText">0%</div>
            </div>
            <div class="stat-card">
                <h3>Results</h3>
                <div class="value" id="resultsCount">0</div>
            </div>
        </div>
        
        <div class="progress-container">
            <div class="progress-bar">
                <div class="progress-fill" id="progressBar" style="width: 0%">0%</div>
            </div>
        </div>
        
        <div class="results">
            <h2>📊 Live Results</h2>
            <div class="chart-container">
                <canvas id="resultsChart"></canvas>
            </div>
            <table class="results-table" id="resultsTable">
                <thead>
                    <tr>
                        <th>Algorithm</th>
                        <th>KeyGen (μs)</th>
                        <th>Operation 1 (μs)</th>
                        <th>Operation 2 (μs)</th>
                        <th>Time</th>
                    </tr>
                </thead>
                <tbody id="resultsBody">
                </tbody>
            </table>
        </div>
    </div>
    
    <script>
        const socket = io();
        let chart = null;
        const results = [];
        
        // Initialize chart
        const ctx = document.getElementById('resultsChart').getContext('2d');
        chart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: [],
                datasets: [{
                    label: 'KeyGen (μs)',
                    data: [],
                    backgroundColor: 'rgba(102, 126, 234, 0.8)'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        title: { display: true, text: 'Time (μs)' }
                    }
                }
            }
        });
        
        // Socket event handlers
        socket.on('progress', (data) => {
            document.getElementById('currentAlgorithm').textContent = data.algorithm;
            document.getElementById('progressText').textContent = data.progress + '%';
            document.getElementById('progressBar').style.width = data.progress + '%';
            document.getElementById('progressBar').textContent = data.progress + '%';
        });
        
        socket.on('result', (data) => {
            results.push(data);
            document.getElementById('resultsCount').textContent = results.length;
            
            // Update chart
            chart.data.labels.push(data.algorithm);
            chart.data.datasets[0].data.push(data.keygen_median_us || 0);
            chart.update();
            
            // Update table
            const tbody = document.getElementById('resultsBody');
            const row = tbody.insertRow(0);
            row.innerHTML = `
                <td><strong>${data.algorithm}</strong></td>
                <td>${(data.keygen_median_us || 0).toFixed(2)}</td>
                <td>${(data.encap_median_us || data.sign_median_us || 0).toFixed(2)}</td>
                <td>${(data.decap_median_us || data.verify_median_us || 0).toFixed(2)}</td>
                <td>${new Date(data.timestamp).toLocaleTimeString()}</td>
            `;
        });
        
        socket.on('complete', (data) => {
            document.getElementById('statusText').textContent = 'Complete';
            document.getElementById('statusIndicator').className = 'status-indicator status-idle';
            document.getElementById('startBtn').disabled = false;
            document.getElementById('stopBtn').disabled = true;
            alert(`Benchmark complete! ${data.total_results} algorithms tested in ${data.duration.toFixed(1)}s`);
        });
        
        function startBenchmark() {
            const iterations = document.getElementById('iterations').value;
            
            fetch('/api/start', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ iterations: parseInt(iterations), algorithms: ['all'] })
            })
            .then(res => res.json())
            .then(data => {
                document.getElementById('statusText').textContent = 'Running';
                document.getElementById('statusIndicator').className = 'status-indicator status-running';
                document.getElementById('startBtn').disabled = true;
                document.getElementById('stopBtn').disabled = false;
            });
        }
        
        function stopBenchmark() {
            fetch('/api/stop', { method: 'POST' })
            .then(res => res.json())
            .then(data => {
                document.getElementById('statusText').textContent = 'Stopped';
                document.getElementById('statusIndicator').className = 'status-indicator status-idle';
                document.getElementById('startBtn').disabled = false;
                document.getElementById('stopBtn').disabled = true;
            });
        }
    </script>
</body>
</html>"""
    
    # Create templates directory
    templates_dir = Path(__file__).parent / 'templates'
    templates_dir.mkdir(exist_ok=True)
    
    with open(templates_dir / 'dashboard.html', 'w', encoding='utf-8') as f:
        f.write(html_content)


def start_dashboard(host='0.0.0.0', port=5000, debug=False):
    """Start the dashboard server."""
    create_dashboard_html()
    print(f"\n{'='*60}")
    print(f"🚀 PQC Benchmark Dashboard Starting")
    print(f"{'='*60}")
    print(f"📡 Server: http://{host}:{port}")
    print(f"🌐 Access from browser: http://localhost:{port}")
    print(f"{'='*60}\n")
    
    socketio.run(app, host=host, port=port, debug=debug, allow_unsafe_werkzeug=True)


if __name__ == '__main__':
    start_dashboard(debug=True)
