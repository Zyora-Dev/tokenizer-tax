"""Does vocabulary coverage explain the tax? And what happened to Urdu?"""
import json, os
HERE=os.path.dirname(os.path.abspath(__file__))
R=json.load(open(os.path.join(HERE,"results.json")))["results"]
C=json.load(open(os.path.join(HERE,"coverage.json")))

SCRIPT={"Hindi":"Devanagari","Marathi":"Devanagari","Nepali":"Devanagari",
 "Sanskrit":"Devanagari","Bhojpuri":"Devanagari","Maithili":"Devanagari",
 "Awadhi":"Devanagari","Magahi":"Devanagari","Chhattisgarhi":"Devanagari",
 "Kashmiri (Deva)":"Devanagari","Bengali":"Bengali","Assamese":"Bengali",
 "Manipuri":"Bengali","Odia":"Oriya","Tamil":"Tamil","Telugu":"Telugu",
 "Kannada":"Kannada","Malayalam":"Malayalam","Gujarati":"Gujarati",
 "Punjabi":"Gurmukhi","Sinhala":"Sinhala","Santali":"OlChiki",
 "Urdu":"Arabic","Sindhi":"Arabic","Kashmiri (Arab)":"Arabic"}

print("COVERAGE vs TAX\n")
print("Coverage is a property of a SCRIPT, not a language: ten languages here\n"
      "share Devanagari and therefore share its token count. Correlating over\n"
      "languages double-counts those ties, so the structural claim is tested\n"
      "per script, one language each.\n")

def spearman(xs, ys):
    n=len(xs)
    rx=sorted(range(n),key=lambda i:xs[i]); ry=sorted(range(n),key=lambda i:ys[i])
    rkx=[0]*n; rky=[0]*n
    for r,i in enumerate(rx): rkx[i]=r
    for r,i in enumerate(ry): rky[i]=r
    d2=sum((rkx[i]-rky[i])**2 for i in range(n))
    return 1-6*d2/(n*(n*n-1))

print(f"{'Tokenizer':<13}{'scripts':>9}{'rho (per script)':>19}{'rho (per language)':>21}")
print("-"*62)
for t in R:
    first={}
    for L,sc in SCRIPT.items():
        if sc not in first: first[sc]=(C[t]["counts"][sc], R[t]["langs"][L]["ratio"])
    rho_s=spearman([v[0] for v in first.values()],[v[1] for v in first.values()])
    xs=[C[t]["counts"][s] for s in SCRIPT.values()]
    ys=[R[t]["langs"][L]["ratio"] for L in SCRIPT]
    print(f"{t:<13}{len(first):>9}{rho_s:>+19.2f}{spearman(xs,ys):>+21.2f}")

print("\n\nMEDIAN COST PER SCRIPT  (Llama-3.1, sorted by coverage)")
import statistics as _st
by={}
for L,sc in SCRIPT.items(): by.setdefault(sc,[]).append(R["Llama-3.1"]["langs"][L]["ratio"])
print(f"  {'Script':<13}{'tokens':>8}{'languages':>11}{'median cost':>13}")
print("  "+"-"*43)
for sc in sorted(by,key=lambda x:C["Llama-3.1"]["counts"][x]):
    print(f"  {sc:<13}{C['Llama-3.1']['counts'][sc]:>8,}{len(by[sc]):>11}"
          f"{_st.median(by[sc]):>12.2f}x")

print("\n\nSAME LANGUAGE, TWO SCRIPTS  (Kashmiri)")
print("Identical meaning, identical language. Only the script differs.\n")
print(f"  {'Tokenizer':<13}{'Devanagari':>12}{'Perso-Arabic':>14}{'penalty':>10}")
print("  "+"-"*47)
for t in R:
    d=R[t]["langs"]["Kashmiri (Deva)"]["ratio"]; a=R[t]["langs"]["Kashmiri (Arab)"]["ratio"]
    print(f"  {t:<13}{d:>12.2f}{a:>14.2f}{a/d:>9.2f}x")

print("\nTHE URDU INVERSION")
print("Sarvam-1 has 0 Arabic-script tokens. Urdu therefore has no vocabulary\n"
      "at all and falls to raw bytes.\n")
print(f"{'Tokenizer':<13}{'Arabic tokens':>15}{'Urdu ratio':>12}{'Urdu bytes/tok':>16}")
print("-"*56)
for t in R:
    print(f"{t:<13}{C[t]['counts']['Arabic']:>15,}{R[t]['langs']['Urdu']['ratio']:>12.2f}"
          f"{R[t]['langs']['Urdu']['bytes_per_tok']:>16.2f}")

print("\n\nSARVAM ACROSS GENERATIONS")
print("Three tokenizers, two years apart. Coverage added shows up directly.\n")
GEN=["Sarvam-1","Sarvam-M","Sarvam-105B"]
print(f"  {'Script':<13}" + "".join(f"{g:>13}" for g in GEN))
print("  "+"-"*52)
for sc in ["Devanagari","Oriya","Arabic","OlChiki","Sinhala"]:
    print(f"  {sc:<13}" + "".join(f"{C[g]['counts'][sc]:>13,}" for g in GEN))
print()
print(f"  {'Language':<13}" + "".join(f"{g:>13}" for g in GEN))
print("  "+"-"*52)
for L in ["Hindi","Odia","Urdu","Santali","Sinhala"]:
    print(f"  {L:<13}" + "".join(f"{R[g]['langs'][L]['ratio']:>12.2f}x" for g in GEN))
print("\n  Arabic 0 -> 8,300 tokens: Urdu 7.39x -> 1.52x")
print("  Ol Chiki 0 -> 1,391 tokens: Santali 11.77x -> 1.81x")
print("  Sinhala 0 -> 0 tokens: 10.94x -> 12.64x, now their worst language")

print("\n\nTHE ODIA FINDING")
print(f"{'Tokenizer':<13}{'Oriya tokens':>14}{'Odia ratio':>12}{'bytes/tok':>11}")
print("-"*50)
for t in R:
    print(f"{t:<13}{C[t]['counts']['Oriya']:>14,}{R[t]['langs']['Odia']['ratio']:>12.2f}"
          f"{R[t]['langs']['Odia']['bytes_per_tok']:>11.2f}")
print("\nOriya is the least-represented Indic script in every tokenizer.\n"
      "Llama-3.1 and Mistral-v3 have exactly zero Oriya tokens.")
