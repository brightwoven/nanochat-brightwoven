# Recurring issues & quick fixes

Short list of things that have come up more than once and how we get them working again.

---

## Training won’t start — “PyTorch cannot see a GPU”

**What you see:**  
`❌ PyTorch cannot see a GPU (torch.cuda.is_available() is False).`

**Why:** The environment where the script ran (e.g. Cursor’s terminal, some SSH sessions, containers) doesn’t have a visible GPU or the right CUDA setup.

**Fix:** Run training from a terminal where the GPU is actually available:

- Same machine: use a normal terminal (not necessarily the one inside Cursor).
- Check first: `nvidia-smi` and `python -c "import torch; print(torch.cuda.is_available())"` should show GPU and `True`.

Then start training there, e.g.:

```bash
cd /path/to/nanoChat-Brightwoven
./scripts/start_generalized_training.sh 102000 2000
```

**Optional:** To allow CPU training anyway (slow):  
`ALLOW_CPU_TRAINING=1 ./scripts/start_training_standard.sh <step> <iters>` (and set `TRAINING_DATA_DIR` if you need a specific data dir).

---

## Exploration server not reachable (e.g. from another device)

**What you see:** Server “started” but you can’t open it in the browser, or only from the same machine.

**Why:** Server was bound to `127.0.0.1` (localhost only), or port is blocked by firewall.

**Fix:**

1. **Bind to all interfaces:** Start with the script that uses `--host 0.0.0.0` (e.g. `./scripts/start_exploration.sh` — it’s already set that way).
2. **From another device:** Use the machine’s LAN IP and port, e.g. `http://<machine-ip>:8001`. The start script prints a “LAN” URL when the health check passes.
3. **Firewall:** If it still doesn’t connect, open the port on the host, e.g.  
   `sudo ufw allow 8001` then `sudo ufw reload` (if you use UFW).
4. **Slow first load:** Model load can take 30–60s; wait a bit then try `curl http://127.0.0.1:8001/health` or the LAN URL.

---

## Exploration server — PermissionError in “compile_worker” subprocess

**What you see:** In `/tmp/exploration_server.log`:  
`PermissionError: [Errno 13] Permission denied` in `torch._inductor.compile_worker`.

**Why:** PyTorch’s inductor spawns a subprocess that can hit permission limits in some environments (e.g. containers, restricted /dev/shm).

**Fix:** The start script already sets `TORCHINDUCTOR_DISABLE=1`; the server also sets it in Python before importing torch. The error may still appear in the log once, but startup should complete and the server should respond. If it keeps crashing, run the server in an environment that allows the subprocess (e.g. not a heavily restricted container).

---

## Quick reference

| Issue | Quick fix |
|-------|-----------|
| Training: no GPU | Run `start_generalized_training.sh` (or `start_training_standard.sh`) from a GPU-visible terminal. |
| Server not reachable | Use `--host 0.0.0.0`, try LAN URL, open port 8001 in firewall if needed. |
| Server: inductor PermissionError | Already mitigated; if it persists, run server in a less restricted environment. |

If you add new recurring issues, drop them in here with a one-line “what you see” and “fix.”
