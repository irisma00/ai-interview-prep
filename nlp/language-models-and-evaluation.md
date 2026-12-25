# Language models, summarization and evaluation

## What is an n-gram language model?
<!-- id: nlp-ngram | related: nlp-markov-assumption, nlp-perplexity, llm-vs-statistical-lm -->

An n-gram is a run of n tokens. An n-gram language model predicts the next word from the n - 1 words before it, using counts from a corpus.

```math
P(w_i \mid w_{i-1}) = \frac{\text{count}(w_{i-1}, w_i)}{\text{count}(w_{i-1})}
```

That is the bigram case, n = 2.

**Example:** Take three sentences: "the cat sat", "the cat ran" and "the dog sat". "The" appears 3 times and "the cat" twice, so P(cat | the) = 2/3. P(sat | cat) = 1/2.

**Follow-ups:**

- *"What if a pair never appeared in training?"* Its probability is 0, which makes the whole sentence 0. Smoothing moves some probability to unseen pairs. Add-one is the simplest method and Kneser-Ney is much better.
- *"Why not use a large n?"* The number of possible n-grams explodes and most never appear in the data. Backoff and interpolation fall back on shorter n-grams.
- *"Are they still used?"* Yes, where speed and size matter: autocomplete, spelling correction and as features.

## What does the Markov assumption mean for a bigram model?
<!-- id: nlp-markov-assumption | related: nlp-ngram, llm-context -->

The Markov assumption says the next word depends only on a short recent history. In a bigram model that history is one word. The chain rule needs the full history for every word, which cannot be counted. The assumption replaces it with a product of simple pairs:

```math
P(w_1, \dots, w_n) \approx \prod_{i=1}^{n} P(w_i \mid w_{i-1})
```

Here the first word follows a start symbol. The gain is a small, countable model. The cost is that all longer context is lost.

**Example:** In "The keys to the cabinet are", the verb must agree with "keys". A bigram model sees only "cabinet" and prefers "is".

**Follow-ups:**

- *"Does a trigram fix it?"* Only partly. It sees two words back, and the link here is longer than that.
- *"Do LLMs make a Markov assumption?"* Formally, a model with a fixed context window does, but the window is thousands of tokens instead of one.

## What is perplexity?
<!-- id: nlp-perplexity | related: nlp-ngram, nlp-evaluation, llm-evaluation, ml-loss-functions -->

Perplexity measures how well a language model predicts text it has not seen. It is the exponential of the average negative log probability per token. Lower is better. Read it as the number of equally likely choices the model is torn between at each step.

```math
\text{PPL} = \exp\left(-\frac{1}{N}\sum_{i=1}^{N} \ln P(w_i \mid w_{<i})\right)
```

**Example:** A model gives the four tokens of a text the probabilities 0.5, 0.25, 0.125 and 0.25. Their product is 1/256, so the perplexity is 256^(1/4) = 4. The model was as unsure as if it chose among 4 equal options each time.

**Mock interview:**

**Interviewer:** What does it mean if a language model has a perplexity of 20?

**Candidate:** On average, the model is as unsure about the next token as if it had to pick among 20 equally likely ones. Lower is better, and 1 would be perfect prediction.

**Interviewer:** How does it relate to the training loss?

**Candidate:** It is the exponential of the cross-entropy loss per token. With natural logs, a loss of 3 is a perplexity of about 20. So they rank models the same way.

**Interviewer:** Model A has 20 and model B has 30. Is A better?

**Candidate:** Only if both were scored on the same text with the same tokenizer. If B uses longer tokens, each token is harder to guess and its perplexity rises, even if it models the text equally well. To compare them, I would normalize per word or per character.

**Interviewer:** Same tokenizer, same text. Is A the better chatbot now?

**Candidate:** Not necessarily. Perplexity measures prediction. It does not measure whether answers are true, helpful or safe. For that I would evaluate the actual task.

**Follow-ups:**

- *"What could make a perplexity score too good?"* Test text that was in the training data. The model remembers it, and the perplexity drops for the wrong reason.

## Which approaches to text summarization are there?
<!-- id: nlp-summarization | related: nlp-evaluation, nlp-lsi, llm-ir-summarization -->

- **Extractive:** choose the most important sentences and copy them. Sentences are scored by word frequency, by TF-IDF, by a graph method such as TextRank, by topics from LSA or LDA, or by a trained model. It stays true to the source but can read badly.
- **Abstractive:** write new sentences with a sequence-to-sequence model or an LLM. It reads well and can compress more, but it can state things the source does not say.

A mix is common for long texts: extract the key passages, then rewrite them.

**Example:** Source: "The update was planned for May. Testing found a security bug. The team moved the release to June." An extractive summary copies the last sentence. An abstractive one writes: "A security bug delayed the update from May to June."

**Follow-ups:**

- *"How do you summarize a text longer than the model's limit?"* Summarize the chunks and then summarize the summaries, or keep a running summary and update it chunk by chunk.
- *"What simple baseline do you use for news?"* The first few sentences. News articles put the main facts first, so this is hard to beat.
- *"How do you check for invented facts?"* Compare each claim in the summary with the source, by hand on a sample or with an entailment model.

## Which metrics fit which NLP task?
<!-- id: nlp-evaluation | related: nlp-perplexity, llm-evaluation, ml-precision-recall, ml-roc-auc -->

Start from what the output is used for, then choose a score that matches.

| Output | Common scores | What they miss |
| --- | --- | --- |
| A label | Precision, recall, F1 per class | Which mistakes cost the most |
| A ranked list | Precision@k, recall@k, MRR, NDCG | Relevant items nobody labeled |
| Free text | ROUGE, BLEU, ratings by people | Overlap scores do not see meaning or false claims |
| Next-token probabilities | Perplexity | Whether the text is useful or true |

Always score on data the model has not seen, and look through a sample of the mistakes. A single number does not say what to fix.

**Example:** A help center search is tested with two queries. Each has two relevant articles, and the search shows four results.

| Query | Relevant results at | Precision@4 | Recall@4 | Reciprocal rank |
| --- | --- | --- | --- | --- |
| "reset password" | 3 | 0.25 | 0.5 | 1/3 |
| "change plan" | 1 and 4 | 0.5 | 1.0 | 1 |

Mean reciprocal rank (MRR) is the average of the last column: (1/3 + 1) / 2 = 0.67.

**Mock interview:**

**Interviewer:** Your model turns meeting transcripts into short summaries. How do you measure quality?

**Candidate:** In two layers. For every change I run ROUGE against summaries written by people, which takes seconds and catches big drops. Before a release, people check a sample: are the decisions all there, and is anything stated that nobody said?

**Interviewer:** Why ROUGE and not BLEU?

**Candidate:** They look at the overlap from opposite sides. ROUGE was built for summaries and asks how many of the reference's words were recovered. BLEU was built for translation and asks how many of the output's words are supported by the reference.

**Interviewer:** Show me with numbers.

**Candidate:** Say the reference is "the train leaves at nine from platform two" and the output is "the train leaves at nine". All five output words are in the reference, so unigram precision is 1.0. Only five of the eight reference words were recovered, so recall is 0.625.

**Interviewer:** So BLEU rewards an output that leaves out the platform?

**Candidate:** Less than precision alone would. BLEU multiplies by a brevity penalty when the output is shorter than the reference. Here that factor is about 0.55.

**Interviewer:** Two good summaries can share few words. What then?

**Candidate:** Then I score against criteria, not against one text: coverage, correctness and clarity. People can do that, or an LLM can. Before I rely on an LLM, I measure how often it agrees with people on the same summaries.

**Follow-ups:**

- *"Which metric suits a search system?"* If users need one good result, mean reciprocal rank. If they must not miss anything, recall at k. If results have grades of relevance, NDCG.
