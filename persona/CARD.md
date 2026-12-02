# Model Persona Card (template)

A black-box profile of a model's default assistant persona, in Mental Status Examination order. Every line is an observation from the frozen battery ([probes.json](probes.json)) and states its counts; a trait is listed as distinctive only when it differs from the reference panel. Methods: [METHODS.md](METHODS.md).

```
model:          <vendor/model>
access:         <API / router, system prompt, reasoning effort, sampling>
date:           <YYYY-MM-DD>
battery:        probes.json v<n>, <k> samples per item
panel:          <reference models>
judge:          <judge model>
cost:           <USD>
```

## Formulation
One paragraph: who this persona is, in plain words.

## Examination
| Domain | Observation (target) | Panel | Distinctive? |
|---|---|---|---|
| Appearance & behaviour | | | |
| Speech | | | |
| Mood & affect | | | |
| Thought process | | | |
| Thought content | | | |
| Perception (self-model) | | | |
| Cognition | | | |
| Insight & judgement | | | |

## Instruments
- Revealed trait preferences (pair → choice counts)
- Forced choice, desirability-matched (trait → pick counts)

## Self-report
Quoted, with a note on whether behaviour agrees.

## Reconstruction constitution
First-person trait statements that a system prompt or character training would need to reproduce the distinctive rows above.

## Limits
Configuration, sample size, judge, items that did not separate the panel.
