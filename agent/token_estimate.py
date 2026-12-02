#!/usr/bin/env python3
"""Estimate text size and rough LLM token count (not tokenizer-exact)."""
from __future__ import annotations
import argparse
from pathlib import Path

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('files', nargs='+')
    ap.add_argument('--chars-per-token', type=float, default=4.0, help='rough estimate; varies by language/model')
    args = ap.parse_args()
    if args.chars_per_token <= 0: ap.error('--chars-per-token must be positive')
    total_chars = total_words = 0
    for raw in args.files:
        p = Path(raw).expanduser()
        try: text = p.read_text(encoding='utf-8')
        except (OSError, UnicodeError) as e:
            print(f'{p}: skipped ({e})'); continue
        chars, words = len(text), len(text.split())
        print(f'{p}: {chars:,} chars, {words:,} words, ~{round(chars / args.chars_per_token):,} tokens')
        total_chars += chars; total_words += words
    print(f'TOTAL: {total_chars:,} chars, {total_words:,} words, ~{round(total_chars / args.chars_per_token):,} tokens')
    print('Estimate only; actual tokenization depends on the model and content.')
    return 0
if __name__ == '__main__': raise SystemExit(main())
