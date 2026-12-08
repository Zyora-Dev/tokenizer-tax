# The Indic tokenization tax

Large language models charge per token. Tokens are not a property of
language — they are a property of a vocabulary somebody chose. This
measures what that choice costs speakers of Indian languages.

**Headline: on Llama-3.1, the same sentence costs 7.65x more in Tamil than
in English, 8.94x in Malayalam, and 12.16x in Odia.** The cause is not the
scripts. It is that nobody spent vocabulary on them.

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

7 tokenizers x 14 languages. No model weights are needed — only
`tokenizer.json`, plus `o200k_base` from `tiktoken` for GPT-4o.

```sh
./run.sh        # fetch, measure, print every table
```

Everything is reproducible from a clean checkout. `fetch_data.py` verifies
that the corpora are line-aligned before anything is measured.

## What it costs

Cost ratio against English, same sentences, 1012 of them:

| Language | Llama-3.1 | Qwen2.5 | Mistral-v3 | DeepSeek-V3 | Gemma-2 | GPT-4o | Sarvam-1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| English | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| Hindi | 2.52 | 4.42 | 4.55 | 2.79 | 1.86 | 1.57 | **1.14** |
| Marathi | 2.80 | 4.62 | 4.66 | 3.00 | 2.26 | 1.82 | **1.07** |
| Bengali | 5.76 | 5.03 | 4.90 | 2.02 | 2.69 | 1.70 | **1.28** |
| Tamil | 7.65 | 6.11 | 5.84 | 3.07 | 2.60 | 1.98 | **1.16** |
| Gujarati | 7.67 | 6.74 | 8.63 | 3.86 | 3.02 | 1.79 | **1.20** |
| Punjabi | 7.81 | 7.28 | 10.40 | 4.48 | 3.23 | 2.62 | **1.39** |
| Telugu | 8.29 | 6.99 | 7.18 | 3.74 | 2.87 | 1.93 | **1.15** |
| Kannada | 8.86 | 6.92 | 6.27 | 3.69 | 3.31 | 1.97 | **1.22** |
| Malayalam | 8.94 | 7.23 | 10.82 | 4.42 | 3.24 | 1.96 | **1.36** |
| Odia | **12.16** | 9.70 | 11.97 | 5.55 | 4.99 | 4.98 | **1.46** |
| Urdu | 3.07 | 3.15 | 4.30 | 2.36 | 1.93 | 1.65 | *7.39* |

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

Coverage predicts cost almost completely. Spearman rho between a script's
token count and its cost ratio is **-0.88** on Llama-3.1, **-0.90** on
Gemma-2, **-0.77** on GPT-4o.

The cleanest demonstration is inside Llama-3.1 alone. Hindi, Marathi and
Nepali share Devanagari, all get 1,012 tokens, all cost about 2.5x.
Gujarati, Punjabi, Telugu, Kannada and Odia get **zero** tokens and cost
7.7x to 12.2x. One tokenizer, one language family, and the dividing line is
purely which script received vocabulary.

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
