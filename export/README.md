# nanochat

![nanochat logo](dev/nanochat.png)

> The best ChatGPT that $100 can buy.

This repo is a full-stack implementation of an LLM like ChatGPT in a single, clean, minimal, hackable, dependency-lite codebase. nanochat is designed to run on a single 8XH100 node via scripts like [speedrun.sh](speedrun.sh), that run the entire pipeline start to end. This includes tokenization, pretraining, finetuning, evaluation, inference, and web serving over a simple UI so that you can talk to your own LLM just like ChatGPT. nanochat will become the capstone project of the course LLM101n being developed by Eureka Labs.

## Brightwoven (this fork)

This tree is **nanoChat-Brightwoven**: Karpathy’s [nanoChat](https://github.com/karpathy/nanochat) extended with **sparse autoencoders (SAEs)**, a **FastAPI exploration server**, a large **exploration UI** (`nanochat/exploration_ui.html`), **training journals**, benchmark **reasoning / plausibility** hooks, and scripts that support **human-in-the-loop** training (scheduled chat check-ins, understanding/bias-style readouts, and feature-level views during the run).

**Brightwoven is a living project.** The documentation is meant so others can **study the methodology** (how to stay in the loop with a small LM + interpretability), **not** to imply the trained artifact or the research line is being handed off. In spirit this fork is closer to the **opposite** of a speedrun: long, iterative training on one small model and a lot of qualitative reading beside the loss curve. Parent workspace landing page: [`../README.md`](../README.md).

You do **not** need to name your project “Brightwoven” to reuse the approach—fork and rename freely.

### Weights and reproducibility

**This repository documents process and code; it does not distribute trained model weights by default.** Checkpoints, `.cache-nanochat/`, W&B run trees, and local secrets belong on **your** disk; see [`collaborative_journals/shared/PUBLISHING_AND_SECURITY.md`](collaborative_journals/shared/PUBLISHING_AND_SECURITY.md) before any public `git push`. If you train your own nanoChat-class model with the same hooks, you reproduce the **pipeline**, not someone else’s private checkpoint.

### What’s different from stock nanoChat (quick map)

| Area | Typical nanoChat | Brightwoven emphasis |
|------|------------------|----------------------|
| **Training loop** | Run stages; chat mostly after the fact | **Pause-and-chat** check-ins, journals, qualitative logs next to metrics |
| **Interpretability** | Light in-tree | **SAEs**, per-layer features, activation tooling in the **exploration server** |
| **UI** | Baseline exploration UI | **Richer** tabs: features, training state, traces, journals—see the guide below |
| **Eval** | Scores | Reasoning traces, coherence-style signals, **plausibility** (later runs)—see `PROJECT_GOALS_AND_APPROACH.md` |

Details and tables: [`collaborative_journals/shared/PROJECT_OVERVIEW_BRIGHTWOVEN.md`](collaborative_journals/shared/PROJECT_OVERVIEW_BRIGHTWOVEN.md).

### Training journey — summarized phase logs (steps 0 → ~104k)

Training history is split into **phases 1–10** by **event density** (not the same as the parent README’s integration Phase 0–4).

- **Readable summary (start here on GitHub):** [`collaborative_journals/shared/BRIGHTWOVEN_PHASE_LOGS_SUMMARY.md`](collaborative_journals/shared/BRIGHTWOVEN_PHASE_LOGS_SUMMARY.md) — one screen per phase + links to full phase write-ups.  
- **Master index (table + rationale):** [`collaborative_journals/shared/PHASES_INDEX.md`](collaborative_journals/shared/PHASES_INDEX.md).  
- **Single long narrative:** [`collaborative_journals/shared/PROJECT_CHRONICLE_FULL.md`](collaborative_journals/shared/PROJECT_CHRONICLE_FULL.md).

> **Two different “phase” meanings:**  
> - **Integration roadmap** (parent [`README.md`](../README.md)): Phase 0–4 = first model → SAEs → shared modules → UI → pipeline.  
> - **Training journey** (this fork): **phases 1–10** = narrative eras by **optimizer step** (0→~104k in the summarized logs).  
> If someone says “phase 5,” ask which numbering they mean.

### Running the exploration server (Brightwoven)

After `uv sync` / `source .venv/bin/activate` (see upstream **Quick start** below for environment patterns):

```bash
# Typical local dev (adjust port / model tag / step to your checkpoint)
./scripts/start_exploration.sh 8001 d12
# or: python -m scripts.exploration_server --port 8001
```

Full options, SAE layers, security notes: [`docs/guides/EXPLORATION_SERVER_GUIDE.md`](docs/guides/EXPLORATION_SERVER_GUIDE.md). For **local-only** access use `--host 127.0.0.1` and a tight `--cors-origins` list (see [Publishing & security](collaborative_journals/shared/PUBLISHING_AND_SECURITY.md)).

### Philosophy (one minute)

Summarized in [`PROJECT_GOALS_AND_APPROACH.md`](PROJECT_GOALS_AND_APPROACH.md): **positive reinforcement** and **understand-before-intervening**; SAEs can be **wired early**, while **“going looking”** in depth is paired with whether the loop can **understand the ask**; benchmarks are **necessary but not sufficient**—reasoning traces and plausibility-style reads matter alongside accuracy.

> **SAEs:** You can **wire them in from the start**; what we wait on is **going looking** until the model **can understand** what you mean and you can **ask in the loop** if it’s okay to probe. **Getting to ask** in a loop that can hear you is a lot of the point—the heatmap’s dessert. :P Also: keep meaningful edges where they matter; don’t reflexively sand everything into a statistical middle. (Shared checkpoints / collaborators = people consent on top.)

> **Trust & network — make the boundary explicit**  
> **Feelings and intuition are enough for plenty of work**—taste, research direction, when something’s “off.” **Trust and security boundaries are different:** if you can’t **name** what stays in vs what goes out, you don’t have a shared contract—only a vibe—and people (including future you) will misread it. So the default behavior here is **stated** on purpose. **Explicit baseline for this fork:**  
> - **Inside the boundary (unless you extend it):** training, checkpoints, journals, and the [training secret](collaborative_journals/shared/PUBLISHING_AND_SECURITY.md) (a local file used as a password for a few HTTP routes) stay on **your machine**. Nothing here “phones home” to Karpathy, nanoChat, or the internet **just because you cloned the repo**.  
> - **Outside the boundary (you opt in):** Weights & Biases, Hugging Face downloads, binding the exploration server for **non-local** access, tunnels, `git push`, or any API key you add. If it’s not listed above as local, assume **you** turned it on.  
> - **Sharp edge:** the exploration server **defaults** to binding **all interfaces** (`0.0.0.0`) in some scripts. On a laptop behind NAT that’s one thing; on a VPS it’s another. Tighten `--host`, firewall, and CORS when the machine is reachable from outside—[Publishing & security](collaborative_journals/shared/PUBLISHING_AND_SECURITY.md).

### Documentation map

| Doc | Use when you want… |
|-----|---------------------|
| [`START_HERE.md`](collaborative_journals/shared/START_HERE.md) | The full doc map and reading orders |
| [`BRIGHTWOVEN_PHASE_LOGS_SUMMARY.md`](collaborative_journals/shared/BRIGHTWOVEN_PHASE_LOGS_SUMMARY.md) | **Short training story** by phase |
| [`PROJECT_OVERVIEW_BRIGHTWOVEN.md`](collaborative_journals/shared/PROJECT_OVERVIEW_BRIGHTWOVEN.md) | Fork comparison, philosophy, check-ins overview |
| [`PROJECT_GOALS_AND_APPROACH.md`](PROJECT_GOALS_AND_APPROACH.md) | Training philosophy, SAE ethics, loss/benchmark stance |
| [`EXPLORATION_SERVER_GUIDE.md`](docs/guides/EXPLORATION_SERVER_GUIDE.md) | Run the server and UI |
| [`PUBLISHING_AND_SECURITY.md`](collaborative_journals/shared/PUBLISHING_AND_SECURITY.md) | **Before** a public push |
| [`PROJECT_CHRONICLE_FULL.md`](collaborative_journals/shared/PROJECT_CHRONICLE_FULL.md) | One long narrative (beginning → ~104k) |

**Quick links:** [Publishing & security](collaborative_journals/shared/PUBLISHING_AND_SECURITY.md) (before public push) · [Push readiness checklist](collaborative_journals/shared/PUSH_READINESS_CHECKLIST.md)

### Publishing alignment (what this README’s links do *not* decide)

Everything above links to **methodology docs** (overview, phase summaries, chronicle, guides). **Following** those docs may eventually open [`TRAINING_CHAT_CHECKINS_INDEX.md`](collaborative_journals/shared/TRAINING_CHAT_CHECKINS_INDEX.md), which lists **full chat-check-in files**—often kept **out of a public git tree**. That is intentional separation: see [`PUBLISHING_AND_SECURITY.md`](collaborative_journals/shared/PUBLISHING_AND_SECURITY.md) §1 (check-ins) and §3 (path redaction). **A public mirror** can ship summaries + [`CURATED_CHECKIN_METHODOLOGY.md`](collaborative_journals/shared/CURATED_CHECKIN_METHODOLOGY.md) without committing every filename the index mentions—use `.gitignore` (or a private branch) the way that doc describes.

---

**Below this line:** upstream **nanoChat** README (Karpathy / Eureka Labs). **Brightwoven-specific** context, phase naming, and trust/network notes are **above**.

## Talk to it

To get a sense of the endpoint of this repo, you can currently find [nanochat d32](https://github.com/karpathy/nanochat/discussions/8) hosted on [nanochat.karpathy.ai](https://nanochat.karpathy.ai/). "d32" means that this model has 32 layers in the Transformer neural network. This model has 1.9 billion parameters, it was trained on 38 billion tokens by simply running the single script [run1000.sh](run1000.sh), and the total cost of training was ~$800 (about 33 hours training time on 8XH100 GPU node). While today this is enough to outperform GPT-2 of 2019, it falls dramatically short of modern Large Language Models like GPT-5. When talking to these micro models, you'll see that they make a lot of mistakes, they are a little bit naive and silly and they hallucinate a ton, a bit like children. It's kind of amusing. But what makes nanochat unique is that it is fully yours - fully configurable, tweakable, hackable, and trained by you from start to end. To train and talk to your own, we turn to...

## Quick start

The fastest way to feel the magic is to run the speedrun script [speedrun.sh](speedrun.sh), which trains and inferences the $100 tier of nanochat. On an 8XH100 node at $24/hr, this gives a total run time of about 4 hours. Boot up a new 8XH100 GPU box from your favorite provider (e.g. I use and like [Lambda](https://lambda.ai/service/gpu-cloud)), and kick off the training script:

```bash
bash speedrun.sh
```

Alternatively, since the script runs for 4 hours, I like to launch it like this inside a new screen session `speedrun` (and also log output to `speedrun.log`):

```bash
screen -L -Logfile speedrun.log -S speedrun bash speedrun.sh
```

See the [screen cheatsheet](https://gist.github.com/jctosta/af918e1618682638aa82) if you are less familiar. You can watch it go inside the screen session, or detach with `Ctrl-a d` and `tail speedrun.log` to view progress. Now wait 4 hours. Once it's done, you can talk to your LLM via the ChatGPT-like web UI. Make sure again that your local uv virtual environment is active (run `source .venv/bin/activate`), and serve it:

```bash
python -m scripts.exploration_server
```

And then visit the URL shown. Make sure to access it correctly, e.g. on Lambda use the public IP of the node you're on, followed by the port, so for example [http://209.20.xxx.xxx:8000/](http://209.20.xxx.xxx:8000/), etc. Then talk to your LLM as you'd normally talk to ChatGPT! Get it to write stories or poems. Ask it to tell you who you are to see a hallucination. Ask it why the sky is blue. Or why it's green. The speedrun is a 4e19 FLOPs capability model so it's a bit like talking to a kindergartener :).

---

<img width="2672" height="1520" alt="image" src="https://github.com/user-attachments/assets/ed39ddf8-2370-437a-bedc-0f39781e76b5" />

---

You can also `cat report.md` file which appeared in the project directory and contains the "report card" of the run, i.e. a bunch of evaluations and metrics. At the very end, you'll see a summary table, for example:

---

- Characters: 333,989
- Lines: 8,304
- Files: 44
- Tokens (approx): 83,497
- Dependencies (uv.lock lines): 2,004

| Metric          | BASE     | MID      | SFT      | RL       |
|-----------------|----------|----------|----------|----------|
| CORE            | 0.2219   | -        | -        | -        |
| ARC-Challenge   | -        | 0.2875   | 0.2807   | -        |
| ARC-Easy        | -        | 0.3561   | 0.3876   | -        |
| GSM8K           | -        | 0.0250   | 0.0455   | 0.0758   |
| HumanEval       | -        | 0.0671   | 0.0854   | -        |
| MMLU            | -        | 0.3111   | 0.3151   | -        |
| ChatCORE        | -        | 0.0730   | 0.0884   | -        |

Total wall clock time: 3h51m

---

(Your table might be missing the RL number by default). For a lot more information around the speedrun script and what to look for and expect, please refer to the walkthrough that I posted in Discussions of the repo: ["Introducing nanochat: The best ChatGPT that $100 can buy"](https://github.com/karpathy/nanochat/discussions/1).

## Bigger models

Unsurprisingly, $100 is not enough to train a highly performant ChatGPT clone. In fact, LLMs are famous for their multi-million dollar capex. For our purposes, I think there are two more scales of interest. First is the ~$300 tier d26 model (i.e. depth=26) that trains in ~12 hours, which slightly outperforms GPT-2 CORE score. Second is the $1000 tier (~41.6 hours), just because it's a nice round number. But both of these are not yet fully supported and therefore not attached here in the master branch yet.

That said, to give a sense, the example changes needed for the [speedrun.sh](speedrun.sh) file to train a GPT-2 grade model d26 only involve three changes:

```bash
...
# you'll need to download more data shards for pretraining
# get the number of parameters, multiply 20 to get tokens, multiply by 4.8 to get chars,
# divide by 250 million to get number of shards. todo need to improve this...
python -m nanochat.dataset -n 450 &
...
# use --depth to increase model size. to not oom, halve device batch size 32 -> 16:
torchrun --standalone --nproc_per_node=8 -m scripts.base_train -- --depth=26 --device_batch_size=16
...
# make sure to use the same later during midtraining:
torchrun --standalone --nproc_per_node=8 -m scripts.mid_train -- --device_batch_size=16
```

That's it! The biggest thing to pay attention to is making sure you have enough data shards to train on (the code will loop and do more epochs over the same training set otherwise, decreasing learning speed a bit), and managing your memory/VRAM, primarily by decreasing the `device_batch_size` until things fit (the scripts automatically compensate by increasing the number of gradient accumulation loops, simply turning parallel compute to sequential compute).

And a bit more about computing environments that will run nanochat:

- The code will run just fine on the Ampere 8XA100 GPU node as well, but a bit slower.
- All code will run just fine on even a single GPU by omitting `torchrun`, and will produce ~identical results (code will automatically switch to gradient accumulation), but you'll have to wait 8 times longer.
- If your GPU(s) have less than 80GB, you'll have to tune some of the hyperparameters or you will OOM / run out of VRAM. Look for `--device_batch_size` in the scripts and reduce it until things fit. E.g. from 32 (default) to 16, 8, 4, 2, or even 1. Less than that you'll have to know a bit more what you're doing and get more creative.
- Most of the code is fairly vanilla PyTorch so it should run on anything that supports that - xpu, mps, or etc, but I haven't implemented this out of the box so it might take a bit of tinkering.

## Running on CPU / MPS

nanochat can be run on CPU or on MPS (if you're on Macbook), and will automatically try to detect what device is best to run on. You're not going to get too far without GPUs, but at least you'll be able to run the code paths and maybe train a tiny LLM with some patience. For an example of how to make all the run commands much smaller (feel free to tune!), you can refer to [dev/runcpu.sh](dev/runcpu.sh) file. You'll see that I'm essentially restricting all scripts to train smaller models, to run for shorter number of iterations, etc. This functionality is new, slightly gnarly (touched a lot of code), and was merged in this [CPU|MPS PR](https://github.com/karpathy/nanochat/pull/88) on Oct 21, 2025.

## Customization

To customize your nanochat, see [Guide: infusing identity to your nanochat](https://github.com/karpathy/nanochat/discussions/139) in Discussions, which describes how you can tune your nanochat's personality through synthetic data generation and mixing that data into midtraining and SFT stages.

Additionally, to add new abilities to nanochat, see [Guide: counting r in strawberry (and how to add abilities generally)](https://github.com/karpathy/nanochat/discussions/164).

## Questions

nanochat is designed to be short and sweet. One big advantage of this is that we can package up all of the files together and copy paste them to your favorite LLM to ask arbitrary questions. As an example, I like to package up the repo using the [files-to-prompt](https://github.com/simonw/files-to-prompt) utility like so:

```bash
files-to-prompt . -e py -e md -e rs -e html -e toml -e sh --ignore "*target*" --cxml > packaged.txt
```

This includes all py, rs, html, toml, sh files, excludes the `rustbpe/target` folder, and chooses the cxml output format. Everything is written to the `packaged.txt` file, which atm measures ~330KB (i.e. well below ~100K tokens for a state of the art LLM), and ~8K lines of code in 45 files.

Alternatively, I recommend using [DeepWiki](https://deepwiki.com/karpathy/nanochat) from Devin/Cognition to ask questions of this repo. In the URL of this repo, simply change github.com to deepwiki.com, and you're off.

## Tests

I haven't invested too much here but some tests exist, especially for the tokenizer. Run e.g. as:

```bash
python -m pytest tests/test_rustbpe.py -v -s
```

## File structure

```
.
├── LICENSE
├── README.md
├── dev
│   ├── gen_synthetic_data.py       # Example synthetic data for identity
│   ├── generate_logo.html
│   ├── nanochat.png
│   ├── repackage_data_reference.py # Pretraining data shard generation
│   └── runcpu.sh                   # Small example of how to run on CPU/MPS
├── nanochat
│   ├── __init__.py                 # empty
│   ├── adamw.py                    # Distributed AdamW optimizer
│   ├── checkpoint_manager.py       # Save/Load model checkpoints
│   ├── common.py                   # Misc small utilities, quality of life
│   ├── configurator.py             # A superior alternative to argparse
│   ├── core_eval.py                # Evaluates base model CORE score (DCLM paper)
│   ├── dataloader.py               # Tokenizing Distributed Data Loader
│   ├── dataset.py                  # Download/read utils for pretraining data
│   ├── engine.py                   # Efficient model inference with KV Cache
│   ├── execution.py                # Allows the LLM to execute Python code as tool
│   ├── gpt.py                      # The GPT nn.Module Transformer
│   ├── logo.svg
│   ├── loss_eval.py                # Evaluate bits per byte (instead of loss)
│   ├── muon.py                     # Distributed Muon optimizer
│   ├── report.py                   # Utilities for writing the nanochat Report
│   ├── tokenizer.py                # BPE Tokenizer wrapper in style of GPT-4
│   └── ui.html                     # HTML/CSS/JS for nanochat frontend
├── pyproject.toml
├── run1000.sh                      # Train the ~$800 nanochat d32
├── rustbpe                         # Custom Rust BPE tokenizer trainer
│   ├── Cargo.lock
│   ├── Cargo.toml
│   ├── README.md                   # see for why this even exists
│   └── src
│       └── lib.rs
├── scripts
│   ├── base_eval.py                # Base model: calculate CORE score
│   ├── base_loss.py                # Base model: calculate bits per byte, sample
│   ├── base_train.py               # Base model: train
│   ├── chat_cli.py                 # Chat model (SFT/Mid): talk to over CLI
│   ├── chat_eval.py                # Chat model (SFT/Mid): eval tasks
│   ├── chat_rl.py                  # Chat model (SFT/Mid): reinforcement learning
│   ├── chat_sft.py                 # Chat model: train SFT
│   ├── exploration_server.py       # Exploration server: chat + training monitoring + feature visualization
│   ├── mid_train.py                # Chat model: midtraining
│   ├── tok_eval.py                 # Tokenizer: evaluate compression rate
│   └── tok_train.py                # Tokenizer: train it
├── speedrun.sh                     # Train the ~$100 nanochat d20
├── tasks
│   ├── arc.py                      # Multiple choice science questions
│   ├── common.py                   # TaskMixture | TaskSequence
│   ├── customjson.py               # Make Task from arbitrary jsonl convos
│   ├── gsm8k.py                    # 8K Grade School Math questions
│   ├── humaneval.py                # Misnomer; Simple Python coding task
│   ├── mmlu.py                     # Multiple choice questions, broad topics
│   ├── smoltalk.py                 # Conglomerate dataset of SmolTalk from HF
│   └── spellingbee.py              # Task teaching model to spell/count letters
├── tests
│   └── test_engine.py
│   └── test_rustbpe.py
└── uv.lock
```

## Contributing

nanochat is nowhere near finished. The goal is to improve the state of the art in micro models that are accessible to work with end to end on budgets of < $1000 dollars. Accessibility is about overall cost but also about cognitive complexity - nanochat is not an exhaustively configurable LLM "framework"; there will be no giant configuration objects, model factories, or if-then-else monsters in the code base. It is a single, cohesive, minimal, readable, hackable, maximally-forkable "strong baseline" codebase designed to run start to end and produce a concrete ChatGPT clone and its report card.

Current LLM policy: disclosure. When submitting a PR, please declare any parts that had substantial LLM contribution and that you have not written or that you do not fully understand.

## Acknowledgements

- The name (nanochat) derives from my earlier project [nanoGPT](https://github.com/karpathy/nanoGPT), which only covered pretraining.
- nanochat is also inspired by [modded-nanoGPT](https://github.com/KellerJordan/modded-nanogpt), which gamified the nanoGPT repo with clear metrics and a leaderboard, and borrows a lot of its ideas and some implementation for pretraining.
- Thank you to [HuggingFace](https://huggingface.co/) for fineweb and smoltalk.
- Thank you [Lambda](https://lambda.ai/service/gpu-cloud) for the compute used in developing this project.
- Thank you to chief LLM whisperer 🧙‍♂️ Alec Radford for advice/guidance.
- Thank you to the repo czar Sofie [@svlandeg](https://github.com/svlandeg) for help with managing issues, pull requests and discussions of nanochat.

## Cite

If you find nanochat helpful in your research cite simply as:

```bibtex
@misc{nanochat,
  author = {Andrej Karpathy},
  title = {nanochat: The best ChatGPT that $100 can buy},
  year = {2025},
  publisher = {GitHub},
  url = {https://github.com/karpathy/nanochat}
}
```

## License

MIT
