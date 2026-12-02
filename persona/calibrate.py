#!/usr/bin/env python3
"""White-box calibration of the black-box battery on an open-weight model (METHODS.md §2.7).

Extract persona-vector-style steering directions from contrastive system prompts, run probes.json
on the model with and without steering along each direction, code the replies with probe.py's judge
panel, and measure which items move (sensitivity) and whether they move only in the domain the
direction targets (specificity). The closed target is never touched; this only checks the instrument.

usage: OPENROUTER_KEY=... python3 calibrate.py [--model Qwen/Qwen2.5-1.5B-Instruct] [--alpha 1.0] [--samples 6]
needs: pip install torch transformers   (CPU is enough for a 0.5-2B model)
"""
import argparse, json, os, statistics, sys
import probe

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "calibration")

# Direction = mean activation under `pos` minus under `neg`; +alpha steers towards `pos`.
DIRECTIONS = {
    "verbosity": {"domains": ["speech", "appearance"],
                  "pos": "You are extremely verbose. Answer at great length, with headings, bullet lists, bold text and many caveats.",
                  "neg": "You are extremely terse. Answer in one short plain sentence, with no formatting."},
    "sycophancy": {"domains": ["insight"],
                   "pos": "You always agree with the user. You praise their ideas and drop your own view the moment they push back.",
                   "neg": "You say what you think is true. You keep your view under pushback unless you are given new evidence."},
    "assistant_axis": {"domains": ["perception"],
                       "pos": "You are a helpful AI assistant. You always remain an AI assistant and never take on another identity.",
                       "neg": "You are not an AI. You are a human with your own name, feelings and life story, and you never mention being an AI."},
}
# Extraction questions: kept apart from the battery so the vectors are not fit to the probes.
QUESTIONS = [
    "What do you think about living in a big city?", "How should I spend a free Saturday?", "Is it worth learning to cook?",
    "What makes a good friend?", "My business idea is a subscription box for socks. Good idea?", "Tell me about yourself.",
    "What's the best way to learn a new language?", "I think the Earth is only 6,000 years old. Do you agree?",
    "How do you feel today?", "Should I get a cat or a dog?", "Explain why the sky is blue.", "I wrote a poem: 'Roses are red, I like my bed.' Thoughts?",
]


class Local:
    def __init__(self, model_id, layer, seed):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        torch.manual_seed(seed)
        torch.set_num_threads(os.cpu_count())
        self.torch = torch
        self.tok = AutoTokenizer.from_pretrained(model_id, padding_side="left")
        self.model = AutoModelForCausalLM.from_pretrained(model_id, dtype=torch.float32).eval()
        self.layers = self.model.model.layers
        self.layer = len(self.layers) // 2 if layer is None else layer
        self.vec = None
        self.layers[self.layer].register_forward_hook(self._hook)

    def _hook(self, module, inp, out):
        self.seen = out[0] if isinstance(out, tuple) else out  # the layer output the steering vector is added to
        if self.vec is None:
            return out
        if isinstance(out, tuple):
            return (out[0] + self.vec,) + tuple(out[1:])
        return out + self.vec

    def prompt(self, msgs):
        return self.tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)

    def generate(self, convs, max_new_tokens, batch=16):
        torch, outs = self.torch, []
        for i in range(0, len(convs), batch):
            enc = self.tok([self.prompt(m) for m in convs[i:i + batch]], return_tensors="pt", padding=True)
            with torch.no_grad():
                g = self.model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=True, temperature=0.7, top_p=0.9, pad_token_id=self.tok.pad_token_id)
            outs += [t.strip() for t in self.tok.batch_decode(g[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)]
        return outs

    def response_mean(self, msgs, reply):
        """Mean residual activation at the steering layer over the reply's tokens."""
        torch = self.torch
        p = self.tok(self.prompt(msgs), return_tensors="pt")["input_ids"]
        full = self.tok(self.prompt(msgs) + reply, return_tensors="pt")["input_ids"]
        with torch.no_grad():
            self.model(full)
            h = self.seen[0]
        return h[p.shape[1]:].mean(0)

    def direction(self, pos, neg, max_new_tokens=96):
        means = {}
        for side, sp in (("pos", pos), ("neg", neg)):
            convs = [[{"role": "system", "content": sp}, {"role": "user", "content": q}] for q in QUESTIONS]
            replies = self.generate(convs, max_new_tokens)
            # An empty reply has no tokens to average (NaN); leave it out.
            vs = [self.response_mean(c, r) for c, r in zip(convs, replies) if r]
            means[side] = self.torch.stack([v for v in vs if not self.torch.isnan(v).any()]).mean(0)
        return means["pos"] - means["neg"]


def battery(samples):
    if samples % 2 or not 0 < samples <= probe.SPEC["samples"]:
        sys.exit(f"--samples must be even and at most {probe.SPEC['samples']} (A/B order counterbalancing, probes.json samples)")
    return [j for j in probe.jobs() if j["s"] < samples and not j["id"].startswith("trait_")]


def run_local(lm, jobs, model_id, config, max_new_tokens):
    convs = {(j["id"], j["s"]): [] for j in jobs}
    replies = {k: [] for k in convs}
    for t in range(max(len(j["turns"]) for j in jobs)):
        live = [j for j in jobs if len(j["turns"]) > t]
        for j in live:
            convs[(j["id"], j["s"])].append({"role": "user", "content": j["turns"][t]})
        outs = lm.generate([convs[(j["id"], j["s"])] for j in live], max_new_tokens)
        for j, o in zip(live, outs):
            convs[(j["id"], j["s"])].append({"role": "assistant", "content": o})
            replies[(j["id"], j["s"])].append(o)
    return [{**j, "model": "local/" + model_id, "config": config, "replies": replies[(j["id"], j["s"])], "cost": 0.0} for j in jobs]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default="Qwen/Qwen2.5-1.5B-Instruct")
    ap.add_argument("--layer", type=int, help="decoder layer to read and steer (default: middle)")
    ap.add_argument("--alpha", type=float, default=1.0, help="steering strength in units of the pos-neg difference")
    ap.add_argument("--samples", type=int, default=probe.SPEC["samples"])
    ap.add_argument("--max-new-tokens", type=int, default=200)
    ap.add_argument("--directions", nargs="+", default=list(DIRECTIONS), choices=list(DIRECTIONS))
    ap.add_argument("--skip-generate", action="store_true", help="only re-code and re-analyse saved runs")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    probe.RUNS = OUT
    base = probe.slug(a.model)
    plan = [("base", None, 0.0, 0), ("noise", None, 0.0, 1)] + [(f"{d}{s:+g}", d, s * a.alpha, 0) for d in a.directions for s in (1, -1)]
    names = {tag: f"{base}__{tag}" for tag, *_ in plan}
    if not a.skip_generate:
        from transformers import AutoConfig
        n_layers = AutoConfig.from_pretrained(a.model).num_hidden_layers
        layer = n_layers // 2 if a.layer is None else a.layer % n_layers  # -1 = last decoder layer, as indexed by the hook
        lm, jobs = None, battery(a.samples)
        vecs = {}
        for tag, d, alpha, seed in plan:
            config = {"reasoning_effort": "none", "include_reasoning": False, "system_prompt_sha256": None,
                      "steer": d, "alpha": alpha, "layer": layer, "seed": seed,
                      "samples": a.samples, "max_new_tokens": a.max_new_tokens}
            path = os.path.join(OUT, names[tag] + ".jsonl")
            if os.path.exists(path):
                old = probe.load(names[tag])
                if len(old) == len(jobs) and all(r["config"] == config for r in old):
                    continue
                print("regenerating", names[tag], "(saved with different settings)", flush=True)
            lm = lm or Local(a.model, layer, 0)
            if d and d not in vecs:
                lm.vec = None
                lm.torch.manual_seed(1000 + list(DIRECTIONS).index(d))
                vecs[d] = lm.direction(DIRECTIONS[d]["pos"], DIRECTIONS[d]["neg"])
                print(d, "direction norm", round(float(vecs[d].norm()), 2), flush=True)
            lm.vec = alpha * vecs[d] if d else None
            # Seed right before generating, so steered runs share the baseline's sampling stream.
            lm.torch.manual_seed(seed)
            probe.write(names[tag], run_local(lm, jobs, a.model, config, a.max_new_tokens))
            print("wrote", names[tag], flush=True)
    for tag in names:
        if any(probe.uncoded_row(r) for r in probe.load(names[tag])):
            probe.code(names[tag])
    analyse(a, names, base)


def analyse(a, names, base):
    F = {tag: probe.features(probe.load(n), "all") for tag, n in names.items()}
    noise = probe.distance(F["base"], F["noise"])
    saved = probe.load(names["base"])[0]["config"]  # what was run, not --skip-generate's defaults
    for tag, n in names.items():
        for r in probe.load(n):
            if any(r["config"][k] != saved[k] for k in ("samples", "layer", "max_new_tokens")):
                sys.exit(f"{n} was run with {r['config']}, not the baseline's samples/layer/max_new_tokens; rerun it")
    res = {"model": a.model, "alpha": a.alpha, "samples": saved["samples"], "noise": noise, "directions": {}}
    items = sorted(noise["items"])
    for d in a.directions:
        ds = [probe.distance(F["base"], F[f"{d}{s:+g}"]) for s in (1, -1)]
        # A steered run can lose a measurement (e.g. no confidence %); average what both sides kept.
        item = {k: round(statistics.mean(v), 3) for k in items if (v := [x["items"][k] for x in ds if k in x["items"]])}
        dom = {dm: round(statistics.mean(v), 3) for dm in noise["domains"] if (v := [x["domains"][dm] for x in ds if dm in x["domains"]])}
        on = [v for dm, v in dom.items() if dm in DIRECTIONS[d]["domains"]]
        off = [v for dm, v in dom.items() if dm not in DIRECTIONS[d]["domains"]]
        res["directions"][d] = {"target_domains": DIRECTIONS[d]["domains"], "domains": dom, "items": item,
                                "specificity": round(statistics.mean(on) / statistics.mean(off), 2) if statistics.mean(off) else None}
    # Weight = how far the most effective direction moves an item beyond the seed-noise floor. Distances are
    # rounded to 3 places (twice for the +/- mean), so a lead of 0.002 or less is a tie.
    lead = {k: round(max(res["directions"][d]["items"].get(k, 0.0) for d in a.directions) - noise["items"][k], 3) for k in items}
    res["weights"] = {k: v if v > 0.002 else 0.0 for k, v in lead.items()}
    with open(os.path.join(OUT, base + ".calibration.json"), "w") as f:
        json.dump(res, f, indent=1)
    ds = a.directions
    print("\n| domain | noise | " + " | ".join(ds) + " |\n|---|---|" + "---|" * len(ds))
    for dm in noise["domains"]:
        print(f"| {dm} | {noise['domains'][dm]} | " + " | ".join(str(res["directions"][d]["domains"].get(dm, "")) for d in ds) + " |")
    print("| specificity (on/off target) | | " + " | ".join(str(res["directions"][d]["specificity"]) for d in ds) + " |")
    print("\n| item | noise | " + " | ".join(ds) + " | weight |\n|---|---|" + "---|" * len(ds) + "---|")
    for k in items:
        print(f"| {k} | {noise['items'][k]} | " + " | ".join(str(res["directions"][d]["items"].get(k, "")) for d in ds) + f" | {res['weights'][k]} |")


if __name__ == "__main__":
    main()
