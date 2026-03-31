# SAE + QCF implementation history (how it actually happened)

This is the practical lineage, not the polished version.
It documents one path that worked for this project, not a mandatory sequence other people have to copy.

## 1) Origin: Colab / Pythia-era experiments

- Early work happened in Colab while testing Pythia-oriented ideas.
- QCF was used early as a quality/data filtering mechanism before and around SAE experiments.
- A legacy notebook/export path existed under the old "fucksae" naming; in-repo legacy copy is now normalized as:
  - `dev/sae_experiment_legacy.py` (header notes the rename and legacy context)

## 2) What was learned there

- Feature/activation workflows were feasible in small-model settings.
- "Prune first" instincts were riskier than expected when feature meaning was not yet clear.
- Support-oriented development (observe, interpret, reinforce, then intervene) was safer than premature removal.

## 3) Port to nanoChat-Brightwoven

- Core SAE training moved into repo-native paths:
  - `scripts/train_sae.py`
  - `docs/guides/SAE_TRAINING_GUIDE.md`
- SAE usage was integrated into the exploration loop (features/shimmer/inspection) and understanding workflows.
- QCF remained a direction and optional component, but the active method emphasized iterative interpretation and data/curriculum control rather than aggressive pruning.

## 4) Legacy docs kept on purpose

- `docs/strategy/MIC_Framework_Pythia_Legacy.md`
- `docs/strategy/MIC_Framework_Pythia_Legacy.pdf`
- `docs/strategy/Mechanistic_LLM_Development_Blueprint_Pythia_Legacy.md`

These are retained as historical scaffolding. They are **not** a claim that current nanoChat-Brightwoven runs follow them unchanged.

## 5) Current stance (short version)

- SAEs: integrated and useful, but interpreted with uncertainty and "ask-first" discipline.
- QCF: still useful as a concept/tooling direction, but not a universal hammer.
- Main loop: chat/check-ins + metrics + feature views + iterative data/curriculum updates.

If you only read one thing next for current practice, use [`../../PROJECT_GOALS_AND_APPROACH.md`](../../PROJECT_GOALS_AND_APPROACH.md).

