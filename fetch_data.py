#!/usr/bin/env python3
"""Fetch everything the measurement needs: tokenizers and the FLORES-200 corpus.

Idempotent -- skips what is already present. Run before measure.py.
"""
import os, sys, json, tarfile, urllib.request, shutil, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
TOK  = os.path.join(HERE, "tok_data")
FL   = os.path.join(TOK, "flores")

# Ungated mirrors are used where the canonical repo is gated: the tokenizer
# files are identical, and a gated download would make this unreproducible.
TOKENIZERS = {
    "llama31":  "unsloth/Meta-Llama-3.1-8B-Instruct",
    "qwen25":   "Qwen/Qwen2.5-7B-Instruct",
    "gemma2":   "unsloth/gemma-2-9b-it",
    "mistral":  "mistralai/Mistral-7B-Instruct-v0.3",
    "deepseek": "deepseek-ai/DeepSeek-V3",
    "sarvam1":  "sarvamai/sarvam-1",
    "sarvamm":  "sarvamai/sarvam-m",
    "sarvam105b": "sarvamai/sarvam-105b",
}
# GPT-4o's o200k_base comes from tiktoken, not a file.

FLORES_URL = "https://tinyurl.com/flores200dataset"
# Every Indian language in FLORES-200, plus English as the baseline.
# Kashmiri appears in both Perso-Arabic and Devanagari: the same language in
# two scripts is the cleanest test of whether script or language drives cost.
LANGS = [
    "eng_Latn",
    # Indo-Aryan, Devanagari
    "hin_Deva","mar_Deva","npi_Deva","san_Deva","bho_Deva","mai_Deva",
    "awa_Deva","mag_Deva","hne_Deva","kas_Deva",
    # Indo-Aryan, other scripts
    "ben_Beng","asm_Beng","guj_Gujr","pan_Guru","ory_Orya","sin_Sinh",
    "urd_Arab","snd_Arab","kas_Arab",
    # Dravidian
    "tam_Taml","tel_Telu","kan_Knda","mal_Mlym",
    # Tibeto-Burman and Munda
    "mni_Beng","sat_Olck",
]

def fetch_tokenizers():
    os.makedirs(TOK, exist_ok=True)
    for name, repo in TOKENIZERS.items():
        dst = os.path.join(TOK, f"{name}.json")
        if os.path.exists(dst) and os.path.getsize(dst) > 10_000:
            print(f"  have {name}.json"); continue
        url = f"https://huggingface.co/{repo}/resolve/main/tokenizer.json"
        print(f"  get  {name}.json  <- {repo}")
        try:
            with urllib.request.urlopen(url, timeout=120) as r, open(dst, "wb") as f:
                shutil.copyfileobj(r, f)
        except Exception as e:
            print(f"  FAIL {name}: {e}", file=sys.stderr)
            if os.path.exists(dst): os.remove(dst)

def fetch_flores():
    os.makedirs(FL, exist_ok=True)
    if all(os.path.exists(os.path.join(FL, f"{l}.devtest")) for l in LANGS):
        print("  have flores devtest"); return
    tmp = os.path.join(TOK, "_flores.tar.gz")
    if not os.path.exists(tmp):
        print(f"  get  flores200 ({FLORES_URL})")
        with urllib.request.urlopen(FLORES_URL, timeout=600) as r, open(tmp,"wb") as f:
            shutil.copyfileobj(r, f)
    print("  extract devtest")
    # Members are stored with a leading "./", so match on basename and the
    # devtest directory rather than on an exact path.
    want = {f"{l}.devtest" for l in LANGS}
    found = 0
    with tarfile.open(tmp, "r:gz") as t:
        for m in t.getmembers():
            base = os.path.basename(m.name)
            if m.isfile() and base in want and "/devtest/" in m.name:
                m.name = base
                t.extract(m, FL, filter="data")
                found += 1
    if found != len(LANGS):
        print(f"  WARNING: extracted {found} of {len(LANGS)}", file=sys.stderr)
    os.remove(tmp)

def verify():
    """The whole method rests on the files being line-aligned translations."""
    counts = {}
    for l in LANGS:
        p = os.path.join(FL, f"{l}.devtest")
        if not os.path.exists(p):
            print(f"  MISSING {l}", file=sys.stderr); return False
        counts[l] = sum(1 for x in open(p, encoding="utf-8") if x.strip())
    uniq = set(counts.values())
    if len(uniq) != 1:
        print(f"  NOT ALIGNED: {counts}", file=sys.stderr); return False
    print(f"  verified: {len(LANGS)} languages x {uniq.pop()} aligned sentences")
    return True

if __name__ == "__main__":
    print("tokenizers:");  fetch_tokenizers()
    print("corpus:");      fetch_flores()
    print("checks:")
    sys.exit(0 if verify() else 1)
