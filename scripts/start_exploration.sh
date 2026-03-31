#!/bin/bash
# Start Exploration Server
# Usage: ./scripts/start_exploration.sh [port] [model-tag] [step] [cpu-offload] [device-type]
#   or:  ./scripts/start_exploration.sh --help

set -e

# Help message
if [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
    cat << EOF
Start Exploration Server

Usage:
    ./scripts/start_exploration.sh [port] [model-tag] [step] [cpu-offload] [device-type]

Arguments:
    port        Port to run server on (default: 8001)
    model-tag   Model tag to load (default: d12)
    step        Specific training step to load (optional)
    cpu-offload Enable CPU offloading: true/false (default: false)
    device-type Force device: cpu | (empty = autodetect). Use "cpu" to leave GPU free for training.

Examples:
    ./scripts/start_exploration.sh
    ./scripts/start_exploration.sh 8001 d12
    ./scripts/start_exploration.sh 8001 d12 88000
    ./scripts/start_exploration.sh 8001 d12 88000 false cpu   # CPU only - GPU free for training

The server will:
- Run entirely offline (no internet required)
- Save PID to /tmp/exploration_server.pid
- Log to /tmp/exploration_server.log
- Be accessible at http://localhost:\$PORT

To stop: ./scripts/stop_exploration.sh
EOF
    exit 0
fi

PORT=${1:-8001}
MODEL_TAG=${2:-d12}
STEP=${3:-}
CPU_OFFLOAD=${4:-false}
DEVICE_TYPE=${5:-}
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_DIR"

# Activate virtual environment
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found. Please run: python -m venv .venv"
    exit 1
fi

source .venv/bin/activate

# Check if server is already running
if pgrep -f "exploration_server" > /dev/null; then
    echo "⚠️  Exploration server is already running!"
    echo "   Stop it first with: ./scripts/stop_exploration.sh"
    exit 1
fi

# Start server in background
echo "🚀 Starting exploration server..."
echo "   Port: $PORT"
echo "   Model: $MODEL_TAG"
if [ -n "$STEP" ]; then
    echo "   Step: $STEP"
fi
if [ "$CPU_OFFLOAD" = "true" ] || [ "$CPU_OFFLOAD" = "1" ]; then
    echo "   CPU Offloading: Enabled (model on CPU, moves to GPU when active)"
else
    echo "   CPU Offloading: Disabled (model on GPU)"
fi
if [ -n "$DEVICE_TYPE" ]; then
    echo "   Device type: $DEVICE_TYPE (GPU left free for training)"
fi
echo "   Log: /tmp/exploration_server.log"
echo "   PID file: /tmp/exploration_server.pid"

STEP_ARG=""
if [ -n "$STEP" ]; then
    STEP_ARG="--step $STEP"
fi

CPU_OFFLOAD_ARG=""
if [ "$CPU_OFFLOAD" = "true" ] || [ "$CPU_OFFLOAD" = "1" ]; then
    CPU_OFFLOAD_ARG="--cpu-offload"
fi

DEVICE_TYPE_ARG=""
if [ -n "$DEVICE_TYPE" ]; then
    DEVICE_TYPE_ARG="--device-type $DEVICE_TYPE"
fi

# Start server (WANDB_MODE=disabled for offline use - no telemetry)
# TORCHINDUCTOR_DISABLE=1 avoids PermissionError in torch inductor compile_worker subprocess in some environments
export WANDB_MODE=disabled
export TORCHINDUCTOR_DISABLE=1
nohup python -m scripts.exploration_server \
    --port "$PORT" \
    --host 0.0.0.0 \
    --source base \
    --model-tag "$MODEL_TAG" \
    $STEP_ARG \
    $CPU_OFFLOAD_ARG \
    $DEVICE_TYPE_ARG \
    > /tmp/exploration_server.log 2>&1 &

SERVER_PID=$!
echo "$SERVER_PID" > /tmp/exploration_server.pid
echo "   PID: $SERVER_PID"

# Wait a moment for server to start
sleep 3

# Check if server started successfully
if curl -s --connect-timeout 5 http://127.0.0.1:$PORT/health > /dev/null 2>&1; then
    echo "✅ Server is running!"
    echo "   Local:  http://127.0.0.1:$PORT  (or http://localhost:$PORT)"
    # Show LAN URL so other devices can connect (bound to 0.0.0.0)
    LAN_IP=$(hostname -I 2>/dev/null | awk '{print $1}' || true)
    if [ -n "$LAN_IP" ]; then
        echo "   LAN:    http://${LAN_IP}:$PORT  (from other devices; open port $PORT in firewall if needed)"
    fi
    echo ""
    echo "Commands:"
    echo "   Stop:     ./scripts/stop_exploration.sh"
    echo "   Logs:    tail -f /tmp/exploration_server.log"
    echo "   Status:  curl http://127.0.0.1:$PORT/health"
else
    echo "⚠️  Server may still be starting (model load can take 30–60s)..."
    echo "   Check logs: tail -f /tmp/exploration_server.log"
    echo "   Then: curl http://127.0.0.1:$PORT/health"
fi

