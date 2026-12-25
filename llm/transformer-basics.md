# Transformer basics

## What is a large language model, and how does it work?
<!-- id: llm-what-is | related: llm-transformer, llm-tokenization, llm-pretraining-finetuning, llm-text-generation -->

A large language model (LLM) is a neural network, almost always a transformer, trained on a very large amount of text to predict the next token. "Large" refers to the number of parameters, which runs from billions up. To answer a prompt, it does four things:

1. Split the text into tokens and map each one to a vector.
2. Pass the vectors through many layers of attention and feed-forward blocks.
3. Turn the last vector into a probability for every token in the vocabulary.
4. Pick a token, append it to the text and repeat until a stop token.

Next-token prediction looks simple, but doing it well on varied text forces the model to pick up grammar, facts and some reasoning patterns. Most chat models then get extra training to follow instructions.

**Example:** For "The capital of France is", the model gives " Paris" a high probability. The same loop writes a whole essay, one token at a time.

**Mock interview:**

**Interviewer:** Explain a large language model to someone who has never built one.

**Candidate:** It is a program that has read a huge amount of text and learned to guess the next piece of a word. You give it a beginning, it guesses the next piece, adds it and guesses again. That is how it writes a full answer.

**Interviewer:** If it only guesses the next word, why can it answer questions?

**Candidate:** To guess well, it has to pick up what the text is about. Finishing "the capital of France is" needs the fact, not just grammar. A second training stage on instructions then teaches it to answer instead of only continuing the text.

**Interviewer:** Why does it make things up?

**Candidate:** It is trained to give likely text, not checked facts. When it has not learned something well, a plausible wrong answer can still be the most likely text. Giving it sources helps, and so does letting it say it does not know.

**Interviewer:** Is the same prompt always answered the same way?

**Candidate:** Usually not, because the next token is sampled. With greedy decoding it is nearly fixed. Small numeric differences on the hardware can still change it.

## What is a transformer?
<!-- id: llm-transformer | related: llm-attention, llm-positional-encoding, llm-encoder-decoder, llm-parallelization, ml-lstm-vs-transformer -->

A transformer is a neural network for sequences that is built around attention. In each layer, every token collects information from the other tokens it may see, and a learned score decides how much it takes from each. Distance does not matter: the first and the last token are linked directly. All positions are computed together during training, which suits GPUs. A recurrent network has to go through the text step by step.

It is a stack of identical blocks. Each block has two parts:

- **Multi-head attention** mixes information between tokens.
- **A feed-forward network** transforms each token on its own.

Each part has a residual connection, which adds the input back to the output, and layer normalization, which keeps values in a stable range. Position information is added, since attention alone ignores order.

| Type | What a token sees | Suits | Example |
| --- | --- | --- | --- |
| Encoder only | Both sides | Classification, search, tagging | BERT |
| Decoder only | The left side | Text generation | GPT |
| Encoder-decoder | Encoder sees all, decoder sees the left side plus the encoder output | Translation, summarization | T5 |

**Example:** "Batter" is a cake mix in "she poured the batter into a pan" and a player in "the batter missed the ball". In an encoder, attention lets "batter" take in "poured" and "pan" in the first sentence and "ball" in the second. After a few layers, the two vectors for "batter" differ.

**Mock interview:**

**Interviewer:** Describe a transformer without using any formulas.

**Candidate:** Picture a group working on a text, one person per word. In each round, everyone looks at the others' notes, decides whose are useful, and updates their own. After many rounds, each note describes the word in its context. The rounds are the layers, and looking at notes is attention.

**Interviewer:** What did it improve over an RNN?

**Candidate:** An RNN passes one note down the line. Details from the start fade on the way, and nobody can begin before the previous person is done. In a transformer, everybody can read every note directly, and all of them work at the same time during training.

**Interviewer:** In your picture, does anyone know who sits where?

**Candidate:** Not by default. Without extra help, "dog bites man" and "man bites dog" would look the same. So position is built in. The original model adds a position vector to each token embedding. Many newer models rotate the queries and keys by an angle that depends on position.

**Interviewer:** And what does this cost?

**Candidate:** Everyone reads everyone, so the work in attention is quadratic in the length. A text of 1,000 tokens has a million pairs, and one of 2,000 tokens has four million. Long inputs get expensive in time, and storing keys and values during generation takes memory.

**Follow-ups:**

- *"What does the feed-forward part do?"* Attention moves information between tokens. The feed-forward network then processes each token separately, with a non-linear function. It also holds a large share of the parameters.
- *"What are the encoder-only and decoder-only types trained on?"* BERT fills in hidden words and may look at the text before and after the gap. GPT continues a text, so later words are hidden from it during training.

## What do the encoder and the decoder do?
<!-- id: llm-encoder-decoder | related: llm-transformer, llm-attention, llm-bert -->

The encoder turns the input into a set of vectors, one per token, that describe it in context. The decoder produces the output one token at a time, using the tokens written so far and the encoder's vectors. This design suits tasks where one sequence becomes another of a different length, such as translation.

An encoder block has self-attention and a feed-forward network. A decoder block has three parts: masked self-attention, which hides later tokens, cross-attention, which looks at the encoder output, and a feed-forward network. In cross-attention, the queries come from the decoder and the keys and values from the encoder.

**Example:** To translate "the red car" into French, the encoder processes all three words. While writing "rouge", the decoder's cross-attention looks mostly at "red", although the word order differs.

**Follow-ups:**

- *"Does an encoder-decoder have to be a transformer?"* No. Earlier versions used RNNs and passed one fixed vector between the two parts. That vector was a bottleneck for long inputs, and attention was introduced to remove it.
- *"Why do most LLMs use only a decoder?"* One stack and one objective, next-token prediction, cover almost any task, since the input can be put in the prompt. It is also simple to scale.
- *"Is the GPT family built from encoders?"* No. It uses decoder blocks without cross-attention.

## How does attention work in a transformer?
<!-- id: llm-attention | related: llm-transformer, llm-positional-encoding, llm-context, llm-parallelization -->

Each token produces three vectors through learned weights: a query (what it looks for), a key (what it offers) and a value (what it passes on). The dot product of a query with every key gives scores. A softmax turns the scores into weights that sum to 1. The output is the weighted sum of the values.

```math
\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^{\top}}{\sqrt{d_k}}\right)V
```

- **Scaling:** dividing by $\sqrt{d_k}$ keeps the scores moderate. Without it, large scores make the softmax nearly one-hot and the gradients tiny.
- **Multi-head:** several attention operations run side by side in smaller dimensions, so each can learn a different relation. Their outputs are joined and passed through one more linear layer.
- **Causal mask:** in a decoder, scores for later tokens are set to minus infinity, so a token cannot see the future.

```python
import numpy as np

def attention(Q, K, V, causal=False):
    scores = Q @ K.T / np.sqrt(K.shape[-1])
    if causal:
        later = np.triu(np.ones(scores.shape, dtype=bool), k=1)
        scores = np.where(later, -np.inf, scores)
    weights = np.exp(scores - scores.max(axis=-1, keepdims=True))
    weights /= weights.sum(axis=-1, keepdims=True)
    return weights @ V, weights
```

**Example:** Scaled scores of 2, 1 and 0 become weights 0.67, 0.24 and 0.09. The output is 0.67 of the first value vector, 0.24 of the second and 0.09 of the third.

**Mock interview:**

**Interviewer:** Walk me through self-attention.

**Candidate:** Each token makes a query, a key and a value. I compare one token's query with every key by dot product, scale the scores and apply a softmax. That gives weights that sum to 1. The token's new vector is the weighted sum of all the values.

**Interviewer:** Why divide by the square root of $d_k$?

**Candidate:** If the entries have variance 1, a dot product over $d_k$ dimensions has variance $d_k$. For 64 dimensions the scores have a standard deviation of 8. The softmax would then put almost all weight on one token and the gradients would vanish. Dividing by 8 brings the spread back to 1.

**Interviewer:** Why several heads?

**Candidate:** One set of weights must average over everything a token needs. With several heads, one can follow the subject of a verb while another follows nearby words. With 512 dimensions and 8 heads, each head works in 64, so the total cost stays about the same as one full-size head.

**Interviewer:** What changes in a decoder?

**Candidate:** The causal mask. I set the scores of later tokens to minus infinity before the softmax, so their weights are 0. Otherwise the model would see the answer during training.

**Follow-ups:**

- *"Do attention weights explain the model's decision?"* Only in part. They show where information was read in one layer and head. The final output mixes many layers, heads and residual paths.

## What are positional encodings, and why are they needed?
<!-- id: llm-positional-encoding | related: llm-attention, llm-transformer, llm-context -->

Attention treats its input as a set. Without position information, "dog bites man" and "man bites dog" would give each word the same output. Positional encodings tell the model where each token is.

| Method | How it works | Used in |
| --- | --- | --- |
| Sinusoidal | Fixed sine and cosine values, added to the embeddings | The original transformer |
| Learned absolute | One trained vector per position, added to the embeddings | BERT, GPT-2 |
| Rotary (RoPE) | Rotate queries and keys by an angle set by the position | Llama and many recent models |
| ALiBi | Subtract a penalty from the score that grows with distance | BLOOM, MPT |

The sinusoidal version uses a different wavelength for each pair of dimensions:

```math
PE_{(p,\,2i)} = \sin\left(\frac{p}{10000^{2i/d}}\right), \qquad PE_{(p,\,2i+1)} = \cos\left(\frac{p}{10000^{2i/d}}\right)
```

**Example:** With d = 4, position 0 is (0, 1, 0, 1) and position 1 is (0.841, 0.540, 0.010, 1.000). The first pair changes quickly with position and the second pair slowly, like the second and minute hands of a clock.

**Mock interview:**

**Interviewer:** Why does a transformer need positional encodings?

**Candidate:** Attention compares contents only. If I shuffle the tokens, each one gets the same output as before. So "dog bites man" and "man bites dog" would look the same. The position signal breaks that.

**Interviewer:** Why not add the position number itself, 1, 2, 3?

**Candidate:** The numbers grow without limit and would swamp the embedding. Sine and cosine values stay between -1 and 1, and the wavelengths cover both short and long distances.

**Interviewer:** What does rotary encoding do better?

**Candidate:** It rotates queries and keys, so their dot product depends on the distance between tokens and not on absolute positions. Distance is often what matters in language. It adds no parameters either.

**Interviewer:** Can I run a model on text longer than it was trained on?

**Candidate:** With learned absolute positions, no: there is no vector for position 513 if training stopped at 512. With rotary it runs, but quality usually drops. People rescale the positions and fine-tune briefly on long text to fix that.

**Follow-ups:**

- *"Does a causal mask not already give some order?"* Some, because each token sees a different number of earlier tokens. The order among those tokens is still not marked directly, so models normally add a position signal.

## How do LLMs connect information that is far apart in a text?
<!-- id: llm-context | related: llm-attention, llm-positional-encoding, nlp-markov-assumption, ml-lstm -->

Attention links any two tokens in the window directly, however far apart they are. Stacked layers then combine these links into more complex ones. The limit is the context window: the model cannot see anything outside it, and it has no memory between calls unless the text is sent again.

Longer windows cost more. Full attention over n tokens needs on the order of n² scores, and during generation the model stores keys and values for every past token (the KV cache). Common ways to cope:

- Faster exact attention, such as FlashAttention, which avoids storing the full score matrix.
- Sparse or sliding-window attention, where each token sees only part of the text.
- Sharing keys and values between heads, which shrinks the cache.
- Retrieval or summaries, so that only the useful text goes into the prompt.

**Example:** 1,000 tokens need 1 million scores per head and layer. 2,000 tokens need 4 million. A causal mask uses about half of them, but the growth is the same.

**Follow-ups:**

- *"Does a long window mean the model uses all of it well?"* No. Studies found that models can miss facts placed in the middle of a long prompt. Put key material near the start or the end, and test it on your task.
- *"What does the KV cache save?"* Without it, each new token would recompute the keys and values of all earlier tokens. With it, only the new token is computed. The price is memory that grows with the length.
- *"How does a chatbot remember earlier turns?"* The application sends them again in each request, or sends a summary.

## Why do transformers parallelize better than RNNs?
<!-- id: llm-parallelization | related: llm-transformer, llm-attention, ml-lstm-vs-transformer, llm-multi-gpu -->

An RNN needs the state of step t - 1 before it can compute step t, so a sequence of length n takes n steps in order. A transformer layer computes all positions at the same time, with a few large matrix multiplications, which is what GPUs do best. Heads and batch items also run in parallel. The layers themselves still run one after the other.

During training, the true next tokens are known, so with a causal mask one pass gives the loss at every position. Generation is different: each new token depends on the one before, so it stays sequential.

**Example:** For a 512-token text, an RNN layer needs 512 dependent steps. A transformer layer needs one pass over a 512 × 512 score matrix.

**Follow-ups:**

- *"So is a transformer always cheaper?"* No. It does more total work on long texts, because attention grows with n². It finishes sooner because the work runs in parallel.
- *"How do you batch texts of different lengths?"* Pad them to the same length and mask the padding, or group texts of similar length to waste less.
- *"How can generation be made faster?"* Use the KV cache, batch many requests, or use speculative decoding: a small model drafts several tokens and the large one checks them in one pass.

## How do LLMs differ from traditional statistical language models?
<!-- id: llm-vs-statistical-lm | related: nlp-ngram, nlp-markov-assumption, llm-what-is, nlp-perplexity -->

Both assign probabilities to text. A statistical model such as an n-gram counts short word sequences. An LLM learns a function with a neural network, so it can generalize to sequences it never saw.

| | N-gram model | LLM |
| --- | --- | --- |
| Context | A few words | Thousands of tokens or more |
| Word meaning | Each word is a separate symbol | Similar words get similar vectors |
| Unseen sequences | Needs smoothing | Handled by generalization |
| Input units | Usually whole words | Subword tokens |
| Tasks | Scores or completes text | Many tasks through a prompt |
| Cost | Cheap, runs on a CPU | Expensive to train and run |
| Inspection | Counts can be read | Hard to explain |

**Example:** The corpus contains "feed the cat" but never "feed the kitten". An unsmoothed trigram model gives "kitten" probability 0 after "feed the". A neural model gives it a fair probability, because "cat" and "kitten" have similar vectors.

**Follow-ups:**

- *"When would you still choose the n-gram model?"* When it must be tiny, fast and predictable, such as keyboard suggestions on a weak device.
- *"Is an LLM not statistical too?"* It is. It also learns a probability distribution from data. The difference is in how the distribution is represented.

## Where does the transformer architecture reach its limits in LLMs?
<!-- id: llm-transformer-limits | related: llm-transformer, llm-context -->

_No answer yet._

## What does the flow of attention across heads and layers tell us?
<!-- id: llm-attention-flow | related: llm-attention -->

_No answer yet._

## How could capsule networks be combined with LLMs?
<!-- id: llm-capsule-networks | related: llm-transformer -->

_No answer yet._
