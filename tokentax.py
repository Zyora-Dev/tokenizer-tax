#!/usr/bin/env python3
"""tokentax -- what does this text cost, in every tokenizer?

  tokentax "your text here"
  tokentax --file doc.txt
  echo "text" | tokentax
  tokentax --compare "English text" "अनुवादित पाठ"   # two texts, same meaning
  tokentax --show "text"                            # what the model sees

Measures tokens, bytes per token, and price. With a baseline (--compare or
--baseline) it reports the ratio: the cost of saying the same thing in a
different script.
"""
import argparse, json, os, sys, unicodedata as ud

HERE = os.path.dirname(os.path.abspath(__file__))
TOK  = os.path.join(HERE, "tok_data")

# name, file (None = tiktoken), $/M input tokens (None = not a priced API)
MODELS = [
    ("GPT-4o",      None,            2.50),
    ("Llama-3.1",   "llama31.json",  None),
    ("Qwen2.5",     "qwen25.json",   None),
    ("Gemma-2",     "gemma2.json",   None),
    ("Mistral-v3",  "mistral.json",  None),
    ("DeepSeek-V3", "deepseek.json", None),
    ("Sarvam-1",    "sarvam1.json",  None),
    ("Sarvam-105B",  "sarvam105b.json", None),
]

SCRIPTS = [
    ("Latin",      0x0041, 0x024F), ("Devanagari", 0x0900, 0x097F),
    ("Bengali",    0x0980, 0x09FF), ("Gurmukhi",   0x0A00, 0x0A7F),
    ("Gujarati",   0x0A80, 0x0AFF), ("Oriya",      0x0B00, 0x0B7F),
    ("Tamil",      0x0B80, 0x0BFF), ("Telugu",     0x0C00, 0x0C7F),
    ("Kannada",    0x0C80, 0x0CFF), ("Malayalam",  0x0D00, 0x0D7F),
    ("Sinhala",    0x0D80, 0x0DFF), ("Ol Chiki",   0x1C50, 0x1C7F),
    ("Meetei Mayek", 0xABC0, 0xABFF), ("Arabic",     0x0600, 0x06FF),
    ("Thai",       0x0E00, 0x0E7F), ("Han",        0x4E00, 0x9FFF),
    ("Cyrillic",   0x0400, 0x04FF), ("Ethiopic",   0x1200, 0x137F),
]

def detect_script(s):
    counts = {}
    for ch in s:
        o = ord(ch)
        for name, lo, hi in SCRIPTS:
            if lo <= o <= hi:
                counts[name] = counts.get(name, 0) + 1
                break
    return max(counts, key=counts.get) if counts else "unknown"

class Enc:
    def __init__(self, name, fname, price):
        self.name, self.price, self._e, self._kind = name, price, None, None
        self.fname = fname
    def load(self):
        if self._e is not None: return True
        if self.fname is None:
            try:
                import tiktoken
                self._e = tiktoken.get_encoding("o200k_base"); self._kind = "tt"
            except Exception: return False
        else:
            p = os.path.join(TOK, self.fname)
            if not os.path.exists(p): return False
            from tokenizers import Tokenizer
            self._e = Tokenizer.from_file(p); self._kind = "hf"
        return True
    def ids(self, s):
        return self._e.encode(s) if self._kind == "tt" else \
               self._e.encode(s, add_special_tokens=False).ids
    def piece(self, i):
        try:
            if self._kind == "tt":
                return self._e.decode_single_token_bytes(i).decode("utf-8", "replace")
            return self._e.decode([i])
        except Exception:
            return "�"

def load_all():
    out = []
    for name, f, price in MODELS:
        e = Enc(name, f, price)
        if e.load(): out.append(e)
    if not out:
        sys.exit("no tokenizers found -- run ./fetch_data.py first")
    return out

def measure(encs, text):
    nbytes = len(text.encode("utf-8"))
    rows = []
    for e in encs:
        n = len(e.ids(text))
        rows.append({"name": e.name, "tokens": n,
                     "bytes_per_tok": nbytes / n if n else 0.0,
                     "price": e.price})
    return rows, nbytes

def fmt_table(rows, base=None, text=None, nbytes=0):
    name_w = max(len(r["name"]) for r in rows) + 2
    head = f"{'tokenizer':<{name_w}}{'tokens':>8}{'bytes/tok':>11}"
    if base: head += f"{'vs base':>9}"
    head += f"{'$ / 1M copies':>14}"
    print(head); print("-" * len(head))
    for r in rows:
        line = f"{r['name']:<{name_w}}{r['tokens']:>8,}{r['bytes_per_tok']:>11.2f}"
        if base:
            b = base[r["name"]]
            line += f"{(r['tokens']/b if b else 0):>8.2f}x"
        # price is $/1M tokens, so a million copies of this text costs
        # tokens * price dollars.
        line += f"{('$'+format(r['tokens']*(r['price'] or 0), ',.2f')) if r['price'] else '-':>14}"
        print(line)

def show_pieces(encs, text, limit):
    print(f"\nWHAT EACH TOKENIZER SEES  (first {limit} tokens)\n")
    for e in encs:
        ids = e.ids(text)[:limit]
        pieces = [e.piece(i) for i in ids]
        broken = sum(1 for p in pieces if "�" in p)
        tag = f"  [{broken}/{len(pieces)} fragments are not whole characters]" if broken else ""
        print(f"  {e.name}{tag}")
        print(f"    {pieces}\n")

def main():
    ap = argparse.ArgumentParser(
        prog="tokentax",
        description="What does this text cost, in every tokenizer?")
    ap.add_argument("text", nargs="*", help="text to measure (or use --file / stdin)")
    ap.add_argument("--file", "-f", help="read text from a file")
    ap.add_argument("--compare", "-c", nargs=2, metavar=("BASE", "OTHER"),
                    help="two texts of the same meaning; report the ratio")
    ap.add_argument("--baseline", "-b", help="baseline text to measure against")
    ap.add_argument("--show", "-s", action="store_true",
                    help="print the tokens each tokenizer produces")
    ap.add_argument("--limit", type=int, default=14, help="tokens to show (default 14)")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    a = ap.parse_args()

    if a.compare:
        base_text, text = a.compare
    else:
        if a.file:
            text = open(a.file, encoding="utf-8").read()
        elif a.text:
            text = " ".join(a.text)
        elif not sys.stdin.isatty():
            text = sys.stdin.read()
        else:
            ap.print_help(); sys.exit(0)
        base_text = a.baseline
    text = text.strip()
    if not text: sys.exit("tokentax: empty text")

    encs = load_all()
    rows, nbytes = measure(encs, text)

    base = None
    if base_text:
        base_text = base_text.strip()
        brows, bbytes = measure(encs, base_text)
        base = {r["name"]: r["tokens"] for r in brows}

    if a.json:
        out = {"text_bytes": nbytes, "script": detect_script(text),
               "tokenizers": rows}
        if base:
            out["baseline"] = {"text_bytes": bbytes, "script": detect_script(base_text),
                               "tokenizers": brows}
        print(json.dumps(out, indent=1, ensure_ascii=False)); return

    print()
    if base:
        print(f'baseline : {detect_script(base_text):<12} {len(base_text)} chars, {bbytes} bytes')
        print(f'measured : {detect_script(text):<12} {len(text)} chars, {nbytes} bytes\n')
    else:
        print(f'{detect_script(text)}, {len(text)} chars, {nbytes} bytes\n')

    fmt_table(rows, base, text, nbytes)

    if base:
        worst = max(rows, key=lambda r: r["tokens"] / (base[r["name"]] or 1))
        best  = min(rows, key=lambda r: r["tokens"] / (base[r["name"]] or 1))
        wr = worst["tokens"] / base[worst["name"]]
        br = best["tokens"] / base[best["name"]]
        print(f"\nworst: {worst['name']} at {wr:.2f}x    best: {best['name']} at {br:.2f}x")
        if wr > 1.5:
            print(f"\nSaying this in {detect_script(text)} costs up to {wr:.1f}x what it costs")
            print(f"in {detect_script(base_text)} -- same meaning, {wr:.1f}x the tokens.")

    if a.show:
        show_pieces(encs, text, a.limit)

if __name__ == "__main__":
    main()
