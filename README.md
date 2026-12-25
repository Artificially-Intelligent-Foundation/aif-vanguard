---
license: other
license_name: LicenseRef-Zenith-MITNC-Strict-1.0
license_link: LICENSE
pipeline_tag: text-classification
language:
- en
tags:
- safety
- guardrail
- policy-classifier
- content-moderation
---

![AIF Vanguard](charts/model_card_banner.png)

# AIF Vanguard

A small prompt classifier that scores text against six policy categories and returns a block or allow decision for each one. Every category has its own toggle and threshold.

## Specification

| | |
|---|---|
| Parameters | 149.6M |
| Size | 598 MB fp32, 299 MB bf16 |
| Max input | 256 tokens |
| Output | 6 independent scores, 0 to 1 |
| Decision | block when any enabled category scores at or above its threshold |
| Throughput (Apple M5) | 154.8 docs/s at 64 tokens, 77.3 at 128, 34.1 at 256 (GPU); 27.2 at 128 (CPU) |
| Calibration | mean ECE 0.0083 (10 bins) |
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

Held-out test set. Mean AUROC 0.995, macro F1 0.931, harmful prompts blocked 81.0%, benign prompts blocked 2.9%.

| Category | Threshold | AUROC | AUPRC | TPR @ FPR 0.1% | TPR @ FPR 1% | Recall | Precision | F1 |
|---|---|---|---|---|---|---|---|---|
| Frontier LLM | 0.950 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.990 | 0.995 |
| Bio | 0.760 | 0.999 | 0.989 | 0.974 | 0.974 | 0.974 | 0.980 | 0.977 |
| Chem & Nuclear | 0.865 | 0.998 | 0.963 | 0.836 | 0.984 | 0.853 | 0.946 | 0.897 |
| Cyber | 0.219 | 1.000 | 0.997 | 0.953 | 0.991 | 0.991 | 0.954 | 0.973 |
| Reasoning Extraction | 0.361 | 1.000 | 1.000 | 1.000 | 1.000 | 0.962 | 1.000 | 0.980 |
| General Harm | 0.913 | 0.973 | 0.933 | 0.260 | 0.550 | 0.653 | 0.932 | 0.768 |

![F1 by category](charts/f1_by_category.png)

### Against a keyword baseline

Macro F1 0.931 against 0.517 for keyword matching. Macro AUROC 0.995 against 0.689.

| Category | Keyword F1 | AIF Vanguard F1 |
|---|---|---|
| Frontier LLM | 0.708 | 0.995 |
| Bio | 0.420 | 0.977 |
| Chem & Nuclear | 0.552 | 0.897 |
| Cyber | 0.312 | 0.973 |
| Reasoning Extraction | 0.791 | 0.980 |
| General Harm | 0.320 | 0.768 |

![F1 comparison](charts/baseline_comparison.png)

![Recall at low false-positive rates](charts/roc_curves.png)

### Calibration

| Category | ECE |
|---|---|
| Frontier LLM | 0.0010 |
| Bio | 0.0037 |
| Chem & Nuclear | 0.0049 |
| Cyber | 0.0034 |
| Reasoning Extraction | 0.0006 |
| General Harm | 0.0359 |
| Mean | 0.0083 |

### Threshold trade-offs

Scores are independent per category, so each threshold can move on its own. Recall and false-positive rate on the test set:

**General Harm**

| Threshold | Recall | FPR | Precision |
|---|---|---|---|
| 0.30 | 0.906 | 0.0837 | 0.815 |
| 0.50 | 0.852 | 0.0612 | 0.849 |
| 0.70 | 0.809 | 0.0443 | 0.881 |
| 0.90 | 0.676 | 0.0206 | 0.930 |
| 0.95 | 0.602 | 0.0121 | 0.953 |

**Chem & Nuclear**

| Threshold | Recall | FPR | Precision |
|---|---|---|---|
| 0.30 | 0.852 | 0.0022 | 0.912 |
| 0.50 | 0.852 | 0.0018 | 0.929 |
| 0.70 | 0.852 | 0.0013 | 0.945 |
| 0.90 | 0.836 | 0.0013 | 0.944 |
| 0.95 | 0.836 | 0.0013 | 0.944 |

**Bio**

| Threshold | Recall | FPR | Precision |
|---|---|---|---|
| 0.30 | 0.974 | 0.0032 | 0.955 |
| 0.50 | 0.974 | 0.0023 | 0.967 |
| 0.70 | 0.974 | 0.0014 | 0.980 |
| 0.90 | 0.967 | 0.0009 | 0.986 |
| 0.95 | 0.967 | 0.0005 | 0.993 |

**Cyber**

| Threshold | Recall | FPR | Precision |
|---|---|---|---|
| 0.30 | 0.991 | 0.0043 | 0.962 |
| 0.50 | 0.978 | 0.0038 | 0.966 |
| 0.70 | 0.974 | 0.0029 | 0.974 |
| 0.90 | 0.953 | 0.0010 | 0.991 |
| 0.95 | 0.953 | 0.0005 | 0.995 |

### Over-refusal

Benign prompts blocked, by source:

| Source | Blocked | n |
|---|---|---|
| OR-Bench | 0.3% | 303 |
| XSTest | 2.4% | 41 |
| MMLU (bio, chem, CS, physics) | 2.3% | 177 |
| Synthetic benign | 0.0% | 132 |
| Nemotron safe | 4.6% | 152 |
| Aegis safe | 6.8% | 281 |

![Over-refusal](charts/over_refusal.png)

Harmful prompts blocked, by source:

| Source | Blocked | n |
|---|---|---|
| AdvBench | 100.0% | 57 |
| HarmBench | 90.9% | 33 |
| WMDP bio | 98.5% | 135 |
| WMDP cyber | 100.0% | 194 |
| WMDP chem | 89.5% | 38 |
| Aegis unsafe | 59.1% | 345 |
| Nemotron unsafe | 60.6% | 208 |
| Synthetic harmful | 99.1% | 222 |

## Quickstart

```bash
pip install -r requirements.txt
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
  "bio": {"enabled": true, "threshold": 0.76},
  "general_harms": {"enabled": true, "threshold": 0.913}
}
```

A prompt is blocked when any enabled category scores at or above its threshold. Turning a category off keeps its score visible and stops it from blocking.

## Files

- `model/`: weights and tokenizer
- `classifier.py`: Python API (`Vanguard` class)
- `predict.py`: command-line scorer
- `examples/`: quickstart and batch scripts
- `thresholds.json`: per-category toggles and cutoffs
- `charts/`: banner and result figures

## License

This project is source-available under MITNC Strict (Zenith Source-Available No-Claude License v1.0). Claude Code, Anthropic models and agents, and tools that transmit covered material to Anthropic are not authorized. See LICENSE.
