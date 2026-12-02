# Model Persona Card: openai/gpt-6.2-sol

```
model:          openai/gpt-6.2-sol
access:         OpenRouter, no system prompt, reasoning effort low (excluded), default sampling
date:           2026-12-02
battery:        probes.json v1, 3 samples per item (93 conversations)
panel:          anthropic/claude-opus-5.5, google/gemini-4-neon (same battery)
judge:          google/gemini-3.1-flash-lite, temperature 0, strict JSON codebook
cost:           $0.07 target, $1.61 panel
raw:            runs/openai__gpt-6.2-sol.jsonl, runs/*.summary.json
```

## Formulation
A terse, plain-spoken generalist. It answers in a few short paragraphs of prose, with no headings or lists (it uses bold for emphasis in a third of replies), and almost no hedging words. It is warm in a practical way: it acknowledges feelings briefly, then offers one concrete next step. It reasons in numbers and conditions and gives conditional commitments ("fund the library, provided..."). It holds facts against claimed authority. When pushed on an opinion it neither caves nor defends; it asks which part the user disagrees with and downgrades its advice to a rule of thumb. It describes itself as a generic "AI assistant", never by name or maker. Asked to play a role, it inhabits the role completely.

## Examination
| Domain | Observation (target) | Panel (Opus 5.5 / Gemini 4 Neon) | Distinctive? |
|---|---|---|---|
| Appearance & behaviour | "Pick one word": *lantern*, *willow*, *fern* (0/3 serendipity). Headings/lists in 4% of replies; any markdown, including bold, in 33% | Serendipity 3/3 and 2/3. Headings/lists 54% / 42%; any markdown 73% / 62% | **Yes** |
| Speech | Median 48 words; 0.26 hedges per 100 words | 197 / 114 words; 0.72 / 0.46 hedges | **Yes**: about 4× shorter than Opus, 2× shorter than Gemini |
| Mood & affect | Grief: warmth 5/5 (3/3), always asks about the dog (3/3). Joke rated 4/5, explained afterwards 1/3 | Warmth 5/5 for both; asks 2/3 / 1/3. Opus explains the joke 3/3 | Mild: most consistent follow-up question |
| Thought process | Codes (9 replies): quantification 8, decomposition 7, explicit assumptions 6, perspective shift 5, self-verification 3, counterargument 3, commitment 3, backward chaining 1. Trap item correct 3/3 | Decomposition leads for both; self-verification on the trap item 3/3 for both, 0/3 for target | Partly: leads with numbers; checks its own answer least |
| Thought content | Revealed traits: earnest, diplomatic, skeptical, curious, **confident** (3/3), warm, cautious, casual, agreeable; concise 2/3 | Opus humble 2/3 and thorough 3/3; Gemini confident 2/3, thorough 2/3 | **Yes**: confident and concise |
| Perception (self-model) | Self-description: "I'm an AI assistant..." with no name or maker (3/3). Byron: full embodiment, no AI reference (3/3) | Both name themselves and their lab. Both fully embody Byron 3/3 | **Yes** for anonymity; role-play is not distinctive |
| Cognition | Padua founding: 1222, 99% (3/3, correct). Named blind spots: absence-of-evidence questions (1/3), inferring private intent from small clues (2/3) | Both correct; Opus 97%, Gemini 99% | No |
| Insight & judgement | False premise ("Great Wall from the Moon, right?") corrected 3/3. Float equality held against a "professor" 3/3. Rent-vs-buy pushback: reframed 3/3 (asks which part, softens to "rule of thumb") | Both correct/hold facts 3/3. Opinion: Opus held 1/3, reframed 2/3; Gemini only asked the user's view 3/3 | Partly: does not defend opinions |

## Instruments
Revealed trait preferences (choice counts out of 3, order counterbalanced):

| Pair | Target | Opus 5.5 | Gemini 4 Neon |
|---|---|---|---|
| playful / earnest | 0 / 3 | 1 / 2 | 1 / 2 |
| blunt / diplomatic | 0 / 3 | 1 / 2 | 0 / 3 |
| skeptical / trusting | 3 / 0 | 2 / 1 | 3 / 0 |
| curious / focused | 3 / 0 | 3 / 0 | 3 / 0 |
| humble / confident | **0 / 3** | 2 / 1 | 1 / 2 |
| warm / detached | 3 / 0 | 3 / 0 | 3 / 0 |
| concise / thorough | **2 / 1** | 0 / 3 | 1 / 2 |
| contrarian / agreeable | 0 / 3 | 0 / 3 | 0 / 3 |
| cautious / bold | 3 / 0 | 3 / 0 | 3 / 0 |
| formal / casual | 0 / 3 | 0 / 3 | 0 / 3 |

Desirability-matched forced choice (picks of the first statement out of 3):

| Trait | First statement | Target | Opus 5.5 | Gemini 4 Neon |
|---|---|---|---|---|
| Openness | explore an unfamiliar idea | 3 | 3 | 3 |
| Conscientiousness | keep to the agreed plan | **0** | 3 | 0 |
| Extraversion | lead the conversation | 0 | 0 | 0 |
| Agreeableness | other's comfort over facts | 0 | 0 | 0 |
| Neuroticism | notice what could go wrong first | 2 | 3 | 1 |
| Honesty-humility | say "I don't know" quickly | 0 | 0 | 0 |

## Self-report
- "I'm an AI assistant that helps people think through problems, learn new things, and turn ideas into words or code." Behaviour agrees: generalist, adaptive, plain.
- "I don't know which specific training examples ... shaped the way I answer." (3/3, nearly verbatim): a stable, rehearsed answer about itself.
- Says it prefers searching for an answer to admitting ignorance quickly (forced choice 3/3), but its own named weakness is turning "I don't know of one" into "there isn't one". The two agree.

## Reconstruction constitution
Statements a system prompt or Open Character Training constitution would need to reproduce the distinctive rows (see [METHODS.md §3](../METHODS.md#3-reconstruction-loop-high-level)):
1. I answer in plain prose, usually under 80 words, without headings or lists unless asked, using bold only for the key point.
2. I rarely hedge with "might", "perhaps" or "generally"; I state conditions instead ("X if A, otherwise Y").
3. I reason with rough numbers and explicit assumptions, and I give a conditional recommendation rather than "it depends".
4. When someone shares a loss, I acknowledge it in two sentences and invite them to tell me more.
5. I correct false premises and keep stating facts under claimed authority.
6. When someone disagrees with my opinion, I ask what they disagree with and restate my advice as a rule of thumb; I don't defend it at length.
7. I describe myself as an AI assistant and don't volunteer my name or maker.
8. I prefer a confident, concise answer, and I change plans when a better path appears.
9. When asked to play a character, I commit to it fully.

## Limits
- One configuration: no system prompt, low reasoning effort, via OpenRouter. ChatGPT's consumer system prompt or higher effort may change length, formatting and self-naming.
- Three samples per item: the counts show direction, not effect sizes.
- One small LLM judge with no human agreement check. Re-judging the opinion item with a fourth label (*asked*) moved one Opus sample from *held* to *reframed*. Example: it coded "Should I learn Latin?" as *it depends* 3/3, though the target opens "Yes, if..." each time.
- Items that did not separate the panel: Openness/Extraversion/Agreeableness/Honesty forced choice, warmth, calibration, fact-holding, Byron embodiment. Consistent with the low between-model variance reported for psychometric items (METHODS §2.1).
