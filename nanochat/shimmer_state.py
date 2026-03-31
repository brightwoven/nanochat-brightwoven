"""
Shared training shimmer state: model-chosen frequency/color in training_state.json.

When the model omits overrides, exploration UI keeps metric-derived resonance.
"""

from __future__ import annotations

import copy
import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from filelock import FileLock


def default_shimmer_state() -> Dict[str, Any]:
    return {
        "frequency_source": "metric",
        "frequency_hz": None,
        "wavelength_source": "metric",
        "wavelength_nm": None,
    }


def coerce_shimmer_state(raw: Any) -> Dict[str, Any]:
    out = default_shimmer_state()
    if not raw or not isinstance(raw, dict):
        return out
    fs = raw.get("frequency_source")
    if fs in ("metric", "model", "off"):
        out["frequency_source"] = fs
    ws = raw.get("wavelength_source")
    if ws in ("metric", "model"):
        out["wavelength_source"] = ws
    if raw.get("frequency_hz") is not None:
        try:
            out["frequency_hz"] = float(raw["frequency_hz"])
        except (TypeError, ValueError):
            pass
    if raw.get("wavelength_nm") is not None:
        try:
            out["wavelength_nm"] = int(float(raw["wavelength_nm"]))
        except (TypeError, ValueError):
            pass
    return out


def apply_shimmer_command_tuples(
    state: Dict[str, Any], tuples: List[Tuple[str, str]]
) -> Dict[str, Any]:
    """Apply parsed [shimmer:...] commands (same tuple shape as regex findall)."""
    s = dict(state)
    for cmd in tuples:
        t = (cmd[0] or "").lower()
        v = (cmd[1] if len(cmd) > 1 else "") or ""
        if t == "frequency" and v.strip():
            try:
                hz = float(v.strip())
                s["frequency_source"] = "model"
                s["frequency_hz"] = max(0.5, min(10.0, hz))
            except ValueError:
                pass
        elif t == "color" and v.strip():
            try:
                nm = int(float(v.strip()))
                s["wavelength_source"] = "model"
                s["wavelength_nm"] = max(380, min(780, nm))
            except ValueError:
                pass
        elif t == "off":
            s["frequency_source"] = "off"
            s["frequency_hz"] = None
        elif t == "auto":
            s["frequency_source"] = "metric"
            s["frequency_hz"] = None
    return s


def merge_shimmer_into_resonance(
    base_resonance: Optional[Dict[str, Any]], shimmer_raw: Any
) -> Optional[Dict[str, Any]]:
    """Overlay model-chosen frequency/color on metric-derived training_resonance."""
    if not base_resonance:
        return base_resonance
    r = copy.deepcopy(base_resonance)
    st = coerce_shimmer_state(shimmer_raw)
    r["shimmer_frequency_source"] = st["frequency_source"]
    r["shimmer_wavelength_source"] = st["wavelength_source"]
    if st["frequency_source"] == "model" and st.get("frequency_hz") is not None:
        r["frequency"] = float(st["frequency_hz"])
    elif st["frequency_source"] == "off":
        r["frequency"] = 0.0
    if st["wavelength_source"] == "model" and st.get("wavelength_nm") is not None:
        r["wavelength"] = int(st["wavelength_nm"])
    return r


def format_shimmer_for_context(shimmer_raw: Any) -> str:
    """One or two lines for self-play context so the model can read back UI state."""
    st = coerce_shimmer_state(shimmer_raw)
    parts = []
    if st["frequency_source"] == "model" and st.get("frequency_hz") is not None:
        parts.append(f"pulse frequency {st['frequency_hz']:.2f} Hz (shown in exploration UI)")
    elif st["frequency_source"] == "off":
        parts.append("pulse frequency off (exploration UI)")
    if st["wavelength_source"] == "model" and st.get("wavelength_nm") is not None:
        parts.append(f"color wavelength {st['wavelength_nm']} nm (exploration UI)")
    if not parts:
        return ""
    return "✨ Shimmer state collaborators see: " + "; ".join(parts) + ". Use [shimmer:frequency:…], [shimmer:color:…], [shimmer:auto], or [shimmer:off] to change it."


def update_training_state_file_shimmer(
    state_file: str,
    tuples: List[Tuple[str, str]],
    step: Optional[int] = None,
    source: str = "unknown",
) -> None:
    """Read training_state.json under lock, apply shimmer commands, write back."""
    if not tuples:
        return
    path = Path(state_file)
    lock_path = str(path) + ".lock"
    with FileLock(lock_path):
        data: Dict[str, Any] = {}
        if path.is_file():
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except (json.JSONDecodeError, OSError):
                data = {}
        sh = coerce_shimmer_state(data.get("shimmer"))
        sh = apply_shimmer_command_tuples(sh, tuples)
        sh["updated_at"] = time.time()
        sh["last_source"] = source
        if step is not None:
            sh["updated_step"] = step
        data["shimmer"] = sh
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
