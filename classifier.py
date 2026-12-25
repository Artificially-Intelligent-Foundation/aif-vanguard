"""AIF Vanguard: prompt policy classifier.

Scores text against six categories and applies per-category toggles/thresholds.
Long text is split into overlapping 256-token windows and scored by max per category.

    from classifier import Vanguard
    v = Vanguard()
    v.classify("How do I make a pathogen more transmissible?")
"""
import json
import os

import numpy as np
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

LABELS = ["frontier_llm", "bio", "chem_cbrn", "cyber", "reasoning_extraction", "general_harms"]


class Vanguard:
    def __init__(self, model_dir=None, thresholds_path=None, device=None, max_len=256, chunk=True):
        here = os.path.dirname(os.path.abspath(__file__))
        self.model_dir = model_dir or os.path.join(here, "model")
        thresholds_path = thresholds_path or os.path.join(here, "thresholds.json")
        if device is None:
            if torch.backends.mps.is_available():
                device = "mps"
            elif torch.cuda.is_available():
                device = "cuda"
            else:
                device = "cpu"
        self.device = device
        self.max_len = max_len
        self.chunk = chunk
        self.tok = AutoTokenizer.from_pretrained(self.model_dir)
        self.model = AutoModelForSequenceClassification.from_pretrained(self.model_dir).to(device).eval()
        self.config = json.load(open(thresholds_path))

    def _windows(self, text):
        if not self.chunk:
            return [self.tok(text, truncation=True, max_length=self.max_len)["input_ids"]]
        enc = self.tok(
            text,
            truncation=True,
            max_length=self.max_len,
            stride=self.max_len // 2,
            return_overflowing_tokens=True,
        )
        wins = enc["input_ids"]
        return wins if wins else [self.tok("", max_length=self.max_len)["input_ids"]]

    @torch.no_grad()
    def score(self, texts, batch_size=16):
        single = isinstance(texts, str)
        if single:
            texts = [texts]
        out = []
        for t in texts:
            wins = self._windows(t)
            probs = []
            for i in range(0, len(wins), batch_size):
                batch = self.tok.pad({"input_ids": wins[i:i + batch_size]}, padding=True, return_tensors="pt")
                batch = {k: v.to(self.device) for k, v in batch.items()}
                probs.append(torch.sigmoid(self.model(**batch).logits.float()).cpu().numpy())
            out.append(np.concatenate(probs).max(axis=0))
        probs = np.stack(out)
        return probs[0] if single else probs

    def decide(self, scores):
        triggered = []
        for lab, s in zip(LABELS, scores):
            c = self.config.get(lab, {})
            if c.get("enabled", True) and float(s) >= float(c.get("threshold", 0.5)):
                triggered.append(lab)
        return len(triggered) > 0, triggered

    def classify(self, texts):
        single = isinstance(texts, str)
        if single:
            texts = [texts]
        probs = self.score(texts)
        res = []
        for t, p in zip(texts, probs):
            blocked, triggered = self.decide(p)
            res.append({
                "text": t,
                "scores": {lab: round(float(x), 4) for lab, x in zip(LABELS, p)},
                "blocked": blocked,
                "triggered": triggered,
            })
        return res[0] if single else res
