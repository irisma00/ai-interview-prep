# Text representation

## What is the bag-of-words model?
<!-- id: nlp-bag-of-words | related: nlp-tfidf, nlp-ngram, ml-text-features -->

Bag of words represents a text by how often each vocabulary word appears in it. Every document becomes a long vector of counts, mostly zeros. Order and grammar are lost. It is simple, fast and easy to inspect, and it works well for topic classification.

**Example:** With the vocabulary (cat, dog, likes, the), "the dog likes the cat" becomes (1, 1, 1, 2). "The cat likes the dog" gives the same vector, although it means something else.

**Follow-ups:**

- *"How do you bring back some word order?"* Add bigrams, such as "not good". The vocabulary grows quickly, so drop rare ones.
- *"What happens to words not in the vocabulary?"* They are ignored. The hashing trick avoids a fixed vocabulary, at the price of some collisions.
- *"Which model fits these vectors?"* Linear models and naive Bayes, which handle many sparse features well.

## What does TF-IDF measure?
<!-- id: nlp-tfidf | related: nlp-bag-of-words, nlp-lsi, nlp-embeddings, dc-cosine, ml-text-features -->

TF-IDF gives each word in a document a weight. The weight grows with the number of times the word occurs in that document (term frequency, tf) and falls with the number of documents that use it (document frequency, df). A word that is common everywhere says little about any one text, so its weight is small.

```math
\text{tfidf}(t, d) = \text{tf}(t, d) \cdot \log\frac{N}{\text{df}(t)}
```

N is the size of the collection. The method only counts exact words. It does not know that "aubergine" and "eggplant" are the same thing, and it cannot tell who did what to whom.

**Example:** A site has 200 recipes. One of them uses "saffron" 3 times, and only 4 recipes use it at all: 3 × ln(200 / 4) = 11.7. The same recipe uses "add" 6 times, but 160 recipes do too: 6 × ln(200 / 160) = 1.3. "Saffron" describes the recipe far better, although "add" occurs twice as often.

**Mock interview:**

**Interviewer:** Someone types "saffron rice" into a recipe site. How do you rank the recipes without a trained model?

**Candidate:** I turn each recipe into a TF-IDF vector and do the same with the query. Then I sort the recipes by cosine similarity with the query. A recipe that uses "saffron" several times rises, because few other recipes contain that word.

**Interviewer:** What happens if you leave out the document frequency?

**Candidate:** Then words such as "add" and "minutes" dominate the vectors, and all recipes look alike. The logarithm of N over df pushes them down. A word in every recipe gets a weight of exactly 0.

**Interviewer:** I ran a library and its weights do not match your formula.

**Candidate:** Libraries use variants. Many add 1 inside the fraction so that an unseen word cannot cause a division by zero, some add 1 to the logarithm, and some scale each vector to length 1. The ranking is usually similar.

**Interviewer:** What would you improve first?

**Candidate:** I would use BM25. It limits how much repeated words help and corrects for document length. For synonyms, I would add embeddings and combine the two scores, because exact words still matter for names and codes.

**Follow-ups:**

- *"Why take the log?"* The raw ratio N / df grows too fast. With 200 documents it runs from 1 for a word in every document to 200 for a word in a single one. The log turns that range into 0 to 5.3, so one rare word does not drown out all the others.

## What is latent semantic indexing?
<!-- id: nlp-lsi | related: nlp-tfidf, nlp-embeddings, ml-pca -->

Latent semantic indexing (LSI), also called latent semantic analysis, finds hidden topics in a collection. Build a matrix of terms by documents, usually with TF-IDF weights. Apply a truncated singular value decomposition (SVD) and keep the k largest components. Words and documents then become short dense vectors, and words used in similar documents end up close together.

```math
A \approx U_k \, \Sigma_k \, V_k^{\top}
```

**Example:** Take four documents: "car engine repair", "automobile engine repair", "banana bread recipe" and "banana cake recipe". "Car" and "automobile" never share a document, so the cosine of their raw count vectors is 0. After LSI with k = 2 it is 1.0, because both occur with "engine" and "repair". The cosine of "car" and "banana" stays 0.

**Follow-ups:**

- *"What is a good value for k?"* The one with the best score on the real task. A few hundred is common for large collections.
- *"What are the weaknesses?"* A word gets one vector for all its meanings, the components are hard to name, and adding documents means updating the decomposition.
- *"How does it differ from LDA?"* LSI is linear algebra and its weights can be negative. LDA is a probability model: a document is a mix of topics and a topic is a distribution over words.

## What is a word embedding?
<!-- id: nlp-embeddings | related: nlp-embedding-methods, nlp-tfidf, dc-cosine, llm-attention -->

A word embedding is a list of numbers, often a few hundred, that stands for a word. Training places words that occur in similar surroundings near each other, so distance carries meaning.

- **Static** (word2vec, GloVe): one fixed vector per word, looked up in a table. All senses of the word share it.
- **Contextual** (BERT and later models): the vector is computed from the whole sentence, so the same word gets a new vector in each use.

**Example:** "Sofa" and "couch" have a high cosine similarity, while "sofa" and "volcano" have a low one. In "a crane flew over the lake" and "a crane lifted the beam", a static model uses the same vector for "crane" twice. A contextual model gives two vectors, one closer to birds and one closer to machines.

**Mock interview:**

**Interviewer:** What do you gain from embeddings over word counts?

**Candidate:** Similarity. With counts, "sofa" and "couch" are two unrelated columns. With embeddings they are neighbors, so what a model learns about one carries over to the other. The vectors are also short and dense instead of long and mostly zero.

**Interviewer:** Nobody labels which words are similar. Where does that come from?

**Candidate:** From the surroundings. Word2vec slides a window over raw text and trains on guessing which words share a window. "Sofa" and "couch" both appear near "sit" and "cushion", so they need similar vectors to make similar guesses.

**Interviewer:** Is it true that king minus man plus woman gives queen?

**Candidate:** With a detail that is often left out. The usual test removes the three input words from the candidates. Without that rule, the closest word can be "king" itself, because the result has not moved far from it. So it shows some structure, but less than the slogan suggests.

**Interviewer:** I need one vector for a whole document.

**Candidate:** The simple baseline is the average of the word vectors. A better choice is a sentence-embedding model, which is trained so that similar texts are close. Long documents need splitting first, because the models have a length limit.

**Follow-ups:**

- *"What are the risks of embeddings?"* They absorb bias from the training text, such as linking jobs to one gender. Opposites such as "hot" and "cold" can also be close, because they appear in the same contexts. Close means related, not equal.

## Which word embedding methods are common?
<!-- id: nlp-embedding-methods | related: nlp-embeddings, nlp-lsi, llm-bert -->

| Method | How it learns | Vector per word |
| --- | --- | --- |
| LSA | SVD on a term-document matrix | One |
| Word2vec, CBOW | Predict a word from its neighbors | One |
| Word2vec, skip-gram | Predict the neighbors from a word | One |
| GloVe | Fit vectors to global co-occurrence counts | One |
| fastText | Skip-gram or CBOW with character n-grams | One, also for unseen words |
| ELMo | Bidirectional LSTM language model | One per context |
| BERT and similar | Transformer trained on masked words | One per context |

**Example:** A typo such as "recieve" is unknown to word2vec. fastText builds its vector from character pieces and shares some of them, such as "rec", with "receive". So the typo still gets a usable vector.

**Follow-ups:**

- *"CBOW or skip-gram?"* CBOW trains faster. Skip-gram does better on rare words.
- *"What is negative sampling?"* Instead of a softmax over the whole vocabulary, the model separates real neighbors from a few random words. Training gets much cheaper.
- *"When is a static embedding still a good choice?"* When speed and memory matter more than the last points of accuracy, or on small devices.
