# Tokenization & Language Modeling From Scratch

## Overview

This project implements a Byte Pair Encoding (BPE) tokenizer and trigram language model 
from scratch, trained on Alice's Adventures in Wonderland to generate new text. I built it 
to understand the statistical foundations of modern language models — specifically how 
meaningful text can emerge from frequency counting alone, without any explicit knowledge of 
English grammar or syntax. This is foundational work toward my longer-term interest in 
building and understanding large language models.

## Background

Tokenization is the process of taking a corpus and breaking it down into manageable units 
that a model can work with. BPE (Byte Pair Encoding) starts by splitting text into individual 
characters, then iteratively merges the most frequent adjacent pairs, building a vocabulary 
of meaningful subword chunks purely from frequency, with no linguistic knowledge required. 
BPE tokenization is the same approach used by modern large language models including GPT and 
Claude. Uderstanding it from scratch gives direct insight into how production LLMs process 
text.

An n-gram is a statistical grouping of elements used in NLP to predict what comes next while 
generating text. The N is the amount of tokens used as context — an n-gram model looks at the 
previous N-1 tokens to estimate the likelihood of the Nth token. By combining BPE and n-gram 
modeling, we can use the right context from our corpus to generate text with the highest 
statistical value, without the program understanding any syntax or semantics.

Choosing a trigram (n=3) for this project became evident as the most efficient n-gram model, 
it allowed for the most coherent text. Testing showed that unigram and bigram models did not 
have enough context to effectively generate text, which is also confirmed by the perplexity 
scores I computed. The trigram achieved the lowest perplexity, and also generated the most 
human-like text using the vocabulary rules learned from BPE.

## Design Decisions

- **Characters vs bytes:** Chose character-level tokenization for simplicity. Bytes are more 
authentic to production tokenizers (full Unicode coverage with a fixed 256-token base 
vocabulary) but add complexity irrelevant to learning the core BPE algorithm.

- **300 merge rules:** Chosen as a practical balance for this corpus size: This was enough to absorb 
high-frequency words like "Alice" and "the" into single tokens, while leaving rarer words as 
interpretable subword fragments. This is why some of the generated words are split up.

- **Trigram (n=3):** Testing showed unigram and bigram models did not have enough context to 
effectively generate text, confirmed by perplexity scores. Trigram achieved the lowest 
perplexity (295.59) and generated the most human-like output. Bigram output notably degraded 
into repetitive loops ("of of of of of") — a classic failure mode of insufficient context.

- **Laplace smoothing:** Applied to prevent zero probabilities for unseen token continuations, 
which would crash log probability calculations during perplexity measurement. Formula: 
`(count + 1) / (total_count + V)` — adds 1 to every count and compensates in the denominator 
by adding V (vocabulary size).

- **Weighted random sampling:** Allows the model to randomly choose a next token according to 
its probability distribution, rather than always selecting the most likely token. Always 
choosing the highest probability produces boring, repetitive output — weighted sampling 
introduces variety while still being guided by learned patterns.

## Results

The trigram model achieved a perplexity of **295.59** on the held-out test set (10% of 
corpus), compared to **359.93** for the bigram model — confirming that additional context 
improves prediction on this corpus size. Both scores are well below the vocabulary size of 
~1,500 tokens, indicating the model learned meaningful patterns beyond random guessing.

Notable observations from the trained vocabulary:
- "Alice" → single token after 300 merges — the most frequent word in the corpus fully absorbed
- "Chilling" → `['C', 'h', 'ill', 'ing']` — partial merge on an unseen word, with real 
morphological boundaries (`'ill'` and `'ing'`) discovered purely from frequency
- `('Wh', 'ite')` always followed by `'Rabbit'` — the model correctly captured "the White 
Rabbit" as a dominant pattern in the text
- Generated text starts coherent near the seed context and degrades as the model ventures into 
unseen contexts — expected n-gram behavior, not a bug

**Trigram generated text** (seed: "Alice was", length: 40):
> Alice was not e v en if my head 's f re e a ," said Alice. "I ' ve be en ch an ge s and 
d re a s m all for a pp le s

**Bigram generated text** (seed: "Alice was", length: 40):
> Alice was was with ? i N - of of of of of of of of of of of of of of of of of of of of of

## What Broke & What I Learned

**`get_pair_count` structural bug:** Initially looped over the corpus treating it as a flat 
list, pairing whole words together instead of characters within each word. Fixed by adding a 
proper outer loop over words and an inner loop over character positions within each word.

**`merge_pair` bounds check:** Compared `word[i+1]` (a character string) to `len(word)` 
(an integer) — a type mismatch that would crash on the last position. Fix: compare `i+1` to 
`len(word)` instead.

**`max(pair_counts, key=pair_counts.get)` confusion:** Misunderstood `key=` as taking a 
separate list to compare against, rather than a function called per-item. Resolved by testing 
`max(words, key=len)` as a simpler analog — seeing it work on string lengths made the pattern 
click.

**`encode` vs `repeat_merge` conflation:** Tried to reuse `repeat_merge` inside `encode`, 
but they serve fundamentally different purposes — `repeat_merge` discovers rules by counting 
frequency, `encode` replays a fixed ordered list of rules. Different jobs, similar loop 
structure.

**`decode` with spaces broke round-trip correctness:** Changed `"".join()` to `" ".join()` 
inside `decode` for readability, which caused `decode(encode("dreams"))` to return `"d re am s"` 
instead of `"dreams"`. Lesson: separate display formatting from data correctness.

**List comprehension vs for loop in `encode`:** Used a list comprehension to apply merge 
rules, not realizing comprehensions don't carry state between iterations. Fixed by switching 
to a regular for loop with reassignment: `word_chars = merge_pair(word_chars, rule)`.

## Limitations & Next Steps

- **Small corpus:** Training on Alice's Adventures in Wonderland (~76K characters) limits 
vocabulary coverage. Words like "chill" never appear in the corpus and cannot be fully merged 
into a single token.

- **Capital vs lowercase treated separately:** "C" and "c" are distinct tokens by design — 
a deliberate simplification that a production tokenizer would handle differently.

- **Higher n-gram requires more data:** A 4-gram or 5-gram model would improve coherence but 
requires exponentially more training data. With only 12,000 training words, trigram is the 
practical limit.

- **No long-range dependencies:** N-gram models cannot connect a sentence's beginning to its 
end — context is always limited to the previous n-1 tokens. A neural language model (RNN or 
transformer) would replace frequency counting with learned representations, dramatically 
improving coherence.

- **Production BPE uses bytes, not characters:** Full Unicode coverage with a fixed 256-token 
base vocabulary — this implementation uses characters for simplicity and clarity.

## How to Run

```bash
git clone https://github.com/oangel9/bpe-tokenizer
cd bpe-tokenizer
python3 tokenizer.py
```

No external dependencies beyond Python's standard library and `numpy`.
