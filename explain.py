"""Does vocabulary coverage explain the tax? And what happened to Urdu?"""
import json, os
HERE=os.path.dirname(os.path.abspath(__file__))
R=json.load(open(os.path.join(HERE,"results.json")))["results"]
C=json.load(open(os.path.join(HERE,"coverage.json")))

SCRIPT={"Hindi":"Devanagari","Marathi":"Devanagari","Nepali":"Devanagari",
 "Bengali":"Bengali","Assamese":"Bengali","Odia":"Oriya","Tamil":"Tamil",
 "Telugu":"Telugu","Kannada":"Kannada","Malayalam":"Malayalam",
 "Gujarati":"Gujarati","Punjabi":"Gurmukhi","Urdu":"Arabic"}

print("COVERAGE vs TAX  (tokens in vocab for that script  ->  cost ratio)\n")
for t in ["Llama-3.1","GPT-4o","Gemma-2","Sarvam-1"]:
    print(f"--- {t}  (vocab {C[t]['vocab']:,})")
    print(f"  {'Language':<11}{'script tokens':>15}{'ratio':>9}{'bytes/tok':>11}")
    pairs=[]
    for L,s in SCRIPT.items():
        n=C[t]["counts"][s]; r=R[t]["langs"][L]["ratio"]; b=R[t]["langs"][L]["bytes_per_tok"]
        pairs.append((n,r,L,b))
    for n,r,L,b in sorted(pairs):
        print(f"  {L:<11}{n:>15,}{r:>9.2f}{b:>11.2f}")
    # rank correlation
    import statistics
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    rx=sorted(range(len(xs)),key=lambda i:xs[i]); ry=sorted(range(len(ys)),key=lambda i:ys[i])
    rkx=[0]*len(xs); rky=[0]*len(ys)
    for rank,i in enumerate(rx): rkx[i]=rank
    for rank,i in enumerate(ry): rky[i]=rank
    n=len(xs); d2=sum((rkx[i]-rky[i])**2 for i in range(n))
    rho=1-6*d2/(n*(n*n-1))
    print(f"  Spearman rho(script tokens, cost ratio) = {rho:+.2f}\n")

print("\nTHE URDU INVERSION")
print("Sarvam-1 has 0 Arabic-script tokens. Urdu therefore has no vocabulary\n"
      "at all and falls to raw bytes.\n")
print(f"{'Tokenizer':<13}{'Arabic tokens':>15}{'Urdu ratio':>12}{'Urdu bytes/tok':>16}")
print("-"*56)
for t in R:
    print(f"{t:<13}{C[t]['counts']['Arabic']:>15,}{R[t]['langs']['Urdu']['ratio']:>12.2f}"
          f"{R[t]['langs']['Urdu']['bytes_per_tok']:>16.2f}")

print("\n\nTHE ODIA FINDING")
print(f"{'Tokenizer':<13}{'Oriya tokens':>14}{'Odia ratio':>12}{'bytes/tok':>11}")
print("-"*50)
for t in R:
    print(f"{t:<13}{C[t]['counts']['Oriya']:>14,}{R[t]['langs']['Odia']['ratio']:>12.2f}"
          f"{R[t]['langs']['Odia']['bytes_per_tok']:>11.2f}")
print("\nOriya is the least-represented Indic script in every tokenizer.\n"
      "Llama-3.1 and Mistral-v3 have exactly zero Oriya tokens.")
