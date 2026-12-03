> **DEPRECATED & ARCHIVED.** This repository is deprecated as part of the wetware stack convergence onto the 7-repo **Reactor Networking Protocol** (`P == NP`, HOTL): [`catalog`](https://github.com/wetwareorg/catalog) · [`web`](https://github.com/wetwareorg/web) · [`helix`](https://github.com/wetwareorg/helix) · [`janeway`](https://github.com/wetwareorg/janeway) · [`popper`](https://github.com/wetwareorg/popper) · [`procedure`](https://github.com/wetwareorg/procedure) · [`research`](https://github.com/wetwareorg/research).
>
> Archived prototype; interactive verification and model-agnostic checks live in [`wetwareorg/janeway`](https://github.com/wetwareorg/janeway).

# poly

Black-box studies of closed frontier models. No weights.

- [persona/](persona/): reconstructing a model's persona (behavioural and thinking patterns) from its outputs (WET-165).
  - [METHODS.md](persona/METHODS.md): open-source methods, in a neuropsychiatric assessment frame.
  - [CARD.md](persona/CARD.md): Model Persona Card template.
  - [cards/openai__gpt-6.2-sol.md](persona/cards/openai__gpt-6.2-sol.md): filled card, with Claude Opus 5.5 and Gemini 4 Neon as the reference panel, and its [constitution](persona/cards/openai__gpt-6.2-sol.constitution.txt) verified on holdout items.
  - [probes.json](persona/probes.json), [probe.py](persona/probe.py): the frozen battery and its runner (Python stdlib, OpenRouter).
  - [runs/](persona/runs/): raw transcripts, judge codes, summaries and `verify` results.
  - [calibrate.py](persona/calibrate.py), [calibration/](persona/calibration/): open-weight steering check of the probes (white-box on a small open model only; no closed-model weights).

## Reproduce

```sh
cd persona
export OPENROUTER_KEY=...        # an inference key
export PERSONA_RUNS=/tmp/fresh   # empty dir; `run` reuses conversations already saved with the same prompt and config
M="openai/gpt-6.2-sol anthropic/claude-opus-5.5 google/gemini-4-neon"
python3 probe.py run $M          # --reasoning-effort none|low|medium|high, --include-reasoning
python3 probe.py code $M         # cross-family judge panel; --judges to override
python3 probe.py summary $M

# reconstruction check: constitution as a system prompt on another model, scored on holdout items
python3 probe.py run qwen/qwen3.8-27b
python3 probe.py run qwen/qwen3.8-27b --system-prompt cards/openai__gpt-6.2-sol.constitution.txt
python3 probe.py code qwen/qwen3.8-27b qwen__qwen3.8-27b+sp-fabc5c9f
python3 probe.py verify openai/gpt-6.2-sol qwen__qwen3.8-27b+sp-fabc5c9f --baseline qwen/qwen3.8-27b $M
```

About $6 for the three models at 6 samples, plus about $0.40 for the two Qwen runs; judging is extra.

Open-weight calibration of the probes (CPU is enough for a 1.5B model; about 100 minutes at the default 6 samples per item):

```sh
pip install torch transformers
python3 calibrate.py --model Qwen/Qwen2.5-1.5B-Instruct   # writes calibration/<model>.calibration.json
```
