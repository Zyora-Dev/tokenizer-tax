import json, os
HERE=os.path.dirname(os.path.abspath(__file__))
d=json.load(open(os.path.join(HERE,"results.json")))
R=d["results"]; N=d["n_sentences"]
LANGS=["English","Hindi","Marathi","Nepali","Sanskrit","Bhojpuri","Maithili",
       "Awadhi","Magahi","Chhattisgarhi","Kashmiri (Deva)","Bengali","Assamese",
       "Gujarati","Punjabi","Odia","Sinhala","Urdu","Sindhi","Kashmiri (Arab)",
       "Tamil","Telugu","Kannada","Malayalam","Manipuri","Santali"]
TOKS=list(R.keys())

print(f"TOKEN RATIO vs ENGLISH  (FLORES-200 devtest, {N} aligned sentences)")
print("Same sentence, every language. 1.00 = same cost as English.\n")
hdr=f"{'Language':<11}"+"".join(f"{t:>12}" for t in TOKS)
print(hdr); print("-"*len(hdr))
for L in LANGS:
    line=f"{L:<11}"
    for t in TOKS:
        line+=f"{R[t]['langs'][L]['ratio']:>12.2f}"
    print(line)

print(f"\n\nTOKENS PER SENTENCE")
print(hdr); print("-"*len(hdr))
for L in LANGS:
    line=f"{L:<11}"
    for t in TOKS:
        line+=f"{R[t]['langs'][L]['tok_per_sent']:>12.1f}"
    print(line)

print(f"\n\nBYTES PER TOKEN  (higher = more efficient; ~4 is good, <1.5 is near-byte-level)")
print(hdr); print("-"*len(hdr))
for L in LANGS:
    line=f"{L:<11}"
    for t in TOKS:
        line+=f"{R[t]['langs'][L]['bytes_per_tok']:>12.2f}"
    print(line)

print("\n\nWORST / BEST per tokenizer")
print(f"{'Tokenizer':<13}{'vocab':>8}{'worst lang':>13}{'ratio':>8}{'best indic':>13}{'ratio':>8}")
print("-"*63)
for t in TOKS:
    ind={L:R[t]['langs'][L]['ratio'] for L in LANGS if L!="English"}
    w=max(ind,key=ind.get); b=min(ind,key=ind.get)
    print(f"{t:<13}{R[t]['vocab']:>8}{w:>13}{ind[w]:>8.2f}{b:>13}{ind[b]:>8.2f}")
