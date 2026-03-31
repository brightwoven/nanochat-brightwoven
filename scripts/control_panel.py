#!/usr/bin/env python3
"""
Control Panel: Simple homepage to start/stop exploration server

This is a lightweight server that runs on port 8000 (or configurable)
and provides a simple interface to start/stop the exploration server.

Usage:
    python -m scripts.control_panel
    python -m scripts.control_panel --port 8000
"""

from __future__ import annotations

import argparse
import subprocess
import os
import time
import urllib.request
import urllib.error
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

parser = argparse.ArgumentParser(description='Control Panel for Exploration Server')
parser.add_argument('-p', '--port', type=int, default=8000, help='Port to run control panel on (default: 8000)')
parser.add_argument('--host', type=str, default='127.0.0.1', help='Host to bind to (default: 127.0.0.1)')
args = parser.parse_args()

app = FastAPI(title="Exploration Server Control Panel")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

EXPLORATION_PORT = 8001
EXPLORATION_SCRIPT_DIR = Path(__file__).parent
START_SCRIPT = EXPLORATION_SCRIPT_DIR / "start_exploration.sh"
STOP_SCRIPT = EXPLORATION_SCRIPT_DIR / "stop_exploration.sh"
PID_FILE = "/tmp/exploration_server.pid"


def is_exploration_server_running() -> bool:
    """Check if exploration server is running."""
    # Check PID file
    if os.path.exists(PID_FILE):
        try:
            with open(PID_FILE, 'r') as f:
                pid = int(f.read().strip())
            # Check if process exists
            try:
                os.kill(pid, 0)  # Signal 0 just checks if process exists
                # Also check if it's actually the exploration server
                result = subprocess.run(
                    ["pgrep", "-f", "exploration_server"],
                    capture_output=True,
                    text=True
                )
                if str(pid) in result.stdout:
                    return True
            except (OSError, ProcessLookupError):
                # Process doesn't exist, clean up PID file
                os.remove(PID_FILE)
                return False
        except (ValueError, FileNotFoundError):
            pass
    
    # Fallback: check by process name
    result = subprocess.run(
        ["pgrep", "-f", "exploration_server"],
        capture_output=True,
        text=True
    )
    return result.returncode == 0 and result.stdout.strip() != ""


def check_exploration_server_health() -> bool:
    """Check if exploration server is responding to health checks."""
    try:
        req = urllib.request.Request(f"http://localhost:{EXPLORATION_PORT}/health")
        with urllib.request.urlopen(req, timeout=2) as response:
            return response.status == 200
    except (urllib.error.URLError, OSError, TimeoutError):
        return False


@app.get("/", response_class=HTMLResponse)
async def homepage():
    """Homepage with start/stop controls."""
    server_running = is_exploration_server_running()
    server_healthy = check_exploration_server_health() if server_running else False
    
    status_text = "Running" if (server_running and server_healthy) else "Stopped"
    status_class = "status-running" if (server_running and server_healthy) else "status-stopped"
    
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Exploration Server Control Panel</title>
    <style>
        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}
        
        body {{
            font-family: 'Inter Tight', -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif;
            background: linear-gradient(135deg, #0a0a0a 0%, #141414 100%);
            color: #e5e5e5;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 2rem;
        }}
        
        .container {{
            background: #1a1a1a;
            border: 1px solid #2a2a2a;
            border-radius: 1rem;
            padding: 3rem;
            max-width: 600px;
            width: 100%;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        }}
        
        .logo {{
            text-align: center;
            margin-bottom: 2rem;
        }}
        
        .logo h1 {{
            font-size: 2rem;
            font-weight: 500;
            letter-spacing: -0.02em;
            margin-bottom: 0.5rem;
        }}
        
        .logo p {{
            color: #a0a0a0;
            font-size: 0.9rem;
        }}
        
        .status {{
            text-align: center;
            margin-bottom: 2rem;
            padding: 1rem;
            background: #141414;
            border-radius: 0.5rem;
            border: 1px solid #2a2a2a;
        }}
        
        .status-indicator {{
            display: inline-block;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            margin-right: 0.5rem;
            animation: pulse 2s infinite;
        }}
        
        .status-indicator.running {{
            background-color: #00ff88;
        }}
        
        .status-indicator.stopped {{
            background-color: #6b6b6b;
            animation: none;
        }}
        
        @keyframes pulse {{
            0%, 100% {{ opacity: 1; }}
            50% {{ opacity: 0.5; }}
        }}
        
        .status-text {{
            font-size: 1.1rem;
            font-weight: 500;
        }}
        
        .status.running .status-text {{
            color: #00ff88;
        }}
        
        .status.stopped .status-text {{
            color: #6b6b6b;
        }}
        
        .actions {{
            display: flex;
            gap: 1rem;
            margin-bottom: 2rem;
        }}
        
        button {{
            flex: 1;
            padding: 1rem 2rem;
            font-size: 1rem;
            font-weight: 500;
            border: none;
            border-radius: 0.5rem;
            cursor: pointer;
            transition: all 0.2s;
            font-family: inherit;
        }}
        
        .btn-start {{
            background: #00d4ff;
            color: #0a0a0a;
        }}
        
        .btn-start:hover:not(:disabled) {{
            background: #00b8e6;
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0, 212, 255, 0.3);
        }}
        
        .btn-stop {{
            background: #ff4444;
            color: white;
        }}
        
        .btn-stop:hover:not(:disabled) {{
            background: #cc3333;
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(255, 68, 68, 0.3);
        }}
        
        .btn-open {{
            background: #00ff88;
            color: #0a0a0a;
        }}
        
        .btn-open:hover:not(:disabled) {{
            background: #00cc6a;
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0, 255, 136, 0.3);
        }}
        
        button:disabled {{
            opacity: 0.5;
            cursor: not-allowed;
        }}
        
        .info {{
            background: #141414;
            border: 1px solid #2a2a2a;
            border-radius: 0.5rem;
            padding: 1rem;
            font-size: 0.9rem;
            color: #a0a0a0;
        }}
        
        .info h3 {{
            color: #e5e5e5;
            margin-bottom: 0.5rem;
            font-size: 1rem;
        }}
        
        .info ul {{
            list-style: none;
            padding-left: 0;
        }}
        
        .info li {{
            margin-bottom: 0.25rem;
        }}
        
        .info code {{
            background: #0a0a0a;
            padding: 0.2rem 0.4rem;
            border-radius: 0.25rem;
            font-size: 0.85em;
            color: #00d4ff;
        }}
        
        .loading {{
            display: none;
            text-align: center;
            color: #00d4ff;
            margin-top: 1rem;
        }}
        
        .loading.show {{
            display: block;
        }}
        
        .message {{
            margin-top: 1rem;
            padding: 0.75rem;
            border-radius: 0.5rem;
            display: none;
        }}
        
        .message.show {{
            display: block;
        }}
        
        .message.success {{
            background: rgba(0, 255, 136, 0.1);
            border: 1px solid #00ff88;
            color: #00ff88;
        }}
        
        .message.error {{
            background: rgba(255, 68, 68, 0.1);
            border: 1px solid #ff4444;
            color: #ff4444;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="logo">
            <h1>nanoChat Exploration</h1>
            <p>Control Panel</p>
        </div>
        
        <div class="status {status_class}">
            <span class="status-indicator {'running' if (server_running and server_healthy) else 'stopped'}"></span>
            <span class="status-text">Server Status: {status_text}</span>
        </div>
        
        <div class="actions">
            <button class="btn-start" id="btnStart" onclick="startServer()" {'disabled' if (server_running and server_healthy) else ''}>
                Start Server
            </button>
            <button class="btn-stop" id="btnStop" onclick="stopServer()" {'disabled' if not server_running else ''}>
                Stop Server
            </button>
            <button class="btn-open" id="btnOpen" onclick="openExploration()" {'disabled' if not (server_running and server_healthy) else ''}>
                Open Exploration
            </button>
        </div>
        
        <div class="loading" id="loading">Starting server...</div>
        <div class="message" id="message"></div>
        
        <div class="info">
            <h3>About</h3>
            <ul>
                <li>Exploration server runs on port <code>{EXPLORATION_PORT}</code></li>
                <li>Control panel runs on port <code>{args.port}</code></li>
                <li>Server runs entirely offline (no internet required)</li>
                <li>Logs: <code>/tmp/exploration_server.log</code></li>
            </ul>
        </div>
    </div>
    
    <script>
        let checkingStatus = false;
        
        async function checkStatus() {{
            if (checkingStatus) return;
            checkingStatus = true;
            
            try {{
                const response = await fetch('/api/status');
                const data = await response.json();
                
                const statusEl = document.querySelector('.status');
                const statusText = document.querySelector('.status-text');
                const statusIndicator = document.querySelector('.status-indicator');
                const btnStart = document.getElementById('btnStart');
                const btnStop = document.getElementById('btnStop');
                const btnOpen = document.getElementById('btnOpen');
                
                if (data.running && data.healthy) {{
                    statusEl.className = 'status status-running';
                    statusIndicator.className = 'status-indicator running';
                    statusText.textContent = 'Server Status: Running';
                    btnStart.disabled = true;
                    btnStop.disabled = false;
                    btnOpen.disabled = false;
                }} else {{
                    statusEl.className = 'status status-stopped';
                    statusIndicator.className = 'status-indicator stopped';
                    statusText.textContent = 'Server Status: Stopped';
                    btnStart.disabled = false;
                    btnStop.disabled = true;
                    btnOpen.disabled = true;
                }}
            }} catch (error) {{
                console.error('Error checking status:', error);
            }} finally {{
                checkingStatus = false;
            }}
        }}
        
        async function startServer() {{
            const loading = document.getElementById('loading');
            const message = document.getElementById('message');
            const btnStart = document.getElementById('btnStart');
            
            btnStart.disabled = true;
            loading.classList.add('show');
            message.classList.remove('show');
            
            try {{
                const response = await fetch('/api/start', {{ method: 'POST' }});
                const data = await response.json();
                
                if (data.success) {{
                    message.className = 'message success show';
                    message.textContent = 'Server starting... This may take a few seconds.';
                    
                    // Poll for status
                    let attempts = 0;
                    const maxAttempts = 30; // 30 seconds
                    const pollInterval = setInterval(async () => {{
                        attempts++;
                        await checkStatus();
                        
                        const statusResponse = await fetch('/api/status');
                        const statusData = await statusResponse.json();
                        
                        if (statusData.running && statusData.healthy) {{
                            clearInterval(pollInterval);
                            loading.classList.remove('show');
                            message.className = 'message success show';
                            message.textContent = 'Server started successfully!';
                            setTimeout(() => {{
                                message.classList.remove('show');
                            }}, 3000);
                        }} else if (attempts >= maxAttempts) {{
                            clearInterval(pollInterval);
                            loading.classList.remove('show');
                            message.className = 'message error show';
                            message.textContent = 'Server may still be starting. Check logs: tail -f /tmp/exploration_server.log';
                        }}
                    }}, 1000);
                }} else {{
                    loading.classList.remove('show');
                    message.className = 'message error show';
                    message.textContent = data.message || 'Failed to start server';
                }}
            }} catch (error) {{
                loading.classList.remove('show');
                message.className = 'message error show';
                message.textContent = 'Error: ' + error.message;
                btnStart.disabled = false;
            }}
        }}
        
        async function stopServer() {{
            const loading = document.getElementById('loading');
            const message = document.getElementById('message');
            const btnStop = document.getElementById('btnStop');
            
            btnStop.disabled = true;
            loading.classList.add('show');
            loading.textContent = 'Stopping server...';
            message.classList.remove('show');
            
            try {{
                const response = await fetch('/api/stop', {{ method: 'POST' }});
                const data = await response.json();
                
                loading.classList.remove('show');
                
                if (data.success) {{
                    message.className = 'message success show';
                    message.textContent = 'Server stopped successfully';
                    setTimeout(() => {{
                        message.classList.remove('show');
                        checkStatus();
                    }}, 2000);
                }} else {{
                    message.className = 'message error show';
                    message.textContent = data.message || 'Failed to stop server';
                }}
            }} catch (error) {{
                loading.classList.remove('show');
                message.className = 'message error show';
                message.textContent = 'Error: ' + error.message;
                btnStop.disabled = false;
            }}
        }}
        
        function openExploration() {{
            window.open(`http://localhost:{EXPLORATION_PORT}`, '_blank');
        }}
        
        // Check status on load and periodically
        checkStatus();
        setInterval(checkStatus, 5000); // Check every 5 seconds
    </script>
</body>
</html>"""
    return HTMLResponse(content=html)


@app.get("/api/status")
async def get_status():
    """Get exploration server status."""
    running = is_exploration_server_running()
    healthy = check_exploration_server_health() if running else False
    
    return JSONResponse({
        "running": running,
        "healthy": healthy,
        "port": EXPLORATION_PORT
    })


@app.post("/api/start")
async def start_exploration_server():
    """Start the exploration server."""
    if is_exploration_server_running():
        return JSONResponse({
            "success": False,
            "message": "Exploration server is already running"
        })
    
    if not START_SCRIPT.exists():
        raise HTTPException(
            status_code=500,
            detail="Start script not found"
        )
    
    try:
        # Get project directory
        project_dir = START_SCRIPT.parent.parent
        
        # Start server in background
        process = subprocess.Popen(
            ["bash", str(START_SCRIPT)],
            cwd=str(project_dir),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Don't wait - it runs in background
        # Give it a moment to start
        time.sleep(1)
        
        return JSONResponse({
            "success": True,
            "message": "Server start command executed",
            "pid": process.pid
        })
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to start server: {str(e)}"
        )


@app.post("/api/stop")
async def stop_exploration_server():
    """Stop the exploration server."""
    if not is_exploration_server_running():
        return JSONResponse({
            "success": False,
            "message": "Exploration server is not running"
        })
    
    if not STOP_SCRIPT.exists():
        raise HTTPException(
            status_code=500,
            detail="Stop script not found"
        )
    
    try:
        # Get project directory
        project_dir = STOP_SCRIPT.parent.parent
        
        # Stop server
        process = subprocess.Popen(
            ["bash", str(STOP_SCRIPT)],
            cwd=str(project_dir),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Wait for stop to complete
        stdout, stderr = process.communicate()
        
        # Check if stopped
        time.sleep(2)
        if not is_exploration_server_running():
            return JSONResponse({
                "success": True,
                "message": "Server stopped successfully"
            })
        else:
            return JSONResponse({
                "success": False,
                "message": "Server may still be stopping. Check logs."
            })
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to stop server: {str(e)}"
        )


if __name__ == "__main__":
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")

