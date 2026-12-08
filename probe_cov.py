"""Vocabulary coverage per script, decoding each vocab correctly.

HF BPE vocabs store bytes via a byte-to-unicode map (GPT-2 style), so the raw
key "à¤" is really UTF-8 bytes. Decoding that back is required before asking
which script a token belongs to -- otherwise every Indic token looks absent.
"""
import os, json
from tokenizers import Tokenizer

HERE=os.path.dirname(os.path.abspath(__file__)); TOK=os.path.join(HERE,"tok_data")

def byte_decoder():
    bs=list(range(33,127))+list(range(161,173))+list(range(174,256))
    cs=bs[:]; n=0
    for b in range(256):
        if b not in bs:
            bs.append(b); cs.append(256+n); n+=1
    return {chr(c):b for b,c in zip(bs,cs)}
BD=byte_decoder()

def decode_hf(tok_str):
    try:
        return bytes(BD[c] for c in tok_str).decode("utf-8")
    except (KeyError, UnicodeDecodeError):
        return tok_str  # sentencepiece-style vocab: already literal

BLOCK={"Latin":(0x0041,0x024F),"Devanagari":(0x0900,0x097F),"Bengali":(0x0980,0x09FF),
       "Oriya":(0x0B00,0x0B7F),"Tamil":(0x0B80,0x0BFF),"Telugu":(0x0C00,0x0C7F),
       "Kannada":(0x0C80,0x0CFF),"Malayalam":(0x0D00,0x0D7F),"Gujarati":(0x0A80,0x0AFF),
       "Gurmukhi":(0x0A00,0x0A7F),"Sinhala":(0x0D80,0x0DFF),"OlChiki":(0x1C50,0x1C7F),
       "Arabic":(0x0600,0x06FF)}

TOKS=[("Llama-3.1","llama31.json"),("GPT-4o",None),("Qwen2.5","qwen25.json"),
      ("Gemma-2","gemma2.json"),("Mistral-v3","mistral.json"),
      ("DeepSeek-V3","deepseek.json"),("Sarvam-1","sarvam1.json"),
      ("Sarvam-M","sarvamm.json"),("Sarvam-105B","sarvam105b.json")]

def vocab_strings(name,f):
    if f is None:
        import tiktoken; enc=tiktoken.get_encoding("o200k_base")
        out=[]
        for i in range(enc.n_vocab):
            try: out.append(enc.decode_single_token_bytes(i).decode("utf-8"))
            except Exception: pass
        return out
    tk=Tokenizer.from_file(os.path.join(TOK,f))
    return [decode_hf(k) for k in tk.get_vocab().keys()]

rows={}
print("TOKENS CONTAINING EACH SCRIPT  (absolute count in the vocabulary)\n")
hdr=f"{'Tokenizer':<13}{'vocab':>9}" + "".join(f"{b[:7]:>9}" for b in BLOCK)
print(hdr); print("-"*len(hdr))
for name,f in TOKS:
    v=vocab_strings(name,f)
    counts={}
    for bname,(lo,hi) in BLOCK.items():
        counts[bname]=sum(1 for t in v if any(lo<=ord(c)<=hi for c in t))
    rows[name]={"vocab":len(v),"counts":counts}
    print(f"{name:<13}{len(v):>9,}" + "".join(f"{counts[b]:>9,}" for b in BLOCK))

json.dump(rows,open(os.path.join(HERE,"coverage.json"),"w"),indent=1)
print("\nwrote coverage.json")
