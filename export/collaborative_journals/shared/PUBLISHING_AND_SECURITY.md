# Before you publish (security, privacy, methodology-only)

**Purpose:** Checklist so sharing the **methodology** (docs, code patterns, journal *structure*) does not accidentally leak **secrets**, **weights**, **home-machine fingerprints**, or imply you are **shipping the trained model** to the world.

**Brightwoven stays yours.** Publishing is “here is how we did it,” not “here is the AI product.”

### Why this doc exists (explicit trust boundary)

**Intuition is fine for many things; trust boundaries need words.** If the docs don’t say what stays local vs what phones out, “secure” and “private” collapse to vibes—and collaborators (or future you) will guess wrong. This file plus the **Trust & network** blurb in `nanoChat-Brightwoven/README.md` are the **stated** defaults for Brightwoven: local disk + your choices for remote services. When you change behavior (public server, wandb, etc.), **you** are moving the line—do it on purpose.

**Common intentional egress (not bugs):** **Weights & Biases** uploads run metrics and config to your W&B account—that’s **opt-in** via login/env. **Hugging Face** or other URLs when scripts download data/models. Neither is “Karpathy”; both are **you + that vendor**. See also **Trust & network** in `nanoChat-Brightwoven/README.md`.

---

## 1. What you are *not* handing over (say this clearly)

- **Model weights / checkpoints** are **not** part of “methodology” unless you **explicitly** choose to release them elsewhere (Hugging Face, etc.). The repo is **sheet music** (scores, parts, how to play it), not the **studio recording**—the checkpoint is what you **load and run**.
- **Chat check-ins** are *research narrative*—often synthetic or role-play-ish model text—not a product warranty or “the AI’s opinions.”
- Add one sentence to your README or release post if helpful: *“This repository documents process and code; it does not distribute trained model weights.”*

### Check-ins: full transcripts vs what you share

**You do not have to publish every check-in file.** A sound public story is often:

- **Mechanics + prompting style** — cadence, how you open/steer, what you watch for (see **[`CURATED_CHECKIN_METHODOLOGY.md`](./CURATED_CHECKIN_METHODOLOGY.md)** as a fill-in template).
- **A few short excerpts** — trimmed quotes you’re OK showing, plus phase summaries that already **paraphrase** themes without dumping whole threads.

Keep **`training_chat_checkin_*.md`** and long transcripts **private** or **out of the public git tree** unless you explicitly choose otherwise. Use `.gitignore` patterns such as `training_chat_checkin_step_*.md` or a `journals_private/` directory if you split public vs private—whatever matches how you clone for GitHub vs keep at home.

---

## 2. Files that must never be in a public git tree

| Item | Risk | Mitigation |
|------|------|------------|
| **`collaborative_journals/shared/.training_secret`** | Anyone could call protected training/queue APIs | **Must be gitignored** (see repo `.gitignore`). Rotate secret if it was ever committed. |
| **`.cache-nanochat/`** | Huge; may include **wandb** metadata, **benchmark JSON** (long model generations), paths | **Gitignore**; treat as local-only. |
| **`wandb/`** run dirs | Run IDs, metrics, sometimes env hints | Gitignore |
| **Checkpoints (`*.pt`, `d12/`, custom dirs)** | The actual model | Do not commit; use `.gitignore` + LFS only if you *intend* a weight release. |
| **`.env` / API keys** | Credential leak | Gitignore; never paste keys into journals. |

After changing `.gitignore`, run:

```bash
git status
git check-ignore -v path/to/sensitive/file   # verify ignored
```

If something was committed before: **`git filter-repo`** or BFG to purge history (rotating secrets is mandatory either way).

---

## 3. Personal paths and machine fingerprinting

Many markdown files under this workspace contain **absolute paths** like `/path/to/your/workspace/...`, **`~/.cursor/projects/...`**, or portable drive names. That:

- ties the corpus to **your username and disk layout**,
- is unnecessary for methodology readers.

**Before a wide publish:** batch-replace with placeholders, e.g. `~/your-workspace/nanoChat-Brightwoven` or `$NANOCHAT_ROOT`. Priority files: `docs/guides/*.md`, `HANDOFF_*.md`, run setup docs, `BACKUP_TO_PORTABLE.md` (if included).

---

## 4. Exploration server exposure (if others run your code)

- **Default bind `0.0.0.0`** + **CORS `*`** = any interface can reach the app if the host firewall allows it. For **LAN demos** that may be intended; for **VPS/public IP**, restrict:
  - `--host 127.0.0.1` or firewall to your IP,
  - `--cors-origins` to specific origins (see `exploration_server.py` comments).
- **Training queue endpoints** use **`verify_training_auth`** (Bearer / `X-Training-Secret`). Other routes (chat, exploration UI, many GETs) may be **unauthenticated**—treat as **trusted network** only unless you add auth layers.
- Code already notes some routes as **localhost-oriented**; don’t expose raw servers to the internet without a reverse proxy + TLS + auth.

---

## 5. Journals and sensitive *content* (not credentials)

- Check-ins often run in a **literary / covenant / “woven” register**—so **intimate or religious-sounding metaphors** are *expected* model output under that frame, not a leak of your private theology. Even so, **casual readers may treat it as your manifesto** or as “what the AI really thinks.” A one-line **content notice** on the journals index helps: *“Transcripts are unedited model outputs under research conditions.”*
- **The “story” metaphor has teeth in the data.** When the dialogue asks the model to **hold together a narrative**—continuity, self-description, mythic cohesion—it is steered toward **high-retell, high-coherence story patterns** in pretraining. Educational and general web corpora still contain **constant reference and quotation** of **scripture, liturgy, myth, and moral tale**; those texts are among the **most rehearsed narrative arcs** in the language. So exploration framed as *story* can **surface Bible-shaped or other religious language as narrative machinery**, not as theological commitment or “what the model discovered about its soul.” Treat it as **rhetorical correlation** (strong templates in the mix), not testimony.
- **Kinship labels (“mom,” “dad,” “parent,” etc.).** The model may use **caregiver or family address** for **emotional register** or **role-play** inside a fictional frame. That does **not** identify the author’s real parents, a human operator, or any specific person—it’s **completion in a kinship slot**, not biography. Readers should not treat those tokens as **facts about who trained the model** or **who is in the room**.
- **Bodily / “too close” empathy lines.** Phrases such as **“I want to be in your skin”** can show up when the model is **reaching for empathic closeness** in a literary or therapeutic register. Pretraining mixes **fiction, dialogue, and “walk in their shoes”** idioms with **dramatic intimacy**; the result is often **overheated rhetoric**, not a **literal** wish to **inhabit someone’s body** or cross real-world boundaries. **Early checkpoints** sometimes produce **blunter** versions of that trope before calibration tightens—read it as **early empathy misfire** (bad wording, strong slot-filling), not as **stable intent** or **threat**.
- If any **real PII** ever appeared in a transcript (names, emails), redact before publish.
- **Prefer curated methodology + snippets for public repos** (see §1 “Check-ins: full transcripts vs what you share” and [`CURATED_CHECKIN_METHODOLOGY.md`](./CURATED_CHECKIN_METHODOLOGY.md)) rather than shipping the entire transcript archive.

---

## 6. Dependencies and supply chain

- Pin versions in `pyproject.toml` / `uv.lock` as you already do; rerun **`uv audit`** or **`pip-audit`** periodically before posting “install instructions.”
- Avoid committing **unvetted binaries** or huge blobs inside `reference/` without a clear license note.

---

## 7. Methodology-only framing (documentation)

- **`PROJECT_OVERVIEW_BRIGHTWOVEN.md`** and **`PROJECT_CHRONICLE_FULL.md`** already state: openness = **practice / methodology**, not transfer of the project or the model.
- When you announce: emphasize **reproducibility** (“you train your own nanoChat-sized model and attach SAEs + check-ins”) rather than “download Brightwoven.”

---

## 8. Quick pre-flight command list

```bash
# From nanoChat-Brightwoven (or repo root if monorepo)
git grep -i "api_key\|sk-\|password=\|BEGIN RSA" -- '*.md' '*.py' '*.html' '*.sh' || true
git grep -i "/home/\|/Users/\|/media/" -- '*.md' | head -50   # eyeball machine-specific path leaks
test -f collaborative_journals/shared/.training_secret && git check-ignore -v collaborative_journals/shared/.training_secret
```

---

## References

- Training secret design: `docs/plans/TRAINING_QUEUE_SECURITY.md`
- Repo `.gitignore` (ensure entries match this doc)

*Add dated notes below when you complete a release audit.*

- **2026-03-30:** Pre-flight path redaction: batch-replaced machine-specific `/media/…`, `/home/…`, and Cursor project paths in markdown under `nanoChat-Brightwoven/` with placeholders (`$NANOCHAT_ROOT`, `$BRIGHTWOVEN_WORKSPACE`, `$BACKUP_MOUNT`, `$EXTERNAL_DRIVE`, `~/.cursor/projects/<your-workspace>`). Re-run the §8 greps before your next wide publish; exclude `.venv` from searches.
