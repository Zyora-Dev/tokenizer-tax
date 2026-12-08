import json, os
HERE=os.path.dirname(os.path.abspath(__file__))
d=json.load(open(os.path.join(HERE,"results.json"))); R=d["results"]
LANGS=["English","Hindi","Bengali","Marathi","Telugu","Tamil","Kannada","Malayalam",
       "Gujarati","Punjabi","Odia","Urdu","Assamese","Nepali"]
SPEAKERS={"Hindi":610,"Bengali":280,"Marathi":99,"Telugu":96,"Tamil":87,"Urdu":70,
 "Gujarati":62,"Kannada":59,"Odia":38,"Malayalam":37,"Punjabi":36,"Assamese":15,"Nepali":32,"English":0}

print("WHAT IT COSTS A REAL USER")
print("GPT-4o input $2.50/M tok. 128K context window. USD 1 = INR 85.\n")
print(f"{'Language':<11}{'ratio':>7}{'cost/1M sent':>14}{'extra vs Eng':>14}{'eff. context':>14}{'ctx lost':>10}")
print("-"*70)
g=R["GPT-4o"]["langs"]
for L in LANGS:
    r=g[L]["ratio"]; tps=g[L]["tok_per_sent"]
    cost=tps*1_000_000/1_000_000*2.50
    extra=cost-(g["English"]["tok_per_sent"]*2.50)
    eff=128000/r
    lost="" if L=="English" else f"{(1-1/r)*100:.0f}%"
    print(f"{L:<11}{r:>7.2f}{'$'+format(cost,',.0f'):>14}{('$'+format(extra,',.0f')) if L!='English' else '-':>14}{eff:>12,.0f}t{lost:>10}")

print("\n\nWORST-CASE (Llama-3.1, the most widely used open tokenizer)")
print(f"{'Language':<11}{'ratio':>7}{'tok/sent':>10}{'eff.ctx of 128K':>18}{'speakers (M)':>14}")
print("-"*62)
l=R["Llama-3.1"]["langs"]
tot=0
for L in LANGS:
    r=l[L]["ratio"]; sp=SPEAKERS[L]
    if L!="English": tot+=sp
    print(f"{L:<11}{r:>7.2f}{l[L]['tok_per_sent']:>10.0f}{128000/r:>16,.0f}t{sp:>14}")
print(f"\nTotal speakers of affected languages: ~{tot} million")

print("\n\nTHE SARVAM CONTROL  (Indic-first tokenizer, 68K vocab)")
print("Proves the tax is a design choice, not a property of the scripts.\n")
print(f"{'Language':<11}{'Llama-3.1':>11}{'GPT-4o':>9}{'Sarvam-1':>10}{'Sarvam vs Llama':>18}")
print("-"*59)
s=R["Sarvam-1"]["langs"]
for L in LANGS:
    if L in ("English","Urdu","Assamese","Nepali"): continue
    print(f"{L:<11}{l[L]['ratio']:>11.2f}{g[L]['ratio']:>9.2f}{s[L]['ratio']:>10.2f}{l[L]['ratio']/s[L]['ratio']:>16.1f}x")
