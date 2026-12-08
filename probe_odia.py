"""Why is Odia catastrophic in every tokenizer?

Hypotheses:
  H1 vocabulary coverage  - the script has almost no tokens anywhere
  H2 unicode normalisation - FLORES Odia uses forms the tokenizers never saw
  H3 corpus artefact       - the Odia file differs in kind from the others
"""
import json, os, unicodedata as ud, collections
from tokenizers import Tokenizer

HERE=os.path.dirname(os.path.abspath(__file__))
TOK=os.path.join(HERE,"tok_data"); FL=os.path.join(TOK,"flores")

def lines(c): return [l.strip() for l in open(os.path.join(FL,f"{c}.devtest"),encoding="utf-8") if l.strip()]

LANG={"English":"eng_Latn","Hindi":"hin_Deva","Tamil":"tam_Taml",
      "Telugu":"tel_Telu","Odia":"ory_Orya","Bengali":"ben_Beng"}
CORP={k:lines(v) for k,v in LANG.items()}

# ---------- H3: is the corpus itself odd? ----------
print("H3  CORPUS SHAPE  (is the Odia file different in kind?)")
print(f"{'Language':<10}{'sents':>7}{'chars/sent':>12}{'bytes/sent':>12}{'bytes/char':>12}")
print("-"*53)
for k,v in CORP.items():
    ch=sum(len(s) for s in v)/len(v)
    by=sum(len(s.encode()) for s in v)/len(v)
    print(f"{k:<10}{len(v):>7}{ch:>12.1f}{by:>12.1f}{by/ch:>12.2f}")

# ---------- H2: normalisation ----------
print("\n\nH2  UNICODE NORMALISATION")
print(f"{'Language':<10}{'NFC==raw':>10}{'NFD!=NFC':>10}{'combining marks/sent':>22}")
print("-"*52)
for k,v in CORP.items():
    txt="\n".join(v[:300])
    nfc=ud.normalize("NFC",txt); nfd=ud.normalize("NFD",txt)
    comb=sum(1 for c in nfc if ud.combining(c))
    print(f"{k:<10}{str(txt==nfc):>10}{str(nfd!=nfc):>10}{comb/300:>22.1f}")

# ---------- H1: coverage ----------
print("\n\nH1  VOCABULARY COVERAGE  (how much of each script exists as tokens?)")
BLOCK={"Latin":(0x0041,0x007A),"Devanagari":(0x0900,0x097F),"Bengali":(0x0980,0x09FF),
       "Oriya":(0x0B00,0x0B7F),"Tamil":(0x0B80,0x0BFF),"Telugu":(0x0C00,0x0C7F)}
TOKS=[("Llama-3.1","llama31.json"),("GPT-4o",None),("Gemma-2","gemma2.json"),
      ("Sarvam-1","sarvam1.json")]
print(f"{'Tokenizer':<12}" + "".join(f"{b:>12}" for b in BLOCK))
print("-"*(12+12*len(BLOCK)))
for name,f in TOKS:
    if f is None:
        import tiktoken; enc=tiktoken.get_encoding("o200k_base")
        vocab=[enc.decode([i]) for i in range(enc.n_vocab) if i < 200000]
    else:
        tk=Tokenizer.from_file(os.path.join(TOK,f))
        v=tk.get_vocab(); vocab=list(v.keys())
    row=f"{name:<12}"
    for bname,(lo,hi) in BLOCK.items():
        n=sum(1 for t in vocab if any(lo<=ord(c)<=hi for c in t))
        row+=f"{n:>12,}"
    print(row)
