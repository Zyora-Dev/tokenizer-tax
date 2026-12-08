# The Indic tokenization tax

Large language models charge per token. Tokens are not a property of
language — they are a property of a vocabulary somebody chose. This
measures what that choice costs speakers of Indian languages.

**Headline: on Llama-3.1, the same sentence costs 7.65x more in Tamil than
in English, 12.16x in Odia, and 12.74x in Santali.** The cause is not the
scripts. It is that nobody spent vocabulary on them.

26 languages: every Indian language in FLORES-200, plus English.

For the full argument, including what the model actually receives and why
nobody has fixed this, see **[WRITEUP.md](WRITEUP.md)**.

## Try it on your own text

```sh
./fetch_data.py                      # once: downloads the tokenizers

./tokentax.py "your text here"
./tokentax.py --compare "The capital of France is Paris." \
                        "பிரான்சின் தலைநகரம் பாரிஸ் ஆகும்."
```

```
baseline : Latin        31 chars, 31 bytes
measured : Tamil        33 chars, 91 bytes

tokenizer      tokens  bytes/tok  vs base  $ / 1M copies
--------------------------------------------------------
GPT-4o             15       6.07    2.14x          $37.50
Llama-3.1          46       1.98    6.57x               -
Qwen2.5            37       2.46    5.29x               -
Gemma-2            18       5.06    2.57x               -
Mistral-v3         38       2.39    5.43x               -
DeepSeek-V3        19       4.79    2.71x               -
Sarvam-1            8      11.38    1.14x               -

worst: Llama-3.1 at 6.57x    best: Sarvam-1 at 1.14x
```

`--show` prints what each tokenizer actually emits, which is the part that
is hard to believe until you see it:

```
Llama-3.1  [10/10 fragments are not whole characters]
  ['�', '�', 'ి�', '�', '�', '�', '�', '�', '்�', '�']

Sarvam-1
  ['பிரான்', 'சின்', 'தலைநக', 'ரம்', 'பா', 'ரிஸ்', 'ஆகும்', '.']
```

Also takes `--file`, stdin, and `--json`.

## Method

[FLORES-200](https://github.com/facebookresearch/flores) devtest: 1012
sentences, professionally translated into every language. Line *n* of the
Hindi file is the same sentence as line *n* of the English file. So
tokens-per-sentence across files compares the cost of **identical meaning**,
with the script as the only variable.

7 tokenizers x 26 languages — every Indian language FLORES-200 carries,
including Kashmiri in **both** of its scripts. No model weights are needed
— only `tokenizer.json`, plus `o200k_base` from `tiktoken` for GPT-4o.

```sh
./run.sh        # fetch, measure, print every table
```

Everything is reproducible from a clean checkout. `fetch_data.py` verifies
that the corpora are line-aligned before anything is measured.

## What it costs

Cost ratio against English, same sentences, 1012 of them:

| Language | Script | Llama-3.1 | Qwen2.5 | Mistral-v3 | DeepSeek-V3 | Gemma-2 | GPT-4o | Sarvam-1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| English | Latin | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| Hindi | Devanagari | 2.52 | 4.42 | 4.55 | 2.79 | 1.86 | 1.57 | **1.14** |
| Marathi | Devanagari | 2.80 | 4.62 | 4.66 | 3.00 | 2.26 | 1.82 | **1.07** |
| Nepali | Devanagari | 2.58 | 4.42 | 4.44 | 2.97 | 2.13 | 1.61 | **1.54** |
| Sanskrit | Devanagari | 2.63 | 4.51 | 4.60 | 2.86 | 2.28 | 2.08 | **1.60** |
| Bhojpuri | Devanagari | 2.59 | 4.30 | 4.43 | 2.91 | 2.12 | 1.77 | **1.40** |
| Maithili | Devanagari | 2.59 | 4.39 | 4.60 | 3.12 | 2.28 | 1.76 | **1.48** |
| Awadhi | Devanagari | 2.53 | 4.30 | 4.44 | 2.90 | 2.04 | 1.71 | **1.29** |
| Magahi | Devanagari | 2.56 | 4.19 | 4.39 | 2.88 | 2.06 | 1.72 | **1.30** |
| Chhattisgarhi | Devanagari | 2.48 | 4.21 | 4.37 | 2.91 | 2.08 | 1.73 | **1.29** |
| Kashmiri | Devanagari | 2.65 | 4.37 | 4.46 | 3.20 | 2.49 | 2.23 | **1.95** |
| Bengali | Bengali | 5.76 | 5.03 | 4.90 | 2.02 | 2.69 | 1.70 | **1.28** |
| Assamese | Bengali | 6.11 | 5.39 | 5.68 | 2.69 | 3.23 | 1.99 | 2.92 |
| Manipuri | Bengali | 6.67 | 5.61 | 5.35 | 3.28 | 3.67 | 3.07 | 2.64 |
| Gujarati | Gujarati | 7.67 | 6.74 | 8.63 | 3.86 | 3.02 | 1.79 | **1.20** |
| Punjabi | Gurmukhi | 7.81 | 7.28 | 10.40 | 4.48 | 3.23 | 2.62 | **1.39** |
| Odia | Oriya | 12.16 | 9.70 | 11.97 | 5.55 | 4.99 | 4.98 | **1.46** |
| Sinhala | Sinhala | 8.63 | 6.88 | 7.40 | 4.57 | 4.08 | 2.70 | *10.94* |
| Tamil | Tamil | 7.65 | 6.11 | 5.84 | 3.07 | 2.60 | 1.98 | **1.16** |
| Telugu | Telugu | 8.29 | 6.99 | 7.18 | 3.74 | 2.87 | 1.93 | **1.15** |
| Kannada | Kannada | 8.86 | 6.92 | 6.27 | 3.69 | 3.31 | 1.97 | **1.22** |
| Malayalam | Malayalam | 8.94 | 7.23 | 10.82 | 4.42 | 3.24 | 1.96 | **1.36** |
| Urdu | Perso-Arabic | 3.07 | 3.15 | 4.30 | 2.36 | 1.93 | 1.65 | *7.39* |
| Sindhi | Perso-Arabic | 2.86 | 2.85 | 4.31 | 2.89 | 2.37 | 1.71 | *6.76* |
| Kashmiri | Perso-Arabic | 3.29 | 3.47 | 4.42 | 3.05 | 2.58 | 2.61 | *7.27* |
| Santali | Ol Chiki | **12.74** | 8.92 | 12.33 | 6.42 | 5.16 | **13.70** | *11.77* |

**Santali is the worst case anywhere in the data**: 13.70x on GPT-4o, its
single worst language, and 12.74x on Llama-3.1. Four of the seven
tokenizers contain zero Ol Chiki tokens.

**Kashmiri appears twice** because FLORES carries it in both scripts. Same
language, same meaning, only the writing system differs — see below.

Two consequences follow directly.

**Money.** APIs bill per token. At GPT-4o's $2.50/M input, a million Tamil
sentences cost $131 against $66 for the same million sentences in English.

**Context.** A 128K context window holds 128K tokens of English. On
Llama-3.1 it holds 16,739 tokens of Tamil, 14,325 of Malayalam and 10,523
of Odia. A Malayalam speaker gets 11% of the context an English speaker
gets from the same model.

## Why it happens

Count the tokens in each vocabulary that contain characters from each
script:

| Tokenizer | vocab | Devanagari | Bengali | Tamil | Telugu | Kannada | Malayalam | Gujarati | Gurmukhi | **Oriya** | Arabic |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Llama-3.1 | 128,256 | 1,012 | 6 | 3 | 0 | 0 | 1 | 0 | 0 | **0** | 3,782 |
| Mistral-v3 | 32,768 | 44 | 33 | 22 | 11 | 18 | 4 | 5 | 2 | **0** | 70 |
| Qwen2.5 | 151,665 | 67 | 44 | 28 | 14 | 25 | 32 | 16 | 10 | **7** | 3,634 |
| DeepSeek-V3 | 128,815 | 297 | 841 | 156 | 79 | 82 | 55 | 47 | 35 | **12** | 3,187 |
| Gemma-2 | 256,000 | 1,516 | 289 | 325 | 233 | 154 | 198 | 160 | 144 | **69** | 6,131 |
| GPT-4o | 198,438 | 3,963 | 2,104 | 962 | 1,296 | 1,297 | 1,657 | 1,591 | 301 | **38** | 8,043 |
| Sarvam-1 | 68,096 | 12,126 | 5,299 | 5,100 | 5,916 | 5,693 | 3,592 | 5,274 | 4,751 | **1,956** | **0** |

Coverage is a property of a *script*, not a language — ten of these
languages share Devanagari and therefore share its token count. Measured
per script, one language each, Spearman's rho between a script's token
count and its cost is **-0.99** on Mistral-v3 and DeepSeek-V3, **-0.96**
on GPT-4o and Gemma-2, **-0.92** on Sarvam-1, and **-0.87** on Qwen2.5.
Llama-3.1 is the exception at **-0.64**: it holds 3,782 Arabic-script
tokens yet still charges 3.07x for Urdu, so coverage alone does not
explain it there.

Median cost per script on Llama-3.1, sorted by how many tokens that script
received:

| Script | Tokens | Languages | Median cost |
|---|---:|---:|---:|
| Ol Chiki | 0 | 1 | 12.74x |
| Oriya | 0 | 1 | 12.16x |
| Kannada | 0 | 1 | 8.86x |
| Sinhala | 0 | 1 | 8.63x |
| Telugu | 0 | 1 | 8.29x |
| Gurmukhi | 0 | 1 | 7.81x |
| Gujarati | 0 | 1 | 7.67x |
| Malayalam | 1 | 1 | 8.94x |
| Tamil | 3 | 1 | 7.65x |
| Bengali | 6 | 3 | 6.11x |
| Devanagari | 1,012 | 10 | **2.59x** |
| Perso-Arabic | 3,782 | 3 | **3.07x** |

Ten languages ride on Devanagari's 1,012 tokens and average 2.59x. Six
scripts received nothing and average 8.95x.

The cleanest demonstration is inside Llama-3.1 alone. Hindi, Marathi and
Nepali share Devanagari, all get 1,012 tokens, all cost about 2.5x.
Gujarati, Punjabi, Telugu, Kannada and Odia get **zero** tokens and cost
7.7x to 12.2x. One tokenizer, one language family, and the dividing line is
purely which script received vocabulary.

### Kashmiri: the same language in two scripts

FLORES carries Kashmiri in both Devanagari and Perso-Arabic. Identical
meaning, identical language, identical morphology — the only variable is
the writing system:

| Tokenizer | Devanagari | Perso-Arabic | Penalty |
|---|---:|---:|---:|
| Gemma-2 | 2.49 | 2.58 | 1.03x |
| Mistral-v3 | 4.46 | 4.42 | 0.99x |
| DeepSeek-V3 | 3.20 | 3.05 | 0.95x |
| Qwen2.5 | 4.37 | 3.47 | 0.79x |
| GPT-4o | 2.23 | 2.61 | 1.17x |
| Llama-3.1 | 2.65 | 3.29 | 1.24x |
| **Sarvam-1** | **1.95** | **7.27** | **3.73x** |

For six tokenizers the script barely matters. For Sarvam-1 the same
Kashmiri sentence costs **3.73x more** written in its own traditional
script than in Devanagari. A Kashmiri speaker is charged for the alphabet
they use.

### Odia

**Llama-3.1 and Mistral-v3 contain zero Oriya tokens.** Not few — none. For
38 million speakers, every character falls back to raw UTF-8 bytes: 1.09
bytes per token, a 12.16x bill. Qwen2.5 has 7 such tokens; GPT-4o has 38.

### Urdu, and why this is not a story about the West

Sarvam-1 is an Indic-first tokenizer, and on Brahmic scripts it is
excellent: Tamil at 1.16x with a **68K** vocabulary, half of Llama's. The
tax is therefore a design choice, not a property of the scripts, and a
smaller vocabulary spent deliberately beats a larger one spent elsewhere.

But Sarvam-1 has **zero** Arabic-script tokens. Urdu — 70 million speakers
in India — lands at exactly 1.00 bytes per token and 7.39x, worse than
every Western tokenizer measured, including Mistral's 32K. Sarvam did not
remove the tax. It moved it onto the language it did not prioritise.

Vocabulary is finite and allocating it is a political act. Somebody always
pays; the only question is who.

## Caveats

- Cost ratios are tokenizer properties. They say nothing about how well a
  model understands a language.
- Sarvam-1's rho is -0.48, weaker than the rest: once coverage is adequate
  everywhere, other factors dominate. Its Assamese result (2.92x despite
  5,299 Bengali-script tokens) is the visible case — Assamese shares a
  script with Bengali but is not Bengali.
- Coverage counts tokens *containing* a character from the script, which
  over-counts mixed tokens slightly and treats shared scripts as shared.
- FLORES is translated news and wiki prose. Other domains will differ.
- Gated repositories are fetched from ungated mirrors of identical files.

## Files

| | |
|---|---|
| `fetch_data.py` | downloads tokenizers and FLORES, verifies alignment |
| `measure.py` | token counts -> `results.json` |
| `probe_cov.py` | vocabulary coverage per script -> `coverage.json` |
| `report.py` | ratio, tokens/sentence and bytes/token tables |
| `cost.py` | dollars and context loss |
| `explain.py` | coverage against cost, and the two outliers |
| `probe_odia.py` | rules out corpus shape and Unicode normalisation |
| `tokentax.py` | CLI: measure any text against every tokenizer |

## License

Code: Apache-2.0. FLORES-200 is CC-BY-SA-4.0 and is downloaded, not
redistributed here.
