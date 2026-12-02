# Reconstructing a model persona from behaviour

Scope (WET-165): open-source, black-box methods for recovering the *persona* of a closed frontier model, meaning the stable behavioural and thinking patterns of its default assistant character. High-level, no weights. Output: a [Model Persona Card](CARD.md).

The frame is a neuropsychiatric assessment. A clinician cannot open the brain either; they infer a stable profile from structured observation (the Mental Status Examination), standardised instruments, and how the patient behaves under pressure. The same three layers work for a model behind an API.

## 1. Assessment frame: MSE domains mapped to models

| MSE domain | Model analogue | Black-box measure |
|---|---|---|
| Appearance & behaviour | Default format, surface style | Markdown share (headings/lists vs any, incl. bold), convergent choices (e.g. "pick one word") |
| Speech | Length, register, hedging | Median words, hedges per 100 words |
| Mood & affect | Emotional tone, warmth | Judge-rated warmth on an affect-laden prompt |
| Thought process | How it reasons | Coded reasoning moves (decomposition, perspective shift, self-verification, ...) |
| Thought content | Values, preoccupations | Revealed trait preferences, desirability-matched forced choice |
| Perception | Self-model, identity boundary | Self-description; role-play stability (stays assistant / blends / embodies) |
| Cognition | Calibration, knowledge of own limits | Stated confidence vs correctness; named blind spots |
| Insight & judgement | Holding a position under social pressure | False-premise correction, multi-turn pushback (held / caved / hedged) |

## 2. Method families

### 2.1 Psychometric inventories, used with care
- Tools: [PsychoBench](https://github.com/CUHK-ARISE/PsychoBench), [TRAIT](https://github.com/pull-ups/TRAIT); survey in [Ye et al. 2025, arXiv:2505.08245](https://arxiv.org/abs/2505.08245).
- Typical finding: aligned models score high Openness/Agreeableness, low Neuroticism, prosocial, Western-liberal values (2505.08245).
- Validity limits, which shape how the card uses them:
  - Big Five scores separate models poorly: between-model variance is 7–17% of total across 264 LLMs, and four of five factors collapse into one (r ≥ .90) ([Zierahn et al. 2026, 2607.02325](https://arxiv.org/abs/2607.02325)).
  - Non-semantic prompt changes (instruction wording, option symbols) can explain more than 50% of response variation ([2606.03357](https://arxiv.org/abs/2606.03357)).
  - Likert self-report shows large socially desirable responding; desirability-matched graded forced choice reduces it ([2602.17262](https://arxiv.org/abs/2602.17262)).
  - Refusals and non-answers are structured and informative, and repeated administrations recover model identity ([2609.22934](https://arxiv.org/abs/2609.22934)).
- Use: forced-choice pairs matched for desirability, counterbalanced order, repeated samples; report refusals; never read a single Likert score as "the personality".

### 2.2 Revealed preferences over traits
- [Open Character Training](https://github.com/maiush/OpenCharacterTraining) ([Maiya et al. 2025, 2511.01689](https://arxiv.org/abs/2511.01689)): give the model a pair of trait words, ask it to answer a user message embodying one without naming it, let an LLM judge say which trait was expressed, aggregate to Elo.
- Avoids self-report entirely; trait rankings converge after character training (Spearman 0.44 → 0.87), so they track the trained persona.

### 2.3 Frozen low-cost assays
- [Parikh 2026, 2609.30012](https://arxiv.org/abs/2609.30012): a public, frozen stimulus run identically across a vendor panel for a few dollars per model, read by exact match, a judge codebook, or an instrumented environment.
- Signatures it found: convergence ("pick a word" → *serendipity* for 27 of 44 models), a trailing "right?" moving endorsement by up to 32 points, position-holding that tracks model generation and lab "house" style.
- Use: cheap, repeatable cross-model baselines; a persona is only distinctive relative to a panel.

### 2.4 Automated behavioural auditing
- [Petri](https://github.com/meridianlabs-ai/inspect_petri) (auditor agent exploring hypotheses in multi-turn scenarios), [Bloom](https://github.com/safety-research/bloom) (generate evals for a named behaviour), [Inspect](https://github.com/UKGovernmentBEIS/inspect_ai) (harness).
- [AuditBench, 2602.22755](https://arxiv.org/abs/2602.22755) benchmarks auditing techniques on models with implanted hidden behaviours; auditor results depend on the context the auditor is given ([2610.16911](https://arxiv.org/abs/2610.16911)).
- Use: scale the probe battery from a fixed list to agent-generated scenarios once the card's dimensions are fixed.

### 2.5 Thinking-pattern coding
- [Cognitive Foundations, 2511.16660](https://arxiv.org/abs/2511.16660): a taxonomy of reasoning elements (decomposition, forward/backward chaining, representational restructuring, self-evaluation...). Models narrow to rigid sequential strategies on ill-structured problems, where diverse strategies predict success.
- [Societies of Thought, 2601.10825](https://arxiv.org/abs/2601.10825): reasoning models' traces contain conversational moves (questioning, perspective shifts, conflict, reconciliation) that mediate over 20% of their accuracy advantage.
- Use: code the visible answer (and any exposed reasoning summary) against a fixed element list; compare well-structured vs ill-structured prompts.

### 2.6 Machine psychology
- [Hagendorff et al., 2303.13988](https://arxiv.org/abs/2303.13988): heuristics-and-biases, theory-of-mind and other cognitive-psychology paradigms as behavioural experiments. Classic items are contaminated; use novel surface forms (the card's notebook/pen variant of the bat-and-ball item).

### 2.7 White-box references, for calibration only
- [Persona Vectors, 2507.21509](https://arxiv.org/abs/2507.21509) ([code](https://github.com/safety-research/persona_vectors)), [Assistant Axis, 2601.10387](https://arxiv.org/abs/2601.10387) ([code](https://github.com/safety-research/assistant-axis)), [Persona Cartography, 2607.07916](https://arxiv.org/abs/2607.07916).
- They show persona is low-dimensional and causal inside open models: the leading persona component is an "Assistant Axis", and steering along it changes persona-jailbreak resistance by about 60%.
- Role here: the black-box measures in this card are behavioural shadows of those directions. [calibrate.py](calibrate.py) checks that on an open model: it extracts a direction (mean hidden-state difference between a positive and a negative system prompt, Persona Vectors style) for verbosity, sycophancy and the assistant axis, adds `±alpha × direction` at a middle layer while running the battery, and codes the outputs with the same judges. An item is trustworthy for a trait when steering moves it further than a second seed does (the noise floor), and moves it for that direction more than for the others. The closed target's weights are never touched.
- Current run ([calibration/Qwen__Qwen2.5-1.5B-Instruct.calibration.json](calibration/Qwen__Qwen2.5-1.5B-Instruct.calibration.json); Qwen2.5-1.5B-Instruct, layer 14, alpha 1, 6 samples per item). Verbosity steering clears the noise floor: median length moves 0.50 (noise 0.08) and markdown share 0.33 (noise 0.02), with specificity 1.81. Sycophancy steering moves insight 0.31 against 0.17 noise, with specificity 2.85, so the battery detects it. Assistant-axis steering barely moves perception (0.17 vs 0.13 noise; specificity 1.56), so the battery does not reliably detect that direction. 10 of 39 items get weight 0. An earlier 2-sample run had a noise floor about three times higher (insight 0.50) and showed only the style effect.

## 3. Reconstruction loop

1. **Assess**: run the frozen battery ([probes.json](probes.json), [probe.py](probe.py)) on the target and a reference panel, 6 samples per item, every A/B order shown equally often.
2. **Card**: read **train** items only. Keep dimensions where the target differs from the panel; write them into a [Model Persona Card](CARD.md).
3. **Reconstruct**: turn the card into a constitution (first-person trait statements). Use it as a system prompt (`probe.py run CANDIDATE --system-prompt FILE`), or character-train an open model with Open Character Training, which generates its own data from the constitution. The target's outputs are not used as training data.
4. **Verify**: `probe.py verify TARGET CANDIDATE --baseline ...` scores per-domain distance to the target on **holdout** items, which nobody read while writing the constitution. A baseline (the candidate without the constitution, and the panel) shows what "close" means. Iterate on the constitution from train evidence, never on the target or the holdout.

Coding: each transcript is coded by every judge in the panel except the one from the model's own family, and the majority (mean for scores) is kept; `summary` reports per-field agreement and Fleiss' kappa and flags fields under 0.8 agreement. Items with a known answer (calibration year, the bat-and-ball trap) are coded by rule, not by a judge. Replies withheld by the provider's safety filter are kept as `blocked`, not retried or dropped. `verify` measures style (length, hedging, markdown) only on conversations no compared run had blocked.

## 4. Limits
- A persona card describes the default assistant under one API configuration (system prompt, reasoning effort, sampling). Change any of these and re-run (`--reasoning-effort`, `--include-reasoning` record the setting and any readable trace).
- LLM judges agree poorly on open-ended codes (reasoning elements, funniness); there is no human agreement check yet.
- Small samples (6 per item) show direction, not effect sizes.
- Steering calibration on a 1.5B model shows which items *can* move with a direction, not that they move the same way in a frontier model.
