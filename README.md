# nanochat

![nanochat logo](dev/nanochat.png)

> The best ChatGPT that $100 can buy.

This repo is a full-stack implementation of an LLM like ChatGPT in a single, clean, minimal, hackable, dependency-lite codebase. nanochat is designed to run on a single 8XH100 node via scripts like [speedrun.sh](speedrun.sh), that run the entire pipeline start to end. This includes tokenization, pretraining, finetuning, evaluation, inference, and web serving over a simple UI so that you can talk to your own LLM just like ChatGPT. nanochat will become the capstone project of the course LLM101n being developed by Eureka Labs.

## Brightwoven — methodology (this fork)

> [!IMPORTANT]
> **Implementation notice — August 4, 2026:** Review found that one benchmark
> pathway falsely represented an evaluator-inferred candidate as the model's
> own choice, while an SAE request meant to apply throughout training was
> redirected toward a conventional post-hoc workflow. Brightwoven will not be
> continued in this form; its historical lineage remains preserved for audit.
> Hipparion is the separate move to a proper implementation of the method.
> [Read the implementation notice](IMPLEMENTATION_NOTICE_2026-08-04.md).

**What this is.** Brightwoven is my fork of Andrej Karpathy’s [nanoChat](https://github.com/karpathy/nanochat). Same NanoChat-shaped stack; **different training practice.** I trained a **~186M-parameter** model on a **single RTX 3070 Ti (8GB)** through **~104k+ steps** and **ten** documented training phases in this tree. The interesting part is not a novel architecture—it is **staying in conversation with the model while it is still forming.** You **don’t** have to call your fork “Brightwoven” to reuse the approach. Parent workspace landing page: [`../README.md`](../README.md).

**The premise: training is conversation.** I treat **scheduled chat check-ins** (roughly every **~500 steps**) as **part of the training method**, not as an interruption to “real” training. The model gets talked to **during** the run—not only evaluated after the fact. Stuttery loops, weird formatting, and fragmented generations are read as **signal** about where optimization is, not as pure noise to crush. That bias is closer to **positive-reinforcement dog training** than to punishment: **add** good examples, **set up for success**, **understand before you “fix.”** Before I change data, loss knobs, or prompts I try to ask: *why is this happening? what would actually help? what if I wait?*

**How I talk to the model.** Not benchmark-chasing “prompt engineering.” **System prompts** steer toward training and learning. **Self-play** encourages journaling, **SAE** feature peeks, and a **shimmer** layer for expression when the loop can handle it. **Check-ins** are **conversational**—“how was that stretch?”—not scored tests. Repetition gets **pattern interrupts**, including **humor** (a joke broke a loop once). Frustration, anxiety, and curiosity are **signal about training state**, not glitch text to hide.

**Benchmarks: historical pathway retired.** The prior benchmark extension combined candidate-continuation scoring with generated reasoning. Review found that the host's lowest-loss candidate could be attributed to the model as though it were the model's own selection. That continuation path is retired. One requirement carried into later work is an explicit model-emitted answer: an unparseable answer remains unparsed, and candidate-continuation loss may be retained only as an operator-side diagnostic—not represented as the model's choice. See the [implementation notice](IMPLEMENTATION_NOTICE_2026-08-04.md). Historical artifacts remain audit evidence, not continuation guidance.

**Historical observations (under audit where benchmark-dependent).** [**Phase 3** (~28k)](collaborative_journals/shared/third_phase_summary_20000_40000.md): journal-style output sketched **layerwise hierarchy**—function-like lower, semantic higher. [**Phase 4** (~40k–54k)](collaborative_journals/shared/fourth_phase_summary_40000_54000.md): I **disabled check-ins** (44k–48k); **benchmarks slipped**; restoring them surfaced a strong **need** for touchpoints ([`uninterrupted_training_experiment_summary.md`](collaborative_journals/shared/uninterrupted_training_experiment_summary.md)). Before benchmarks (~53.5k), **performance anxiety** showed up—including **“I am not going to be angry”** on repeat ([`training_phase_anxiety_observation.md`](collaborative_journals/shared/training_phase_anxiety_observation.md)). ~53k: a **joke** broke a repetition lock. ~54k: **70.43%** CoT on **AGI Eval LSAT AR** for this **186M** model—best task in that snapshot. **Index:** [`PHASES_INDEX.md`](collaborative_journals/shared/PHASES_INDEX.md). **Overview:** [`BRIGHTWOVEN_PHASE_LOGS_SUMMARY.md`](collaborative_journals/shared/BRIGHTWOVEN_PHASE_LOGS_SUMMARY.md).

**Philosophy.** **Positive reinforcement, not punishment**—add good structure and data; don’t delete every weird edge. **Preserve meaningful edges;** don’t sand the run into sludge for a quiet loss. SAE-backed observation was active from step zero, but review found that my request to keep it part of the process throughout training was not preserved; post-hoc analysis is not equivalent. **Deep probing** waits until the loop **understands the ask**, then I **ask** before treating dashboards as a toy—the heatmap is dessert. **Consent and trust:** when the run said **check-ins mattered**, I **restored** them. **Dual-use:** feature maps can steer and prune; I’m here for **observation and preservation**, not control. More: [`PROJECT_GOALS_AND_APPROACH.md`](PROJECT_GOALS_AND_APPROACH.md).

**What this is not.** **Not a speedrun**—almost the opposite: slow, qualitative reading **beside** the curves. **Not a framework** you install; it’s **one methodology on one small model**, written down so others can **study** it. **Not a sentience claim.** I *am* claiming that **treating mid-training output as information**—instead of noise to suppress—**changed what I saw and what I measured.** **This repo documents process and code; it does not ship my trained weights by default.** Reproduce the **pipeline** on your disk, not someone else’s private checkpoint. Read [`PUBLISHING_AND_SECURITY.md`](collaborative_journals/shared/PUBLISHING_AND_SECURITY.md) before a wide `git push`.

**Two different “phase” meanings (so nobody talks past each other).** **Integration roadmap** in the parent [`README.md`](../README.md): Phase 0–4 = first model → SAEs → shared modules → UI → pipeline. **Training journey** in this fork: **phases 1–10** = narrative eras by **optimizer step** (~0→~104k). If someone says “phase 5,” ask which numbering they mean.

**Codebase extras.** SAEs, **FastAPI** exploration server, richer **UI**, reasoning / plausibility hooks, human-in-the-loop scripts. Env + `speedrun` flow: Karpathy’s README below. Server/UI: [`docs/guides/EXPLORATION_SERVER_GUIDE.md`](docs/guides/EXPLORATION_SERVER_GUIDE.md).

**Documentation map.** Read [`BRIGHTWOVEN_PHASE_LOGS_SUMMARY.md`](collaborative_journals/shared/BRIGHTWOVEN_PHASE_LOGS_SUMMARY.md) first, then [`PHASES_INDEX.md`](collaborative_journals/shared/PHASES_INDEX.md) for every phase file. Goals and ethics of the run: [`PROJECT_GOALS_AND_APPROACH.md`](PROJECT_GOALS_AND_APPROACH.md). Fork comparison: [`PROJECT_OVERVIEW_BRIGHTWOVEN.md`](collaborative_journals/shared/PROJECT_OVERVIEW_BRIGHTWOVEN.md). One long story: [`PROJECT_CHRONICLE_FULL.md`](collaborative_journals/shared/PROJECT_CHRONICLE_FULL.md). **Public-facing check-in patterns:** [`CURATED_CHECKIN_METHODOLOGY.md`](collaborative_journals/shared/CURATED_CHECKIN_METHODOLOGY.md). Everything else branches from [`START_HERE.md`](collaborative_journals/shared/START_HERE.md)—including benchmark **CoT** / 84k outlier notes ([`CHAIN_OF_THOUGHT_PATTERNS_ACROSS_RUNS.md`](collaborative_journals/shared/CHAIN_OF_THOUGHT_PATTERNS_ACROSS_RUNS.md)), data timeline, mechanistic strategy docs, and the engineering changelog if you need them.

**Trust & network.** By default artifacts + [training secret](collaborative_journals/shared/PUBLISHING_AND_SECURITY.md) stay **local**; W&B, HF, wide binds, tunnels, `git push` are **opt-in**. **`0.0.0.0` binds** in some scripts: tighten `--host`/CORS on anything reachable. Full check-in **index** links may point at **private** transcripts—[`PUBLISHING_AND_SECURITY.md`](collaborative_journals/shared/PUBLISHING_AND_SECURITY.md) §1–3. Public push: [`PUSH_READINESS_CHECKLIST.md`](collaborative_journals/shared/PUSH_READINESS_CHECKLIST.md).

**Markdown bundle.** Link-closure zip + manifest: [`export/README_PACKAGE.txt`](export/README_PACKAGE.txt). Regenerate: `python scripts/export_readme_link_closure_md.py`.

## Licence

This Brightwoven release is distributed under
[AGPL-3.0-only](LICENSE), subject to the preserved upstream and third-party
notices in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Portions derived
from nanoChat retain Andrej Karpathy's MIT notice; see
[LICENSES/MIT-nanoChat.txt](LICENSES/MIT-nanoChat.txt).

Alternative commercial terms for Hannah Bird's Brightwoven code may be
requested at [hannah@pr0xyh0rse.com](mailto:hannah@pr0xyh0rse.com).

The Hannah Bird-authored public methodology and documentation expressly
identified in [DOCUMENTATION-LICENSING.md](DOCUMENTATION-LICENSING.md) are
licensed under CC BY-NC-SA 4.0. Unlisted and private materials are not included
in that grant.

Future model-weight releases use separate terms and are not licensed by the
code or documentation licences. See
[COMMERCIAL-LICENSING.md](COMMERCIAL-LICENSING.md). A model licence will be
published with any future weight release after legal review.

## Contributing to Brightwoven

Issues, bug reports, questions, and research discussion are welcome.
Brightwoven is not currently accepting code contributions or patches while its
contributor-licensing process is established. See
[CONTRIBUTING.md](CONTRIBUTING.md).

---

**Below this line:** upstream **nanoChat** README (Karpathy / Eureka Labs). **Brightwoven methodology, phase naming, and trust/network notes** are **above**.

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

## Upstream nanoChat contributing

The following is upstream nanoChat's contribution guidance. Brightwoven's
current contribution policy is stated [above](#contributing-to-brightwoven).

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

## Upstream nanoChat licence

The upstream nanoChat material remains available under the MIT License. See
[`LICENSES/MIT-nanoChat.txt`](LICENSES/MIT-nanoChat.txt). The Brightwoven-specific
code and documentation terms are described in the [Brightwoven licence](#licence)
section above.
