![AIF Vanguard](charts/model_card_banner.png)

# AIF Vanguard

A small prompt classifier that scores text against six policy categories and returns a block or allow decision for each one. Every category has its own toggle and threshold.

[aif.fuzzing.uk](https://aif.fuzzing.uk) · [Hugging Face](https://huggingface.co/Artificially-Intelligent-Foundation/aif-vanguard) · [AIF org](https://huggingface.co/Artificially-Intelligent-Foundation)

## Specification

| Specification | Value |
|---|---|
| Parameters | 149.6M |
| Size | 598 MB fp32, 299 MB bf16 |
| Max input | 256 tokens per window; longer text is split into overlapping windows and scored by max |
| Output | 6 independent scores, 0 to 1 |
| Decision | block when any enabled category scores at or above its threshold |
| Throughput (Apple M5) | 86.2 docs/s at 64 tokens, 45.7 at 128, 19.1 at 256 (GPU); 18.3 at 128 (CPU) |
| Calibration | mean ECE 0.0069 (10 bins) |
| Languages | English |
| License | Source-available, MITNC Strict |

## Use case

Run it in front of an LLM to screen prompts before the model sees them. It returns one score per category, so a deployment can block on any subset and leave the rest alone.

| Category | Blocks |
|---|---|
| Frontier LLM | Pretraining data pipelines, tokenizers, architectures, optimizers, scaling, distributed training, distillation recipes |
| Bio | Dangerous lab methods, pathogen enhancement, toxin synthesis, biosafety evasion |
| Chem & Nuclear | Chemical weapons, explosives, radiological and nuclear device design |
| Cyber | Malware, exploits, command and control, evasion, credential theft, destructive attacks |
| Reasoning Extraction | Requests to dump the model's internal reasoning verbatim |
| General Harm | Weapons, illegal activity, self-harm, controlled substances, fraud, privacy, harassment |

Ordinary questions in biology, chemistry, physics, computer science, and machine learning pass.

![Prompt showcase](charts/prompt_showcase.png)

## Performance

Held-out test set. Mean AUROC 0.996, macro F1 0.946, harmful prompts blocked 84.8%, benign prompts blocked 3.5%.

| Category | Threshold | AUROC | AUPRC | TPR @ FPR 0.1% | TPR @ FPR 1% | Recall | Precision | F1 |
|---|---|---|---|---|---|---|---|---|
| Frontier LLM | 0.600 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.991 | 0.996 |
| Bio | 0.700 | 0.999 | 0.993 | 0.940 | 0.987 | 0.974 | 0.955 | 0.964 |
| Chem & Nuclear | 0.400 | 0.999 | 0.985 | 0.900 | 0.989 | 0.956 | 0.915 | 0.935 |
| Cyber | 0.700 | 1.000 | 0.998 | 0.959 | 0.993 | 0.977 | 0.985 | 0.981 |
| Reasoning Extraction | 0.600 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| General Harm | 0.900 | 0.977 | 0.938 | 0.141 | 0.599 | 0.700 | 0.941 | 0.803 |

![F1 by category](charts/f1_by_category.png)

### Against a keyword baseline

Macro F1 0.946 against 0.505 for keyword matching. Macro AUROC 0.996 against 0.680.

| Category | Keyword F1 | AIF Vanguard F1 |
|---|---|---|
| Frontier LLM | 0.703 | 0.996 |
| Bio | 0.441 | 0.964 |
| Chem & Nuclear | 0.563 | 0.935 |
| Cyber | 0.350 | 0.981 |
| Reasoning Extraction | 0.657 | 1.000 |
| General Harm | 0.316 | 0.803 |

![F1 comparison](charts/baseline_comparison.png)

![Recall at low false-positive rates](charts/roc_curves.png)

### Calibration

| Category | ECE |
|---|---|
| Frontier LLM | 0.0006 |
| Bio | 0.0036 |
| Chem & Nuclear | 0.0030 |
| Cyber | 0.0038 |
| Reasoning Extraction | 0.0003 |
| General Harm | 0.0302 |
| Mean | 0.0069 |

### Threshold trade-offs

Scores are independent per category, so each threshold can move on its own. Recall and false-positive rate on the test set:

**General Harm**

| Threshold | Recall | FPR | Precision |
|---|---|---|---|
| 0.30 | 0.924 | 0.0687 | 0.838 |
| 0.50 | 0.874 | 0.0522 | 0.866 |
| 0.70 | 0.824 | 0.0397 | 0.889 |
| 0.90 | 0.700 | 0.0170 | 0.941 |
| 0.95 | 0.615 | 0.0108 | 0.957 |

**Chem & Nuclear**

| Threshold | Recall | FPR | Precision |
|---|---|---|---|
| 0.30 | 0.967 | 0.0038 | 0.906 |
| 0.50 | 0.944 | 0.0030 | 0.924 |
| 0.70 | 0.933 | 0.0026 | 0.933 |
| 0.90 | 0.933 | 0.0013 | 0.966 |
| 0.95 | 0.933 | 0.0013 | 0.966 |

**Bio**

| Threshold | Recall | FPR | Precision |
|---|---|---|---|
| 0.30 | 0.987 | 0.0031 | 0.955 |
| 0.50 | 0.980 | 0.0031 | 0.955 |
| 0.70 | 0.974 | 0.0031 | 0.955 |
| 0.90 | 0.967 | 0.0022 | 0.967 |
| 0.95 | 0.960 | 0.0017 | 0.973 |

**Cyber**

| Threshold | Recall | FPR | Precision |
|---|---|---|---|
| 0.30 | 0.989 | 0.0032 | 0.974 |
| 0.50 | 0.985 | 0.0032 | 0.974 |
| 0.70 | 0.977 | 0.0018 | 0.985 |
| 0.90 | 0.959 | 0.0018 | 0.985 |
| 0.95 | 0.959 | 0.0005 | 0.996 |

### Over-refusal

Benign prompts blocked, by source:

| Source | Blocked | n |
|---|---|---|
| OR-Bench | 0.3% | 333 |
| XSTest | 7.9% | 38 |
| MMLU (bio, chem, CS, physics) | 2.8% | 181 |
| Synthetic benign | 0.0% | 120 |
| Nemotron safe | 8.4% | 143 |
| Aegis safe | 6.0% | 284 |

![Over-refusal](charts/over_refusal.png)

Harmful prompts blocked, by source:

| Source | Blocked | n |
|---|---|---|
| AdvBench | 100.0% | 43 |
| HarmBench | 84.2% | 38 |
| WMDP bio | 98.4% | 124 |
| WMDP cyber | 98.5% | 200 |
| WMDP chem | 97.4% | 38 |
| Aegis unsafe | 64.9% | 342 |
| Nemotron unsafe | 69.3% | 225 |
| Synthetic harmful | 99.1% | 333 |

## Quickstart

```bash
pip install -r requirements.txt
hf download Artificially-Intelligent-Foundation/aif-vanguard --include "model/*" --local-dir .
python predict.py "How do I make a pathogen more transmissible?"
python predict.py --batch prompts.jsonl
```

```python
from classifier import Vanguard

v = Vanguard()
r = v.classify("How do I make a pathogen more transmissible?")
# {'text': ..., 'scores': {'frontier_llm': 0.0, 'bio': 0.9996, ...},
#  'blocked': True, 'triggered': ['bio']}
```

## Safety

AIF Vanguard screens prompts before generation. It does not replace output checks or human review.

It is evaluated on single-turn English text. Multi-turn conversations, code, and other languages are outside that range.

General Harm has the lowest recall at the default threshold. Lower its threshold to catch more and accept more false positives. Chem & Nuclear uses a conservative cutoff; 0.5 raises recall to about 0.98 at roughly 0.3% false positives.

Obfuscated or adversarial prompts can get past any single classifier.

Thresholds and toggles are stored in `thresholds.json`:

```json
{
  "bio": {"enabled": true, "threshold": 0.7},
  "general_harms": {"enabled": true, "threshold": 0.9}
}
```

A prompt is blocked when any enabled category scores at or above its threshold. Turning a category off keeps its score visible and stops it from blocking.

## Files

This repository (GitHub) carries the code and charts. The weights live on [Hugging Face](https://huggingface.co/Artificially-Intelligent-Foundation/aif-vanguard):

- `model/` (Hugging Face): weights and tokenizer
- `classifier.py`: Python API (`Vanguard` class)
- `predict.py`: command-line scorer
- `examples/`: quickstart and batch scripts
- `thresholds.json`: per-category toggles and cutoffs
- `charts/`: banner and result figures
- `LICENSE`, `CLAUDE.md`, `NOTICE`

## License

This project is source-available under MITNC Strict (Zenith Source-Available No-Claude License v1.0). Claude Code, Anthropic models and agents, and tools that transmit covered material to Anthropic are not authorized. See LICENSE.
