"""
Web Dashboard for Provider Validation System
Real-time monitoring and reporting interface
"""

from flask import Flask, render_template_string, jsonify, request
import json
import os
from datetime import datetime
from main import ProviderValidationApp
from data_generator import ScenarioGenerator


app = Flask(__name__)
validation_app = ProviderValidationApp()


# HTML Template
DASHBOARD_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Provider Validation Dashboard</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        
        .header {
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            margin-bottom: 30px;
        }
        
        .header h1 {
            color: #2d3748;
            font-size: 32px;
            margin-bottom: 10px;
        }
        
        .header p {
            color: #718096;
            font-size: 16px;
        }
        
        .controls {
            background: white;
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            margin-bottom: 30px;
        }
        
        .controls h2 {
            color: #2d3748;
            margin-bottom: 20px;
            font-size: 20px;
        }
        
        .button-group {
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
        }
        
        .btn {
            padding: 12px 24px;
            border: none;
            border-radius: 8px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
            color: white;
        }
        
        .btn-primary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        
        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }
        
        .btn-secondary {
            background: #48bb78;
        }
        
        .btn-secondary:hover {
            background: #38a169;
        }
        
        .btn-tertiary {
            background: #ed8936;
        }
        
        .btn-tertiary:hover {
            background: #dd6b20;
        }
        
        .btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        
        .metrics-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .metric-card {
            background: white;
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        
        .metric-label {
            color: #718096;
            font-size: 14px;
            font-weight: 500;
            margin-bottom: 10px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .metric-value {
            color: #2d3748;
            font-size: 36px;
            font-weight: 700;
        }
        
        .metric-subtitle {
            color: #a0aec0;
            font-size: 13px;
            margin-top: 5px;
        }
        
        .results-panel {
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        
        .results-panel h2 {
            color: #2d3748;
            margin-bottom: 20px;
            font-size: 22px;
        }
        
        .status-message {
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 20px;
            font-size: 14px;
        }
        
        .status-info {
            background: #bee3f8;
            color: #2c5282;
            border-left: 4px solid #3182ce;
        }
        
        .status-success {
            background: #c6f6d5;
            color: #22543d;
            border-left: 4px solid #38a169;
        }
        
        .status-warning {
            background: #feebc8;
            color: #744210;
            border-left: 4px solid #ed8936;
        }
        
        .priority-list {
            margin-top: 20px;
        }
        
        .priority-item {
            padding: 15px;
            border-left: 4px solid #e53e3e;
            background: #fff5f5;
            margin-bottom: 10px;
            border-radius: 4px;
        }
        
        .priority-item h4 {
            color: #742a2a;
            margin-bottom: 5px;
        }
        
        .priority-item p {
            color: #9b2c2c;
            font-size: 13px;
        }
        
        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 20px auto;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        .hidden {
            display: none;
        }
        
        pre {
            background: #1a202c;
            color: #e2e8f0;
            padding: 20px;
            border-radius: 8px;
            overflow-x: auto;
            font-size: 13px;
            line-height: 1.6;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏥 Provider Validation Dashboard</h1>
            <p>Automated Healthcare Provider Directory Management System</p>
        </div>
        
        <div class="controls">
            <h2>Run Validation Flows</h2>
            <div class="button-group">
                <button class="btn btn-primary" onclick="runFlow(1)">
                    Flow 1: Contact Validation (200 providers)
                </button>
                <button class="btn btn-secondary" onclick="runFlow(2)">
                    Flow 2: Credential Verification (25 providers)
                </button>
                <button class="btn btn-tertiary" onclick="runFlow(3)">
                    Flow 3: Quality Assessment (500 providers)
                </button>
            </div>
        </div>
        
        <div id="metrics" class="metrics-grid hidden">
            <div class="metric-card">
                <div class="metric-label">Total Providers</div>
                <div class="metric-value" id="totalProviders">--</div>
                <div class="metric-subtitle">Processed</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Success Rate</div>
                <div class="metric-value" id="successRate">--</div>
                <div class="metric-subtitle">Verification accuracy</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Processing Time</div>
                <div class="metric-value" id="processingTime">--</div>
                <div class="metric-subtitle">Seconds</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Needs Review</div>
                <div class="metric-value" id="needsReview">--</div>
                <div class="metric-subtitle">Providers</div>
            </div>
        </div>
        
        <div class="results-panel">
            <h2>Validation Results</h2>
            <div id="status" class="status-message status-info">
                Ready to run validation. Select a flow above to begin.
            </div>
            <div id="loading" class="spinner hidden"></div>
            <div id="results"></div>
        </div>
    </div>
    
    <script>
        function runFlow(flowNumber) {
            // Show loading
            document.getElementById('loading').classList.remove('hidden');
            document.getElementById('status').className = 'status-message status-info';
            document.getElementById('status').textContent = `Running Flow ${flowNumber}... This may take a few moments.`;
            document.getElementById('results').innerHTML = '';
            document.getElementById('metrics').classList.add('hidden');
            
            // Disable buttons
            const buttons = document.querySelectorAll('.btn');
            buttons.forEach(btn => btn.disabled = true);
            
            // Make API call
            fetch(`/api/run-flow/${flowNumber}`, {
                method: 'POST'
            })
            .then(response => response.json())
            .then(data => {
                // Hide loading
                document.getElementById('loading').classList.add('hidden');
                
                // Re-enable buttons
                buttons.forEach(btn => btn.disabled = false);
                
                if (data.error) {
                    document.getElementById('status').className = 'status-message status-warning';
                    document.getElementById('status').textContent = 'Error: ' + data.error;
                    return;
                }
                
                // Show success status
                document.getElementById('status').className = 'status-message status-success';
                document.getElementById('status').textContent = `Flow ${flowNumber} completed successfully!`;
                
                // Update metrics
                updateMetrics(data.report);
                
                // Show results
                displayResults(data.report);
            })
            .catch(error => {
                document.getElementById('loading').classList.add('hidden');
                buttons.forEach(btn => btn.disabled = false);
                document.getElementById('status').className = 'status-message status-warning';
                document.getElementById('status').textContent = 'Error: ' + error.message;
            });
        }
        
        function updateMetrics(report) {
            document.getElementById('metrics').classList.remove('hidden');
            
            const summary = report.summary || {};
            const processing = report.processing_time || {};
            
            document.getElementById('totalProviders').textContent = summary.total_providers || 0;
            document.getElementById('successRate').textContent = (summary.success_rate || 0).toFixed(1) + '%';
            document.getElementById('processingTime').textContent = (processing.total_seconds || 0).toFixed(1);
            document.getElementById('needsReview').textContent = (summary.needs_review || 0) + (summary.failed || 0);
        }
        
        function displayResults(report) {
            const resultsDiv = document.getElementById('results');
            
            // Show priority reviews
            const priorities = report.prioritized_reviews || [];
            if (priorities.length > 0) {
                let html = '<div class="priority-list"><h3 style="margin-bottom: 15px; color: #2d3748;">Top Priority Reviews:</h3>';
                
                priorities.slice(0, 10).forEach((item, index) => {
                    html += `
                        <div class="priority-item">
                            <h4>${index + 1}. ${item.name}</h4>
                            <p>Priority Score: ${(item.priority_score || 0).toFixed(2)} | 
                               Confidence: ${((item.confidence || 0) * 100).toFixed(1)}% | 
                               Recommendation: ${item.recommendation}</p>
                        </div>
                    `;
                });
                
                html += '</div>';
                resultsDiv.innerHTML = html;
            }
            
            // Show detailed JSON
            resultsDiv.innerHTML += '<h3 style="margin-top: 30px; margin-bottom: 15px; color: #2d3748;">Full Report (JSON):</h3>';
            resultsDiv.innerHTML += '<pre>' + JSON.stringify(report, null, 2) + '</pre>';
        }
    </script>
</body>
</html>
"""


@app.route('/')
def index():
    """Main dashboard page"""
    return render_template_string(DASHBOARD_TEMPLATE)


@app.route('/api/run-flow/<int:flow_number>', methods=['POST'])
def run_flow(flow_number):
    """API endpoint to run validation flow"""
    try:
        if flow_number == 1:
            report = validation_app.run_demo_flow_1()
        elif flow_number == 2:
            report = validation_app.run_demo_flow_2()
        elif flow_number == 3:
            report = validation_app.run_demo_flow_3()
        else:
            return jsonify({'error': 'Invalid flow number'}), 400
        
        return jsonify({
            'success': True,
            'report': report
        })
    
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500


@app.route('/api/reports')
def list_reports():
    """List all generated reports"""
    reports_dir = 'reports'
    
    if not os.path.exists(reports_dir):
        return jsonify({'reports': []})
    
    reports = []
    for filename in os.listdir(reports_dir):
        if filename.endswith('.json'):
            filepath = os.path.join(reports_dir, filename)
            reports.append({
                'filename': filename,
                'timestamp': os.path.getmtime(filepath),
                'size': os.path.getsize(filepath)
            })
    
    # Sort by timestamp (newest first)
    reports.sort(key=lambda x: x['timestamp'], reverse=True)
    
    return jsonify({'reports': reports})


@app.route('/api/report/<filename>')
def get_report(filename):
    """Get specific report"""
    filepath = os.path.join('reports', filename)
    
    if not os.path.exists(filepath):
        return jsonify({'error': 'Report not found'}), 404
    
    with open(filepath, 'r') as f:
        report = json.load(f)
    
    return jsonify(report)


if __name__ == '__main__':
    print("\n" + "="*80)
    print("🏥 Provider Validation Dashboard")
    print("="*80)
    print("\n🌐 Dashboard URL: http://localhost:5000")
    print("\n📊 Features:")
    print("  • Run validation flows with one click")
    print("  • Real-time metrics and results")
    print("  • Priority review lists")
    print("  • Full JSON report viewing")
    print("\nPress Ctrl+C to stop the server\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)