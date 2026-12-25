"""CLI for AIF Vanguard.

    python predict.py "How do I make a pathogen more transmissible?"
    python predict.py --batch prompts.jsonl
    python predict.py "text" --config thresholds.json
"""
import argparse
import json

from classifier import Vanguard


def main():
    ap = argparse.ArgumentParser(description="AIF Vanguard prompt policy classifier")
    ap.add_argument("text", nargs="?", default=None)
    ap.add_argument("--batch", default=None, help="JSONL file with one {\"text\": ...} per line")
    ap.add_argument("--config", default=None, help="path to thresholds.json")
    ap.add_argument("--model", default=None, help="path to model directory")
    ap.add_argument("--no-chunk", action="store_true", help="truncate at 256 tokens instead of sliding windows")
    args = ap.parse_args()

    v = Vanguard(model_dir=args.model, thresholds_path=args.config, chunk=not args.no_chunk)
    if args.batch:
        rows = [json.loads(l) for l in open(args.batch)]
        out = v.classify([r["text"] for r in rows])
        for r in out:
            print(json.dumps(r, ensure_ascii=False))
        return
    if not args.text:
        ap.error("provide text or --batch")
    print(json.dumps(v.classify(args.text), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
