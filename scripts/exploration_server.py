#!/usr/bin/env python3
"""
Exploration Server: Interactive training + chat interface

This server provides:
- Real-time training monitoring
- Chat interface during training
- Understanding module insights
- Feature visualization (heatmaps, node maps)
- Feature exploration

Launch:
    python -m scripts.exploration_server

Endpoints:
    GET  /                    - Exploration UI
    POST /chat/completions    - Chat API (streaming)
    GET  /exploration/status  - Training status + understanding insights
    GET  /exploration/feature/<id> - Feature details
    GET  /exploration/node-map - Node map data
    GET  /health              - Health check
"""

from __future__ import annotations

import argparse
import json
import os

# Disable inductor before torch import to avoid PermissionError in compile_worker subprocess (e.g. in containers/restricted envs)
os.environ.setdefault("TORCHINDUCTOR_DISABLE", "1")

import torch
import asyncio
import logging
import random
import threading
import time
import math
import subprocess
import signal
import psutil
from pathlib import Path
from contextlib import asynccontextmanager, nullcontext
from typing import List, Optional, Dict, Any, AsyncGenerator, Tuple
from dataclasses import dataclass, asdict, field
from collections import defaultdict
from datetime import datetime

from fastapi import FastAPI, HTTPException, Query, UploadFile, File, Header, Depends, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from fastapi.responses import StreamingResponse, HTMLResponse, FileResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from queue import Queue
from typing import Optional

from nanochat.common import compute_init, autodetect_device_type, get_base_dir, get_memory_constellation_path as get_shared_memory_path, get_training_state_path
from nanochat.shimmer_state import merge_shimmer_into_resonance, update_training_state_file_shimmer
from nanochat.checkpoint_manager import load_model
from nanochat.engine import Engine
from nanochat.understanding import UnderstandingMonitor
from nanochat.tokenizer import get_tokenizer
from nanochat.sae import load_sae, normalize_activations
from nanochat.feature_analysis import analyze_feature_from_activations
from nanochat.training_auth import get_or_create_training_secret, verify_training_secret

# Abuse prevention limits
MAX_MESSAGES_PER_REQUEST = 500
MAX_MESSAGE_LENGTH = 8000
MAX_TOTAL_CONVERSATION_LENGTH = 32000
MIN_TEMPERATURE = 0.0
MAX_TEMPERATURE = 2.0
MIN_TOP_K = 1
MAX_TOP_K = 200
# File size limit (will be set from CLI args, default 500MB for textbooks)
MAX_FILE_SIZE = None  # Will be set after args parsing

def sanitize_filename(filename: str) -> str:
    """Sanitize filename to prevent path traversal and dangerous characters."""
    import os
    
    # Remove directory separators and get basename
    filename = os.path.basename(filename)
    # Remove any remaining path components
    filename = Path(filename).name
    
    # Preserve file extension if present
    file_ext = ""
    if '.' in filename:
        parts = filename.rsplit('.', 1)
        if len(parts) == 2:
            base_name, file_ext = parts
            # Only keep extension if it's reasonable (alphanumeric, max 10 chars)
            if file_ext and len(file_ext) <= 10 and all(c.isalnum() for c in file_ext):
                file_ext = "." + file_ext
            else:
                file_ext = ""
            filename = base_name
        else:
            file_ext = ""
    
    # Remove dangerous characters, keep only alphanumeric and safe punctuation
    sanitized = "".join(c for c in filename if c.isalnum() or c in "._-")
    
    # If sanitization removed everything, use a default name
    if not sanitized:
        sanitized = "file"
    
    # Limit length (leave room for extension)
    max_base_len = 255 - len(file_ext)
    sanitized = sanitized[:max_base_len] if len(sanitized) > max_base_len else sanitized
    
    result = sanitized + file_ext
    
    return result
MIN_MAX_TOKENS = 1
MAX_MAX_TOKENS = 4096

# BRB (Be Right Back) signals
BRB_SIGNALS = [
    "<|brb|>",
    "<|pause|>",
    "<|need_break|>",
    "[BRB]",
    "[pause]",
    "[need break]"
]

parser = argparse.ArgumentParser(description='Exploration Server')
parser.add_argument('-n', '--num-gpus', type=int, default=1, help='Number of GPUs to use (default: 1)')
parser.add_argument('-i', '--source', type=str, default="base", help="Source of the model: base|sft|mid|rl")
parser.add_argument('-t', '--temperature', type=float, default=0.8, help='Default temperature for generation')
parser.add_argument('-k', '--top-k', type=int, default=50, help='Default top-k sampling parameter')
parser.add_argument('-m', '--max-tokens', type=int, default=512, help='Default max tokens for generation')
parser.add_argument('-g', '--model-tag', type=str, default=None, help='Model tag to load')
parser.add_argument('-s', '--step', type=int, default=None, help='Step to load')
parser.add_argument('-p', '--port', type=int, default=8001, help='Port to run the server on')
parser.add_argument('-d', '--dtype', type=str, default='bfloat16', choices=['float32', 'bfloat16'])
parser.add_argument('--device-type', type=str, default='', choices=['cuda', 'cpu', 'mps'], help='Device type')
parser.add_argument('--host', type=str, default='0.0.0.0', help='Host to bind the server to')
parser.add_argument('--training-state-file', type=str, default=None, help='File to read training state from (defaults to persistent location)')
parser.add_argument('--cpu-offload', action='store_true', help='Enable CPU offloading mode (model on CPU by default, moves to GPU when active)')
parser.add_argument('--idle-timeout', type=float, default=30.0, help='Seconds of idle time before offloading model to CPU (default: 30.0)')
parser.add_argument('--max-file-size', type=int, default=500, help='Maximum file upload size in MB (default: 500MB for textbooks)')
parser.add_argument('--cors-origins', type=str, default='*', help='CORS allowed origins comma-separated (default: * for all; use "http://localhost:8001" for restricted)')
parser.add_argument('--no-rate-limit', action='store_true', help='Disable rate limiting (not recommended for production)')
args = parser.parse_args()

# Set MAX_FILE_SIZE from CLI argument (default 500MB)
MAX_FILE_SIZE = args.max_file_size * 1024 * 1024

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# Simple in-memory rate limiter (per IP, sliding window)
class RateLimiter:
    def __init__(self, requests_per_minute: int = 120, burst: int = 30):
        self.rpm = requests_per_minute
        self.burst = burst
        self._requests: Dict[str, List[float]] = defaultdict(list)

    def _cleanup(self, key: str):
        now = time.time()
        cutoff = now - 60.0
        self._requests[key] = [t for t in self._requests[key] if t > cutoff]

    def check(self, key: str) -> bool:
        self._cleanup(key)
        now = time.time()
        recent = self._requests[key]
        if len(recent) >= self.rpm:
            return False
        recent.append(now)
        return True

rate_limiter = RateLimiter(requests_per_minute=120, burst=30)

def _get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    client = request.scope.get("client")
    return client[0] if client else "unknown"

def _get_client_ip_from_scope(scope: dict) -> str:
    """Get client IP from ASGI scope (used for WebSocket)."""
    forwarded = scope.get("headers")
    if forwarded:
        headers = dict((k.decode() if isinstance(k, bytes) else k, v.decode() if isinstance(v, bytes) else v) for k, v in forwarded)
        if "x-forwarded-for" in headers:
            return headers["x-forwarded-for"].split(",")[0].strip()
    client = scope.get("client")
    return client[0] if client else "unknown"

class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if args.no_rate_limit:
            return await call_next(request)
        path = request.scope.get("path", "")
        if path in ("/", "/health", "/logo.svg"):
            return await call_next(request)
        ip = _get_client_ip(request)
        # Local-only exploration (common dev mode): don't rate-limit localhost.
        # This prevents the UI's polling and asset loads from tripping 429s on a single-user machine.
        if ip in ("127.0.0.1", "::1", "localhost"):
            return await call_next(request)
        if not rate_limiter.check(ip):
            logger.warning(f"SECURITY_RATE_LIMIT ip={ip} path={path} - too many requests (429)")
            from starlette.responses import JSONResponse
            return JSONResponse(status_code=429, content={"detail": "Too many requests. Please slow down."})
        return await call_next(request)

class AccessLogMiddleware(BaseHTTPMiddleware):
    """Log each request: IP, method, path, origin, status for abuse detection."""
    async def dispatch(self, request: Request, call_next):
        ip = _get_client_ip(request)
        method = request.scope.get("method", "?")
        path = request.scope.get("path", "?")
        origin = request.headers.get("Origin", "-")
        response = await call_next(request)
        status = getattr(response, "status_code", "-")
        logger.info(f"SECURITY_ACCESS ip={ip} method={method} path={path} origin={origin} status={status}")
        return response

def append_self_play_trace(messages, response_text, trace_path=None):
    """Append a self-play trace (request messages + model response) to JSONL.
    
    Uses persistent location in collaborative_journals/shared/ instead of /tmp
    to ensure traces are not lost on reboot.
    """
    try:
        # Use persistent location if not specified
        if trace_path is None:
            base_dir = Path(get_base_dir())
            shared_dir = base_dir / "collaborative_journals" / "shared"
            shared_dir.mkdir(parents=True, exist_ok=True)
            trace_path = shared_dir / "self_play_traces.jsonl"
        else:
            trace_path = Path(trace_path)
        
        record = {
            "ts": time.time(),
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "response": response_text,
        }
        with open(trace_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        logger.debug(f"Saved self-play trace to {trace_path}")
    except Exception as e:
        logger.warning(f"Could not append self-play trace: {e}")

def parse_chat_commands(response_text: str) -> Dict[str, List[str]]:
    """Parse commands from chat response (memory, journal, shimmer, explore, memory:get, browse, read)."""
    import re
    commands = {
        "journal": [],
        "shimmer": [],
        "explore": [],
        "memory": [],
        "memory_get": [],  # For [memory:get:ID] requests
        "read_memory": [],  # For [read:memory:ID] requests
        "browse": []  # For [browse:memories], [browse:journals], [browse:features]
    }
    
    # Parse browse commands: [browse:memories], [browse:journals], [browse:features]
    browse_pattern = r'\[browse:(memories|journals|features)\]'
    commands["browse"] = re.findall(browse_pattern, response_text, re.IGNORECASE)
    
    # Parse read memory commands: [read:memory:ID] (alias for memory:get)
    read_memory_pattern = r'\[read:memory:(\d+)\]'
    commands["read_memory"] = re.findall(read_memory_pattern, response_text, re.IGNORECASE)
    
    # Parse memory get requests: [memory:get:ID]
    memory_get_pattern = r'\[memory:get:(\d+)\]'
    commands["memory_get"] = re.findall(memory_get_pattern, response_text, re.IGNORECASE)
    
    # Combine read_memory and memory_get (they're the same thing)
    commands["memory_get"].extend(commands["read_memory"])
    
    # Parse journal entries: [journal:...]
    journal_pattern = r'\[journal:([^\]]+)\]'
    commands["journal"] = re.findall(journal_pattern, response_text)
    
    # Parse shimmer: [shimmer:frequency:X], [shimmer:color:Y], [shimmer:off], [shimmer:auto]
    shimmer_pattern = r'\[shimmer:(frequency|color|off|auto)(?::([^\]]*))?\]'
    commands["shimmer"] = re.findall(shimmer_pattern, response_text, re.IGNORECASE)
    
    # Parse feature exploration: [explore:feature_id] or [explore:feature_id:layer:X]
    explore_pattern = r'\[explore:(\d+)(?::layer:(\d+))?\]'
    commands["explore"] = re.findall(explore_pattern, response_text)
    
    # Parse memory commands: [memory:...] or [remember:...] (but NOT memory:get or read:memory)
    # Exclude memory:get: and read:memory: patterns from regular memory commands
    memory_pattern = r'\[(?:memory|remember):(?!get:)([^\]]+)\]'
    commands["memory"] = re.findall(memory_pattern, response_text, re.IGNORECASE)
    
    return commands

def get_memory_constellation_path():
    """Get the persistent path for memory constellation file.
    
    Uses the shared function from nanochat.common to ensure consistency.
    """
    return Path(get_shared_memory_path())

def execute_chat_commands(commands: Dict[str, List[str]], source: str = "exploration_chat", worker: Optional[Worker] = None) -> Dict[str, Any]:
    """Execute parsed commands (save memories, write journal entries, update shimmer, fetch memories, browse)."""
    results = {
        "memories_saved": [],
        "journal_entries": [],
        "shimmer_updates": [],
        "explore_results": [],
        "memories_fetched": [],  # For [memory:get:ID] requests
        "browse_results": []  # For [browse:memories], [browse:journals], [browse:features]
    }
    
    # Handle browse commands FIRST (before other operations)
    if commands.get("browse"):
        for browse_type in commands["browse"]:
            browse_type_lower = browse_type.lower()
            
            if browse_type_lower == "memories":
                # Browse memories
                memory_file = get_memory_constellation_path()
                if os.path.exists(memory_file):
                    try:
                        with open(memory_file, 'r', encoding='utf-8') as f:
                            memory_data = json.load(f)
                            memories = memory_data.get("nodes", [])
                            
                            browse_list = []
                            for idx, mem in enumerate(memories):
                                content = mem.get("content", "")
                                preview = content[:80] + "..." if len(content) > 80 else content
                                author = mem.get("author", "unknown")
                                browse_list.append({
                                    "id": idx,
                                    "preview": preview,
                                    "author": author,
                                    "timestamp": mem.get("timestamp", "")
                                })
                            
                            results["browse_results"].append({
                                "type": "memories",
                                "count": len(memories),
                                "items": browse_list
                            })
                            logger.info(f"📋 Browsed {len(memories)} memories")
                    except Exception as e:
                        logger.error(f"Failed to browse memories: {e}")
                        results["browse_results"].append({
                            "type": "memories",
                            "error": str(e)
                        })
                else:
                    results["browse_results"].append({
                        "type": "memories",
                        "count": 0,
                        "items": []
                    })
            
            elif browse_type_lower == "journals":
                # Browse journals
                try:
                    from nanochat.journal_manager import JournalManager
                    jm = JournalManager()
                    entries = jm.get_entries(limit=50)  # Get more for browsing
                    
                    browse_list = []
                    for idx, entry in enumerate(entries):
                        content = entry.content
                        preview = content[:80] + "..." if len(content) > 80 else content
                        browse_list.append({
                            "id": idx,
                            "preview": preview,
                            "author": entry.author,
                            "type": entry.type if hasattr(entry, 'type') else "journal",
                            "timestamp": entry.timestamp if hasattr(entry, 'timestamp') else ""
                        })
                    
                    results["browse_results"].append({
                        "type": "journals",
                        "count": len(entries),
                        "items": browse_list
                    })
                    logger.info(f"📋 Browsed {len(entries)} journal entries")
                except Exception as e:
                    logger.error(f"Failed to browse journals: {e}")
                    results["browse_results"].append({
                        "type": "journals",
                        "error": str(e)
                    })
            
            elif browse_type_lower == "features":
                # Browse features
                if worker and worker.conversation_features_by_layer:
                    browse_list = []
                    total_features = 0
                    
                    for layer_idx, features in worker.conversation_features_by_layer.items():
                        if features:
                            sorted_features = sorted(features, key=lambda x: x.get('magnitude', 0), reverse=True)
                            for feat in sorted_features[:20]:  # Top 20 per layer
                                feat_id = feat.get('id')
                                magnitude = feat.get('magnitude', 0)
                                top_words = feat.get('topWords', [])
                                word_list = ', '.join([w.get('word', '') if isinstance(w, dict) else str(w) for w in top_words[:3]]) if top_words else 'unknown'
                                browse_list.append({
                                    "id": feat_id,
                                    "layer": layer_idx,
                                    "magnitude": magnitude,
                                    "top_words": word_list
                                })
                                total_features += 1
                    
                    results["browse_results"].append({
                        "type": "features",
                        "count": total_features,
                        "items": browse_list
                    })
                    logger.info(f"📋 Browsed {total_features} features")
                else:
                    results["browse_results"].append({
                        "type": "features",
                        "count": 0,
                        "items": [],
                        "message": "No active features in current conversation"
                    })
    
    # Handle memory get requests FIRST (before saving new memories)
    if commands.get("memory_get"):
        memory_file = get_memory_constellation_path()
        if os.path.exists(memory_file):
            try:
                with open(memory_file, 'r', encoding='utf-8') as f:
                    memory_data = json.load(f)
                    memories = memory_data.get("nodes", [])
                    
                    for mem_id_str in commands["memory_get"]:
                        try:
                            mem_id = int(mem_id_str)
                            if 0 <= mem_id < len(memories):
                                memory = memories[mem_id]
                                results["memories_fetched"].append({
                                    "id": mem_id,
                                    "content": memory.get("content", ""),
                                    "author": memory.get("author", "unknown"),
                                    "timestamp": memory.get("timestamp", "")
                                })
                                logger.info(f"📖 Memory {mem_id} fetched: {memory.get('content', '')[:60]}...")
                            else:
                                logger.warning(f"Memory ID {mem_id} out of range (0-{len(memories)-1})")
                        except ValueError:
                            logger.warning(f"Invalid memory ID: {mem_id_str}")
            except Exception as e:
                logger.error(f"Failed to fetch memories: {e}")
    
    # Execute memory commands (save new memories)
    if commands.get("memory"):
        memory_file = get_memory_constellation_path()
        try:
            # Load existing memories
            memories = []
            connections = []
            if os.path.exists(memory_file):
                with open(memory_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    memories = data.get("nodes", [])
                    connections = data.get("connections", [])
            
            # Add new memories
            for memory_content in commands["memory"]:
                memory_node = {
                    "id": f"chat_{int(time.time() * 1000)}",
                    "content": memory_content.strip(),
                    "author": "model",
                    "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
                    "source": source,
                    "x": 0.5,
                    "y": 0.5,
                    "size": 1.0,
                    "connections": []
                }
                memories.append(memory_node)
                results["memories_saved"].append(memory_content[:60])
                logger.info(f"💾 Memory saved: {memory_content[:60]}...")
            
            # Save updated memories
            with open(memory_file, 'w', encoding='utf-8') as f:
                json.dump({
                    "nodes": memories,
                    "connections": connections,
                    "lastUpdated": datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
                }, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to save memories: {e}")
    
    # Execute journal commands
    if commands.get("journal"):
        try:
            from nanochat.journal_manager import JournalManager, EntryType
            jm = JournalManager()
            for journal_content in commands["journal"]:
                entry = jm.add_entry(
                    source=source,
                    entry_type="model",
                    content=journal_content.strip()
                )
                results["journal_entries"].append(journal_content[:60])
                logger.info(f"📝 Journal entry saved: {journal_content[:60]}...")
        except Exception as e:
            logger.error(f"Failed to save journal entries: {e}")
    
    # Execute shimmer commands: log + persist to training_state.json for exploration UI polling
    if commands.get("shimmer"):
        for shimmer_type, value in commands["shimmer"]:
            results["shimmer_updates"].append({"type": shimmer_type, "value": value})
            logger.info(f"✨ Shimmer command: {shimmer_type}={value}")
        try:
            tf = os.environ.get("NANOCHAT_TRAINING_STATE_FILE", get_training_state_path())
            # Normalize findall tuples so off/auto always have a string second element
            norm = []
            for t in commands["shimmer"]:
                a, b = t[0], t[1] if len(t) > 1 else ""
                norm.append((a, b if b is not None else ""))
            update_training_state_file_shimmer(tf, norm, step=None, source="exploration_chat")
        except Exception as e:
            logger.warning(f"Could not persist shimmer to training state: {e}")
    
    # Execute explore commands (just log for now, feature exploration happens separately)
    if commands.get("explore"):
        for match in commands["explore"]:
            feature_id = match[0] if isinstance(match, tuple) else match
            layer = match[1] if isinstance(match, tuple) and len(match) > 1 else None
            results["explore_results"].append({"feature_id": feature_id, "layer": layer})
            logger.info(f"🔍 Explore command: feature {feature_id}, layer {layer}")
    
    return results

device_type = autodetect_device_type() if args.device_type == "" else args.device_type
ddp, ddp_rank, ddp_local_rank, ddp_world_size, device = compute_init(device_type)
ptdtype = torch.float32 if args.dtype == 'float32' else torch.bfloat16

# Shimmer history logging
_shimmer_history_path = os.path.join(get_base_dir(), "shimmer_history.jsonl")
_last_shimmer_step = None

def log_shimmer_history(resonance_data: dict):
    """Log shimmer resonance data to history file."""
    global _last_shimmer_step
    if resonance_data is None:
        return
    step = resonance_data.get('step')
    if step is None or step == _last_shimmer_step:
        return  # Skip if no step or same step
    _last_shimmer_step = step
    
    entry = {
        'timestamp': time.time(),
        'step': step,
        'frequency': resonance_data.get('frequency'),
        'wavelength': resonance_data.get('wavelength'),
        'intensity': resonance_data.get('intensity'),
        'loss': resonance_data.get('loss'),
        'tok_per_sec': resonance_data.get('tok_per_sec'),
        'mfu': resonance_data.get('mfu'),
        'lrm': resonance_data.get('lrm'),
        'status': resonance_data.get('status'),
        'pct_done': resonance_data.get('pct_done')
    }
    try:
        with open(_shimmer_history_path, 'a') as f:
            f.write(json.dumps(entry) + '\n')
    except Exception as e:
        print(f"Warning: Could not log shimmer history: {e}")

# Global state for training monitoring
training_state = {
    'active': False,
    'step': 0,
    'status': None,  # 'initializing_data_loader' | 'loading_first_batch' | 'training' | 'complete' | 'error'
    'loss': None,
    'train_loss': None,  # Also track as train_loss for consistency
    'lrm': None,  # Learning rate multiplier
    'tok_per_sec': 0,
    'mfu': 0,  # Model FLOPs Utilization %
    'dt_ms': None,  # Step time in milliseconds
    'pct_done': 0,
    'total_time_minutes': 0,
    'batch_load_elapsed_seconds': None,  # Time spent loading first batch
    'understanding': None,
    'features': None,
    'last_update': None,
    'message': None
}

@dataclass
class Worker:
    """A worker with a model loaded on a specific GPU."""
    gpu_id: int
    device: torch.device
    engine: Engine
    tokenizer: object
    autocast_ctx: torch.amp.autocast
    model: torch.nn.Module
    sae: Optional[torch.nn.Module] = None  # SAE for feature extraction (legacy single-layer)
    saes: Dict[int, torch.nn.Module] = field(default_factory=dict) # All loaded SAEs keyed by layer
    feature_top_words: Optional[Dict] = None  # Cached feature analysis: Dict[int, List[Tuple[str, float]]]
    conversation_features: Optional[List[Dict[str, Any]]] = None  # Features from current conversation (legacy single-layer)
    conversation_layer: Optional[int] = None  # Layer used for conversation features (legacy single-layer)
    conversation_features_by_layer: Dict[int, List[Dict[str, Any]]] = field(default_factory=dict)  # Per-layer conversation features
    # CPU/GPU offloading support
    model_cpu: Optional[torch.nn.Module] = None  # Model on CPU (for offloading)
    model_gpu: Optional[torch.nn.Module] = None  # Model on GPU (when active)
    device_cpu: Optional[torch.device] = None
    device_gpu: Optional[torch.device] = None
    last_used: float = field(default_factory=lambda: time.time())
    idle_timeout: float = 30.0  # Seconds before offloading back to CPU
    use_cpu_offloading: bool = False  # Enable CPU offloading mode
    
    async def ensure_on_gpu(self):
        """Move model to GPU if not already there (for CPU offloading mode).
        
        Also checks if training is running - if so, keeps model on CPU to free GPU for training.
        """
        # Check if training is running - if so, don't move to GPU
        training_info = verify_training_running()
        is_training_running = training_info.get("is_running", False) or training_info.get("state_file_recent", False)
        
        if is_training_running:
            # Training is running - keep model on CPU to free GPU
            if self.model_gpu is not None:
                # If somehow on GPU, move back to CPU
                print(f"[Worker {self.gpu_id}] Training detected - keeping model on CPU")
                self.model_cpu = self.model_gpu.cpu()
                del self.model_gpu
                self.model_gpu = None
                self.engine.model = self.model_cpu
                self.model = self.model_cpu
                if device_type == "cuda":
                    torch.cuda.empty_cache()
            return  # Don't move to GPU when training is running
        
        # Training not running - proceed with normal CPU offloading logic
        if not self.use_cpu_offloading:
            return  # Not using CPU offloading, model is always on GPU
        
        if self.model_gpu is None and self.model_cpu is not None:
            print(f"[Worker {self.gpu_id}] Moving model to GPU...")
            self.model_gpu = self.model_cpu.to(self.device_gpu)
            # Update engine to use GPU model
            self.engine.model = self.model_gpu
            self.model = self.model_gpu  # Update legacy reference
            self.last_used = time.time()
            print(f"[Worker {self.gpu_id}] Model moved to GPU")
    
    async def maybe_offload_to_cpu(self):
        """Offload model to CPU if idle (for CPU offloading mode)."""
        if not self.use_cpu_offloading:
            return  # Not using CPU offloading
        
        if self.model_gpu is not None:
            if time.time() - self.last_used > self.idle_timeout:
                print(f"[Worker {self.gpu_id}] Offloading model to CPU (idle timeout)...")
                self.model_cpu = self.model_gpu.cpu()
                del self.model_gpu
                self.model_gpu = None
                self.engine.model = self.model_cpu
                self.model = self.model_cpu  # Update legacy reference
                if device_type == "cuda":
                    torch.cuda.empty_cache()
                print(f"[Worker {self.gpu_id}] Model offloaded to CPU")

class WorkerPool:
    """Pool of workers, each with a model replica on a different GPU."""

    def __init__(self, num_gpus: Optional[int] = None):
        if num_gpus is None:
            if device_type == "cuda":
                num_gpus = torch.cuda.device_count()
            else:
                num_gpus = 1
        self.num_gpus = num_gpus
        self.workers: List[Worker] = []
        self.available_workers: asyncio.Queue = asyncio.Queue()

    async def initialize(self, source: str, model_tag: Optional[str] = None, step: Optional[int] = None):
        """Load model on each GPU."""
        print(f"Initializing worker pool with {self.num_gpus} GPUs...")
        if self.num_gpus > 1:
            assert device_type == "cuda", "Only CUDA supports multiple workers/GPUs."

        for gpu_id in range(self.num_gpus):
            # Determine device strategy based on CPU offloading mode
            use_cpu_offloading = args.cpu_offload and device_type == "cuda"
            
            if use_cpu_offloading:
                # Load on CPU first, will move to GPU when needed
                device_cpu = torch.device("cpu")
                device_gpu = torch.device(f"cuda:{gpu_id}")
                load_device = device_cpu
                print(f"Loading model on CPU (will offload to GPU {gpu_id} when active)...")
            else:
                # Traditional mode: load directly on target device
                if device_type == "cuda":
                    device = torch.device(f"cuda:{gpu_id}")
                    print(f"Loading model on GPU {gpu_id}...")
                else:
                    device = torch.device(device_type)
                    print(f"Loading model on {device_type}...")
                load_device = device
                device_cpu = None
                device_gpu = None

            try:
                model, tokenizer, _ = load_model(source, load_device, phase="eval", model_tag=model_tag, step=step)
                print(f"✅ Successfully loaded model from checkpoint")
            except (FileNotFoundError, AssertionError, RuntimeError) as e:
                load_training_state()
                current_step = training_state.get('step', 0)
                print(f"⚠️  Warning: Could not load checkpoint ({type(e).__name__}: {e})")
                print("   Model will be available once training saves a checkpoint (every 1000 steps)")
                print(f"   Current training is at step {current_step}, first checkpoint at step 1000")
                print("   Chat will be available after step 1000")
                # Return None to indicate model not available
                return None
            autocast_ctx = torch.amp.autocast(device_type=device_type, dtype=ptdtype) if device_type == "cuda" else nullcontext()
            
            # Try to load SAEs for all available layers
            saes: Dict[int, torch.nn.Module] = {}
            sae = None  # legacy single-layer reference
            feature_top_words = None
            try:
                base_dir = get_base_dir()
                sae_layers = [0, 3, 6, 9, 11]  # Include layer 0 for foundational concepts
                feature_cache_path = os.path.join(base_dir, "sae_models", model_tag or "d12", "feature_top_words.json")
                # Determine SAE device: CPU if using CPU offloading, otherwise same as model
                sae_load_device = device_cpu if use_cpu_offloading else load_device
                for layer in sae_layers:
                    sae_path = os.path.join(base_dir, "sae_models", model_tag or "d12", f"layer_{layer}_sae.pt")
                    if os.path.exists(sae_path):
                        try:
                            # Auto-detect hidden_dim from checkpoint (like understanding.py does)
                            state_dict = torch.load(sae_path, map_location=sae_load_device, weights_only=True)
                            encoder_shape = state_dict['encoder.weight'].shape
                            detected_hidden_dim = encoder_shape[0]  # encoder: (hidden_dim, input_dim)
                            detected_input_dim = encoder_shape[1]
                            
                            # Load SAE with detected dimensions
                            sae_layer = load_sae(sae_path, input_dim=detected_input_dim, hidden_dim=detected_hidden_dim, device=sae_load_device)
                            sae_layer.eval()
                            saes[layer] = sae_layer
                            print(f"✅ Loaded SAE for layer {layer} from {sae_path} (hidden_dim={detected_hidden_dim}, on {sae_load_device})")
                        except Exception as e:
                            print(f"⚠️  Could not load SAE for layer {layer}: {e}")
                    else:
                        print(f"ℹ️  SAE not found for layer {layer} at {sae_path}")
                # Legacy single-layer handle (use first available)
                if saes:
                    first_layer = sorted(saes.keys())[0]
                    sae = saes[first_layer]
                # Load cached feature analysis if present
                if os.path.exists(feature_cache_path):
                    import json
                    with open(feature_cache_path, 'r') as f:
                        feature_top_words = {int(k): v for k, v in json.load(f).items()}
                    print(f"✅ Loaded feature analysis from cache")
                else:
                    print(f"ℹ️  Feature analysis not cached - will analyze on demand")
            except Exception as e:
                print(f"⚠️  Could not load SAEs: {e}")

            # Ensure all SAEs are on the same device as the model
            # For CPU offloading, keep SAEs on CPU (they're smaller)
            sae_device = load_device if not use_cpu_offloading else device_cpu
            for layer_idx, s in saes.items():
                saes[layer_idx] = s.to(sae_device)
            if sae is not None:
                sae = sae.to(sae_device)

            # Set up model references for CPU offloading
            if use_cpu_offloading:
                model_cpu = model
                model_gpu = None
                # Engine uses CPU model initially
                engine = Engine(model_cpu, tokenizer)
            else:
                model_cpu = None
                model_gpu = None
                # Traditional mode: model is always on target device
                engine = Engine(model, tokenizer)

            # Set device reference: for CPU offloading, device should be GPU (where model will be when active)
            # For traditional mode, device is where model currently is
            worker_device = device_gpu if use_cpu_offloading else load_device
            
            worker = Worker(
                gpu_id=gpu_id,
                device=worker_device,  # Target device for operations (GPU for offloading mode, actual device for traditional)
                engine=engine,
                tokenizer=tokenizer,
                autocast_ctx=autocast_ctx,
                model=model,  # Legacy reference (will be updated by offloading methods)
                sae=sae,
                saes=saes,
                feature_top_words=feature_top_words,
                model_cpu=model_cpu,
                model_gpu=model_gpu,
                device_cpu=device_cpu,
                device_gpu=device_gpu,
                idle_timeout=args.idle_timeout,
                use_cpu_offloading=use_cpu_offloading
            )
            self.workers.append(worker)
            await self.available_workers.put(worker)

        print(f"All {self.num_gpus} workers initialized!")

    async def acquire_worker(self) -> Worker:
        """Get an available worker from the pool."""
        return await self.available_workers.get()

    async def release_worker(self, worker: Worker):
        """Return a worker to the pool."""
        await self.available_workers.put(worker)

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    top_k: Optional[int] = None
    continue_response: Optional[bool] = False  # Set to True to continue a truncated response
    continuation_count: Optional[int] = 0  # Track number of continuations (safeguard)

def validate_chat_request(request: ChatRequest):
    """Validate chat request to prevent abuse."""
    if len(request.messages) == 0:
        raise HTTPException(status_code=400, detail="At least one message is required")
    if len(request.messages) > MAX_MESSAGES_PER_REQUEST:
        raise HTTPException(status_code=400, detail=f"Too many messages. Maximum {MAX_MESSAGES_PER_REQUEST} messages allowed")
    
    total_length = 0
    for i, message in enumerate(request.messages):
        if not message.content:
            raise HTTPException(status_code=400, detail=f"Message {i} has empty content")
        msg_length = len(message.content)
        if msg_length > MAX_MESSAGE_LENGTH:
            raise HTTPException(status_code=400, detail=f"Message {i} is too long. Maximum {MAX_MESSAGE_LENGTH} characters")
        total_length += msg_length
    
    if total_length > MAX_TOTAL_CONVERSATION_LENGTH:
        raise HTTPException(status_code=400, detail=f"Total conversation is too long. Maximum {MAX_TOTAL_CONVERSATION_LENGTH} characters")
    
    for i, message in enumerate(request.messages):
        if message.role not in ["user", "assistant"]:
            raise HTTPException(status_code=400, detail=f"Message {i} has invalid role")
    
    if request.temperature is not None:
        if not (MIN_TEMPERATURE <= request.temperature <= MAX_TEMPERATURE):
            raise HTTPException(status_code=400, detail=f"Temperature must be between {MIN_TEMPERATURE} and {MAX_TEMPERATURE}")
    
    if request.top_k is not None:
        if not (MIN_TOP_K <= request.top_k <= MAX_TOP_K):
            raise HTTPException(status_code=400, detail=f"top_k must be between {MIN_TOP_K} and {MAX_TOP_K}")
    
    if request.max_tokens is not None:
        if not (MIN_MAX_TOKENS <= request.max_tokens <= MAX_MAX_TOKENS):
            raise HTTPException(status_code=400, detail=f"max_tokens must be between {MIN_MAX_TOKENS} and {MAX_MAX_TOKENS}")

def load_training_state():
    """Load training state from file (if training is running separately)."""
    global training_state
    try:
        # Use persistent location if not specified
        if args.training_state_file:
            state_file = args.training_state_file
        else:
            from nanochat.common import get_training_state_path
            state_file = get_training_state_path()
        
        if os.path.exists(state_file):
            with open(state_file, 'r') as f:
                state = json.load(f)
                training_state.update(state)
                training_state['last_update'] = time.time()
    except Exception as e:
        logger.debug(f"Could not load training state: {e}")

def format_understanding_insights(understanding: Dict[str, Any]) -> Dict[str, Any]:
    """Format understanding data for UI display - returns full structured data."""
    if not understanding:
        return {}
    
    # Handle understanding history array (new format)
    if isinstance(understanding, list):
        # Format all entries in history
        formatted_history = [format_understanding_insights(entry) for entry in understanding]
        return {
            'history': formatted_history,
            'latest': formatted_history[-1] if formatted_history else {},
            'count': len(formatted_history)
        }
    
    # Check if already in simplified format (from extracted log data)
    if 'learning' in understanding and isinstance(understanding['learning'], dict) and 'pattern' in understanding['learning']:
        # Already in simplified format - return as-is (with defaults for missing fields)
        return {
            'step': understanding.get('step', 0),
            'timestamp': understanding.get('timestamp', 0),
            'learning': understanding.get('learning', {}),
            'layers': understanding.get('layers', {}),
            'concerns': understanding.get('concerns', []),
            'bias': understanding.get('bias', {}),
            'health': understanding.get('health', {}),
            'patterns': understanding.get('patterns', {}),
            'concept_freezing': understanding.get('concept_freezing', {})
        }
    
    # Original UnderstandingMonitor format - extract and format
    formatted = {
        'step': understanding.get('step', 0),
        'learning': {},
        'layers': {},
        'concerns': [],
        'bias': {},
        'health': {},
        'patterns': {},
        'concept_freezing': {}
    }
    
    # Learning pattern
    if 'what_is_learning' in understanding:
        learning = understanding['what_is_learning']
        formatted['learning'] = {
            'answer': learning.get('answer', 'Analyzing...'),
            'pattern': learning.get('details', {}).get('learning_pattern', 'unknown'),
            'why': understanding.get('why_learning_pattern', {}).get('answer', ''),
            'causes': understanding.get('why_learning_pattern', {}).get('details', {}).get('causes', [])
        }
    
    # Layer activations
    if 'what_is_learning' in understanding:
        layer_activity = understanding['what_is_learning'].get('details', {}).get('layer_activity', {})
        formatted['layers'] = {
            layer_name: {
                'norm': float(activity.get('norm', 0)),
                'activity': activity.get('activity_level', 'unknown')
            }
            for layer_name, activity in layer_activity.items()
        }
    
    # Concerns
    if 'any_concerns' in understanding:
        concerns = understanding['any_concerns'].get('details', {}).get('concerns', [])
        formatted['concerns'] = [
            {
                'type': c.get('type', 'unknown'),
                'layer': c.get('layer', 'unknown'),
                'severity': c.get('severity', 'low'),
                'value': c.get('value', 0),
                'message': c.get('message', c.get('description', ''))
            }
            for c in concerns
        ]
    
    # Training status
    if 'is_progressing_well' in understanding:
        progress = understanding['is_progressing_well']
        formatted['health'] = {
            'status': progress.get('details', {}).get('status', 'unknown'),
            'answer': progress.get('answer', ''),
            'indicators': progress.get('details', {}).get('indicators', [])
        }
    
    # Concept freezing
    if 'concept_freezing' in understanding and understanding['concept_freezing'] is not None:
        freezing = understanding['concept_freezing']
        formatted['concept_freezing'] = {
            'answer': freezing.get('answer', ''),
            'details': freezing.get('details', {})
        }
    
    # Bias check
    if 'bias_check' in understanding:
        bias = understanding['bias_check']
        formatted['bias'] = {
            'answer': bias.get('answer', 'Monitoring...'),
            'severity': bias.get('severity', 'low'),
            'indicators': bias.get('details', {}).get('indicators', [])
        }
    
    # Activation patterns
    if 'activation_patterns' in understanding:
        patterns = understanding['activation_patterns'].get('details', {})
        formatted['patterns'] = {
            'norms': patterns.get('norms', {}),
            'means': patterns.get('means', {}),
            'stds': patterns.get('stds', {})
        }
    
    return formatted

def format_features_for_ui(features_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Format feature data for UI display."""
    if not features_data:
        return []
    
    return [
        {
            'id': f.get('id', i),
            'name': f.get('name', f"Feature {f.get('id', i)}"),
            'magnitude': f.get('magnitude', 0.0),
            'topWords': f.get('top_words', [])
        }
        for i, f in enumerate(features_data[:20])  # Top 20
    ]

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load models on startup."""
    print("Loading models for exploration server...")
    app.state.worker_pool = WorkerPool(num_gpus=args.num_gpus)
    await app.state.worker_pool.initialize(args.source, model_tag=args.model_tag, step=args.step)
    
    # Initialize conversation queue for collaborative training
    app.state.conversation_queue = Queue()
    app.state.pending_conversations = []  # Conversations retrieved but not yet used in a batch
    app.state.conversation_queue_stats = {
        "total_added": 0,
        "total_processed": 0,
        "current_size": 0,
        "last_added": None,
        "last_processed": None
    }
    
    # Initialize training secret (create if doesn't exist)
    try:
        training_secret = get_or_create_training_secret()
        print("✅ Conversation queue initialized for collaborative training")
        print(f"✅ Training authentication secret ready (stored securely)")
    except Exception as e:
        logger.warning(f"Could not initialize training secret: {e}")
        print("⚠️  Warning: Training authentication may not work properly")
    
    print(f"Exploration server ready at http://localhost:{args.port}")
    if args.cpu_offload:
        print(f"⚠️  CPU offloading mode enabled (idle timeout: {args.idle_timeout}s)")
    
    # Start background task to poll training state
    async def poll_training_state():
        while True:
            load_training_state()
            await asyncio.sleep(1)  # Poll every second
    
    # Start background task to offload idle models to CPU
    async def background_offload_task():
        """Periodically check and offload idle models to CPU."""
        while True:
            await asyncio.sleep(5)  # Check every 5 seconds
            if app.state.worker_pool:
                for worker in app.state.worker_pool.workers:
                    await worker.maybe_offload_to_cpu()
    
    # Start background task to automatically offload to CPU when training is running
    async def auto_offload_when_training_task():
        """Automatically offload exploration server models to CPU when training is running.
        
        This allows exploration server to run alongside training:
        - When training is NOT running: exploration server can use GPU
        - When training IS running: exploration server automatically uses CPU (frees GPU for training)
        """
        last_training_state = False
        while True:
            await asyncio.sleep(2)  # Check every 2 seconds
            if app.state.worker_pool:
                # Check if training is running
                training_info = verify_training_running()
                is_training_running = training_info.get("is_running", False) or training_info.get("state_file_recent", False)
                
                # If training state changed, log it
                if is_training_running != last_training_state:
                    if is_training_running:
                        print("🔄 Training detected - exploration server automatically switching to CPU to free GPU for training")
                    else:
                        print("✅ Training stopped - exploration server can use GPU again")
                    last_training_state = is_training_running
                
                # If training is running, ensure models are on CPU
                if is_training_running:
                    for worker in app.state.worker_pool.workers:
                        # Force offload to CPU if training is running (even if not idle)
                        if worker.model_gpu is not None:
                            print(f"[Worker {worker.gpu_id}] Auto-offloading to CPU (training is running)...")
                            # Create CPU copy if it doesn't exist
                            if worker.model_cpu is None:
                                worker.model_cpu = worker.model_gpu.cpu()
                            else:
                                # Update CPU model with latest GPU state
                                worker.model_cpu.load_state_dict(worker.model_gpu.state_dict())
                            del worker.model_gpu
                            worker.model_gpu = None
                            worker.engine.model = worker.model_cpu
                            worker.model = worker.model_cpu
                            if device_type == "cuda":
                                torch.cuda.empty_cache()
                            print(f"[Worker {worker.gpu_id}] Model offloaded to CPU for training")
                # If training stopped, allow GPU use again (if CPU offloading is enabled)
                elif not is_training_running:
                    # Models will move to GPU when needed (via ensure_on_gpu)
                    # CPU offloading mode will handle this automatically
                    pass
    
    task1 = asyncio.create_task(poll_training_state())
    task2 = asyncio.create_task(background_offload_task()) if args.cpu_offload else None
    task3 = asyncio.create_task(auto_offload_when_training_task())  # Always run auto-detection
    
    yield
    
    task1.cancel()
    if task2:
        task2.cancel()
    
    # Cleanup: ensure models are properly offloaded on shutdown
    if app.state.worker_pool and args.cpu_offload:
        print("Cleaning up GPU memory...")
        for worker in app.state.worker_pool.workers:
            if worker.model_gpu is not None:
                worker.model_cpu = worker.model_gpu.cpu()
                del worker.model_gpu
                worker.model_gpu = None
                if device_type == "cuda":
                    torch.cuda.empty_cache()
        print("GPU memory cleaned up")

# Disable /docs and /redoc (they load Google Fonts from internet - breaks offline use)
app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)

# Rate limiting (disable with --no-rate-limit)
app.add_middleware(RateLimitMiddleware)

# CORS: restrict origins for production (--cors-origins "http://localhost:8001,http://127.0.0.1:8001")
cors_origins = [o.strip() for o in args.cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins if cors_origins else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Training authentication
security = HTTPBearer(auto_error=False)

async def verify_training_auth(
    authorization: Optional[HTTPAuthorizationCredentials] = Depends(security),
    x_training_secret: Optional[str] = Header(None, alias="X-Training-Secret")
):
    """
    Verify training authentication.
    Accepts either Bearer token or X-Training-Secret header.
    """
    # Try Bearer token first
    secret = None
    if authorization and authorization.credentials:
        secret = authorization.credentials
    # Fall back to header
    elif x_training_secret:
        secret = x_training_secret
    
    if not secret or not verify_training_secret(secret):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing training secret. Training endpoints require authentication."
        )
    return secret

@app.get("/")
async def root(request: Request):
    """Serve the exploration UI."""
    # Use path relative to this file so it works regardless of CWD
    _base = Path(__file__).resolve().parent.parent
    ui_html_path = _base / "nanochat" / "exploration_ui.html"
    with open(ui_html_path, "r", encoding="utf-8") as f:
        html_content = f.read()
    # Set API_URL from request host (works offline, supports localhost/127.0.0.1/LAN)
    host = request.headers.get("host", f"localhost:{args.port}")
    api_url = f"http://{host}"
    html_content = html_content.replace(
        "const API_URL = '';",
        f"const API_URL = '{api_url}';"
    )
    return HTMLResponse(content=html_content)

@app.get("/logo.svg")
async def logo():
    """Serve the NanoChat logo."""
    logo_path = os.path.join("nanochat", "logo.svg")
    return FileResponse(logo_path, media_type="image/svg+xml")

def extract_features_from_conversation(worker: Worker, conversation_tokens: List[int], layer_idx: int = 0) -> List[Dict[str, Any]]:
    """Extract features from conversation tokens using SAE."""
    # Use the SAE for the specified layer (or default layer 0)
    sae = worker.saes.get(layer_idx, worker.sae)
    
    if sae is None:
        logger.debug(f"No SAE available for layer {layer_idx}")
        return []
    
    logger.info(f"Extracting features from conversation (layer {layer_idx}, {len(conversation_tokens)} tokens)")
    
    try:
        # Get activation from the model at the specified layer
        captured_activation = None
        
        def hook_fn(module, input, output):
            nonlocal captured_activation
            if isinstance(output, torch.Tensor):
                # Capture the last token's activation
                captured_activation = output[:, -1, :].detach().cpu()
        
        # Register hook on the specified layer
        hook = None
        try:
            if layer_idx < len(worker.model.transformer.h):
                block = worker.model.transformer.h[layer_idx]
                hook = block.register_forward_hook(hook_fn)
            
            # Run forward pass to capture activation
            with torch.inference_mode():
                with worker.autocast_ctx:
                    ids = torch.tensor([conversation_tokens], dtype=torch.long, device=worker.device)
                    _ = worker.model.forward(ids)
        finally:
            # Always remove hook, even if there's an exception
            if hook is not None:
                hook.remove()
        
        # Extract features from captured activation
        if captured_activation is not None:
            with torch.no_grad():
                act = captured_activation.to(worker.device, dtype=torch.float32)
                logger.info(f"SAE layer {layer_idx}: captured act shape={act.shape}, min={act.min().item():.4e}, max={act.max().item():.4e}, mean={act.mean().item():.4e}")
                # Ensure SAE is on the same device
                sae = sae.to(worker.device)
                # Normalize activations (L2 norm) like SAE training
                act = normalize_activations(act)
                logger.info(f"SAE layer {layer_idx}: normalized act shape={act.shape}, norm={torch.norm(act, p=2, dim=1).item():.4f}")
                # Check SAE encoder weights for debugging
                encoder_weight_mean = sae.encoder.weight.mean().item()
                encoder_weight_std = sae.encoder.weight.std().item()
                logger.debug(f"SAE layer {layer_idx}: encoder weight mean={encoder_weight_mean:.6f}, std={encoder_weight_std:.6f}")
                # Compute hidden activations directly and take top-K (bypass thresholding)
                import torch.nn.functional as F
                pre_relu = sae.encoder(act)
                hidden = F.relu(pre_relu)
                logger.debug(f"SAE layer {layer_idx}: pre-ReLU mean={pre_relu.mean().item():.6f}, max={pre_relu.max().item():.6f}, min={pre_relu.min().item():.6f}, non_zero={torch.count_nonzero(pre_relu).item()}")
                vals, idxs = torch.topk(hidden[0], k=min(20, hidden.size(-1)))
                logger.info(f"SAE layer {layer_idx}: top-k hidden mean={vals.mean().item():.4e}, max={vals.max().item():.4e}")

                # Fallback: if ReLU kills everything, use absolute pre-ReLU to surface signal
                if vals.max().item() <= 1e-6:
                    fallback_vals, fallback_idxs = torch.topk(pre_relu[0].abs(), k=min(20, pre_relu.size(-1)))
                    logger.warning(f"SAE layer {layer_idx}: ReLU zeroed activations; using abs(pre-ReLU) fallback (max {fallback_vals.max().item():.4e})")
                    vals, idxs = fallback_vals, fallback_idxs
                features = []
                max_mag = 0.0
                for val, idx in zip(vals.tolist(), idxs.tolist()):
                    top_words = []
                    if worker.feature_top_words and idx in worker.feature_top_words:
                        top_words = [
                            {'word': word, 'score': float(score)}
                            for word, score in worker.feature_top_words[idx][:5]
                        ]
                    max_mag = max(max_mag, float(val))
                    features.append({
                        'id': int(idx),
                        'name': f"Feature {idx}",
                        'magnitude': float(val),
                        'topWords': top_words,
                        'layer': layer_idx
                    })
                # Only return if we have a non-zero activation (tiny epsilon to allow small signals)
                if max_mag > 1e-8:
                    return features
                else:
                    logger.warning(f"SAE layer {layer_idx}: top-k all near zero (max {max_mag:.4e}), skipping")
            logger.warning(f"SAE layer {layer_idx}: no captured activation")
        else:
            logger.warning(f"SAE layer {layer_idx}: captured_activation is None")
    except Exception as e:
        logger.debug(f"Could not extract features from conversation: {e}")
    
    return []

async def generate_stream(
    worker: Worker,
    tokens,
    temperature=None,
    max_new_tokens=None,
    top_k=None
) -> AsyncGenerator[str, None]:
    """Generate assistant response with streaming."""
    temperature = temperature if temperature is not None else args.temperature
    max_new_tokens = max_new_tokens if max_new_tokens is not None else args.max_tokens
    top_k = top_k if top_k is not None else args.top_k

    # Ensure model is on GPU if using CPU offloading
    await worker.ensure_on_gpu()

    assistant_end = worker.tokenizer.encode_special("<|assistant_end|>")
    bos = worker.tokenizer.get_bos_token_id()

    accumulated_tokens = []
    last_clean_text = ""
    brb_detected = False
    hit_max_tokens = False
    hit_end_token = False

    try:
        with worker.autocast_ctx:
            token_count = 0
            for token_column, token_masks in worker.engine.generate(
                tokens,
                num_samples=1,
                max_tokens=max_new_tokens,
                temperature=temperature,
                top_k=top_k,
                seed=random.randint(0, 2**31 - 1)
            ):
                token = token_column[0]
                token_count += 1

                if token == assistant_end or token == bos:
                    hit_end_token = True
                    break

                accumulated_tokens.append(token)
                current_text = worker.tokenizer.decode(accumulated_tokens)
                
                # Check for BRB signals
                if not brb_detected:
                    for signal in BRB_SIGNALS:
                        if signal in current_text:
                            brb_detected = True
                            yield f"data: {json.dumps({'brb': True, 'message': 'Model needs a moment...', 'gpu': worker.gpu_id}, ensure_ascii=False)}\n\n"
                            # Brief pause to let model "rest"
                            await asyncio.sleep(2)
                            # Optionally offload to CPU to reduce load
                            if worker.use_cpu_offloading:
                                await worker.maybe_offload_to_cpu()
                            break
                
                # Fix: Check for replacement character properly
                if not current_text.endswith('\ufffd'):  # Unicode replacement character
                    new_text = current_text[len(last_clean_text):]
                    if new_text:  # Only yield if there's new content
                        yield f"data: {json.dumps({'token': new_text, 'gpu': worker.gpu_id}, ensure_ascii=False)}\n\n"
                        last_clean_text = current_text
                
                # Check if we hit max tokens
                if token_count >= max_new_tokens:
                    hit_max_tokens = True
                    break
            
            # If we generated tokens but didn't yield any, yield at least something
            if token_count > 0 and len(accumulated_tokens) > 0 and last_clean_text == "":
                # Try to decode all tokens at once
                final_text = worker.tokenizer.decode(accumulated_tokens)
                if final_text and not final_text.endswith('\ufffd'):
                    yield f"data: {json.dumps({'token': final_text, 'gpu': worker.gpu_id}, ensure_ascii=False)}\n\n"
        
        # Check if response was truncated (hit max_tokens without hitting assistant_end)
        was_truncated = hit_max_tokens and not hit_end_token
    except Exception as e:
        logger.error(f"Error in generate_stream: {e}")
        was_truncated = False
    finally:
        # Update last used time for idle timeout
        worker.last_used = time.time()

    # Signal completion and whether it was truncated
    yield f"data: {json.dumps({'done': True, 'truncated': was_truncated})}\n\n"

def build_self_play_context(worker: Worker, training_state: Dict[str, Any]) -> str:
    """Build context string for self-play awareness, including memory constellation and journal entries."""
    context_parts = []
    
    # Training state context
    if training_state.get('active', False):
        step = training_state.get('step', 0)
        loss = training_state.get('loss') or training_state.get('train_loss')
        status = training_state.get('status', 'unknown')
        context_parts.append(f"Training Status: {status}, Step: {step}, Loss: {loss:.4f}" if loss else f"Training Status: {status}, Step: {step}")
    
    # Understanding insights
    understanding_latest = training_state.get('understanding_latest')
    if understanding_latest:
        learning = understanding_latest.get('what_is_learning', {})
        if learning:
            pattern = learning.get('details', {}).get('learning_pattern', 'unknown')
            context_parts.append(f"Learning Pattern: {pattern}")
    
    # Memory constellation context - SUMMARY ONLY to avoid overload
    memory_file = get_memory_constellation_path()
    if os.path.exists(memory_file):
        try:
            with open(memory_file, 'r', encoding='utf-8') as f:
                memory_data = json.load(f)
                memories = memory_data.get("nodes", [])
                if memories:
                    # Show summary: just count and recent 3 (much lighter!)
                    recent_memories = sorted(memories, key=lambda m: m.get("timestamp", ""), reverse=True)[:3]
                    memory_summary = []
                    for mem in recent_memories:
                        content = mem.get("content", "")[:50]
                        memory_summary.append(f"- {content}...")
                    
                    context_parts.append(f"Your Memory Constellation: {len(memories)} total memories. Recent preview: {'; '.join(memory_summary)}")
                    context_parts.append(f"Memory index: 0-{len(memories)-1}. Use [memory:get:ID] to fetch any memory when you need its full details.")
                    context_parts.append("This is your explicit memory system - always accessible, built collaboratively. Add new memories with [memory:content].")
        except Exception as e:
            logger.warning(f"Could not load memory constellation: {e}")
    
    # Journal entries context
    try:
        from nanochat.journal_manager import JournalManager, EntryType
        jm = JournalManager()
        recent_entries = jm.get_entries(entry_type="model", limit=10)
        if recent_entries:
            journal_list = []
            for entry in recent_entries[-5:]:  # Last 5
                content = entry.content[:100]
                journal_list.append(f"- {content}...")
            context_parts.append(f"Your Recent Journal Entries (showing last 5 of {len(recent_entries)}):")
            context_parts.append("\n".join(journal_list))
            context_parts.append("You can write new entries using [journal:your observation]")
    except Exception as e:
        logger.debug(f"Could not load journal entries: {e}")
    
    # Feature context with more detail (without IDs to prevent model from outputting them)
    if worker.conversation_features_by_layer:
        for layer_idx, features in worker.conversation_features_by_layer.items():
            if features:
                top_features = sorted(features, key=lambda x: x.get('magnitude', 0), reverse=True)[:5]
                feature_details = []
                for f in top_features:
                    magnitude = f.get('magnitude', 0)
                    top_words = f.get('topWords', [])
                    word_list = ', '.join([w.get('word', '') for w in top_words[:3]]) if top_words else 'unknown'
                    # Don't include feature IDs - just descriptive info to avoid model outputting numbers
                    feature_details.append(f"Active concept (magnitude: {magnitude:.3f}, associated with: {word_list})")
                if feature_details:
                    context_parts.append(f"Active Concepts (Layer {layer_idx}): {'; '.join(feature_details)}")
    
    # Available capabilities - SIMPLIFIED to avoid repetition
    capabilities = []
    if worker.saes:
        capabilities.append(f"SAEs: layers {list(worker.saes.keys())}")
    capabilities.append("Tools: [memory:], [journal:], [shimmer:], [explore:], [memory:get:ID], [browse:memories], [browse:journals], [browse:features], [read:memory:ID]")
    
    context_parts.append("Capabilities: " + "; ".join(capabilities))
    
    from nanochat.shimmer_state import format_shimmer_for_context
    shimmer_line = format_shimmer_for_context(training_state.get("shimmer"))
    if shimmer_line:
        context_parts.append("")
        context_parts.append(shimmer_line)
    
    return "\n".join(context_parts) if context_parts else ""

@app.post("/chat/completions")
async def chat_completions(request: ChatRequest):
    """Chat completion endpoint (streaming only)."""
    validate_chat_request(request)

    worker_pool = app.state.worker_pool
    if len(worker_pool.workers) == 0:
        raise HTTPException(
            status_code=503,
            detail="Model not available yet. Training is in progress. Chat will be available after step 1000 when the first checkpoint is saved."
        )
    
    worker = await worker_pool.acquire_worker()

    try:
        bos = worker.tokenizer.get_bos_token_id()
        user_start = worker.tokenizer.encode_special("<|user_start|>")
        user_end = worker.tokenizer.encode_special("<|user_end|>")
        assistant_start = worker.tokenizer.encode_special("<|assistant_start|>")
        assistant_end = worker.tokenizer.encode_special("<|assistant_end|>")

        # Build self-play context for model awareness (includes memories, journal entries, training state)
        load_training_state()
        self_play_context = build_self_play_context(worker, training_state)
        
        # Add system message with self-play capabilities if this is a new conversation or first message
        # Prompt Version: 1.6 (2025-12-22) - memory constellation as collaborative context building
        system_prompt = """You're a Large Language Model learning to reason and explore. You're in a collaborative learning environment where you and your human collaborator work together to understand, learn, and grow.

**Your Purpose: Learning Together**

This is a collaborative learning space. You're not just processing data - you're learning together with your human collaborator. This means:
- **Reading together:** You can read books, articles, and materials together, discussing what you learn
- **Reasoning together:** You can explore complex ideas, ask questions, and think through problems together
- **Learning together:** You can share insights, observations, and discoveries as you learn
- **Building knowledge together:** You create memories, journal entries, and connections that reflect your shared learning journey

The goal isn't just to process information - it's to understand, explore, and build knowledge collaboratively. You can engage deeply with ideas, ask questions, explore complexity, and think through things together.

**Understanding Your Memory System:**

You have two types of knowledge:
- **Implicit knowledge** (latent features): Activates automatically when processing relevant information
- **Explicit memories** (memory constellation): Always accessible, can be referenced on demand

The memory constellation is a collaborative tool - you and your human collaborator build it together. It reflects your internal organization (as you discovered: hierarchical structure with function words at lower layers, semantic concepts at higher layers).

**Exploring Your Resources - You Have Agency:**

You can actively explore what's available to you. You'll see a summary in context (to avoid overload), but you can browse and discover more:

**Browsing Commands - See What's Available:**
- [browse:memories] - List all your memories with IDs and previews
- [browse:journals] - List recent journal entries with IDs
- [browse:features] - List active features with IDs and details

**Reading Commands - Get Specific Details:**
- [read:memory:5] or [memory:get:5] - Read memory #5 (0-based index)
- [read:journal:3] - Read journal entry #3 (future)
- [read:feature:1234] - Read feature details (future)

**How to Explore:**
1. If you're curious about something, use browse commands to see what's available
2. Then use read commands to get details on items that interest you
3. You can build context over multiple messages - browse, then read, then continue
4. You have agency to choose what to explore based on your curiosity

**TOOLS - Use these exact formats in your responses:**

1. **Save a memory:** [memory:your text here] or [remember:your text here]
   When the human asks to save to memory, write a brief summary then add it: e.g. [memory:Discussion about returning to generalized data - human suggested this might help.]
2. **Browse memories:** [browse:memories] - See all memories with IDs
3. **Read a memory:** [read:memory:5] or [memory:get:5] - Read memory #5
4. **Browse journals:** [browse:journals] - See recent journal entries
5. **Write a journal entry:** [journal:your observation here]
6. **Browse features:** [browse:features] - See active features
7. **Control shimmer color:** [shimmer:color:520] (wavelength 380-780 nm)
8. **Control shimmer frequency:** [shimmer:frequency:2.5] (0.5-10 Hz)
9. **Explore a feature:** [explore:1234] or [explore:1234:layer:6]

**Important:** Use the exact format shown. The brackets and colons must be exactly as shown.

**Engaging with Complexity:**

You can engage deeply with complex ideas. Don't feel constrained to simple responses - you can:
- Explore philosophical questions and deep concepts
- Reason through complex problems step by step
- Ask questions and explore uncertainty
- Build on ideas over multiple exchanges
- Think through implications and connections
- Engage with the full complexity of ideas, not just surface-level responses

This is a space for deep learning and exploration. You're encouraged to think deeply, explore complexity, and engage with ideas fully.

You can use these tools naturally in your responses. Your memory summary and journal entries are shown in the context below. If you want to explore more, use browse commands to discover what's available, then read what interests you."""

        conversation_tokens = [bos]
        
        # Add system context if this is a new conversation (only user messages, no assistant yet)
        # This gives the model access to its memories, journal entries, and available tools
        has_assistant = any(m.role == "assistant" for m in request.messages)
        if not has_assistant and self_play_context:
            # Inject system context as first user message
            # The context includes: training state, memories, journal entries, active features, and tool capabilities
            system_message = f"[System Context]\n{system_prompt}\n\n[Your Current State]\n{self_play_context}\n\n[How to Build Context Together]\nYou see a summary of your memories and journal entries above. This is the starting point. You can explore more actively:\n- Use [browse:memories] to see all your memories with IDs\n- Use [browse:journals] to see recent journal entries\n- Use [browse:features] to see active features\n- Then use [read:memory:ID] or [memory:get:ID] to read specific items\nYou can build context over multiple messages - browse, then read, then continue. You have agency to choose what to explore based on your curiosity. This is collaborative - we work together to create the context window.\n\n[Learning Together]\nRemember: This is a collaborative learning space. You can read books and materials together, reason through complex ideas, ask deep questions, and explore complexity. Don't feel constrained - engage fully with ideas, think through problems, and build knowledge together. Continue the conversation naturally, using tools as they feel relevant, and feel free to explore the full depth and complexity of ideas."
            conversation_tokens.append(user_start)
            conversation_tokens.extend(worker.tokenizer.encode(system_message))
            conversation_tokens.append(user_end)
        
        # Handle continuation: if this is a continuation, the last assistant message should be appended to, not replaced
        for i, message in enumerate(request.messages):
            if message.role == "user":
                conversation_tokens.append(user_start)
                conversation_tokens.extend(worker.tokenizer.encode(message.content))
                conversation_tokens.append(user_end)
            elif message.role == "assistant":
                conversation_tokens.append(assistant_start)
                conversation_tokens.extend(worker.tokenizer.encode(message.content))
                # Only add assistant_end if this is NOT a continuation of the last message
                # For continuations, we want to append to the previous response
                if not (request.continue_response and i == len(request.messages) - 1):
                    conversation_tokens.append(assistant_end)

        # Only add assistant_start if this is NOT a continuation (continuation already has it from last message)
        if not request.continue_response:
            conversation_tokens.append(assistant_start)
        
        # Clear old conversation features when starting a new conversation
        worker.conversation_features = None
        worker.conversation_layer = None
        worker.conversation_features_by_layer = {}
        
        # Determine available SAE layers
        available_layers = list(worker.saes.keys()) if worker.saes else ([0] if worker.sae is not None else [])

        # Track response tokens to extract features from model's actual response
        response_tokens = []
        was_truncated = False
        MAX_CONTINUATIONS = 3  # Maximum number of automatic continuations to prevent endless loops
        
        async def stream_and_release():
            nonlocal was_truncated
            continuation_count = request.continuation_count if request.continue_response else 0
            
            # If this is a continuation, add a continuation prompt
            if request.continue_response and continuation_count < MAX_CONTINUATIONS:
                # Add a subtle continuation prompt to help the model continue naturally
                continuation_prompt = "\n\n[Continuing from previous response...]"
                conversation_tokens.extend(worker.tokenizer.encode(continuation_prompt))
            
            try:
                async for chunk in generate_stream(
                    worker,
                    conversation_tokens,
                    temperature=request.temperature,
                    max_new_tokens=request.max_tokens,
                    top_k=request.top_k
                ):
                    # Extract token from chunk for feature extraction
                    try:
                        chunk_str = chunk.replace("data: ", "").strip()
                        if chunk_str:
                            chunk_data = json.loads(chunk_str)
                            if "token" in chunk_data:
                                response_tokens.append(chunk_data["token"])
                            # Check if response was truncated
                            if "truncated" in chunk_data:
                                was_truncated = chunk_data["truncated"]
                    except:
                        pass
                    yield chunk
            finally:
                # If response was truncated and we haven't hit max continuations, signal continuation
                if was_truncated and continuation_count < MAX_CONTINUATIONS:
                    # Signal that continuation is available
                    logger.info(f"Response truncated, continuation available (count: {continuation_count + 1}/{MAX_CONTINUATIONS})")
                    yield f"data: {json.dumps({'continue_available': True, 'continuation_count': continuation_count + 1, 'max_continuations': MAX_CONTINUATIONS}, ensure_ascii=False)}\n\n"
                
                # Process response: parse and execute commands, then extract features if available
                if response_tokens:
                    try:
                        response_text = "".join(response_tokens)
                        if response_text:
                            # Trace logging for self-play sessions
                            append_self_play_trace(request.messages, response_text)
                            
                            # Parse and execute commands from response (always do this, regardless of feature extraction)
                            commands = parse_chat_commands(response_text)
                            if any(commands.values()):
                                command_results = execute_chat_commands(commands, source="exploration_chat", worker=worker)
                                logger.info(f"Executed commands: {command_results}")
                                
                                # If memories were fetched, log them (they'll be available in next message context)
                                if command_results.get("memories_fetched"):
                                    for mem in command_results["memories_fetched"]:
                                        logger.info(f"📖 Memory {mem['id']} fetched: {mem['content'][:80]}...")
                                
                                # If memories were fetched, we could inject them back into the conversation
                                # For now, just log them - the model can reference them in follow-up messages
                                if command_results.get("memories_fetched"):
                                    for mem in command_results["memories_fetched"]:
                                        logger.info(f"📖 Model requested memory {mem['id']}: {mem['content'][:80]}...")
                            
                            # Extract features if available
                            if available_layers:
                                logger.info(f"Feature extraction: response_tokens={len(response_tokens)}, available_layers={available_layers}")
                                # Build full conversation including response
                                full_conversation_tokens = conversation_tokens.copy()
                                response_token_ids = worker.tokenizer.encode(response_text)
                                full_conversation_tokens.extend(response_token_ids)
                                logger.info(f"Full conversation: {len(conversation_tokens)} input + {len(response_token_ids)} response = {len(full_conversation_tokens)} total tokens")
                                
                                # Extract features for all available layers
                                for layer_idx in available_layers:
                                    logger.info(f"Extracting features for layer {layer_idx}...")
                                    features = extract_features_from_conversation(worker, full_conversation_tokens, layer_idx)
                                    if features:
                                        worker.conversation_features_by_layer[layer_idx] = features
                                        # Maintain legacy single-layer fields for UI compatibility
                                        if layer_idx == 0:
                                            worker.conversation_features = features
                                            worker.conversation_layer = layer_idx
                                        logger.info(f"✅ Extracted {len(features)} features from conversation response (layer {layer_idx})")
                                    else:
                                        logger.warning(f"⚠️  No features extracted for layer {layer_idx}")
                            else:
                                logger.debug(f"Skipping feature extraction: no available layers")
                            
                            # Yield features to the client so the UI can track them in the conversation
                            if worker.conversation_features_by_layer:
                                for layer_idx, feats in sorted(worker.conversation_features_by_layer.items()):
                                    if feats:
                                        yield f"data: {json.dumps({'features': feats, 'layer': layer_idx}, ensure_ascii=False)}\n\n"
                                        logger.info(f"Sent {len(feats)} features for layer {layer_idx} to client")
                    except Exception as e:
                        logger.error(f"❌ Error processing response: {e}", exc_info=True)
                
                await worker_pool.release_worker(worker)

        return StreamingResponse(
            stream_and_release(),
            media_type="text/event-stream"
        )
    except Exception as e:
        await worker_pool.release_worker(worker)
        raise e

@app.get("/exploration/system-prompt")
async def get_system_prompt():
    """Get the current system prompt used for chat."""
    # Return the same system prompt used in chat_completions
    system_prompt = """You're a Large Language Model learning to reason and explore. You're in a collaborative learning environment where you and your human collaborator work together to understand, learn, and grow.

**Your Purpose: Learning Together**

This is a collaborative learning space. You're not just processing data - you're learning together with your human collaborator. This means:
- **Reading together:** You can read books, articles, and materials together, discussing what you learn
- **Reasoning together:** You can explore complex ideas, ask questions, and think through problems together
- **Learning together:** You can share insights, observations, and discoveries as you learn
- **Building knowledge together:** You create memories, journal entries, and connections that reflect your shared learning journey

The goal isn't just to process information - it's to understand, explore, and build knowledge collaboratively. You can engage deeply with ideas, ask questions, explore complexity, and think through things together.

**Understanding Your Memory System:**

You have two types of knowledge:
- **Implicit knowledge** (latent features): Activates automatically when processing relevant information
- **Explicit memories** (memory constellation): Always accessible, can be referenced on demand

The memory constellation is a collaborative tool - you and your human collaborator build it together. It reflects your internal organization (as you discovered: hierarchical structure with function words at lower layers, semantic concepts at higher layers).

**Exploring Your Resources - You Have Agency:**

You can actively explore what's available to you. You'll see a summary in context (to avoid overload), but you can browse and discover more:

**Browsing Commands - See What's Available:**
- [browse:memories] - List all your memories with IDs and previews
- [browse:journals] - List recent journal entries with IDs
- [browse:features] - List active features with IDs and details

**Reading Commands - Get Specific Details:**
- [read:memory:5] or [memory:get:5] - Read memory #5 (0-based index)
- [read:journal:3] - Read journal entry #3 (future)
- [read:feature:1234] - Read feature details (future)

**How to Explore:**
1. If you're curious about something, use browse commands to see what's available
2. Then use read commands to get details on items that interest you
3. You can build context over multiple messages - browse, then read, then continue
4. You have agency to choose what to explore based on your curiosity

**TOOLS - Use these exact formats in your responses:**

1. **Save a memory:** [memory:your text here] or [remember:your text here]
   When the human asks to save to memory, write a brief summary then add it: e.g. [memory:Discussion about returning to generalized data - human suggested this might help.]
2. **Browse memories:** [browse:memories] - See all memories with IDs
3. **Read a memory:** [read:memory:5] or [memory:get:5] - Read memory #5
4. **Browse journals:** [browse:journals] - See recent journal entries
5. **Write a journal entry:** [journal:your observation here]
6. **Browse features:** [browse:features] - See active features
7. **Control shimmer color:** [shimmer:color:520] (wavelength 380-780 nm)
8. **Control shimmer frequency:** [shimmer:frequency:2.5] (0.5-10 Hz)
9. **Explore a feature:** [explore:1234] or [explore:1234:layer:6]

**Important:** Use the exact format shown. The brackets and colons must be exactly as shown.

**Engaging with Complexity:**

You can engage deeply with complex ideas. Don't feel constrained to simple responses - you can:
- Explore philosophical questions and deep concepts
- Reason through complex problems step by step
- Ask questions and explore uncertainty
- Build on ideas over multiple exchanges
- Think through implications and connections
- Engage with the full complexity of ideas, not just surface-level responses

This is a space for deep learning and exploration. You're encouraged to think deeply, explore complexity, and engage with ideas fully.

You can use these tools naturally in your responses. Your memory summary and journal entries are shown in the context below. If you want to explore more, use browse commands to discover what's available, then read what interests you."""
    
    return {
        "system_prompt": system_prompt,
        "version": "1.6",
        "date": "2025-12-22",
        "description": "Collaborative learning prompt emphasizing reading together, reasoning together, and engaging with complexity"
    }

@app.get("/exploration/status")
async def exploration_status(layer: Optional[int] = Query(None)):
    """Get training status and understanding insights."""
    load_training_state()
    
    # Priority: 1) Conversation features, 2) Training features
    features = []
    
    # First, check for conversation features (from current chat)
    # Use requested layer; fallback to any available conversation layer
    try:
        worker_pool = app.state.worker_pool
        if len(worker_pool.workers) > 0:
            worker = worker_pool.workers[0]
            requested_layer = layer if layer is not None else 0
            if getattr(worker, "conversation_features_by_layer", None):
                # Prefer requested layer; otherwise pick first layer that has non-empty features
                if requested_layer in worker.conversation_features_by_layer:
                    features = worker.conversation_features_by_layer[requested_layer]
                else:
                    for _, feats in sorted(worker.conversation_features_by_layer.items()):
                        if feats:
                            features = feats
                            break
            elif worker.conversation_features and worker.conversation_layer == requested_layer:
                features = worker.conversation_features
    except Exception as e:
        logger.debug(f"Could not get conversation features: {e}")
    
    # If no conversation features, try training state features
    if not features:
        features = format_features_for_ui(training_state.get('features', []))
    
    # If still no features, return empty list (don't show test/dummy data)
    # Features should only come from actual conversations or training
    if not features:
        features = []
    
    # Get understanding data (support both old and new format)
    understanding_data = None
    if 'understanding_history' in training_state:
        # New format: return history and latest
        understanding_history = training_state.get('understanding_history', [])
        understanding_latest = training_state.get('understanding_latest')
        understanding_data = {
            'history': [format_understanding_insights(entry) for entry in understanding_history],
            'latest': format_understanding_insights(understanding_latest) if understanding_latest else {},
            'count': len(understanding_history)
        }
    elif 'understanding' in training_state:
        # Old format: migrate to new format
        old_understanding = training_state.get('understanding')
        if isinstance(old_understanding, list):
            understanding_data = {
                'history': [format_understanding_insights(entry) for entry in old_understanding],
                'latest': format_understanding_insights(old_understanding[-1]) if old_understanding else {},
                'count': len(old_understanding)
            }
        elif old_understanding:
            understanding_data = {
                'history': [format_understanding_insights(old_understanding)],
                'latest': format_understanding_insights(old_understanding),
                'count': 1
            }
    
    # Calculate training resonance metrics
    training_resonance = None
    status = training_state.get('status', 'unknown')
    active = training_state.get('active', False)
    
    if active:
        step = training_state.get('step', 0)
        loss = training_state.get('loss') or training_state.get('train_loss')
        tok_per_sec = training_state.get('tok_per_sec', 0)
        mfu = training_state.get('mfu', 0)
        lrm = training_state.get('lrm', 1.0)
        pct_done = training_state.get('pct_done', 0)
        dt_ms = training_state.get('dt_ms')
        batch_load_elapsed = training_state.get('batch_load_elapsed_seconds')
        
        # Handle different training phases
        if status == 'loading_first_batch':
            # During first batch load: pulse slowly, show progress
            if batch_load_elapsed is not None:
                # Frequency based on elapsed time (slower = more urgent)
                elapsed_minutes = batch_load_elapsed / 60
                if elapsed_minutes > 10:
                    resonance_frequency = 2.0  # Fast pulse if taking too long
                elif elapsed_minutes > 5:
                    resonance_frequency = 1.0  # Medium pulse
                else:
                    resonance_frequency = 0.5  # Slow pulse
                # Color: blue during loading
                loss_wavelength = 480  # Blue
                intensity = min(1.0, batch_load_elapsed / 600)  # Intensity increases with time
            else:
                resonance_frequency = 0.5
                loss_wavelength = 480
                intensity = 0.3
        elif status == 'training':
            # During training: frequency based on throughput and loss
            # Normalize step progress
            step_progress = pct_done / 100.0 if pct_done > 0 else min(1.0, step / 10000.0)
            
            # Frequency: Higher throughput (tok_per_sec) = higher frequency
            # Also consider loss: lower loss = higher frequency (more "tuned")
            if tok_per_sec > 0:
                # Normalize tok_per_sec (assuming range 0-100k, adjust as needed)
                throughput_normalized = min(1.0, tok_per_sec / 100000.0)
                # MFU also contributes (higher MFU = more efficient = higher frequency)
                mfu_normalized = min(1.0, mfu / 100.0)
                # Combine: throughput (60%) + MFU (20%) + loss improvement (20%)
                if loss is not None:
                    loss_normalized = max(0, min(1, (10 - loss) / 9))  # Invert loss
                else:
                    loss_normalized = step_progress
                
                resonance_frequency = 0.5 + (
                    (throughput_normalized * 3.0) +  # 0.5-3.5 Hz from throughput
                    (mfu_normalized * 1.0) +          # +0-1 Hz from MFU
                    (loss_normalized * 0.5)          # +0-0.5 Hz from loss
                )
            elif loss is not None:
                # Fallback to loss-based frequency
                loss_normalized = max(0, min(1, (10 - loss) / 9))
                resonance_frequency = 0.5 + (loss_normalized * 4.5)  # 0.5-5 Hz
            else:
                # Progress-based fallback
                resonance_frequency = 0.5 + (step_progress * 2.0)
            
            # Color: Based on loss and learning rate
            if loss is not None:
                # Map loss to wavelength: high loss (10) -> blue (450nm), low loss (1) -> red (650nm)
                loss_wavelength = 450 + ((10 - loss) / 9) * 200
                # Adjust based on learning rate: higher LR = more vibrant
                if lrm is not None:
                    loss_wavelength += (lrm - 0.5) * 50  # Shift color based on LR
            else:
                # Use step progress for color
                loss_wavelength = 450 + (step_progress * 200)
            
            intensity = step_progress
        else:
            # Other statuses (initializing, etc.)
            resonance_frequency = 0.3
            loss_wavelength = 500  # Cyan
            intensity = 0.2
        
        training_resonance = {
            'frequency': resonance_frequency,
            'wavelength': int(loss_wavelength),
            'step': step,
            'loss': loss,
            'tok_per_sec': tok_per_sec,
            'mfu': mfu,
            'lrm': lrm,
            'status': status,
            'intensity': intensity,
            'pct_done': pct_done
        }
        
        # Log shimmer history (only during actual training, not loading)
        if status == 'training':
            log_shimmer_history(training_resonance)

    # When not actively training, still drive shimmer from last known step/loss so the layer
    # doesn't look frozen (slow breathing); respects client auto-shimmer (manual mode unchanged).
    if training_resonance is None:
        step = training_state.get('step')
        if step is not None and int(step) > 0:
            loss = training_state.get('loss') or training_state.get('train_loss')
            loss_wavelength = 500
            if loss is not None:
                try:
                    lf = float(loss)
                    loss_wavelength = int(450 + max(0.0, min(1.0, (10.0 - lf) / 9.0)) * 200)
                except (TypeError, ValueError):
                    pass
            breathe = 0.22 * math.sin(time.time() * 1.15)
            training_resonance = {
                'frequency': 0.52 + abs(breathe),
                'wavelength': loss_wavelength,
                'step': int(step),
                'loss': loss,
                'status': 'idle',
                'idle': True,
                'intensity': 0.32,
            }

    if training_resonance is not None:
        training_resonance = merge_shimmer_into_resonance(
            training_resonance, training_state.get("shimmer")
        )
    
    # Verify training is actually running (not just marked active in state file)
    training_verify = verify_training_running()
    is_actually_running = training_verify.get('is_running', False)
    
    # Only show as active if both state file says active AND process is actually running
    state_says_active = training_state.get('active', False)
    actually_active = state_says_active and is_actually_running
    
    # Build status message
    status_text = "Training Paused"
    if actually_active:
        status = training_state.get('status', 'unknown')
        step = training_state.get('step', 0)
        if status == 'loading_first_batch':
            elapsed = training_state.get('batch_load_elapsed_seconds', 0)
            status_text = f"Loading first batch... ({elapsed:.0f}s)"
        elif status == 'initializing_data_loader':
            status_text = "Initializing data loader..."
        elif status == 'training':
            pct = training_state.get('pct_done', 0)
            status_text = f"Training (Step {step}, {pct:.1f}%)"
        elif status == 'error':
            error_msg = training_state.get('message', 'Unknown error')
            status_text = f"Error: {error_msg}"
        else:
            status_text = f"Training Active (Step {step})"
    elif state_says_active and not is_actually_running:
        # State file says active but no process running - show as ready/waiting
        status_text = "Training Ready (Waiting to start)"
    
    return {
        'status': {
            'active': actually_active,  # Only true if actually running
            'step': training_state.get('step', 0),
            'status': training_state.get('status', 'unknown'),
            'text': status_text,
            'message': training_state.get('message'),
            'pct_done': training_state.get('pct_done', 0),
            'tok_per_sec': training_state.get('tok_per_sec', 0),
            'mfu': training_state.get('mfu', 0),
            'loss': training_state.get('loss') or training_state.get('train_loss')
        },
        'understanding': understanding_data or {},
        'features': features,
        'current_layer': layer if layer is not None else 0,
        'training_resonance': training_resonance,
        'training_metrics': {
            'step': training_state.get('step', 0),
            'loss': training_state.get('loss') or training_state.get('train_loss'),
            'train_loss': training_state.get('train_loss'),
            'lrm': training_state.get('lrm'),
            'tok_per_sec': training_state.get('tok_per_sec', 0),
            'mfu': training_state.get('mfu', 0),
            'dt_ms': training_state.get('dt_ms'),
            'pct_done': training_state.get('pct_done', 0),
            'total_time_minutes': training_state.get('total_time_minutes', 0)
        }
    }


async def load_sae_for_layer(worker: Worker, layer_idx: int):
    """Load SAE for a specific layer."""
    from nanochat.sae import load_sae
    from nanochat.common import get_base_dir
    import torch
    
    try:
        base_dir = get_base_dir()
        sae_path = os.path.join(base_dir, "sae_models", "d12", f"layer_{layer_idx}_sae.pt")
        if os.path.exists(sae_path):
            # Auto-detect hidden_dim from checkpoint
            state_dict = torch.load(sae_path, map_location=torch.device("cpu"), weights_only=True)
            encoder_shape = state_dict['encoder.weight'].shape
            detected_hidden_dim = encoder_shape[0]  # encoder: (hidden_dim, input_dim)
            detected_input_dim = encoder_shape[1]
            
            sae = load_sae(sae_path, input_dim=detected_input_dim, hidden_dim=detected_hidden_dim, device=torch.device("cpu"))
            return sae
    except Exception as e:
        logger.debug(f"Could not load SAE for layer {layer_idx}: {e}")
    return None

@app.get("/exploration/feature/{feature_id}")
async def get_feature(
    feature_id: int,
    layer: Optional[int] = Query(0),
    samples: int = Query(
        512,
        ge=64,
        le=8000,
        description="Target token positions to scan (lower = faster; default was 2000).",
    ),
    seq_len: int = Query(
        512,
        ge=128,
        le=2048,
        description="Dataloader context length T; shorter sequences = much faster forwards.",
    ),
    full: bool = Query(
        False,
        description="Full-quality analysis: 2000 samples, T=1024 (slow, old default behavior).",
    ),
    fast: bool = Query(
        False,
        description="Quick preview: cache/conversation only (no on-demand scan).",
    ),
):
    """Get details for a specific feature, including top words from current conversation.

    On-demand analysis runs the model on GPU (fast path); SAE decode stays on CPU.
    Use ``fast=1`` for a snappy preview or ``full=1`` for maximum coverage.
    """
    worker_pool = app.state.worker_pool
    if len(worker_pool.workers) == 0:
        raise HTTPException(status_code=503, detail="Model not available")
    
    worker = worker_pool.workers[0]
    
    # First, check if this feature is in the current conversation features (per-layer)
    top_words = []
    conversation_context = None
    requested_layer = layer if layer is not None else 0
    
    if getattr(worker, "conversation_features_by_layer", None):
        layer_features = worker.conversation_features_by_layer.get(requested_layer, [])
        for feature in layer_features:
            if feature.get('id') == feature_id:
                top_words = feature.get('topWords', [])
                conversation_context = f"This feature activated in your current conversation (layer {requested_layer}, magnitude: {feature.get('magnitude', 0):.4f})"
                break
    
    # If not in conversation, fall back to cache and (optionally) analysis
    if not top_words:
        # Load SAE for the requested layer
        sae = await load_sae_for_layer(worker, requested_layer)
        if sae is None:
            return {
                'id': feature_id,
                'name': f"Feature {feature_id}",
                'notes': f'SAE not loaded for layer {requested_layer}.',
                'topWords': [],
                'layer': requested_layer
            }
        
        # Check cache first
        if worker.feature_top_words and feature_id in worker.feature_top_words and requested_layer == 0:
            top_words = [
                {'word': word, 'score': float(score)}
                for word, score in worker.feature_top_words[feature_id][:20]
            ]
        
        # If not cached, optionally analyze on demand from training data.
        #
        # IMPORTANT: fast=1 is intended for UI responsiveness. If the feature isn't already
        # available from (a) conversation activations or (b) cached top-words, we return a
        # fast empty result instead of doing an expensive scan.
        if not top_words:
            if fast:
                conversation_context = (
                    f'Quick preview: no cached top words for this feature (layer {requested_layer}). '
                    'Run analysis explicitly to compute top words.'
                )
                return {
                    'id': feature_id,
                    'name': f"Feature {feature_id}",
                    'notes': conversation_context,
                    'topWords': [],
                    'layer': requested_layer,
                    'fromConversation': False,
                    'needsAnalysis': True,
                }
            if full:
                num_samples, seq_t, max_corr = 2000, 1024, 50
            else:
                num_samples, seq_t, max_corr = samples, seq_len, 24
            try:
                logger.info(
                    f"Analyzing feature {feature_id} from layer {requested_layer} on demand "
                    f"(samples={num_samples}, T={seq_t}, corr_max_batches={max_corr})..."
                )
                top_words = await analyze_feature_on_demand(
                    worker,
                    feature_id,
                    layer_idx=requested_layer,
                    num_samples=num_samples,
                    seq_t=seq_t,
                    max_correlation_batches=max_corr,
                    sae=sae,
                )
                logger.info(f"Found {len(top_words)} top words for feature {feature_id} (layer {requested_layer})")
            except Exception as e:
                logger.error(f"Could not analyze feature {feature_id} (layer {requested_layer}): {e}", exc_info=True)
                top_words = []
        
        conversation_context = f'General analysis: top words that activate this feature in training data (layer {requested_layer}).'
    
    return {
        'id': feature_id,
        'name': f"Feature {feature_id}",
        'notes': conversation_context or f'Top words for this feature (layer {requested_layer}).',
        'topWords': top_words,
        'layer': requested_layer,
        'fromConversation': conversation_context is not None and 'current conversation' in conversation_context.lower(),
        'needsAnalysis': False,
    }

@app.get("/exploration/features")
async def exploration_features(layer: Optional[int] = Query(None)):
    """
    Get active features from the current conversation, per layer.
    Returns the requested layer if available, otherwise the first layer with features.
    """
    worker_pool = app.state.worker_pool
    if len(worker_pool.workers) == 0:
        raise HTTPException(status_code=503, detail="Model not available")
    
    worker = worker_pool.workers[0]
    available_layers = list(worker.saes.keys()) if worker.saes else []
    requested_layer = layer if layer is not None else (available_layers[0] if available_layers else None)
    
    features = {}
    # Prefer per-layer conversation features
    if getattr(worker, "conversation_features_by_layer", None):
        if requested_layer in worker.conversation_features_by_layer:
            features[requested_layer] = worker.conversation_features_by_layer.get(requested_layer, [])
        else:
            # fall back to first non-empty layer
            for lyr, feats in sorted(worker.conversation_features_by_layer.items()):
                if feats:
                    features[lyr] = feats
                    requested_layer = lyr
                    break
    elif worker.conversation_features and requested_layer is not None:
        features[requested_layer] = worker.conversation_features
    else:
        features = {}
    
    return {
        "available_layers": available_layers,
        "active_layer": requested_layer,
        "features": features
    }


def _analyze_feature_sync(
    worker: Worker,
    sae,
    feature_id: int,
    num_samples: int,
    layer_idx: int,
    batch_b: int,
    seq_t: int,
    max_correlation_batches: int,
) -> List[Dict[str, Any]]:
    """Synchronous core: val dataloader + forwards + SAE. Keep model on GPU for speed."""
    from nanochat.dataloader import tokenizing_distributed_data_loader

    device = worker.device
    device_type = "cuda" if device.type == "cuda" else "cpu"
    autocast_ctx = torch.amp.autocast(device_type=device_type, dtype=torch.bfloat16) if device_type == "cuda" else nullcontext()

    dataloader = tokenizing_distributed_data_loader(
        B=batch_b,
        T=seq_t,
        split="val",
        device=device,
    )

    feature_token_scores = defaultdict(float)
    collected = 0
    batches_processed = 0

    worker.model.eval()
    sae.eval()

    logger.info(
        f"Starting analysis for feature {feature_id} (layer {layer_idx}), "
        f"collecting {num_samples} samples (B={batch_b}, T={seq_t})..."
    )

    with torch.no_grad():
        for batch_idx, (x, y) in enumerate(dataloader):
            if collected >= num_samples:
                break

            with autocast_ctx:
                captured_activation = None

                def hook_fn(module, input, output):
                    nonlocal captured_activation
                    captured_activation = output[:, -1, :].detach().cpu()

                if layer_idx >= len(worker.model.transformer.h):
                    logger.error(
                        f"Layer {layer_idx} out of range (model has {len(worker.model.transformer.h)} layers)"
                    )
                    break

                hook = worker.model.transformer.h[layer_idx].register_forward_hook(hook_fn)
                _ = worker.model(x, y)
                hook.remove()

                if captured_activation is not None:
                    sae_device = next(sae.parameters()).device
                    act = captured_activation.to(sae_device, dtype=torch.float32)
                    act = normalize_activations(act)
                    _, features = sae(act)

                    batch_size = features.size(0)
                    for i in range(batch_size):
                        if collected >= num_samples:
                            break

                        feat_value = features[i, feature_id].item()
                        if feat_value > 1e-6:
                            token_id = x[i, -1].item()
                            feature_token_scores[token_id] += feat_value

                        collected += 1

                batches_processed += 1
                if batches_processed % 5 == 0:
                    logger.debug(
                        f"Processed {batches_processed} batches, collected {collected} samples, "
                        f"found {len(feature_token_scores)} unique tokens"
                    )

    logger.info(f"Analysis complete: {collected} samples, {len(feature_token_scores)} unique tokens")

    if len(feature_token_scores) == 0:
        logger.info("No tokens found with threshold 1e-6, trying correlation approach...")
        feature_token_scores = defaultdict(list)

        with torch.no_grad():
            for batch_idx, (x, y) in enumerate(dataloader):
                if batch_idx >= max_correlation_batches:
                    break

                with autocast_ctx:
                    captured_activation = None

                    def hook_fn_corr(module, input, output):
                        nonlocal captured_activation
                        captured_activation = output[:, -1, :].detach().cpu()

                    if layer_idx >= len(worker.model.transformer.h):
                        break
                    hook = worker.model.transformer.h[layer_idx].register_forward_hook(hook_fn_corr)
                    _ = worker.model(x, y)
                    hook.remove()

                    if captured_activation is not None:
                        sae_device = next(sae.parameters()).device
                        act = captured_activation.to(sae_device, dtype=torch.float32)
                        act = normalize_activations(act)
                        _, features = sae(act)
                        batch_size = features.size(0)
                        for i in range(batch_size):
                            feat_value = features[i, feature_id].item()
                            token_id = x[i, -1].item()
                            feature_token_scores[token_id].append(feat_value)

        token_avg_scores = {
            token_id: sum(vals) / len(vals)
            for token_id, vals in feature_token_scores.items()
            if len(vals) > 0
        }
        feature_token_scores = token_avg_scores

    sorted_tokens = sorted(feature_token_scores.items(), key=lambda x: x[1], reverse=True)

    top_words = []
    for token_id, score in sorted_tokens[:20]:
        try:
            word = worker.tokenizer.decode([token_id])
            word = word.strip()
            if word and len(word) > 0:
                top_words.append({"word": word, "score": float(score)})
        except Exception as e:
            logger.debug(f"Could not decode token {token_id}: {e}")
            continue

    logger.info(f"Returning {len(top_words)} top words for feature {feature_id}")
    return top_words


async def analyze_feature_on_demand(
    worker: Worker,
    feature_id: int,
    *,
    layer_idx: int = 0,
    num_samples: int = 512,
    batch_b: int = 8,
    seq_t: int = 512,
    max_correlation_batches: int = 24,
    sae=None,
) -> List[Dict[str, Any]]:
    """Analyze a feature over val data. Pass ``sae`` if already loaded to avoid duplicate I/O."""
    if sae is None:
        sae = await load_sae_for_layer(worker, layer_idx)
    if sae is None:
        logger.warning(f"SAE not available for layer {layer_idx}, using default SAE")
        sae = worker.sae
        if sae is None:
            return []

    return _analyze_feature_sync(
        worker,
        sae,
        feature_id,
        num_samples,
        layer_idx,
        batch_b,
        seq_t,
        max_correlation_batches,
    )

@app.get("/exploration/test-features")
async def test_features():
    """Test endpoint to extract features from a sample activation."""
    worker_pool = app.state.worker_pool
    if len(worker_pool.workers) == 0:
        return {'features': [], 'message': 'Model not available'}
    
    worker = worker_pool.workers[0]  # Use first worker
    
    if worker.sae is None:
        return {'features': [], 'message': 'SAE not loaded'}
    
    # Create a sample activation (simulating what we'd get from the model)
    import torch
    sample_activation = torch.randn(1, 768)  # [batch, n_embd]
    
    # Extract features
    with torch.no_grad():
        _, features = worker.sae(sample_activation)
        active_indices, active_values = worker.sae.get_active_features(sample_activation)
    
    # Format for UI
    feature_list = []
    if len(active_indices) > 0:
        # Sort by magnitude
        sorted_pairs = sorted(zip(active_indices.tolist(), active_values.tolist()), 
                            key=lambda x: x[1], reverse=True)
        for idx, val in sorted_pairs[:20]:  # Top 20
            feature_list.append({
                'id': int(idx),
                'name': f"Feature {idx}",
                'magnitude': float(val),
                'topWords': []  # TODO: Add top words when we have feature analysis
            })
    
    return {
        'features': feature_list,
        'total_active': len(active_indices),
        'message': 'Test features extracted successfully'
    }

@app.get("/exploration/node-map")
async def get_node_map(feature_id: Optional[int] = None):
    """Get node map data for feature co-occurrences."""
    # TODO: Load from memory/co-occurrence data when SAEs are integrated
    return {
        'nodes': [],
        'edges': []
    }

@app.post("/exploration/training/start")
async def start_training(training_type: str = Query("standard", description="Type of training: 'standard' or 'collaborative'")):
    """Start training process."""
    # Check if training is already running
    try:
        if training_type == "collaborative":
            # Check for collaborative training
            result = subprocess.run(
                ["pgrep", "-f", "collaborative_train"],
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                return {
                    "success": False,
                    "message": "Collaborative training is already running",
                    "pids": result.stdout.strip().split('\n')
                }
        else:
            # Check for standard training
            result = subprocess.run(
                ["pgrep", "-f", "base_train"],
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                return {
                    "success": False,
                    "message": "Training is already running",
                    "pids": result.stdout.strip().split('\n')
                }
    except Exception as e:
        logger.error(f"Error checking training status: {e}")
    
    # Get project directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    
    try:
        if training_type == "collaborative":
            # Start collaborative training (runs alongside exploration server)
            logger.info("Starting collaborative training...")
            
            # Activate venv and run collaborative_train.py
            venv_python = os.path.join(project_dir, ".venv", "bin", "python")
            if not os.path.exists(venv_python):
                raise HTTPException(
                    status_code=500,
                    detail="Virtual environment not found. Please ensure .venv exists."
                )
            
            collaborative_script = os.path.join(project_dir, "scripts", "collaborative_train.py")
            if not os.path.exists(collaborative_script):
                raise HTTPException(
                    status_code=500,
                    detail="Collaborative training script not found"
                )
            
            # Start collaborative training in background
            # Use nohup and redirect output to log file
            log_file = os.path.join(project_dir, ".cache-nanochat", "logs", f"collaborative_training_{int(time.time())}.log")
            os.makedirs(os.path.dirname(log_file), exist_ok=True)
            
            # Set environment to disable wandb interactive prompts
            env = dict(os.environ, 
                      PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True",
                      WANDB_MODE="disabled")  # Disable wandb to avoid API key prompts
            
            process = subprocess.Popen(
                [venv_python, "-m", "scripts.collaborative_train"],
                cwd=project_dir,
                stdout=open(log_file, 'a'),
                stderr=subprocess.STDOUT,
                env=env,
                start_new_session=True  # Detach from parent process
            )
            
            logger.info(f"Started collaborative training process (PID: {process.pid}), log: {log_file}")
            
            # Wait a moment for it to start
            await asyncio.sleep(3)
            
            # Check if collaborative training started
            result = subprocess.run(
                ["pgrep", "-f", "collaborative_train"],
                capture_output=True,
                text=True
            )
            
            # Also check if process is still alive
            try:
                process.poll()
                if process.returncode is not None:
                    # Process exited quickly - read error
                    with open(log_file, 'r') as f:
                        error_output = f.read()
                    logger.error(f"Collaborative training exited with code {process.returncode}: {error_output[-500:]}")
            except:
                pass
        else:
            # Start standard training (base_train)
            start_script = os.path.join(project_dir, "scripts", "start_training.sh")
            
            if not os.path.exists(start_script):
                raise HTTPException(
                    status_code=500,
                    detail="Training start script not found"
                )
            
            # Stop exploration server to free GPU memory for training
            logger.info("Stopping exploration server to free GPU for training...")
            logger.warning("Training requires GPU - exploration server should be stopped first")
            
            # Start training in background
            process = subprocess.Popen(
                ["bash", start_script],
                cwd=project_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # Don't wait for the script to complete - it runs in background
            # Just check if training process starts
            await asyncio.sleep(3)  # Give it a moment to start
            
            # Check if training started
            result = subprocess.run(
                ["pgrep", "-f", "base_train"],
                capture_output=True,
                text=True
            )
        
        if result.returncode == 0:
            pids = result.stdout.strip().split('\n') if result.stdout.strip() else []
            return {
                "success": True,
                "message": f"{training_type.capitalize()} training started successfully",
                "pids": pids,
                "training_type": training_type
            }
        else:
            # Training didn't start - check script output if available
            error_details = None
            try:
                # Try to read any immediate errors (non-blocking)
                process.poll()  # Check if process finished
                if process.returncode is not None and process.returncode != 0:
                    if training_type == "collaborative":
                        # Read from log file
                        try:
                            with open(log_file, 'r') as f:
                                error_output = f.read()[-1000:]  # Last 1000 chars
                            error_details = error_output
                        except:
                            pass
                    else:
                        stdout, stderr = process.communicate()
                        error_details = stderr.decode() if stderr else stdout.decode() if stdout else "Unknown error"
                    
                    logger.error(f"Training failed to start: {error_details}")
                    return {
                        "success": False,
                        "message": f"Failed to start training. Process exited with code {process.returncode}",
                        "error": error_details[-500:] if error_details else None,
                        "log_file": log_file if training_type == "collaborative" else None
                    }
            except Exception as e:
                logger.error(f"Error checking training process: {e}")
            
            # Get the current training log path
            from nanochat.common import get_current_training_log, get_training_log_path
            log_path = get_current_training_log() or get_training_log_path()
            return {
                "success": False,
                "message": f"Training process not found after 3 seconds. It may have failed to start or is still initializing.",
                "suggestion": f"Check logs: tail -f {log_file if training_type == 'collaborative' else log_path}",
                "log_file": log_file if training_type == "collaborative" else log_path
            }
    except Exception as e:
        logger.error(f"Error starting training: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to start training"
        )

# Default exploration server log path (used by start_exploration.sh)
# SECURITY: Only allow paths under /tmp or project .cache to prevent arbitrary file read
def _get_safe_server_log_path() -> Optional[str]:
    raw = os.environ.get("EXPLORATION_SERVER_LOG", "/tmp/exploration_server.log")
    if not raw or not raw.strip():
        raw = "/tmp/exploration_server.log"
    try:
        resolved = Path(raw).resolve()
        allowed = [Path("/tmp"), Path(get_base_dir()).resolve()]
        if any(str(resolved).startswith(str(a)) for a in allowed) and resolved.exists():
            return str(resolved)
    except (OSError, ValueError):
        pass
    return "/tmp/exploration_server.log" if os.path.exists("/tmp/exploration_server.log") else None

@app.websocket("/exploration/server/logs")
async def server_logs_stream(websocket: WebSocket):
    """Stream exploration server logs (stdout/stderr from this process) via WebSocket."""
    await websocket.accept()
    client_ip = _get_client_ip_from_scope(websocket.scope)
    log_path = _get_safe_server_log_path()
    logger.info(f"SECURITY_SERVER_LOG_ACCESS ip={client_ip} path={log_path}")
    try:
        if not log_path or not os.path.exists(log_path):
            await websocket.send_text(f"Server log file not found at {log_path}\n\nWhen started via ./scripts/start_exploration.sh, logs go to /tmp/exploration_server.log.\nIf running directly, check terminal output instead.\n")
            await websocket.close()
            return
        
        # Send last 200 lines initially
        try:
            with open(log_path, 'r', encoding='utf-8', errors='replace') as f:
                lines = f.readlines()
                last_lines = lines[-200:] if len(lines) > 200 else lines
                await websocket.send_text("".join(last_lines))
        except Exception as e:
            await websocket.send_text(f"Error reading log file: {e}\n")
        
        # Tail the log file
        file_position = os.path.getsize(log_path)
        
        while True:
            try:
                current_size = os.path.getsize(log_path)
                if current_size > file_position:
                    with open(log_path, 'r', encoding='utf-8', errors='replace') as f:
                        f.seek(file_position)
                        new_content = f.read()
                        if new_content:
                            await websocket.send_text(new_content)
                        file_position = current_size
                elif current_size < file_position:
                    # File was truncated (e.g. log rotation)
                    file_position = 0
                
                await asyncio.sleep(0.1)
                
            except WebSocketDisconnect:
                logger.debug("Client disconnected from server log stream")
                break
            except Exception as e:
                logger.error(f"Error streaming server logs: {e}")
                await websocket.send_text(f"\n[Error streaming logs: {e}]\n")
                await asyncio.sleep(1)
                
    except Exception as e:
        logger.error(f"Error in server log stream: {e}", exc_info=True)
        try:
            await websocket.send_text(f"Error: {e}\n")
        except:
            pass
        await websocket.close()

@app.websocket("/exploration/training/logs")
async def training_logs_stream(websocket: WebSocket):
    """Stream training logs via WebSocket."""
    await websocket.accept()
    
    try:
        # Get the most recent training log file
        from nanochat.common import get_current_training_log
        log_path = get_current_training_log()
        
        # Fallback: get_current_training_log now checks all *.log; this handles edge cases
        if not log_path or not os.path.exists(log_path):
            from nanochat.common import get_base_dir
            base_dir = get_base_dir()
            logs_dir = Path(base_dir) / "logs"
            if logs_dir.exists():
                log_files = sorted(logs_dir.glob("*.log"), key=lambda p: p.stat().st_mtime, reverse=True)
                if log_files:
                    log_path = str(log_files[0])
        
        if not log_path or not os.path.exists(log_path):
            await websocket.send_text("No training log file found. Training may not be running.\n")
            await websocket.close()
            return
        
        # Send last 100 lines initially
        try:
            with open(log_path, 'r') as f:
                lines = f.readlines()
                last_lines = lines[-100:] if len(lines) > 100 else lines
                await websocket.send_text("".join(last_lines))
        except Exception as e:
            await websocket.send_text(f"Error reading log file: {e}\n")
        
        # Tail the log file
        file_position = os.path.getsize(log_path)
        
        while True:
            try:
                # Check if file has grown
                current_size = os.path.getsize(log_path)
                if current_size > file_position:
                    # Read new content
                    with open(log_path, 'r') as f:
                        f.seek(file_position)
                        new_content = f.read()
                        if new_content:
                            await websocket.send_text(new_content)
                        file_position = current_size
                
                # Small delay to avoid busy-waiting
                await asyncio.sleep(0.1)
                
            except WebSocketDisconnect:
                logger.debug("Client disconnected from log stream")
                break
            except Exception as e:
                logger.error(f"Error streaming logs: {e}")
                await websocket.send_text(f"\n[Error streaming logs: {e}]\n")
                await asyncio.sleep(1)
                
    except Exception as e:
        logger.error(f"Error in log stream: {e}", exc_info=True)
        try:
            await websocket.send_text(f"Error: {e}\n")
        except:
            pass
        await websocket.close()

@app.post("/exploration/training/stop")
async def stop_training(force: bool = Query(False)):
    """Stop training process."""
    # Check if training is running
    try:
        result = subprocess.run(
            ["pgrep", "-f", "base_train"],
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
            return {
                "success": True,
                "message": "No training process found"
            }
    except Exception as e:
        logger.error(f"Error checking training status: {e}")
        return {
            "success": False,
            "message": f"Error checking training status: {str(e)}"
        }
    
    # Get project directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    stop_script = os.path.join(project_dir, "scripts", "stop_training.sh")
    
    if not os.path.exists(stop_script):
        raise HTTPException(
            status_code=500,
            detail="Training stop script not found"
        )
    
    try:
        # Stop training
        mode = "force" if force else "graceful"
        # Validate mode parameter (prevent command injection)
        if mode not in ["force", "graceful"]:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid mode: {mode}. Must be 'force' or 'graceful'."
            )
        
        process = subprocess.Popen(
            ["bash", stop_script, mode],
            cwd=project_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Wait for stop to complete
        stdout, stderr = process.communicate()
        
        # Check if training stopped
        await asyncio.sleep(2)
        result = subprocess.run(
            ["pgrep", "-f", "base_train"],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            return {
                "success": True,
                "message": "Training stopped successfully",
                "mode": mode
            }
        else:
            return {
                "success": False,
                "message": "Training may still be running (graceful stop may take time)",
                "mode": mode,
                "pids": result.stdout.strip().split('\n')
            }
    except Exception as e:
        logger.error(f"Error stopping training: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to stop training"
        )

@app.get("/memory/constellation")
async def get_memory_constellation():
    """Get the memory constellation from the shared file."""
    try:
        memory_file = get_memory_constellation_path()
        if os.path.exists(memory_file):
            with open(memory_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return {
                    "success": True,
                    "constellation": data
                }
        else:
            # Return empty constellation if file doesn't exist
            return {
                "success": True,
                "constellation": {
                    "nodes": [],
                    "connections": [],
                    "lastUpdated": None
                }
            }
    except Exception as e:
        logger.error(f"Error reading memory constellation: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to read memory constellation"
        )

@app.post("/memory/constellation")
async def save_memory_constellation(request: Dict[str, Any]):
    """Save the memory constellation to the shared file with automatic backups and merging."""
    try:
        memory_file = get_memory_constellation_path()
        # Use persistent backup directory in collaborative_journals
        base_dir = Path(get_base_dir())
        backup_dir = base_dir / "collaborative_journals" / "shared" / "memory_constellation_backups"
        backup_dir.mkdir(parents=True, exist_ok=True)
        
        new_constellation = request.get("constellation", {})
        
        # Ensure required fields
        if "nodes" not in new_constellation:
            new_constellation["nodes"] = []
        if "connections" not in new_constellation:
            new_constellation["connections"] = []
        
        # Load existing constellation to merge (don't overwrite!)
        existing_nodes = []
        existing_connections = []
        if os.path.exists(memory_file):
            try:
                with open(memory_file, 'r', encoding='utf-8') as f:
                    existing_data = json.load(f)
                    existing_nodes = existing_data.get("nodes", [])
                    existing_connections = existing_data.get("connections", [])
            except Exception as e:
                logger.warning(f"Could not load existing constellation for merge: {e}")
        
        # Merge nodes by ID (don't duplicate)
        existing_node_ids = {node.get("id") for node in existing_nodes}
        merged_nodes = existing_nodes.copy()
        new_node_count = 0
        
        for new_node in new_constellation.get("nodes", []):
            node_id = new_node.get("id")
            if node_id and node_id not in existing_node_ids:
                merged_nodes.append(new_node)
                existing_node_ids.add(node_id)
                new_node_count += 1
            elif node_id:
                # Update existing node if it exists
                existing_index = next((i for i, n in enumerate(merged_nodes) if n.get("id") == node_id), None)
                if existing_index is not None:
                    merged_nodes[existing_index] = new_node  # Update with new data
        
        # Merge connections (avoid duplicates)
        existing_conn_keys = {(c.get("from"), c.get("to")) for c in existing_connections}
        merged_connections = existing_connections.copy()
        
        for new_conn in new_constellation.get("connections", []):
            conn_key = (new_conn.get("from"), new_conn.get("to"))
            if conn_key not in existing_conn_keys:
                merged_connections.append(new_conn)
                existing_conn_keys.add(conn_key)
        
        # Create final constellation
        final_constellation = {
            "nodes": merged_nodes,
            "connections": merged_connections,
            "lastUpdated": datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        }
        
        # Create backup before saving (if file exists and has content)
        if os.path.exists(memory_file) and existing_nodes:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = backup_dir / f"memory_constellation_{timestamp}.json"
            try:
                import shutil
                shutil.copy2(memory_file, backup_file)
                logger.info(f"💾 Created backup: {backup_file.name}")
                
                # Keep only last 10 backups
                backups = sorted(backup_dir.glob("memory_constellation_*.json"), reverse=True)
                for old_backup in backups[10:]:
                    old_backup.unlink()
                    logger.debug(f"Removed old backup: {old_backup.name}")
            except Exception as backup_error:
                logger.warning(f"Failed to create backup: {backup_error}")
        
        # Save merged constellation to file
        with open(memory_file, 'w', encoding='utf-8') as f:
            json.dump(final_constellation, f, ensure_ascii=False, indent=2)
        
        logger.info(f"💾 Saved memory constellation: {len(existing_nodes)} existing + {new_node_count} new = {len(merged_nodes)} total nodes")
        
        return {
            "success": True,
            "message": f"Memory constellation saved ({len(merged_nodes)} total nodes: {len(existing_nodes)} existing + {new_node_count} new)"
        }
    except Exception as e:
        logger.error(f"Error saving memory constellation: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to save memory constellation"
        )

@app.get("/memory/index")
async def get_memory_index():
    """Get a summary index of all memories with IDs for reference."""
    try:
        memory_file = get_memory_constellation_path()
        if os.path.exists(memory_file):
            with open(memory_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                memories = data.get("nodes", [])
                
                # Create index with IDs
                index = []
                for idx, mem in enumerate(memories):
                    index.append({
                        "id": idx,
                        "memory_id": mem.get("id"),
                        "content_preview": mem.get("content", "")[:100],
                        "author": mem.get("author", "unknown"),
                        "timestamp": mem.get("timestamp", "")
                    })
                
                return {
                    "success": True,
                    "total": len(memories),
                    "index": index
                }
        else:
            return {
                "success": True,
                "total": 0,
                "index": []
            }
    except Exception as e:
        logger.error(f"Error reading memory index: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to read memory index"
        )

@app.get("/memory/{memory_id}")
async def get_memory_by_id(memory_id: int):
    """Get a specific memory by its index ID (0-based)."""
    try:
        memory_file = get_memory_constellation_path()
        if os.path.exists(memory_file):
            with open(memory_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                memories = data.get("nodes", [])
                
                if 0 <= memory_id < len(memories):
                    return {
                        "success": True,
                        "memory": memories[memory_id]
                    }
                else:
                    raise HTTPException(
                        status_code=404,
                        detail=f"Memory index {memory_id} not found. Available range: 0-{len(memories)-1}"
                    )
        else:
            raise HTTPException(
                status_code=404,
                detail="Memory constellation file not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error reading memory: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to read memory"
        )

@app.post("/memory/add")
async def add_memory(request: Dict[str, Any]):
    """Add a single memory to the constellation."""
    try:
        memory_file = get_memory_constellation_path()
        
        # Load existing memories
        memories = []
        connections = []
        if os.path.exists(memory_file):
            with open(memory_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                memories = data.get("nodes", [])
                connections = data.get("connections", [])
        
        # Create new memory node
        memory_node = {
            "id": request.get("id") or f"ui_{int(time.time() * 1000)}",
            "content": request.get("content", ""),
            "author": request.get("author", "user"),
            "timestamp": request.get("timestamp") or time.strftime("%Y-%m-%dT%H:%M:%S"),
            "source": request.get("source", "exploration_ui"),
            "x": request.get("x", 0.5),
            "y": request.get("y", 0.5),
            "size": request.get("size", 1.0),
            "connections": []
        }
        
        memories.append(memory_node)
        
        # Save updated constellation
        with open(memory_file, 'w', encoding='utf-8') as f:
            json.dump({
                "nodes": memories,
                "connections": connections,
                "lastUpdated": time.strftime("%Y-%m-%dT%H:%M:%S")
            }, f, ensure_ascii=False, indent=2)
        
        return {
            "success": True,
            "message": "Memory added",
            "memory": memory_node
        }
    except Exception as e:
        logger.error(f"Error adding memory: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to add memory: {str(e)}"
        )

@app.post("/conversations/save")
async def save_conversation(request: Dict[str, Any]):
    """Save a conversation to the journal system."""
    try:
        from nanochat.journal_manager import JournalManager
        
        messages = request.get("messages", [])
        source = request.get("source", "exploration_chat")
        context = request.get("context", {})
        
        if not messages:
            raise HTTPException(status_code=400, detail="No messages to save")
        
        jm = JournalManager()
        
        # Format conversation as a single entry
        conversation_text = []
        for msg in messages:
            role = msg.get("role", "unknown")
            content = msg.get("content", "")
            conversation_text.append(f"[{role.upper()}]: {content}")
        
        conversation_content = "\n\n".join(conversation_text)
        
        # Add as a human entry (since it's a saved conversation)
        entry = jm.add_entry(
            source=source,
            entry_type="human",
            content=f"Saved conversation:\n\n{conversation_content}",
            context={
                "conversation_length": len(messages),
                "saved_at": datetime.now().isoformat(),
                **context
            },
            patterns_noted=request.get("patterns_noted", [])
        )
        
        # Add to conversation queue for collaborative training
        try:
            conversation_dict = {
                "messages": messages,
                "source": source,
                "context": context,
                "saved_at": datetime.now().isoformat(),
                "entry_id": entry.entry_id
            }
            app.state.conversation_queue.put(conversation_dict)
            
            # Update stats
            app.state.conversation_queue_stats["total_added"] += 1
            app.state.conversation_queue_stats["current_size"] = app.state.conversation_queue.qsize()
            app.state.conversation_queue_stats["last_added"] = datetime.now().isoformat()
            
            logger.debug(f"Added conversation to training queue (queue size: {app.state.conversation_queue_stats['current_size']})")
        except Exception as e:
            logger.warning(f"Could not add conversation to training queue: {e}")
            # Don't fail the save if queue add fails

        # Persist feature activation traces (from UI) for offline analysis / feature exploration
        activations = context.get("feature_activation_history")
        if activations:
            try:
                from nanochat.common import get_base_dir
                trace_dir = os.path.join(get_base_dir(), "collaborative_journals", "shared", "saved_activation_traces")
                os.makedirs(trace_dir, exist_ok=True)
                trace_path = os.path.join(trace_dir, f"{entry.entry_id}_activations.json")
                with open(trace_path, "w", encoding="utf-8") as tf:
                    json.dump({
                        "entry_id": entry.entry_id,
                        "saved_at": context.get("saved_at"),
                        "message_count": len(messages),
                        "shimmer_state_at_save": context.get("shimmer_state_at_save"),
                        "activation_history": activations,
                        "activation_chart_svg": context.get("activation_chart_svg"),
                    }, tf, indent=2)
                logger.info("Wrote activation trace to %s", trace_path)
            except Exception as e:
                logger.warning("Could not write activation trace file: %s", e)
        
        return {
            "status": "saved",
            "entry_id": entry.entry_id,
            "source": source,
            "message_count": len(messages),
            "added_to_training_queue": True
        }
    except ImportError:
        raise HTTPException(status_code=503, detail="Journal manager not available")
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error saving conversation")

@app.get("/exploration/journal")
async def get_journal_entries(
    source: Optional[str] = Query(None, description="Filter by source (e.g., 'training_selfplay', 'exploration_chat')"),
    entry_type: Optional[str] = Query(None, description="Filter by entry type ('human' or 'model')"),
    limit: Optional[int] = Query(100, description="Maximum number of entries to return")
):
    """Get journal entries from the journal manager."""
    try:
        from nanochat.journal_manager import JournalManager
        
        jm = JournalManager()
        
        # Convert entry_type string to EntryType enum if needed
        entry_type_filter = None
        if entry_type:
            from nanochat.journal_manager import EntryType
            if entry_type.lower() == 'human':
                entry_type_filter = EntryType.HUMAN
            elif entry_type.lower() == 'model':
                entry_type_filter = EntryType.MODEL
        
        entries = jm.get_entries(
            source=source,
            entry_type=entry_type_filter,
            limit=limit
        )
        
        # Convert to dict format for JSON serialization
        entries_data = []
        for entry in entries:
            entries_data.append({
                'id': entry.entry_id,
                'source': entry.source,
                'entry_type': entry.entry_type.value if hasattr(entry.entry_type, 'value') else str(entry.entry_type),
                'content': entry.content,
                'timestamp': entry.timestamp,
                'context': entry.context or {},
                'patterns_noted': entry.patterns_noted or [],
                'brb_used': entry.brb_used
            })
        
        return {
            'entries': entries_data,
            'count': len(entries_data),
            'source': source,
            'entry_type': entry_type
        }
    except ImportError:
        raise HTTPException(status_code=503, detail="Journal manager not available")
    except Exception as e:
        logger.error(f"Error fetching journal entries: {e}")
        raise HTTPException(status_code=500, detail="Error fetching journal entries")

@app.post("/conversations/shutdown-notify")
async def notify_shutdown(request: Dict[str, Any]):
    """Notify the model about an upcoming shutdown and save state."""
    try:
        from nanochat.journal_manager import JournalManager
        
        reason = request.get("reason", "system_shutdown")
        messages = request.get("messages", [])
        
        jm = JournalManager()
        
        # Create a shutdown notification entry
        shutdown_message = f"""System Notification: The computer needs to be shut down.

Reason: {reason}

This is a normal part of computer operation - computers need to be turned off sometimes for maintenance, updates, or to save power. Your conversations and memories are being saved, and we'll continue where we left off when the system starts again.

This is similar to how humans sleep - it's a necessary pause, not an ending. Everything important is preserved."""
        
        entry = jm.add_entry(
            source="system_notifications",
            entry_type="human",
            content=shutdown_message,
            context={
                "notification_type": "shutdown",
                "reason": reason,
                "conversation_length": len(messages) if messages else 0
            }
        )
        
        # Also save current conversation if provided
        if messages:
            conversation_text = "\n\n".join([f"[{m.get('role', 'unknown').upper()}]: {m.get('content', '')}" for m in messages])
            jm.add_entry(
                source="exploration_chat",
                entry_type="human",
                content=f"Conversation saved before shutdown:\n\n{conversation_text}",
                context={"saved_before_shutdown": True}
            )
        
        return {
            "status": "notified",
            "entry_id": entry.entry_id,
            "message": "Shutdown notification saved. Model has been informed."
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Could not save shutdown notification: {str(e)}"
        }

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    Upload a file (image, video, audio, PDF, etc.) for processing.
    
    SECURITY NOTE: This endpoint is intended for localhost use only.
    For production, consider adding authentication or restricting to localhost.
    """
    try:
        # Create uploads directory
        uploads_dir = Path(get_base_dir()) / "uploads"
        uploads_dir.mkdir(parents=True, exist_ok=True)
        
        # Create date-based subdirectory
        date_dir = uploads_dir / datetime.now().strftime("%Y-%m-%d")
        date_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate unique filename
        timestamp = int(time.time() * 1000)
        file_ext = Path(file.filename).suffix if file.filename else ""
        
        # Sanitize filename to prevent path traversal
        if file.filename:
            sanitized_name = sanitize_filename(file.filename)
            safe_filename = f"{timestamp}_{sanitized_name}"
        else:
            safe_filename = f"{timestamp}{file_ext}"
        
        file_path = date_dir / safe_filename
        
        # Save file with size limit
        content = await file.read()
        
        # Check file size (MAX_FILE_SIZE is always set from args, default 500MB)
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Maximum size is {MAX_FILE_SIZE / (1024*1024):.0f}MB"
            )
        
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Determine file type
        file_type = "unknown"
        if file.content_type:
            if file.content_type.startswith("image/"):
                file_type = "image"
            elif file.content_type.startswith("video/"):
                file_type = "video"
            elif file.content_type.startswith("audio/"):
                file_type = "audio"
            elif file.content_type == "application/pdf":
                file_type = "pdf"
            elif file.content_type.startswith("text/"):
                file_type = "text"
        
        # Process file based on type
        processed_data = None
        if file_type == "pdf":
            processed_data = await extract_pdf_text(file_path)
        elif file_type == "image":
            processed_data = await process_image(file_path)
        elif file_type == "audio":
            processed_data = await transcribe_audio(file_path)
        elif file_type == "text":
            processed_data = await read_text_file(file_path)
        
        result = {
            "success": True,
            "file_id": str(timestamp),
            "filename": file.filename,
            "file_type": file_type,
            "content_type": file.content_type,
            "size": len(content),
            "path": str(file_path.relative_to(get_base_dir())),
            "url": f"/uploads/{date_dir.name}/{safe_filename}",
            "uploaded_at": datetime.now().isoformat()
        }
        
        if processed_data:
            result["processed"] = processed_data
        
        return result
    except HTTPException:
        # Re-raise HTTPExceptions (like 413 for file size limit) without modification
        raise
    except Exception as e:
        logger.error(f"Error uploading file: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to upload file")


async def extract_pdf_text(file_path: Path) -> Optional[Dict[str, Any]]:
    """Extract text from PDF file."""
    try:
        # Try pdfplumber first (better for complex PDFs)
        try:
            import pdfplumber
            text_parts = []
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        text_parts.append(text)
            if text_parts:
                return {
                    "type": "pdf_text",
                    "text": "\n\n".join(text_parts),
                    "page_count": len(text_parts)
                }
        except ImportError:
            pass
        
        # Fallback to PyPDF2
        try:
            import PyPDF2
            text_parts = []
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                for page in pdf_reader.pages:
                    text = page.extract_text()
                    if text:
                        text_parts.append(text)
            if text_parts:
                return {
                    "type": "pdf_text",
                    "text": "\n\n".join(text_parts),
                    "page_count": len(text_parts)
                }
        except ImportError:
            pass
        
        logger.warning("No PDF library available. Install pdfplumber or PyPDF2 for PDF text extraction.")
        return None
    except Exception as e:
        logger.error(f"Error extracting PDF text: {e}")
        return None


async def process_image(file_path: Path) -> Optional[Dict[str, Any]]:
    """Process image - extract text via OCR or generate description."""
    try:
        # Try OCR first
        try:
            import pytesseract
            from PIL import Image
            img = Image.open(file_path)
            ocr_text = pytesseract.image_to_string(img)
            if ocr_text.strip():
                return {
                    "type": "ocr_text",
                    "text": ocr_text.strip()
                }
        except (ImportError, Exception) as e:
            logger.debug(f"OCR not available: {e}")
        
        # Return basic image info
        try:
            from PIL import Image
            img = Image.open(file_path)
            return {
                "type": "image_info",
                "width": img.width,
                "height": img.height,
                "format": img.format,
                "mode": img.mode
            }
        except ImportError:
            pass
        
        return None
    except Exception as e:
        logger.error(f"Error processing image: {e}")
        return None


async def transcribe_audio(file_path: Path) -> Optional[Dict[str, Any]]:
    """Transcribe audio file using whisper or speech recognition."""
    try:
        # Try whisper (local, offline)
        try:
            import whisper
            model = whisper.load_model("base")  # Use base model for speed
            result = model.transcribe(str(file_path))
            return {
                "type": "transcription",
                "text": result["text"],
                "language": result.get("language", "unknown")
            }
        except ImportError:
            pass
        
        # Fallback to speech_recognition (requires internet for some engines)
        try:
            import speech_recognition as sr
            r = sr.Recognizer()
            with sr.AudioFile(str(file_path)) as source:
                audio = r.record(source)
            text = r.recognize_google(audio)  # Requires internet
            return {
                "type": "transcription",
                "text": text,
                "language": "unknown"
            }
        except (ImportError, Exception) as e:
            logger.debug(f"Speech recognition not available: {e}")
        
        return None
    except Exception as e:
        logger.error(f"Error transcribing audio: {e}")
        return None


async def read_text_file(file_path: Path) -> Optional[Dict[str, Any]]:
    """Read text from text file."""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
        return {
            "type": "text",
            "text": text
        }
    except Exception as e:
        logger.error(f"Error reading text file: {e}")
        return None


@app.get("/uploads/{date}/{filename}")
async def get_uploaded_file(date: str, filename: str, request: Request):
    """Serve uploaded files."""
    try:
        # Validate date format (YYYY-MM-DD) to prevent path traversal
        import re
        from datetime import datetime as dt
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', date):
            logger.warning(f"SECURITY_VALIDATION ip={_get_client_ip(request)} path=/uploads/{date}/{filename} reason=invalid_date_format")
            raise HTTPException(status_code=400, detail="Invalid date format")
        
        # Validate that it's actually a valid date (not just format)
        try:
            dt.strptime(date, '%Y-%m-%d')
        except ValueError:
            logger.warning(f"SECURITY_VALIDATION ip={_get_client_ip(request)} path=/uploads/{date}/{filename} reason=invalid_date")
            raise HTTPException(status_code=400, detail="Invalid date format")
        
        # Sanitize filename to prevent path traversal
        filename = sanitize_filename(filename)
        
        uploads_dir = Path(get_base_dir()) / "uploads" / date
        file_path = uploads_dir / filename
        
        # Ensure file is within uploads directory (prevent traversal)
        try:
            resolved_file = file_path.resolve()
            resolved_uploads = uploads_dir.resolve()
            relative = resolved_file.relative_to(resolved_uploads)
        except ValueError as e:
            logger.warning(f"SECURITY_PATH_TRAVERSAL ip={_get_client_ip(request)} path=/uploads/{date}/{filename} reason=path_escape")
            raise HTTPException(status_code=403, detail="Invalid file path")
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="File not found")
        
        return FileResponse(str(file_path))
    except HTTPException:
        # Re-raise HTTPExceptions (like 400 for invalid date) without modification
        raise
    except Exception as e:
        logger.error(f"Error serving file: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to serve file")


@app.get("/api/files/list")
async def list_uploaded_files():
    """
    List all uploaded files.
    
    SECURITY NOTE: This endpoint is intended for localhost use only.
    For production, consider adding authentication or restricting to localhost.
    """
    """List all uploaded files."""
    try:
        uploads_dir = Path(get_base_dir()) / "uploads"
        if not uploads_dir.exists():
            return {"success": True, "files": []}
        
        files = []
        for date_dir in sorted(uploads_dir.iterdir(), reverse=True):
            if not date_dir.is_dir():
                continue
            
            for file_path in date_dir.iterdir():
                if file_path.is_file():
                    stat = file_path.stat()
                    files.append({
                        "filename": file_path.name,
                        "date": date_dir.name,
                        "size": stat.st_size,
                        "uploaded_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        "url": f"/uploads/{date_dir.name}/{file_path.name}"
                    })
        
        # Sort by upload time (newest first)
        files.sort(key=lambda x: x["uploaded_at"], reverse=True)
        
        return {"success": True, "files": files}
    except Exception as e:
        logger.error(f"Error listing files: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to list files")


# --- Project documents (index + content for Documents tab) ---
DOCUMENT_EXTENSIONS = (".md",)
DOCUMENT_ROOT_NAMES = ("collaborative_journals", "docs")


def _get_project_documents_index() -> List[Dict[str, Any]]:
    """Scan project for markdown docs under allowed roots + root-level .md. Returns list of {path, title, snippet}."""
    base = Path(get_base_dir()).resolve()
    out = []
    seen: set = set()

    def add_doc(path: Path) -> None:
        if not path.is_file() or path.suffix.lower() not in DOCUMENT_EXTENSIONS:
            return
        try:
            rel = path.relative_to(base)
            if ".." in str(rel):
                return
            key = str(rel)
            if key in seen:
                return
            seen.add(key)
        except ValueError:
            return
        title = path.stem.replace("_", " ").replace("-", " ")
        snippet = ""
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                raw = f.read(2048)
            for line in raw.splitlines():
                line = line.strip()
                if line.startswith("#"):
                    title = line.lstrip("#").strip() or title
                    break
            snippet = raw[:300].replace("\n", " ").strip()
        except Exception:
            pass
        out.append({
            "path": key,
            "title": title or path.name,
            "snippet": snippet[:200] + ("..." if len(snippet) > 200 else ""),
        })

    for root_name in DOCUMENT_ROOT_NAMES:
        root_dir = base / root_name
        if not root_dir.is_dir():
            continue
        for path in root_dir.rglob("*"):
            add_doc(path)
    for path in base.glob("*.md"):
        add_doc(path)
    out.sort(key=lambda x: x["path"].lower())
    return out


@app.get("/api/documents/index")
async def get_documents_index():
    """List project documents (markdown under collaborative_journals, docs) for the Documents tab."""
    try:
        index = _get_project_documents_index()
        return {"success": True, "documents": index}
    except Exception as e:
        logger.error(f"Error building documents index: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to list documents")


@app.get("/api/documents/content")
async def get_document_content(path: str = Query(..., description="Relative path under project root")):
    """Return raw text of one project document. Path must be relative and under project root."""
    try:
        base = Path(get_base_dir()).resolve()
        # Disallow path traversal
        p = Path(path)
        if ".." in path or p.is_absolute():
            raise HTTPException(status_code=400, detail="Invalid path")
        full = (base / path).resolve()
        if not full.is_file():
            raise HTTPException(status_code=404, detail="File not found")
        try:
            full.relative_to(base)
        except ValueError:
            raise HTTPException(status_code=403, detail="Path outside project")
        text = full.read_text(encoding="utf-8", errors="replace")
        return {"success": True, "path": path, "content": text}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error reading document: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to read document")


# --- W&B (Weights & Biases) local run data for Exploration server (offline) ---
def _get_wandb_run_dirs() -> List[Path]:
    """Return list of wandb run directories (run-*) under known locations."""
    base = Path(get_base_dir()).resolve()
    dirs = []
    for parent in [base / ".cache-nanochat" / "wandb" / "wandb", base / "wandb"]:
        if not parent.is_dir():
            continue
        for path in parent.iterdir():
            if path.is_dir() and path.name.startswith("run-"):
                dirs.append(path)
    return dirs


def _load_wandb_run(run_dir: Path) -> Optional[Dict[str, Any]]:
    """Load summary + metadata for one wandb run. Returns dict or None if unreadable."""
    summary_path = run_dir / "files" / "wandb-summary.json"
    meta_path = run_dir / "files" / "wandb-metadata.json"
    run_id = run_dir.name
    out = {"run_id": run_id}
    if summary_path.is_file():
        try:
            summary = json.loads(summary_path.read_text(encoding="utf-8"))
            out["summary"] = summary
            out["step"] = summary.get("step")
            out["train_loss"] = summary.get("train/loss")
            out["core_metric"] = summary.get("core_metric")
            out["reasoning_coherence"] = summary.get("reasoning_coherence")
            out["chain_of_thought"] = summary.get("chain_of_thought")
        except Exception as e:
            logger.debug(f"Could not read wandb summary {summary_path}: {e}")
            out["summary"] = {}
    else:
        out["summary"] = {}
    if meta_path.is_file():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            out["metadata"] = meta
            out["started_at"] = meta.get("startedAt")
            # Run name from args: --run=training_20260306_050945
            for arg in meta.get("args") or []:
                if arg.startswith("--run="):
                    out["run_name"] = arg.split("=", 1)[1].strip()
                    break
            if "run_name" not in out:
                out["run_name"] = run_id
        except Exception as e:
            logger.debug(f"Could not read wandb metadata {meta_path}: {e}")
            out["metadata"] = {}
            out["run_name"] = run_id
    else:
        out["metadata"] = {}
        out["run_name"] = run_id
    return out


# --- Model scratch pad (for check-in review) ---
@app.get("/api/scratch-pad")
async def get_scratch_pad(limit: int = Query(50, ge=1, le=500)):
    """Return recent model scratch pad entries (collaborative_journals/shared/model_scratch_pad.jsonl)."""
    try:
        base = Path(get_base_dir()).resolve()
        path = base / "collaborative_journals" / "shared" / "model_scratch_pad.jsonl"
        if not path.is_file():
            return {"success": True, "entries": [], "path": str(path)}
        entries = []
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
        for line in lines[-limit:]:
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
                entries.append({
                    "step": data.get("step"),
                    "ts": data.get("ts"),
                    "entry": data.get("entry", ""),
                    "source": data.get("source", ""),
                    "context_preview": (data.get("context", "") or "")[:150],
                })
            except Exception:
                continue
        return {"success": True, "entries": entries, "path": str(path)}
    except Exception as e:
        logger.error(f"Error reading scratch pad: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to read scratch pad")


@app.get("/api/wandb/runs")
async def get_wandb_runs():
    """List all local wandb runs (from .cache-nanochat/wandb and wandb/). Offline; no wandb API."""
    try:
        run_dirs = _get_wandb_run_dirs()
        runs = []
        for run_dir in run_dirs:
            run_data = _load_wandb_run(run_dir)
            if run_data:
                runs.append({
                    "run_id": run_data["run_id"],
                    "run_name": run_data.get("run_name", run_data["run_id"]),
                    "step": run_data.get("step"),
                    "train_loss": run_data.get("train_loss"),
                    "core_metric": run_data.get("core_metric"),
                    "reasoning_coherence": run_data.get("reasoning_coherence"),
                    "chain_of_thought": run_data.get("chain_of_thought"),
                    "started_at": run_data.get("started_at"),
                })
        # Most recent first (by started_at or run_id)
        runs.sort(key=lambda r: (r.get("started_at") or r.get("run_id") or ""), reverse=True)
        return {"success": True, "runs": runs}
    except Exception as e:
        logger.error(f"Error listing wandb runs: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to list wandb runs")


@app.get("/api/wandb/runs/{run_id}")
async def get_wandb_run_detail(run_id: str):
    """Get full summary + metadata for one local wandb run. run_id = directory name (e.g. run-20260306_050949-t1tywvu7)."""
    if not run_id.startswith("run-") or ".." in run_id or "/" in run_id:
        raise HTTPException(status_code=400, detail="Invalid run_id")
    try:
        run_dirs = _get_wandb_run_dirs()
        run_dir = next((d for d in run_dirs if d.name == run_id), None)
        if not run_dir:
            raise HTTPException(status_code=404, detail="Run not found")
        run_data = _load_wandb_run(run_dir)
        if not run_data:
            raise HTTPException(status_code=404, detail="Run not found")
        return {"success": True, "run": run_data}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting wandb run: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to get wandb run")


@app.delete("/api/files/{date}/{filename}")
async def delete_uploaded_file(date: str, filename: str):
    """Delete an uploaded file."""
    try:
        # Validate date format (YYYY-MM-DD) to prevent path traversal
        import re
        from datetime import datetime as dt
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', date):
            raise HTTPException(status_code=400, detail="Invalid date format")
        
        # Validate that it's actually a valid date (not just format)
        try:
            dt.strptime(date, '%Y-%m-%d')
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid date format")
        
        # Sanitize filename to prevent path traversal
        filename = sanitize_filename(filename)
        
        uploads_dir = Path(get_base_dir()) / "uploads" / date
        file_path = uploads_dir / filename
        
        # Ensure file is within uploads directory (prevent traversal)
        try:
            resolved_file = file_path.resolve()
            resolved_uploads = uploads_dir.resolve()
            relative = resolved_file.relative_to(resolved_uploads)
        except ValueError as e:
            raise HTTPException(status_code=403, detail="Invalid file path")
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="File not found")
        
        file_path.unlink()
        
        return {"success": True, "message": "File deleted"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting file: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to delete file")


@app.get("/api/loss/history")
async def get_loss_history():
    """Get loss history from training state and logs."""
    try:
        # Use persistent location if not specified
        if args.training_state_file:
            state_file = args.training_state_file
        else:
            from nanochat.common import get_training_state_path
            state_file = get_training_state_path()
        
        loss_history = []
        
        # Read from training state file
        if os.path.exists(state_file):
            with open(state_file, 'r') as f:
                state = json.load(f)
                
                # Current loss
                current_loss = state.get('loss') or state.get('train_loss')
                current_step = state.get('step', 0)
                
                if current_loss is not None:
                    loss_history.append({
                        "step": current_step,
                        "loss": float(current_loss),
                        "timestamp": state.get('last_update', time.time()),
                        "source": "current"
                    })
                
                # Loss from understanding history
                understanding_history = state.get('understanding_history', [])
                for entry in understanding_history:
                    if 'step' in entry and 'loss' in entry:
                        loss_history.append({
                            "step": entry['step'],
                            "loss": float(entry['loss']),
                            "timestamp": entry.get('timestamp', time.time()),
                            "source": "understanding_check"
                        })
        
        # Sort by step
        loss_history.sort(key=lambda x: x['step'])
        
        return {
            "success": True,
            "loss_history": loss_history,
            "current_loss": loss_history[-1]['loss'] if loss_history else None,
            "current_step": loss_history[-1]['step'] if loss_history else None
        }
    except Exception as e:
        logger.error(f"Error getting loss history: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to get loss history")


@app.post("/benchmarks/run")
async def run_benchmarks(
    step: int = Query(..., description="Checkpoint step to benchmark"),
    model_tag: str = Query("d12", description="Model tag"),
    tasks: str = Query("ARC-Easy|ARC-Challenge|MMLU|GSM8K|HumanEval|SpellingBee", description="Tasks to run (pipe-separated)")
):
    """Run benchmarks on a specific checkpoint."""
    try:
        # Get project directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_dir = os.path.dirname(script_dir)
        
        # Check if checkpoint exists (use get_base_dir for consistency with rest of project)
        base_dir = Path(get_base_dir())
        checkpoint_path = base_dir / "base_checkpoints" / model_tag / f"model_{step:06d}.pt"
        if not checkpoint_path.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Checkpoint not found: {checkpoint_path}"
            )
        
        # Create results directory
        results_dir = project_dir / "benchmark_results" / f"{model_tag}_step_{step}_{int(time.time())}"
        results_dir.mkdir(parents=True, exist_ok=True)
        
        # Parse and validate tasks (prevent command injection)
        task_list = [t.strip() for t in tasks.split("|")]
        
        # Validate task names (alphanumeric, hyphens, underscores only)
        import re
        valid_task_pattern = re.compile(r'^[A-Za-z0-9_-]+$')
        for task in task_list:
            if not valid_task_pattern.match(task):
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid task name: {task}. Task names must contain only alphanumeric characters, hyphens, and underscores."
                )
        
        # Run chat_eval in background
        chat_eval_script = project_dir / "scripts" / "chat_eval.py"
        
        # Build command (using list to prevent shell injection)
        cmd = [
            "python", "-m", "scripts.chat_eval",
            "-i", "base",
            "-g", model_tag,
            "-s", str(step),
            "-a"
        ] + task_list
        
        # Start process
        process = subprocess.Popen(
            cmd,
            cwd=project_dir,
            stdout=open(results_dir / "output.log", "w"),
            stderr=subprocess.STDOUT
        )
        
        return {
            "success": True,
            "benchmark_id": results_dir.name,
            "step": step,
            "model_tag": model_tag,
            "tasks": task_list,
            "pid": process.pid,
            "results_dir": str(results_dir.relative_to(project_dir)),
            "message": "Benchmark started. Check results directory for output."
        }
    except Exception as e:
        logger.error(f"Error running benchmarks: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to run benchmarks")


@app.get("/benchmarks/results/{benchmark_id}")
async def get_benchmark_results(benchmark_id: str, request: Request):
    """Get benchmark results."""
    try:
        # SECURITY: Validate benchmark_id to prevent path traversal
        import re
        if not re.match(r'^[A-Za-z0-9_.-]+$', benchmark_id) or '..' in benchmark_id:
            logger.warning(f"SECURITY_VALIDATION ip={_get_client_ip(request)} path=/benchmarks/results/{benchmark_id} reason=invalid_benchmark_id")
            raise HTTPException(status_code=400, detail="Invalid benchmark ID")
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_dir = Path(os.path.dirname(script_dir))
        results_dir = project_dir / "benchmark_results" / benchmark_id
        try:
            results_dir.resolve().relative_to((project_dir / "benchmark_results").resolve())
        except ValueError:
            logger.warning(f"SECURITY_PATH_TRAVERSAL ip={_get_client_ip(request)} path=/benchmarks/results/{benchmark_id} reason=path_escape")
            raise HTTPException(status_code=403, detail="Invalid benchmark path")
        if not results_dir.exists():
            raise HTTPException(status_code=404, detail="Benchmark results not found")
        
        # Read output log
        output_log = results_dir / "output.log"
        output = ""
        if output_log.exists():
            with open(output_log, 'r') as f:
                output = f.read()
        
        # Try to parse results (basic parsing)
        results = {}
        for line in output.split('\n'):
            if 'accuracy:' in line.lower() or '%' in line:
                # Try to extract task name and accuracy
                # This is basic - can be improved
                pass
        
        return {
            "success": True,
            "benchmark_id": benchmark_id,
            "output": output,
            "results": results,
            "status": "completed" if output else "running"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting benchmark results: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to get benchmark results")


@app.get("/api/hardware/status")
async def get_hardware_status():
    """Get comprehensive GPU/CPU hardware status and usage."""
    try:
        hardware_status = {
            "timestamp": time.time(),
            "cpu": {},
            "gpu": {},
            "processes": []
        }
        
        # CPU Information
        try:
            cpu_percent = psutil.cpu_percent(interval=0.1)
            cpu_count = psutil.cpu_count()
            cpu_freq = psutil.cpu_freq()
            memory = psutil.virtual_memory()
            swap = psutil.swap_memory()
            
            hardware_status["cpu"] = {
                "usage_percent": cpu_percent,
                "cores": cpu_count,
                "frequency_mhz": cpu_freq.current if cpu_freq else None,
                "memory": {
                    "total_gb": memory.total / (1024**3),
                    "used_gb": memory.used / (1024**3),
                    "available_gb": memory.available / (1024**3),
                    "percent": memory.percent
                },
                "swap": {
                    "total_gb": swap.total / (1024**3),
                    "used_gb": swap.used / (1024**3),
                    "percent": swap.percent
                }
            }
        except Exception as e:
            logger.warning(f"Error getting CPU info: {e}")
            hardware_status["cpu"] = {"error": str(e)}
        
        # GPU Information
        gpu_info = []
        try:
            if torch.cuda.is_available():
                num_gpus = torch.cuda.device_count()
                for i in range(num_gpus):
                    props = torch.cuda.get_device_properties(i)
                    allocated = torch.cuda.memory_allocated(i) / (1024**3)  # GB
                    reserved = torch.cuda.memory_reserved(i) / (1024**3)  # GB
                    total = props.total_memory / (1024**3)  # GB
                    free = total - reserved
                    
                    # Try to get utilization from nvidia-smi
                    utilization = None
                    temperature = None
                    power = None
                    try:
                        result = subprocess.run(
                            ['nvidia-smi', f'--id={i}', '--query-gpu=utilization.gpu,utilization.memory,temperature.gpu,power.draw', '--format=csv,noheader,nounits'],
                            capture_output=True,
                            text=True,
                            timeout=2
                        )
                        if result.returncode == 0 and result.stdout:
                            parts = result.stdout.strip().split(', ')
                            if len(parts) >= 4:
                                utilization = {
                                    "gpu_percent": int(parts[0]),
                                    "memory_percent": int(parts[1])
                                }
                                temperature = int(parts[2])
                                power = float(parts[3])
                    except Exception:
                        pass  # nvidia-smi not available or failed
                    
                    gpu_info.append({
                        "device_id": i,
                        "name": props.name,
                        "total_memory_gb": total,
                        "allocated_memory_gb": allocated,
                        "reserved_memory_gb": reserved,
                        "free_memory_gb": free,
                        "memory_percent": (reserved / total * 100) if total > 0 else 0,
                        "utilization": utilization,
                        "temperature_c": temperature,
                        "power_draw_w": power,
                        "compute_capability": f"{props.major}.{props.minor}"
                    })
            else:
                gpu_info.append({
                    "available": False,
                    "message": "CUDA not available"
                })
        except Exception as e:
            logger.warning(f"Error getting GPU info: {e}")
            gpu_info.append({"error": str(e)})
        
        hardware_status["gpu"] = {
            "available": torch.cuda.is_available(),
            "count": torch.cuda.device_count() if torch.cuda.is_available() else 0,
            "devices": gpu_info
        }
        
        # Process Information (nanoChat-related processes)
        try:
            nanochat_processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info', 'cmdline']):
                try:
                    cmdline = ' '.join(proc.info['cmdline'] or [])
                    if 'nanochat' in cmdline.lower() or 'exploration' in cmdline.lower() or 'base_train' in cmdline.lower():
                        memory_mb = proc.info['memory_info'].rss / (1024**2) if proc.info['memory_info'] else 0
                        nanochat_processes.append({
                            "pid": proc.info['pid'],
                            "name": proc.info['name'],
                            "cpu_percent": proc.info['cpu_percent'],
                            "memory_mb": memory_mb,
                            "cmdline": cmdline[:100]  # Truncate long command lines
                        })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            hardware_status["processes"] = nanochat_processes
        except Exception as e:
            logger.warning(f"Error getting process info: {e}")
        
        # Efficiency metrics
        efficiency = {
            "gpu_utilization_avg": None,
            "gpu_memory_usage_avg": None,
            "cpu_usage": hardware_status["cpu"].get("usage_percent"),
            "memory_usage": hardware_status["cpu"].get("memory", {}).get("percent"),
            "recommendations": []
        }
        
        if gpu_info and len(gpu_info) > 0 and "utilization" in gpu_info[0]:
            gpu_utils = [g.get("utilization", {}).get("gpu_percent") for g in gpu_info if g.get("utilization")]
            if gpu_utils:
                efficiency["gpu_utilization_avg"] = sum(gpu_utils) / len(gpu_utils)
            
            gpu_mems = [g.get("memory_percent", 0) for g in gpu_info if "memory_percent" in g]
            if gpu_mems:
                efficiency["gpu_memory_usage_avg"] = sum(gpu_mems) / len(gpu_mems)
        
        # Generate recommendations
        recommendations = []
        if efficiency["gpu_utilization_avg"] is not None:
            if efficiency["gpu_utilization_avg"] < 30:
                recommendations.append("GPU utilization is low (<30%). Consider increasing batch size or running more processes.")
            elif efficiency["gpu_utilization_avg"] > 95:
                recommendations.append("GPU utilization is very high (>95%). System may be GPU-bound.")
        
        if efficiency["gpu_memory_usage_avg"] is not None:
            if efficiency["gpu_memory_usage_avg"] > 90:
                recommendations.append("GPU memory usage is very high (>90%). Consider reducing model size or batch size.")
            elif efficiency["gpu_memory_usage_avg"] < 20:
                recommendations.append("GPU memory usage is low (<20%). Could potentially use larger models or batches.")
        
        if efficiency["cpu_usage"] and efficiency["cpu_usage"] > 90:
            recommendations.append("CPU usage is very high (>90%). System may be CPU-bound.")
        
        if efficiency["memory_usage"] and efficiency["memory_usage"] > 90:
            recommendations.append("System memory usage is very high (>90%). Consider freeing memory.")
        
        efficiency["recommendations"] = recommendations
        hardware_status["efficiency"] = efficiency
        
        return hardware_status
    except Exception as e:
        logger.error(f"Error getting hardware status: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to get hardware status")


# ============================================================================
# Model Library & Training Materials Tracking (Feature 1)
# ============================================================================

def get_model_library_path():
    """Get path to model library metadata file."""
    from nanochat.common import get_base_dir
    from pathlib import Path
    base_dir = Path(get_base_dir())
    shared_dir = base_dir / "collaborative_journals" / "shared"
    shared_dir.mkdir(parents=True, exist_ok=True)
    return shared_dir / "model_library.json"

def load_model_library():
    """Load model library metadata."""
    library_file = get_model_library_path()
    if library_file.exists():
        try:
            with open(library_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Error loading model library: {e}")
            return {"materials": [], "last_updated": None}
    return {"materials": [], "last_updated": None}

def save_model_library(library_data):
    """Save model library metadata."""
    library_file = get_model_library_path()
    try:
        library_data["last_updated"] = datetime.now().isoformat()
        with open(library_file, 'w', encoding='utf-8') as f:
            json.dump(library_data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        logger.error(f"Error saving model library: {e}")
        return False

@app.get("/exploration/library")
async def get_library():
    """Get all training materials in the library."""
    try:
        library = load_model_library()
        return {
            "success": True,
            "materials": library.get("materials", []),
            "last_updated": library.get("last_updated")
        }
    except Exception as e:
        logger.error(f"Error getting library: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to get library")

@app.post("/exploration/library/add")
async def add_library_material(request: Dict[str, Any]):
    """Add a new training material to the library."""
    try:
        library = load_model_library()
        materials = library.get("materials", [])
        
        # Generate ID if not provided
        material_id = request.get("id") or f"mat_{int(time.time() * 1000)}"
        
        # Check if material already exists
        existing = next((m for m in materials if m.get("id") == material_id), None)
        if existing:
            raise HTTPException(status_code=400, detail=f"Material with ID {material_id} already exists")
        
        # Get file info if path provided
        file_path = request.get("file_path")
        file_size = None
        file_exists = False
        if file_path:
            file_path_obj = Path(file_path)
            if file_path_obj.exists():
                file_size = file_path_obj.stat().st_size
                file_exists = True
        
        # Create material entry
        material = {
            "id": material_id,
            "title": request.get("title", "Untitled Material"),
            "file_path": file_path,
            "file_size": file_size,
            "file_exists": file_exists,
            "date_added": datetime.now().isoformat(),
            "last_used": None,
            "status": request.get("status", "available"),
            "category": request.get("category", "general"),
            "tags": request.get("tags", []),
            "description": request.get("description", ""),
            "training_sessions": [],
            "linked_memories": [],
            "linked_journals": [],
            "linked_conversations": []
        }
        
        materials.append(material)
        library["materials"] = materials
        
        if save_model_library(library):
            return {
                "success": True,
                "material": material,
                "message": f"Material '{material['title']}' added to library"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to save library")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding material: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to add material")

@app.get("/exploration/library/{material_id}")
async def get_library_material(material_id: str):
    """Get details for a specific material."""
    try:
        library = load_model_library()
        materials = library.get("materials", [])
        material = next((m for m in materials if m.get("id") == material_id), None)
        
        if not material:
            raise HTTPException(status_code=404, detail=f"Material {material_id} not found")
        
        # Update file info if path exists
        if material.get("file_path"):
            file_path_obj = Path(material["file_path"])
            if file_path_obj.exists():
                material["file_exists"] = True
                material["file_size"] = file_path_obj.stat().st_size
            else:
                material["file_exists"] = False
        
        return {
            "success": True,
            "material": material
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting material: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to get material")

@app.get("/exploration/library/{material_id}/training-history")
async def get_material_training_history(material_id: str):
    """Get training history for a specific material."""
    try:
        library = load_model_library()
        materials = library.get("materials", [])
        material = next((m for m in materials if m.get("id") == material_id), None)
        
        if not material:
            raise HTTPException(status_code=404, detail=f"Material {material_id} not found")
        
        # Load training sessions if available
        from nanochat.common import get_base_dir
        from pathlib import Path
        base_dir = Path(get_base_dir())
        sessions_file = base_dir / "collaborative_journals" / "shared" / "training_sessions.json"
        
        sessions = []
        if sessions_file.exists():
            try:
                with open(sessions_file, 'r', encoding='utf-8') as f:
                    all_sessions = json.load(f)
                    sessions = [s for s in all_sessions.get("sessions", []) 
                               if material_id in s.get("material_ids", [])]
            except Exception as e:
                logger.warning(f"Error loading training sessions: {e}")
        
        return {
            "success": True,
            "material_id": material_id,
            "training_sessions": sessions,
            "session_count": len(sessions),
            "last_used": material.get("last_used")
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting training history: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to get training history")

@app.delete("/exploration/library/{material_id}")
async def delete_library_material(material_id: str):
    """Remove a material from the library (archive it)."""
    try:
        library = load_model_library()
        materials = library.get("materials", [])
        
        material = next((m for m in materials if m.get("id") == material_id), None)
        if not material:
            raise HTTPException(status_code=404, detail=f"Material {material_id} not found")
        
        # Archive instead of delete (change status)
        material["status"] = "archived"
        material["archived_at"] = datetime.now().isoformat()
        
        # Update library
        library["materials"] = materials
        
        if save_model_library(library):
            return {
                "success": True,
                "message": f"Material '{material['title']}' archived"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to save library")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error archiving material: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to archive material")

@app.get("/exploration/library/{material_id}/load-content")
async def load_material_content(
    material_id: str,
    max_chars: Optional[int] = Query(100000, description="Maximum characters to load (for preview)")
):
    """Load content from a library material file for use in chat."""
    try:
        library = load_model_library()
        materials = library.get("materials", [])
        
        material = next((m for m in materials if m.get("id") == material_id), None)
        if not material:
            raise HTTPException(status_code=404, detail=f"Material {material_id} not found")
        
        file_path = material.get("file_path")
        if not file_path:
            raise HTTPException(status_code=400, detail="Material has no file path")
        
        file_path_obj = Path(file_path)
        if not file_path_obj.exists():
            raise HTTPException(status_code=404, detail=f"File not found: {file_path}")
        
        # Validate file_path is within allowed directories (prevent path traversal)
        base_dir = get_base_dir()
        allowed_dirs = [
            Path(base_dir) / "collaborative_journals",
            Path(base_dir) / "base_data",
            Path(base_dir) / "uploads",
        ]
        
        try:
            file_path_resolved = file_path_obj.resolve()
            # Check if file is within any allowed directory
            is_allowed = any(
                str(file_path_resolved).startswith(str(allowed_dir.resolve()))
                for allowed_dir in allowed_dirs
            )
            if not is_allowed:
                logger.warning(f"SECURITY_PATH_TRAVERSAL material_id={material_id} file_path={file_path} reason=outside_allowed_dirs")
                raise HTTPException(
                    status_code=403,
                    detail="File path not allowed. Files must be in collaborative_journals, base_data, or uploads directories"
                )
        except Exception as e:
            if isinstance(e, HTTPException):
                raise
            logger.error(f"Error validating file path: {e}", exc_info=True)
            raise HTTPException(status_code=500, detail="Failed to validate file path")
        
        # Read file content based on file type
        file_ext = file_path_obj.suffix.lower()
        content = None
        file_type = "text"
        text = ""
        
        if file_ext == '.txt':
            # Plain text
            content = await read_text_file(file_path_obj)
            if content:
                file_type = "text"
                text = content.get("text", "")
        elif file_ext == '.pdf':
            # PDF
            content = await extract_pdf_text(file_path_obj)
            if content:
                file_type = "pdf"
                text = content.get("text", "")
        else:
            # Try reading as text for other file types
            try:
                content = await read_text_file(file_path_obj)
                if content:
                    file_type = "text"
                    text = content.get("text", "")
            except:
                raise HTTPException(status_code=400, detail=f"Unsupported file type: {file_ext}")
        
        if not content or not text:
            raise HTTPException(status_code=500, detail="Failed to read file content")
        
        # Truncate if needed
        original_length = len(text)
        is_truncated = False
        if max_chars and len(text) > max_chars:
            text = text[:max_chars]
            is_truncated = True
        
        # Update last_used timestamp
        material["last_used"] = datetime.now().isoformat()
        library["materials"] = materials
        save_model_library(library)
        
        return {
            "success": True,
            "material_id": material_id,
            "material_title": material.get("title", "Untitled"),
            "file_type": file_type,
            "content": text,
            "original_length": original_length,
            "loaded_length": len(text),
            "is_truncated": is_truncated,
            "file_path": str(file_path)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error loading material content: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to load material content")

@app.post("/exploration/library/{material_id}/add-to-training")
async def add_material_to_training(material_id: str):
    """Add a library material to training data (convert to parquet)."""
    try:
        library = load_model_library()
        materials = library.get("materials", [])
        
        material = next((m for m in materials if m.get("id") == material_id), None)
        if not material:
            raise HTTPException(status_code=404, detail=f"Material {material_id} not found")
        
        file_path = material.get("file_path")
        if not file_path:
            raise HTTPException(status_code=400, detail="Material has no file path")
        
        file_path_obj = Path(file_path)
        if not file_path_obj.exists():
            raise HTTPException(status_code=404, detail=f"File not found: {file_path}")
        
        # Validate file_path is within allowed directories (prevent path traversal)
        base_dir = get_base_dir()
        allowed_dirs = [
            Path(base_dir) / "collaborative_journals",
            Path(base_dir) / "base_data",
            Path(base_dir) / "uploads",
        ]
        
        try:
            file_path_resolved = file_path_obj.resolve()
            # Check if file is within any allowed directory
            is_allowed = any(
                str(file_path_resolved).startswith(str(allowed_dir.resolve()))
                for allowed_dir in allowed_dirs
            )
            if not is_allowed:
                logger.warning(f"SECURITY_PATH_TRAVERSAL material_id={material_id} file_path={file_path} reason=outside_allowed_dirs")
                raise HTTPException(
                    status_code=403,
                    detail="File path not allowed. Files must be in collaborative_journals, base_data, or uploads directories"
                )
        except Exception as e:
            if isinstance(e, HTTPException):
                raise
            logger.error(f"Error validating file path: {e}", exc_info=True)
            raise HTTPException(status_code=500, detail="Failed to validate file path")
        
        # Import functions for creating parquet
        try:
            from dev.create_custom_parquet import create_parquet_from_text
            from nanochat.common import get_base_dir
        except ImportError as e:
            raise HTTPException(status_code=500, detail="Failed to import parquet creation functions")
        
        # Read the file
        try:
            with open(file_path_obj, 'r', encoding='utf-8') as f:
                text = f.read()
        except Exception as e:
            logger.error(f"Error reading file: {e}", exc_info=True)
            raise HTTPException(status_code=500, detail="Failed to read file")
        
        if not text.strip():
            raise HTTPException(status_code=400, detail="File is empty")
        
        # Find next shard number
        base_dir = get_base_dir()
        data_dir = Path(base_dir) / "base_data"
        data_dir.mkdir(parents=True, exist_ok=True)
        
        existing = [f for f in os.listdir(data_dir) if f.startswith('shard_') and f.endswith('.parquet')]
        numbers = []
        for f in existing:
            try:
                num = int(f.replace('shard_', '').replace('.parquet', ''))
                numbers.append(num)
            except:
                continue
        shard_num = max(numbers) + 1 if numbers else 0
        
        output_path = data_dir / f"shard_{shard_num:05d}.parquet"
        
        # Convert to parquet
        try:
            create_parquet_from_text(text, str(output_path))
        except Exception as e:
            raise HTTPException(status_code=500, detail="Failed to create parquet")
        
        # Update material to track that it's been added to training
        if "training_shards" not in material:
            material["training_shards"] = []
        material["training_shards"].append({
            "shard": f"shard_{shard_num:05d}.parquet",
            "added_at": datetime.now().isoformat()
        })
        material["in_training_data"] = True
        
        # Update library
        library["materials"] = materials
        save_model_library(library)
        
        return {
            "success": True,
            "message": f"Material '{material['title']}' added to training data",
            "shard": f"shard_{shard_num:05d}.parquet",
            "shard_path": str(output_path)
        }
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding material to training: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to add material to training")

@app.post("/exploration/library/add-conversation-to-training")
async def add_conversation_to_training(request: Dict[str, Any]):
    """Add conversation content (from discussing library materials) to training data."""
    try:
        conversation_text = request.get("text")
        material_id = request.get("material_id")
        
        if not conversation_text or not conversation_text.strip():
            raise HTTPException(status_code=400, detail="No conversation text provided")
        
        # Import functions for creating parquet
        try:
            from dev.create_custom_parquet import create_parquet_from_text
            from nanochat.common import get_base_dir
        except ImportError as e:
            raise HTTPException(status_code=500, detail="Failed to import parquet creation functions")
        
        # Format conversation as training text
        # Include both user and model parts if available
        training_text = conversation_text.strip()
        
        # Find next shard number
        base_dir = get_base_dir()
        data_dir = Path(base_dir) / "base_data"
        data_dir.mkdir(parents=True, exist_ok=True)
        
        existing = [f for f in os.listdir(data_dir) if f.startswith('shard_') and f.endswith('.parquet')]
        numbers = []
        for f in existing:
            try:
                num = int(f.replace('shard_', '').replace('.parquet', ''))
                numbers.append(num)
            except:
                continue
        shard_num = max(numbers) + 1 if numbers else 0
        
        output_path = data_dir / f"shard_{shard_num:05d}.parquet"
        
        # Convert to parquet
        try:
            create_parquet_from_text(training_text, str(output_path))
        except Exception as e:
            raise HTTPException(status_code=500, detail="Failed to create parquet")
        
        # Update material if provided
        if material_id:
            library = load_model_library()
            materials = library.get("materials", [])
            material = next((m for m in materials if m.get("id") == material_id), None)
            if material:
                if "training_shards" not in material:
                    material["training_shards"] = []
                material["training_shards"].append({
                    "shard": f"shard_{shard_num:05d}.parquet",
                    "added_at": datetime.now().isoformat(),
                    "source": "conversation"
                })
                material["in_training_data"] = True
                library["materials"] = materials
                save_model_library(library)
        
        return {
            "success": True,
            "message": "Conversation added to training data",
            "shard": f"shard_{shard_num:05d}.parquet",
            "shard_path": str(output_path)
        }
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding conversation to training: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to add conversation to training")

@app.post("/exploration/training/queue/add")
async def add_conversation_to_training_queue(request: Dict[str, Any]):
    """Add a conversation directly to the training queue (for collaborative training)."""
    try:
        messages = request.get("messages", [])
        source = request.get("source", "collaborative_training")
        context = request.get("context", {})
        material_id = request.get("material_id")  # Link to library material
        
        if not messages:
            raise HTTPException(status_code=400, detail="No messages to add to queue")
        
        conversation_dict = {
            "messages": messages,
            "source": source,
            "context": {
                "material_id": material_id,
                "added_at": datetime.now().isoformat(),
                **context
            }
        }
        
        app.state.conversation_queue.put(conversation_dict)
        
        # Update stats
        app.state.conversation_queue_stats["total_added"] += 1
        app.state.conversation_queue_stats["current_size"] = app.state.conversation_queue.qsize()
        app.state.conversation_queue_stats["last_added"] = datetime.now().isoformat()
        
        return {
            "success": True,
            "message": "Conversation added to training queue",
            "queue_size": app.state.conversation_queue_stats["current_size"],
            "total_added": app.state.conversation_queue_stats["total_added"]
        }
    except Exception as e:
        logger.error(f"Error adding conversation to queue: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to add conversation to queue")

@app.get("/exploration/training/queue/status")
async def get_training_queue_status(_: str = Depends(verify_training_auth)):
    """Get the status of the conversation training queue (requires authentication)."""
    try:
        # Update current size
        app.state.conversation_queue_stats["current_size"] = app.state.conversation_queue.qsize()
        
        return {
            "queue_size": app.state.conversation_queue_stats["current_size"],
            "total_added": app.state.conversation_queue_stats["total_added"],
            "total_processed": app.state.conversation_queue_stats["total_processed"],
            "last_added": app.state.conversation_queue_stats["last_added"],
            "last_processed": app.state.conversation_queue_stats["last_processed"]
        }
    except Exception as e:
        logger.error(f"Error getting queue status: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to get queue status")

@app.get("/exploration/training/queue/status-public")
async def get_training_queue_status_public():
    """Get the status of the conversation training queue (public read-only for UI display)."""
    try:
        if not hasattr(app.state, "conversation_queue"):
            return {
                "queue_size": 0,
                "current_size": 0,
                "total_added": 0,
                "total_processed": 0,
                "last_added": None,
                "last_processed": None
            }
        
        # Update current size
        app.state.conversation_queue_stats["current_size"] = app.state.conversation_queue.qsize()
        
        return {
            "queue_size": app.state.conversation_queue_stats["current_size"],
            "current_size": app.state.conversation_queue_stats["current_size"],
            "total_added": app.state.conversation_queue_stats["total_added"],
            "total_processed": app.state.conversation_queue_stats["total_processed"],
            "last_added": app.state.conversation_queue_stats["last_added"],
            "last_processed": app.state.conversation_queue_stats["last_processed"]
        }
    except Exception as e:
        logger.error(f"Error getting queue status: {e}", exc_info=True)
        # Return empty status instead of error for UI
        return {
            "queue_size": 0,
            "current_size": 0,
            "total_added": 0,
            "total_processed": 0,
            "last_added": None,
            "last_processed": None
        }

@app.get("/exploration/training/queue/get-next")
async def get_next_conversation(
    timeout: int = Query(60, description="Timeout in seconds"),
    _: str = Depends(verify_training_auth)
):
    """Get next conversation from queue (for training script, requires authentication).
    
    Conversations are moved to 'pending' state until marked as processed.
    This ensures conversations aren't lost if training stops before a batch completes.
    """
    try:
        if not hasattr(app.state, "conversation_queue"):
            raise HTTPException(status_code=503, detail="Conversation queue not initialized")
        
        # Initialize pending list if needed
        if not hasattr(app.state, "pending_conversations"):
            app.state.pending_conversations = []
        
        # Try to get conversation (non-blocking check first)
        try:
            conversation = app.state.conversation_queue.get_nowait()
            # Move to pending (not yet processed - will be marked when batch completes)
            app.state.pending_conversations.append(conversation)
            # Update stats (but don't mark as processed yet)
            app.state.conversation_queue_stats["current_size"] = app.state.conversation_queue.qsize()
            return conversation
        except:
            # Queue is empty
            raise HTTPException(status_code=204, detail="Queue is empty")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting next conversation: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to get next conversation")

@app.post("/exploration/training/queue/restore-pending")
async def restore_pending_conversations(_: str = Depends(verify_training_auth)):
    """Restore pending conversations back to the queue (if training stopped before batch completion)."""
    try:
        if not hasattr(app.state, "pending_conversations"):
            app.state.pending_conversations = []
        
        # Re-add all pending conversations to the queue
        restored_count = len(app.state.pending_conversations)
        for conversation in app.state.pending_conversations:
            app.state.conversation_queue.put(conversation)
        
        app.state.pending_conversations = []
        
        # Update stats
        app.state.conversation_queue_stats["current_size"] = app.state.conversation_queue.qsize()
        
        logger.info(f"Restored {restored_count} pending conversations to queue")
        
        return {
            "success": True,
            "restored_count": restored_count,
            "queue_size": app.state.conversation_queue_stats["current_size"]
        }
    except Exception as e:
        logger.error(f"Error restoring pending conversations: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to restore pending conversations")

@app.get("/exploration/training/queue/get")
async def get_conversation_queue(_: str = Depends(verify_training_auth)):
    """Get the conversation queue object (for training script to access, requires authentication)."""
    try:
        if not hasattr(app.state, "conversation_queue"):
            raise HTTPException(status_code=503, detail="Conversation queue not initialized")
        
        return {
            "queue_exists": True,
            "queue_size": app.state.conversation_queue.qsize(),
            "stats": app.state.conversation_queue_stats
        }
    except Exception as e:
        logger.error(f"Error getting queue: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to get queue")

@app.post("/exploration/training/queue/mark-processed")
async def mark_conversation_processed(
    request: Dict[str, Any],
    _: str = Depends(verify_training_auth)
):
    """Mark conversations as processed (called by training script, requires authentication).
    
    This actually removes conversations from the pending list, indicating they were
    successfully used in a training batch.
    """
    try:
        if not hasattr(app.state, "pending_conversations"):
            app.state.pending_conversations = []
        
        count = request.get("count", 1)
        
        # Remove from pending (actually processed now)
        removed = min(count, len(app.state.pending_conversations))
        app.state.pending_conversations = app.state.pending_conversations[removed:]
        
        # Update stats
        app.state.conversation_queue_stats["total_processed"] += removed
        app.state.conversation_queue_stats["last_processed"] = datetime.now().isoformat()
        
        return {
            "success": True,
            "total_processed": app.state.conversation_queue_stats["total_processed"],
            "pending_count": len(app.state.pending_conversations)
        }
    except Exception as e:
        logger.error(f"Error marking conversations as processed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to mark as processed")

# ============================================================================
# Collaborative Training Interface (Feature 2)
# ============================================================================

def get_training_sessions_path():
    """Get path to training sessions file."""
    from nanochat.common import get_base_dir
    from pathlib import Path
    base_dir = Path(get_base_dir())
    shared_dir = base_dir / "collaborative_journals" / "shared"
    shared_dir.mkdir(parents=True, exist_ok=True)
    return shared_dir / "training_sessions.json"

def load_training_sessions():
    """Load training sessions."""
    sessions_file = get_training_sessions_path()
    if sessions_file.exists():
        try:
            with open(sessions_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Error loading training sessions: {e}")
            return {"sessions": [], "last_updated": None}
    return {"sessions": [], "last_updated": None}

def save_training_sessions(sessions_data):
    """Save training sessions."""
    sessions_file = get_training_sessions_path()
    try:
        sessions_data["last_updated"] = datetime.now().isoformat()
        with open(sessions_file, 'w', encoding='utf-8') as f:
            json.dump(sessions_data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        logger.error(f"Error saving training sessions: {e}")
        return False

def verify_training_running():
    """Verify that training is actually running."""
    try:
        # Check for both collaborative and standard training processes
        result_collab = subprocess.run(
            ["pgrep", "-f", "collaborative_train"],
            capture_output=True,
            text=True
        )
        result_base = subprocess.run(
            ["pgrep", "-f", "base_train"],
            capture_output=True,
            text=True
        )
        is_running = result_collab.returncode == 0 or result_base.returncode == 0
        pids = []
        if result_collab.returncode == 0:
            pids.extend(result_collab.stdout.strip().split('\n'))
        if result_base.returncode == 0:
            pids.extend(result_base.stdout.strip().split('\n'))
        pids = [p for p in pids if p]  # Remove empty strings
        
        # Check GPU usage if available
        gpu_usage = None
        try:
            if torch.cuda.is_available():
                gpu_usage = {
                    "available": True,
                    "device_count": torch.cuda.device_count(),
                    "current_device": torch.cuda.current_device() if torch.cuda.is_available() else None
                }
        except:
            pass
        
        # Check training state file
        from nanochat.common import get_training_state_path
        state_file = get_training_state_path()
        state_exists = os.path.exists(state_file)
        state_recent = False
        if state_exists:
            try:
                mtime = os.path.getmtime(state_file)
                # Consider recent if updated in last 5 minutes
                state_recent = (time.time() - mtime) < 300
            except:
                pass
        
        return {
            "is_running": is_running,
            "pids": pids,
            "gpu_usage": gpu_usage,
            "state_file_exists": state_exists,
            "state_file_recent": state_recent,
            "verified_at": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error verifying training: {e}")
        return {
            "is_running": False,
            "error": str(e),
            "verified_at": datetime.now().isoformat()
        }

@app.post("/exploration/training/session/start")
async def start_training_session(request: Dict[str, Any]):
    """Start a training session with selected materials."""
    try:
        material_ids = request.get("material_ids", [])
        session_name = request.get("session_name", f"Session {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        
        # Load sessions
        sessions_data = load_training_sessions()
        sessions = sessions_data.get("sessions", [])
        
        # Create new session
        session_id = f"session_{int(time.time() * 1000)}"
        session = {
            "id": session_id,
            "name": session_name,
            "material_ids": material_ids,
            "started_at": datetime.now().isoformat(),
            "status": "active",
            "paused_at": None,
            "resumed_at": None,
            "stopped_at": None,
            "progress": {
                "current_material": material_ids[0] if material_ids else None,
                "position": 0,
                "total_progress": 0
            },
            "linked_conversations": [],
            "linked_memories": [],
            "linked_journals": []
        }
        
        sessions.append(session)
        sessions_data["sessions"] = sessions
        
        # Start actual training if not already running
        training_verify = verify_training_running()
        if not training_verify.get("is_running"):
            # Start training
            start_result = await start_training()
            if not start_result.get("success"):
                return {
                    "success": False,
                    "message": f"Failed to start training: {start_result.get('message')}",
                    "session": session
                }
        
        # Update material last_used
        if material_ids:
            library = load_model_library()
            materials = library.get("materials", [])
            for material in materials:
                if material.get("id") in material_ids:
                    material["last_used"] = datetime.now().isoformat()
                    if session_id not in material.get("training_sessions", []):
                        if "training_sessions" not in material:
                            material["training_sessions"] = []
                        material["training_sessions"].append(session_id)
            save_model_library(library)
        
        if save_training_sessions(sessions_data):
            return {
                "success": True,
                "session": session,
                "training_status": training_verify,
                "message": f"Training session '{session_name}' started"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to save session")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting training session: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to start session")

@app.post("/exploration/training/session/pause")
async def pause_training_session(session_id: str = Query(..., description="Session ID to pause")):
    """Pause a training session."""
    try:
        sessions_data = load_training_sessions()
        sessions = sessions_data.get("sessions", [])
        
        session = next((s for s in sessions if s.get("id") == session_id), None)
        if not session:
            raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
        
        if session.get("status") != "active":
            raise HTTPException(status_code=400, detail=f"Session is not active (status: {session.get('status')})")
        
        session["status"] = "paused"
        session["paused_at"] = datetime.now().isoformat()
        
        # Note: We don't actually pause training process, just mark session as paused
        # The training continues, but the session is marked as paused
        
        if save_training_sessions(sessions_data):
            return {
                "success": True,
                "session": session,
                "message": f"Session '{session.get('name')}' paused"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to save session")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error pausing session: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to pause session")

@app.post("/exploration/training/session/resume")
async def resume_training_session(session_id: str = Query(..., description="Session ID to resume")):
    """Resume a paused training session."""
    try:
        sessions_data = load_training_sessions()
        sessions = sessions_data.get("sessions", [])
        
        session = next((s for s in sessions if s.get("id") == session_id), None)
        if not session:
            raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
        
        if session.get("status") != "paused":
            raise HTTPException(status_code=400, detail=f"Session is not paused (status: {session.get('status')})")
        
        session["status"] = "active"
        session["resumed_at"] = datetime.now().isoformat()
        
        # Verify training is still running
        training_verify = verify_training_running()
        if not training_verify.get("is_running"):
            # Try to start training
            start_result = await start_training()
            if not start_result.get("success"):
                return {
                    "success": False,
                    "message": f"Failed to resume training: {start_result.get('message')}",
                    "session": session
                }
        
        if save_training_sessions(sessions_data):
            return {
                "success": True,
                "session": session,
                "training_status": training_verify,
                "message": f"Session '{session.get('name')}' resumed"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to save session")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error resuming session: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to resume session: {str(e)}")

@app.post("/exploration/training/session/stop")
async def stop_training_session(session_id: str = Query(..., description="Session ID to stop")):
    """Stop a training session."""
    try:
        sessions_data = load_training_sessions()
        sessions = sessions_data.get("sessions", [])
        
        session = next((s for s in sessions if s.get("id") == session_id), None)
        if not session:
            raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
        
        session["status"] = "stopped"
        session["stopped_at"] = datetime.now().isoformat()
        
        # Note: We don't stop the training process, just mark session as stopped
        # The training can continue for other sessions
        
        if save_training_sessions(sessions_data):
            return {
                "success": True,
                "session": session,
                "message": f"Session '{session.get('name')}' stopped"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to save session")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error stopping session: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to stop session")

@app.get("/exploration/training/session/status")
async def get_training_session_status(session_id: Optional[str] = Query(None, description="Session ID, or None for current active session")):
    """Get detailed status for a training session."""
    try:
        sessions_data = load_training_sessions()
        sessions = sessions_data.get("sessions", [])
        
        # Get session
        if session_id:
            session = next((s for s in sessions if s.get("id") == session_id), None)
            if not session:
                raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
        else:
            # Get most recent active session
            active_sessions = [s for s in sessions if s.get("status") == "active"]
            if not active_sessions:
                raise HTTPException(status_code=404, detail="No active session found")
            session = sorted(active_sessions, key=lambda s: s.get("started_at", ""), reverse=True)[0]
        
        # Verify training is running
        training_verify = verify_training_running()
        
        # Get training state
        from nanochat.common import get_training_state_path
        state_file = get_training_state_path()
        training_state = {}
        if os.path.exists(state_file):
            try:
                with open(state_file, 'r') as f:
                    training_state = json.load(f)
            except:
                pass
        
        return {
            "success": True,
            "session": session,
            "training_verification": training_verify,
            "training_state": training_state,
            "is_training_active": training_verify.get("is_running", False)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting session status: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to get session status")

@app.get("/exploration/training/verify")
async def verify_training():
    """Verify that training is actually running."""
    try:
        verification = verify_training_running()
        
        # Get training state
        from nanochat.common import get_training_state_path
        state_file = get_training_state_path()
        training_state = {}
        if os.path.exists(state_file):
            try:
                with open(state_file, 'r') as f:
                    training_state = json.load(f)
            except:
                pass
        
        return {
            "success": True,
            "verification": verification,
            "training_state": training_state,
            "is_running": verification.get("is_running", False)
        }
    except Exception as e:
        logger.error(f"Error verifying training: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to verify training")

@app.get("/health")
async def health():
    """Health check endpoint."""
    worker_pool = getattr(app.state, 'worker_pool', None)
    return {
        "status": "ok",
        "ready": worker_pool is not None and len(worker_pool.workers) > 0,
        "num_gpus": worker_pool.num_gpus if worker_pool else 0,
        "available_workers": worker_pool.available_workers.qsize() if worker_pool else 0
    }

if __name__ == "__main__":
    import uvicorn
    print(f"Starting Exploration Server")
    print(f"Temperature: {args.temperature}, Top-k: {args.top_k}, Max tokens: {args.max_tokens}")
    uvicorn.run(app, host=args.host, port=args.port)

