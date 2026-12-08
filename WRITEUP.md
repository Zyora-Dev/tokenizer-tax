# The Indic tokenization tax

*A measurement of what vocabulary allocation costs speakers of Indian
languages, and evidence that the cost is a design choice rather than a
property of their scripts.*

---

## One sentence

FLORES-200 is a parallel corpus: the same 1012 sentences, professionally
translated into 200 languages. Here is its first sentence in English and in
Tamil, tokenized by Llama-3.1:

| | tokens |
|---|---:|
| `"We now have 4-month-old mice that are non-diabetic that used to be diabetic," he added.` | **22** |
| `"எங்களிடம் இப்போது 4-மாத-வயதுடைய எலி ஒன்று உள்ளது, முன்னர் அதற்கு நீரிழிவு இருந்தது" என்று அவர் மேலும் கூறினார்.` | **151** |

Same meaning. Same model. Just under seven times the tokens.

Since APIs bill per token and context windows are measured in tokens, that
multiplier is simultaneously a price, a memory limit, and a constraint on
what the model can be asked to do.

## What the model actually receives

The token count is the visible half. This is the other half — the first
fourteen tokens Llama-3.1 produces for that Tamil sentence, decoded:

```
'"', '�', '�', '�', '�', '்�', '�', '�', '�', 'ி�', '�', '�', '�', '்'
```

Those replacement characters are not a display problem. They are what the
tokenizer emitted: fragments that do not align to Tamil character
boundaries. The model is not reading damaged Tamil. It is reading
fragments of UTF-8 encoding that happen to encode Tamil.

The same sentence through Sarvam-1, a tokenizer built for Indian
languages:

```
'"', 'எ', 'ங்கள', 'ிடம்', 'இப்போது', '', '4', '-', 'மா', 'த', '-', 'வ', 'ய', 'து'
```

Words and morphemes. 33 tokens instead of 151.

## Method

Comparing token counts across languages is only meaningful if the texts
mean the same thing. FLORES-200 makes this exact: line *n* of the Hindi
file is a professional translation of line *n* of the English file. Token
counts per line therefore compare the cost of **identical meaning**, with
the script as the only variable.

Nine tokenizers — Llama-3.1, GPT-4o (`o200k_base`), Qwen2.5, Gemma-2,
Mistral-v3, DeepSeek-V3, and three generations of Sarvam (1, M, 105B) — across twenty-six languages: every
Indian language FLORES-200 carries, plus English. Kashmiri appears twice,
in Devanagari and in Perso-Arabic, which turns out to be the most
informative pair in the set. 1012 sentences each. No model weights are involved; this measures tokenizers,
not models.

Everything is reproducible: `git clone`, then `./run.sh`.

## The tax

Cost ratio against English, averaged over all 1012 sentences:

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

Two consequences follow arithmetically.

**Price.** At GPT-4o's $2.50 per million input tokens, a million Tamil
sentences cost $131 against $66 for the same million sentences in English.
The multiplier applies to every call, forever.

**Context.** A 128,000-token window holds 128,000 tokens of English. On
Llama-3.1 it holds 16,739 tokens of Tamil, 14,325 of Malayalam, and 10,523
of Odia. A Malayalam speaker gets 11% of the working memory an English
speaker gets from the same model — not a worse answer, but a smaller
question.

## Why it happens

The obvious hypotheses are wrong. The Odia corpus is not unusual in shape:
133 characters and 357 bytes per sentence, in line with Telugu and
Bengali. Unicode normalisation is not the cause either; Odia carries 11.1
combining marks per sentence, fewer than Tamil's 22.3, which is far
cheaper.

The cause is simpler. Counting how many tokens in each vocabulary contain
a character from each script:

| Tokenizer | vocab | Devanagari | Bengali | Tamil | Telugu | Kannada | Malayalam | Gujarati | Gurmukhi | **Oriya** | Arabic |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Llama-3.1 | 128,256 | 1,012 | 6 | 3 | 0 | 0 | 1 | 0 | 0 | **0** | 3,782 |
| Mistral-v3 | 32,768 | 44 | 33 | 22 | 11 | 18 | 4 | 5 | 2 | **0** | 70 |
| Qwen2.5 | 151,665 | 67 | 44 | 28 | 14 | 25 | 32 | 16 | 10 | **7** | 3,634 |
| DeepSeek-V3 | 128,815 | 297 | 841 | 156 | 79 | 82 | 55 | 47 | 35 | **12** | 3,187 |
| Gemma-2 | 256,000 | 1,516 | 289 | 325 | 233 | 154 | 198 | 160 | 144 | **69** | 6,131 |
| GPT-4o | 198,438 | 3,963 | 2,104 | 962 | 1,296 | 1,297 | 1,657 | 1,591 | 301 | **38** | 8,043 |
| Sarvam-1 | 68,096 | 12,126 | 5,299 | 5,100 | 5,916 | 5,693 | 3,592 | 5,274 | 4,751 | **1,956** | **0** |

Coverage is a property of a script, not a language: ten of these languages
share Devanagari and therefore share its token count exactly. Correlating
over languages would count that tie ten times, so the claim is tested per
script, one language each. Spearman's rho between a script's token count
and its cost is **-0.99** on Mistral-v3 and DeepSeek-V3, **-0.96** on
GPT-4o and Gemma-2, **-0.92** on Sarvam-1, **-0.87** on Qwen2.5.

Llama-3.1 is the exception at **-0.64**, and it is worth stating rather
than burying: it holds 3,782 Arabic-script tokens and still charges 3.07x
for Urdu, so for that tokenizer coverage is necessary but not sufficient.

The cleanest demonstration needs only one tokenizer and one language
family. Within Llama-3.1:

| Language | Script | Tokens for that script | Cost | Bytes/token |
|---|---|---:|---:|---:|
| Hindi | Devanagari | 1,012 | 2.52x | 4.92 |
| Nepali | Devanagari | 1,012 | 2.58x | 4.84 |
| Marathi | Devanagari | 1,012 | 2.80x | 4.68 |
| Gujarati | Gujarati | **0** | 7.67x | 1.59 |
| Punjabi | Gurmukhi | **0** | 7.81x | 1.62 |
| Telugu | Telugu | **0** | 8.29x | 1.57 |
| Kannada | Kannada | **0** | 8.86x | 1.56 |
| Odia | Oriya | **0** | 12.16x | 1.09 |

These are neighbouring languages of comparable morphological complexity.
The ones that received vocabulary cost about 2.5x. The ones that received
none cost 7.7x to 12.2x, and their bytes-per-token collapses toward 1,
which is the signature of falling back to raw UTF-8.

Note also that Devanagari's 1,012 tokens are shared across Hindi, Marathi
and Nepali, while Llama-3.1 spends 3,782 tokens on Arabic script and
100,908 on Latin — 79% of its entire vocabulary.

## Kashmiri, written twice

Everything above compares different languages, which leaves a gap: Tamil
and English differ in morphology as well as script, so some of the gap
might be linguistic rather than allocational.

FLORES closes that gap. It carries Kashmiri in both Devanagari and
Perso-Arabic — same language, same sentences, same morphology, same
speakers. Only the writing system changes.

| Tokenizer | Devanagari | Perso-Arabic | Penalty |
|---|---:|---:|---:|
| Qwen2.5 | 4.37 | 3.47 | 0.79x |
| DeepSeek-V3 | 3.20 | 3.05 | 0.95x |
| Mistral-v3 | 4.46 | 4.42 | 0.99x |
| Gemma-2 | 2.49 | 2.58 | 1.03x |
| GPT-4o | 2.23 | 2.61 | 1.17x |
| Llama-3.1 | 2.65 | 3.29 | 1.24x |
| **Sarvam-1** | **1.95** | **7.27** | **3.73x** |

For six of the seven, the script is worth at most 24% either way. For
Sarvam-1 it is worth **3.73x**: the same Kashmiri sentence costs nearly
four times as much written in the script most Kashmiri speakers actually
use.

Language held constant, cost moved by a factor of four. Whatever is being
priced, it is not the language.

## Santali

Santali is a scheduled language of India, written in Ol Chiki, a script
devised for it in the 1920s.

| Tokenizer | Ol Chiki tokens | Cost | Bytes/token |
|---|---:|---:|---:|
| GPT-4o | 0 | **13.70x** | 1.00 |
| Llama-3.1 | 0 | 12.74x | 1.07 |
| Mistral-v3 | 0 | 12.33x | 1.00 |
| Sarvam-1 | 0 | 11.77x | 1.00 |
| Qwen2.5 | 1 | 8.92x | 1.50 |
| DeepSeek-V3 | 4 | 6.42x | 2.13 |
| Gemma-2 | 44 | 5.16x | 2.65 |

13.70x is GPT-4o's worst result in the entire measurement — worse than
Odia's 4.98x, and worse than any language it handles in any other script.
Four tokenizers hold exactly zero Ol Chiki tokens and bill at 1.00 bytes
per token, which is the arithmetic floor: every byte is its own token.

## Odia

**Llama-3.1 contains zero tokens with an Oriya character. So does
Mistral-v3.** Not few: none.

For its speakers — on the order of 35 million, per census figures — every
single character is encoded as raw UTF-8
bytes — 1.09 bytes per token, the worst ratio in the entire measurement,
and a 12.16x bill on every request. Qwen2.5 has seven such tokens. GPT-4o
has thirty-eight.

Odia is not an edge case in the data. It is the clearest instance of the
general mechanism: a script that nobody allocated vocabulary to, priced
accordingly.

## Urdu, and why this is not a story about the West

Sarvam-1 is an Indic-first tokenizer, and on Brahmic scripts it is
excellent. Tamil costs 1.16x instead of Llama's 7.65x. Telugu 1.15x
instead of 8.29x. Odia 1.46x instead of 12.16x.

It does this with **68,096** tokens — half of Llama-3.1's vocabulary and a
quarter of Gemma-2's. Allocation beats size: Sarvam spends 18,066 tokens
on Latin where GPT-4o spends 136,776, and reallocates the difference.

This is the control that makes the argument hold. The tax is not caused by
Indic morphology, agglutination, or Unicode. A smaller vocabulary, spent
deliberately, brings nine Indian languages within 50% of English.

**But Sarvam-1 contains zero Arabic-script tokens.** Urdu, one of India's
scheduled languages, lands at exactly 1.00 bytes per token and
7.39x, worse than every Western tokenizer measured, including Mistral's
32K vocabulary.

An Indic-first tokenizer did not remove the tax. It moved it onto the
language it did not prioritise.

That is the honest conclusion. Vocabulary is finite, and dividing it is a
decision about who pays. The decision is usually made by frequency
counting over whatever corpus was at hand, which quietly encodes whoever
was well represented in that corpus. Somebody always pays. The only
question is who, and whether anyone chose deliberately.

## Why nobody fixes it

A tokenizer is frozen before pretraining. Every embedding weight is tied
to specific token IDs, so changing the vocabulary invalidates the model.
A tokenizer chosen in an afternoon by counting byte pairs becomes a
permanent property of a system that cost tens of millions of dollars to
train.

The principled fix is to not tokenize at all — let the model read bytes.
No vocabulary, no allocation, no tax, and every script equally
represented. This has been tried: ByT5, CANINE, Charformer, and more
recently Byte Latent Transformer.

They share one problem. Dropping to bytes multiplies sequence length by
roughly four for these scripts, and attention cost grows quadratically, so
the compute cost grows by roughly sixteen. Byte-level models are correct,
elegant, and too slow to deploy.

Which means the blocker is not a modeling problem. It is a performance
problem: how to process four times the sequence length without sixteen
times the cost. That is a question about memory layout, attention
efficiency, and kernel engineering — not about linguistics.

## Limitations

- These are tokenizer properties. They say nothing about how well any
  model understands a language.
- Coverage counts tokens *containing* a character from a script, which
  slightly over-counts mixed tokens and cannot separate languages that
  share a script.
- Sarvam-1's rho is -0.48, weaker than the others. Once coverage is
  adequate everywhere, other factors dominate. Its Assamese result (2.92x
  against Bengali's 1.28x, on the same script and the same 5,299 tokens)
  is the visible case: Assamese shares a script with Bengali but is not
  Bengali, and shared-script coverage does not transfer evenly.
- FLORES-200 is translated news and encyclopedic prose. Conversational
  text, code-mixed text and social media will differ.
- Gated tokenizer repositories were fetched from ungated mirrors of
  identical files.

## Reproducing

```sh
git clone https://github.com/Zyora-Dev/tokenizer-tax
cd tokenizer-tax
./run.sh
```

Downloads seven tokenizers and the FLORES-200 devtest set, verifies that
the corpora are line-aligned before measuring anything, and prints every
table above. No GPU required.

---

Data: [FLORES-200](https://github.com/facebookresearch/flores) (CC-BY-SA-4.0).
Code: Apache-2.0.
