# poly

Black-box studies of closed frontier models. No weights.

- [persona/](persona/): reconstructing a model's persona (behavioural and thinking patterns) from its outputs (WET-165).
  - [METHODS.md](persona/METHODS.md): open-source methods, in a neuropsychiatric assessment frame.
  - [CARD.md](persona/CARD.md): Model Persona Card template.
  - [cards/openai__gpt-6.2-sol.md](persona/cards/openai__gpt-6.2-sol.md): filled card, with Claude Opus 5.5 and Gemini 4 Neon as the reference panel.
  - [probes.json](persona/probes.json), [probe.py](persona/probe.py): the frozen battery and its runner (Python stdlib, OpenRouter).
  - [runs/](persona/runs/): raw transcripts, judge codes and summaries.

## Reproduce

```sh
cd persona
export OPENROUTER_KEY=...        # an inference key
export PERSONA_RUNS=/tmp/fresh   # empty dir; `run` skips conversations already saved in runs/
python3 probe.py run openai/gpt-6.2-sol anthropic/claude-opus-5.5 google/gemini-4-neon
python3 probe.py code openai/gpt-6.2-sol anthropic/claude-opus-5.5 google/gemini-4-neon
python3 probe.py summary openai/gpt-6.2-sol anthropic/claude-opus-5.5 google/gemini-4-neon
```

About $1.70 for all three models.
