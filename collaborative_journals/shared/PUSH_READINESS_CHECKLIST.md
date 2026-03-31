# Push readiness checklist (Brightwoven)

Use this to do one final pass before publishing docs/code while training is running.

## 0) Methodology-only GitHub repo (recommended)

**Goal:** Ship **methodology** (code, guides, phase summaries, curated check-in *patterns*)—not weights, caches, W&B dumps, or full raw transcripts.

- **Git root:** **`nanoChat-Brightwoven/`** only. Keep `brightwoven_rhettcon/` (backups, extra drives, workspace clutter) **out** of that repo.
- **`.gitignore`** already drops: `.venv/`, `.cache-nanochat/`, `wandb/`, `*.pt`, secrets, and **many** `training_chat_*` / `training_conversation_*` transcript globs under `shared/`. You still **commit** things like `*phase_summary*.md`, [`BRIGHTWOVEN_PHASE_LOGS_SUMMARY.md`](./BRIGHTWOVEN_PHASE_LOGS_SUMMARY.md), [`CURATED_CHECKIN_METHODOLOGY.md`](./CURATED_CHECKIN_METHODOLOGY.md), and indexes if you want them public.
- **Before push:** skim [`PUBLISHING_AND_SECURITY.md`](./PUBLISHING_AND_SECURITY.md); use selective `git add` if anything sensitive isn’t caught by ignore rules.

## 0b) Git not initialized yet?

- `cd nanoChat-Brightwoven` → `git init` → add GitHub `origin` → commit → push (see GitHub setup in your notes or docs).

## 1) What changed in this pass (review targets)

- [`README.md`](../../README.md)
- [`PROJECT_GOALS_AND_APPROACH.md`](../../PROJECT_GOALS_AND_APPROACH.md) (incl. SAE framing + link to bias note in exploration guide)
- [`docs/guides/EXPLORATION_SERVER_GUIDE.md`](../../docs/guides/EXPLORATION_SERVER_GUIDE.md) (incl. **UI tour** screenshots under `docs/guides/images/exploration_ui/`)
- [`START_HERE.md`](./START_HERE.md)
- [`PROJECT_VOICE.md`](./PROJECT_VOICE.md)
- [`PUBLISHING_AND_SECURITY.md`](./PUBLISHING_AND_SECURITY.md) (before any public push)
- [`ENGINEERING_CHANGELOG.md`](./ENGINEERING_CHANGELOG.md)
- [`DOC_REVIEW_PACKAGE.md`](./DOC_REVIEW_PACKAGE.md) (full skim list, if you use it)
- [`PUSH_READINESS_CHECKLIST.md`](./PUSH_READINESS_CHECKLIST.md) (this file)

**Logo assets (Brightwoven wordmark):**

- [`dev/nanochat.png`](../../dev/nanochat.png) (active README / UI logo)
- [`dev/nanochat-original.png`](../../dev/nanochat-original.png) (upstream-style backup)
- [`dev/logo_candidates/nanochat-brightwoven-selected.png`](../../dev/logo_candidates/nanochat-brightwoven-selected.png) (labeled chosen variant)
- Other variants: [`dev/logo_candidates/`](../../dev/logo_candidates/) (same folder on disk)

## 2) Fast human review order (10-15 min)

1. [`START_HERE.md`](./START_HERE.md)
2. [`README.md`](../../README.md) (Brightwoven block near top + logo)
3. [`PROJECT_GOALS_AND_APPROACH.md`](../../PROJECT_GOALS_AND_APPROACH.md) (SAE ask/probe framing + bias cross-link)
4. [`docs/guides/EXPLORATION_SERVER_GUIDE.md`](../../docs/guides/EXPLORATION_SERVER_GUIDE.md) (scope/SAE notes, bias section, **UI tour** images)
5. [`PROJECT_VOICE.md`](./PROJECT_VOICE.md) (tone line consistency)
6. [`PUBLISHING_AND_SECURITY.md`](./PUBLISHING_AND_SECURITY.md)
7. [`ENGINEERING_CHANGELOG.md`](./ENGINEERING_CHANGELOG.md)
8. Logo files under [`dev/`](../../dev/) (see list in §1)

## Optional polish before public push :P

- [`docs/guides/images/exploration_ui/`](../../docs/guides/images/exploration_ui/) — screenshots are **placeholders** for now. Replace with **tidied / cropped / prettier** versions when you feel like it; same filenames keep the guide working. (Also noted in [`EXPLORATION_SERVER_GUIDE.md`](../../docs/guides/EXPLORATION_SERVER_GUIDE.md) § *UI tour*.)

## 3) Confirm wording intent

- SAEs can be in the stack from day one.
- "Going looking" is deferred until model can engage and you can ask in-loop.
- The ask itself is part of the method (not just a gate).
- RLHF caveat is explicit: preference loops can homogenize models and can accidentally inject rater bias/preference into behavior.
- Benchmarks are not sufficient alone: "wrong" answers are sometimes more plausible/coherent than keyed answers.
- Benchmark reading method is explicit: include pre/post reasoning traces per question and plausibility-oriented rating, not score-only reporting.
- Check-in interpretation avoids default "noise" framing: repetition can be the model working through a concept, not just failure.
- If another assistant/agent is in the loop, remind it repeatedly not to collapse repetition into "just noise."
- Concept-freezing readiness is still in flux: no final criterion yet; "PhD-style question + thesis defense" is a promising direction once coherence is higher.
- No policy drift: publishing/security remains the canonical public boundary doc.
- Loss/gradients: don’t optimize for the prettiest loss curve; spikes smoothed over recent windows; temporary loss rise + slow recovery can be OK; knob changes framed as hypotheses (see [`PROJECT_GOALS_AND_APPROACH.md`](../../PROJECT_GOALS_AND_APPROACH.md) §2, **Loss and gradients**).

## 4) Keep training artifacts out of push

- Ensure these stay ignored/private:
  - `.cache-nanochat/`
  - `wandb/`
  - checkpoints (`*.pt`, model dirs)
  - `collaborative_journals/shared/.training_secret`
  - any local `.env` / API keys

## 5) Final pre-push commands (in a real git clone)

```bash
git status
git diff --stat
git diff
```

If clean and intentional:

```bash
git add README.md PROJECT_GOALS_AND_APPROACH.md docs/guides/EXPLORATION_SERVER_GUIDE.md docs/guides/images/exploration_ui/*.png dev/nanochat.png dev/nanochat-original.png dev/logo_candidates/ collaborative_journals/shared/START_HERE.md collaborative_journals/shared/PROJECT_VOICE.md collaborative_journals/shared/PUBLISHING_AND_SECURITY.md collaborative_journals/shared/ENGINEERING_CHANGELOG.md collaborative_journals/shared/PUSH_READINESS_CHECKLIST.md
git commit -m "Refine SAE framing and update doc map for publish readiness"
git push
```

## 6) Training run note

- Active run was started for 104000 -> 106000 generalized continuation.
- You can push docs while run is active; just avoid committing logs/cache/checkpoints.
