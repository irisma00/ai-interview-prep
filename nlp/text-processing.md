# Text processing and structure

## What are the usual text preprocessing steps?
<!-- id: nlp-preprocessing | related: nlp-stemming-lemmatization, nlp-project-start, llm-tokenization, ml-text-features -->

Preprocessing turns raw text into units a model can use. The steps depend on the model.

| Step | What it does | Classic model (word counts) | Transformer |
| --- | --- | --- | --- |
| Clean | Remove markup, fix encoding | Yes | Yes |
| Tokenize | Cut the text into units | Words | Subwords, with the model's own tokenizer |
| Lowercase, drop punctuation | Merge variants of a word | Usually | No, unless the tokenizer does it |
| Remove stop words | Drop words like "the" and "of" | Sometimes | No |
| Stem or lemmatize | Merge word forms | Sometimes | No |

A subword tokenizer splits an unknown word into smaller pieces it does know, so nothing has to be thrown away as unknown.

**Example:** "Two kittens CHASED the leaves!" gives the lowercase words two, kittens, chased, the, leaves. Without the stop word "the", a lemmatizer returns two, kitten, chase, leaf. A Porter stemmer returns "leav" for the last word, which is not English but still groups "leaves" with "leaving".

**Mock interview:**

**Interviewer:** You get 30,000 messages from an app's feedback form. How do you prepare them?

**Candidate:** I read a sample first, then decide by model. For word counts with a linear classifier, I would remove markup, lowercase, split into words and perhaps lemmatize. For a transformer, I would fix broken characters, remove duplicates and stop there.

**Interviewer:** Why treat the transformer differently?

**Candidate:** It learned from ordinary text with capitals, punctuation and small words. If I strip those, I remove clues and hand it a kind of text it has rarely seen.

**Interviewer:** For the simple model, do you remove stop words?

**Candidate:** I would look at the list first. Many lists contain negations. "It does not crash" and "it does crash" would then become the same text, which is the worst possible mistake for feedback. I would keep the negations and add word pairs.

**Interviewer:** How do you know a step helps?

**Candidate:** I test it. I run the pipeline with and without the step and compare the validation score.

**Follow-ups:**

- *"When does lowercasing hurt?"* When a capital separates two meanings: "Polish" the language and "polish" the verb, or "Apple" and "apple". Finding names also gets harder.

## What do you do first with a new text dataset?
<!-- id: nlp-project-start | related: nlp-preprocessing, nlp-evaluation, ml-text-features, ml-cross-validation -->

1. **Read it.** Look at a random sample by hand. Note the language, the length, the noise and the odd cases.
2. **Define the target.** Agree on labels and a metric. If labels are missing, write guidelines, have two people label the same sample and measure their agreement.
3. **Clean it.** Fix the encoding, strip markup, remove exact and near duplicates.
4. **Split it.** Make train, validation and test sets before fitting anything. Keep texts from the same author or thread together, and split by time if the model will run on future text.
5. **Preprocess and extract features.** Choose the steps that fit the model.
6. **Build a baseline.** TF-IDF with logistic regression is hard to beat on simple tasks.

**Example:** In a support ticket dataset, a sample shows that many tickets contain a copied email signature. Without removing it, the classifier learns the names in the signatures instead of the topic.

**Follow-ups:**

- *"Why remove duplicates before the split?"* A copy in both train and test lets the model score by memory.
- *"Why fit the vocabulary on the training set only?"* Test words and document frequencies would leak into the features, and the score would be too good.

## How do stemming and lemmatization differ?
<!-- id: nlp-stemming-lemmatization | related: nlp-preprocessing, nlp-pos-tagging -->

Both reduce word forms to a common base. Stemming strips endings with rules, so it is fast and may return something that is not a word. Lemmatization looks up the dictionary form and often uses the part of speech, so it is slower and returns a real word.

| Word | Porter stemmer | Lemmatizer |
| --- | --- | --- |
| ponies | poni | pony |
| running (verb) | run | run |
| better (adjective) | better | good |

**Example:** In a search engine, stemming lets the query "connect" match "connected" and "connecting". The odd stems do not matter, because users never see them.

**Follow-ups:**

- *"What are the typical errors of a stemmer?"* Over-stemming merges different words: "universe" and "university" both become "univers". Under-stemming keeps related forms apart, such as "ran" and "run".
- *"Why does a lemmatizer need the part of speech?"* "Meeting" as a verb becomes "meet", but as a noun it stays "meeting".
- *"Do transformer models need either?"* No. Subword tokens and context cover word forms.

## How would you do part-of-speech tagging?
<!-- id: nlp-pos-tagging | related: nlp-dependency-parsing, nlp-stemming-lemmatization, nlp-embeddings, ml-lstm -->

Part-of-speech tagging labels each token as a noun, verb, adjective and so on. It is a sequence labeling task, because the right tag depends on the neighbors. For most work, use a pretrained tagger from a library such as spaCy or Stanza. If the domain or language is unusual, fine-tune a transformer encoder with a classifier on each token.

| Approach | Idea | Notes |
| --- | --- | --- |
| Most frequent tag | Give each word its commonest tag | A strong baseline |
| Rules | Hand-written patterns | Easy to read, costly to maintain |
| Hidden Markov model | Score tag sequences and words, decode with Viterbi | Fast, uses little context |
| Conditional random field | Score the whole sequence with rich features | Good with little data |
| BiLSTM or transformer | Learn context from data | Most accurate, most compute |

**Example:** In "They book a flight", "book" is a verb. In "They read a book", it is a noun. The word before it gives the clue.

**Follow-ups:**

- *"How do you handle a word never seen in training?"* Use its shape: endings such as "-ing", capitals and digits. Subword models do this on their own.
- *"With subword tokens, which piece gets the tag?"* Usually the first piece of each word. The other pieces are ignored in the loss.
- *"Is 97% accuracy good?"* Less than it sounds. With 20 tokens per sentence and independent errors, only about 54% of sentences would be fully right.

## What is dependency parsing?
<!-- id: nlp-dependency-parsing | related: nlp-pos-tagging, nlp-ambiguity -->

Dependency parsing finds the grammatical structure of a sentence as links between words. Each word points to one head, and the link has a label such as subject or object. One word is the root, so the result is a tree.

There are two main families:

- **Transition-based:** read left to right and build the tree with shift and arc actions chosen by a classifier. It runs in linear time.
- **Graph-based:** score every possible link and take the best tree. It is slower and handles long links well.

**Example:** In "The cat chased a mouse", "chased" is the root, "cat" is its subject, "mouse" is its object, and "the" and "a" attach to their nouns.

**Follow-ups:**

- *"How does it differ from constituency parsing?"* Constituency parsing groups words into nested phrases, such as noun phrases. Dependency parsing links single words. Dependency trees suit languages with free word order.
- *"How is it evaluated?"* UAS is the share of words with the right head. LAS also needs the right label.
- *"What is it used for?"* Extracting who did what to whom, and checking grammar. Large language models now do many of these tasks directly.

## What kinds of ambiguity appear in language?
<!-- id: nlp-ambiguity | related: nlp-embeddings, nlp-dependency-parsing, llm-attention -->

| Kind | Source of the ambiguity | Example |
| --- | --- | --- |
| Lexical | A word has several meanings | "She saw a bat": animal or sports gear |
| Syntactic | The sentence has several structures | "Old men and women": are the women old too? |
| Scope | It is unclear what a quantifier covers | "Every student read a book": the same book or different ones? |
| Referential | It is unclear what a pronoun points to | "The box did not fit in the bag because it was too big" |
| Pragmatic | The intent differs from the words | "Can you open the window?" is a request, not a question about ability |

Lexical ambiguity has two forms. In homonymy the meanings are unrelated, such as the bat above. In polysemy they are related, such as "paper" as a material and as a published article.

**Example:** Search for "jaguar speed" could mean the animal or the car. Earlier queries or clicks settle it.

**Follow-ups:**

- *"How do models deal with it?"* Contextual models give a word a different vector in each sentence, so the context picks the meaning.
- *"What if the context is not enough?"* Ask the user, or return several readings. A system that guesses silently is the worst choice when the cost of an error is high.
