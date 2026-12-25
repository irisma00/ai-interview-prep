# Tokenization and data

## Why do LLMs use subword tokens, and how does byte pair encoding work?
<!-- id: llm-tokenization | related: llm-tokenization-steps, llm-vocabulary, nlp-preprocessing, nlp-embedding-methods -->

A tokenizer splits text into units and maps each one to an integer ID. Whole words need a huge vocabulary and fail on new words. Single characters make sequences very long. Subwords sit in between: common words stay whole and rare words split into known pieces.

Byte pair encoding (BPE) learns the pieces from data:

1. Start with single characters or bytes.
2. Count all neighboring pairs in the corpus.
3. Merge the most frequent pair into a new token.
4. Repeat until the vocabulary has the size you want.

To encode new text, apply the learned merges in the same order.

What this gives:

- Rare and new words are still represented, by their pieces.
- The vocabulary stays at a fixed size, commonly tens or hundreds of thousands of tokens.
- Sequences are far shorter than with characters, so training and inference cost less.
- Pieces often match word parts such as "play" and "ed".
- One tokenizer can cover many languages.

**Example:** The corpus has "play" 5 times, "played" 4 times and "slowed" 3 times. The first merges build "pl", "pla", "play" and then "ed". Now "played" is "play" + "ed" after four merges, and a new word such as "slow" can still be written with smaller pieces.

**Mock interview:**

**Interviewer:** Why not just use words as tokens?

**Candidate:** The vocabulary would be huge and still miss new words, names and typos. With subwords, a rare word is split into known pieces, so nothing is truly unknown.

**Interviewer:** Then why not characters?

**Candidate:** The sequences get several times longer, and attention cost grows with the square of the length. The model would also have to learn spelling before meaning.

**Interviewer:** How does BPE choose the pieces?

**Candidate:** It starts from characters or bytes, counts which neighboring pair is most frequent and merges it. It repeats that until the vocabulary is full. Frequent words end up as one token.

**Interviewer:** LLMs sometimes fail to count the letters in a word. Is that related?

**Candidate:** Yes, tokenization is one cause. The model sees token IDs, not letters. If a word is one or two tokens, its spelling is not directly visible.

**Follow-ups:**

- *"Does the tokenizer matter for cost?"* Yes. Services usually charge per token, and the context limit is in tokens. A language that was rare in the tokenizer's training data is split into more pieces, so the same message costs more.
- *"Can you swap the tokenizer of a trained model?"* Not freely. Each ID is tied to a learned embedding. A few new tokens can be added, but their embeddings need training.

## Which steps does a tokenizer run on input text, and why does each one matter?
<!-- id: llm-tokenization-steps | related: llm-tokenization -->

_No answer yet._

## Which preprocessing steps matter most for LLM input data?
<!-- id: llm-data-preprocessing | related: llm-tokenization, nlp-preprocessing -->

_No answer yet._

## How is a vocabulary built and maintained for an LLM?
<!-- id: llm-vocabulary | related: llm-tokenization -->

_No answer yet._

## What needs attention when an LLM must support several languages?
<!-- id: llm-multilingual | related: llm-tokenization, llm-translation -->

_No answer yet._
