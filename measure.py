"""
Tokenizer fertility across Indic scripts vs English.

Method: FLORES-200 devtest, 1012 sentences, professionally translated into
every language. Line N in each file is the SAME SENTENCE. So tokens-per-line
across files is a like-for-like comparison of cost for identical meaning.

Reports, per (tokenizer, language):
  tok/sent  : mean tokens per sentence
  ratio     : tok/sent relative to English  -> the tax multiplier
  bytes/tok : UTF-8 bytes per token         -> compression efficiency
"""
import json, os, statistics as st
from tokenizers import Tokenizer

HERE = os.path.dirname(os.path.abspath(__file__))
TOK_DIR = os.path.join(HERE, "tok_data")
FLORES = os.path.join(TOK_DIR, "flores")

TOKENIZERS = [
    ("Llama-3.1",  "llama31.json",  128256),
    ("GPT-4o",     None,            200019),   # tiktoken o200k_base
    ("Qwen2.5",    "qwen25.json",   151665),
    ("Gemma-2",    "gemma2.json",   256000),
    ("Mistral-v3", "mistral.json",  32768),
    ("DeepSeek-V3","deepseek.json", 129280),
    ("Sarvam-1",   "sarvam1.json",  68096),
    ("Sarvam-M",   "sarvamm.json",  131072),
    ("Sarvam-105B","sarvam105b.json", 262144),
]

LANGS = [
    ("English",   "eng_Latn"),
    # Indo-Aryan, Devanagari
    ("Hindi",     "hin_Deva"), ("Marathi",   "mar_Deva"),
    ("Nepali",    "npi_Deva"), ("Sanskrit",  "san_Deva"),
    ("Bhojpuri",  "bho_Deva"), ("Maithili",  "mai_Deva"),
    ("Awadhi",    "awa_Deva"), ("Magahi",    "mag_Deva"),
    ("Chhattisgarhi", "hne_Deva"), ("Kashmiri (Deva)", "kas_Deva"),
    # Indo-Aryan, other scripts
    ("Bengali",   "ben_Beng"), ("Assamese",  "asm_Beng"),
    ("Gujarati",  "guj_Gujr"), ("Punjabi",   "pan_Guru"),
    ("Odia",      "ory_Orya"), ("Sinhala",   "sin_Sinh"),
    ("Urdu",      "urd_Arab"), ("Sindhi",    "snd_Arab"),
    ("Kashmiri (Arab)", "kas_Arab"),
    # Dravidian
    ("Tamil",     "tam_Taml"), ("Telugu",    "tel_Telu"),
    ("Kannada",   "kan_Knda"), ("Malayalam", "mal_Mlym"),
    # Tibeto-Burman and Munda
    ("Manipuri",  "mni_Beng"), ("Santali",   "sat_Olck"),
]

def load_lines(code):
    p = os.path.join(FLORES, f"{code}.devtest")
    with open(p, encoding="utf-8") as f:
        return [l.strip() for l in f if l.strip()]

def get_encoder(name, fname):
    if fname is None:
        import tiktoken
        enc = tiktoken.get_encoding("o200k_base")
        return lambda s: len(enc.encode(s))
    tk = Tokenizer.from_file(os.path.join(TOK_DIR, fname))
    return lambda s: len(tk.encode(s, add_special_tokens=False).ids)

def main():
    corpora = {name: load_lines(code) for name, code in LANGS}
    n = min(len(v) for v in corpora.values())
    assert all(len(v) == n for v in corpora.values()), "corpora not aligned"
    print(f"FLORES-200 devtest | {n} aligned sentences | {len(LANGS)} languages\n")

    results = {}
    for tname, fname, vocab in TOKENIZERS:
        try:
            enc = get_encoder(tname, fname)
        except Exception as e:
            print(f"skip {tname}: {e}"); continue
        row = {}
        for lname, _ in LANGS:
            lines = corpora[lname][:n]
            counts = [enc(l) for l in lines]
            nbytes = sum(len(l.encode("utf-8")) for l in lines)
            row[lname] = {
                "tok_per_sent": st.mean(counts),
                "total_tokens": sum(counts),
                "bytes_per_tok": nbytes / sum(counts),
            }
        base = row["English"]["tok_per_sent"]
        for lname in row:
            row[lname]["ratio"] = row[lname]["tok_per_sent"] / base
        results[tname] = {"vocab": vocab, "langs": row}
        print(f"  measured {tname}")

    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump({"n_sentences": n, "results": results}, f, indent=1)
    print(f"\nwrote results.json")

if __name__ == "__main__":
    main()
