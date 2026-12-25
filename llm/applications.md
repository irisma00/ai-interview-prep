# Applications

## Where are LLMs used today?
<!-- id: llm-applications | related: llm-domain-adaptation, llm-chatbots, llm-translation, llm-ir-summarization, llm-prompting-rag-finetuning -->

| Area | Typical tasks | Main risk |
| --- | --- | --- |
| Writing | Drafting, editing, changing tone | Bland or wrong content |
| Search and question answering | Answers over documents with sources | Invented facts |
| Software | Code completion, tests, explaining code | Bugs that look right |
| Customer support | Chatbots, ticket routing, reply drafts | Wrong promises to customers |
| Data work | Extracting fields, labeling, writing SQL | Silent errors |
| Translation | Text and chat between languages | Weak results in rare languages |
| Education | Tutoring, practice questions, feedback | Confident wrong explanations |
| Accessibility | Simplifying text, describing images | Missing key details |

They fit best where the input is messy language, a draft is useful and a mistake is easy to catch.

**Example:** Turning 10,000 free-text delivery notes into a table of date, address and problem is a good fit. Rules miss the many wordings, and a sample of the rows can be checked by hand.

**Follow-ups:**

- *"When would you not use an LLM?"* For exact arithmetic, for simple rules, for structured tables where gradient boosting does well, or when each decision must be fully explained.
- *"How do you lower the risk?"* Give sources, limit what the system can do, validate the output format, and keep a person in the loop for costly decisions.

## How are LLMs adapted to specific domains?
<!-- id: llm-domain-adaptation | related: llm-prompting-rag-finetuning, llm-pretraining-finetuning -->

There are four routes, from cheap to expensive: a prompt with domain instructions, retrieval over domain documents, fine-tuning on domain tasks, and pretraining on domain text, either from scratch or by continuing from a general model.

| Domain | Published models | What they do |
| --- | --- | --- |
| Biomedicine | BioBERT, Med-PaLM | Find entities in papers, answer medical questions |
| Science | SciBERT | Classify and tag scientific text |
| Finance | FinBERT, BloombergGPT | Sentiment and questions on financial text |
| Programming | Codex, Code Llama | Write and complete code |

**Example:** BloombergGPT has 50 billion parameters. Its dataset holds 363 billion tokens of financial text plus 345 billion tokens of general text. Training from scratch ended early, after 569 billion of the 709 billion available tokens (the parts are rounded), because the loss on held-out data had stopped improving ([paper](https://arxiv.org/abs/2303.17564)). BioBERT took the cheaper route: it continued BERT's pretraining on biomedical papers.

**Follow-ups:**

- *"Is a domain model always better than a general one?"* No. A larger general model can match or beat a smaller domain model. Compare them on your task before paying for training.
- *"What is special about high-risk domains?"* Expert review, privacy rules for the data, sources for each claim, and a test set made by domain experts.

## How do LLMs help with sentiment analysis?
<!-- id: llm-sentiment-analysis | related: nlp-preprocessing, nlp-evaluation, llm-bert, ml-text-features -->

Sentiment analysis decides whether a text is positive, negative or neutral, or how it feels about each aspect. Older methods count positive and negative words or train a classifier on word counts. LLMs use the whole context, so they handle negation, mixed opinions and some sarcasm better. They also work with few or no labels.

Two ways to use them:

- **Fine-tune a small encoder** such as BERT on labeled texts. It is cheap per text and stable, but needs labels.
- **Prompt a large model.** It needs no training and can return aspects and reasons, but it costs more per text.

**Example:** "The battery is great, but I returned it after a week." A word counter sees "great" and says positive. A context model can return: battery positive, overall negative.

**Follow-ups:**

- *"What stays hard?"* Sarcasm without context, slang and differences between cultures. People often disagree on these labels too, which limits any score.
- *"How would you process a million reviews a day?"* Label a sample with a large model, check it by hand, and train a small classifier on it. Check that the large model's license allows that use.

## How do LLMs generate text, and how do you control the output?
<!-- id: llm-text-generation | related: llm-what-is, llm-beam-search, llm-greedy-decoding, llm-evaluation -->

The model gives a probability for every possible next token. A decoding method picks one, and the loop repeats.

| Method | Rule | Effect |
| --- | --- | --- |
| Greedy | Take the most likely token | Repeatable, can loop or sound dull |
| Beam search | Keep the k best partial texts | Good for translation, dull for open writing |
| Temperature T | Divide the scores by T before the softmax | Low T is safer, high T more varied |
| Top-k | Sample from the k most likely tokens | Cuts off unlikely tokens |
| Top-p (nucleus) | Sample from the smallest set with total probability of at least p | The set adapts to how sure the model is |

Other controls are a length limit, stop sequences, a repetition penalty and constrained decoding, which allows only tokens that fit a format such as JSON.

Synthetic text made this way is used for training data, test cases and examples that contain no private data.

**Example:** Scores of 2, 1 and 0 give probabilities 0.67, 0.24 and 0.09 at T = 1. At T = 0.5 they are 0.87, 0.12 and 0.02. At T = 2 they are 0.51, 0.31 and 0.19.

**Mock interview:**

**Interviewer:** What does the temperature setting do?

**Candidate:** It divides the scores before the softmax. Below 1, the gap between likely and unlikely tokens grows, so the output is safer. Above 1, the gap shrinks and the output is more varied. As it goes to 0, it becomes greedy decoding.

**Interviewer:** Top-k or top-p?

**Candidate:** Top-k always keeps the same number of tokens. That is too many when the model is sure and too few when many words fit. Top-p keeps as many tokens as needed to reach a total probability, so it adapts. With 0.5, 0.3, 0.15 and 0.05 and p of 0.9, it keeps the first three.

**Interviewer:** Which settings for extracting fields from invoices?

**Candidate:** Temperature 0 and constrained decoding to a JSON schema. There is one right answer, so variety only adds errors. The schema fixes the format, not the values, so I still validate those.

**Interviewer:** You want 5,000 synthetic customer questions for training. What do you watch for?

**Candidate:** Variety and truth. A model repeats its favorite phrasings, so I vary the topics, styles and seed examples in the prompt, then remove near duplicates. I check a sample by hand, and I evaluate on real questions only.

## How can LLMs be used for translation?
<!-- id: llm-translation | related: llm-encoder-decoder, nlp-evaluation, llm-multilingual -->

An LLM trained on several languages can translate from a plain instruction. Its advantage over a classic translation system is control: the prompt can set the tone, give a glossary, include the surrounding text and ask for an explanation. Dedicated translation models can still be cheaper, faster and better, above all for languages with little text online.

- **Zero-shot:** only the instruction.
- **Few-shot:** add some translated pairs in the wanted style.
- **With context:** add the previous paragraphs and a term list, so names and terms stay consistent.
- **Fine-tuned:** train on parallel text for one domain or language pair.

**Example:** English "you" can be "tu" or "vous" in French. A prompt that says "a formal email to a customer" settles it. A system that sees one sentence alone has to guess.

**Follow-ups:**

- *"How do you evaluate it?"* BLEU or chrF for a quick check, a learned metric such as COMET, and bilingual reviewers for the final word.
- *"How do you handle a language with little data?"* Use a multilingual model, create extra pairs by back-translation (translate target-language text into the source language), and test with native speakers.
- *"What errors are typical?"* Dropped sentences, added content, wrong gender or formality, and translated product names.

## How are LLMs used in chatbots and conversational AI?
<!-- id: llm-chatbots | related: llm-chatbot-design, llm-prompting-rag-finetuning, llm-context, llm-evaluation -->

Older chatbots were pipelines: classify the intent, extract the entities, follow a dialogue script, fill a reply template. An LLM can do all of these in one model, handle wording nobody planned for and keep track of references such as "the second one". A production chatbot still needs parts around the model:

- A system prompt with the role, the rules and the limits.
- The conversation history, cut or summarized to fit the window.
- Retrieval, so answers rest on current documents.
- Tools, so the bot can look up an order or book a slot.
- Safety checks on input and output, and a handover to a person.

**Example:** A user writes "Where is my order? And can I change the address?" The model calls the order tool, sees that the package has not shipped, and offers to change the address. An intent classifier with one label per message would have missed half of it.

**Follow-ups:**

- *"Is an intent classifier still useful?"* Yes. A small classifier can route simple requests cheaply and send only the rest to the LLM.
- *"What is prompt injection?"* Text from a user or a document that tries to override the instructions. Give the tools the smallest rights they need, treat retrieved text as data, and ask for confirmation before any costly action.
- *"How do you measure success?"* The share of issues solved without a person, user ratings, the rate of wrong answers in a reviewed sample, and response time.

## How do LLMs improve search and document summarization?
<!-- id: llm-ir-summarization | related: llm-prompting-rag-finetuning, nlp-summarization, nlp-tfidf, nlp-evaluation, agent-hybrid-search -->

In search, they add meaning to keyword matching:

- **Query rewriting:** fix, expand or split the question.
- **Dense retrieval:** embed queries and documents, so "cheap flights" finds "low-cost airfare".
- **Re-ranking:** a stronger model reads the query with each of the top results and orders them again.
- **Answering:** write one answer from the retrieved passages, with sources (RAG).

In summarization, they write fluent abstractive summaries and can adapt the length, the focus and the reader. For long documents, summarize the parts and then combine them.

**Example:** For "laptop turns off by itself", keyword search misses an article called "Unexpected shutdowns". Dense retrieval can find it, and a re-ranker can move it to the top.

**Follow-ups:**

- *"How do you combine keyword search, dense retrieval and re-ranking?"* See [How do you build a good retrieval step?](../llm-agents/retrieval.md#how-do-you-build-a-good-retrieval-step)
- *"How do you check a summary for false statements?"* Split it into claims and check each against the source, by hand on a sample and with an entailment model or an LLM judge at scale.

## How would you build a chatbot on top of an LLM?
<!-- id: llm-chatbot-design | related: llm-chatbots, llm-prompting-rag-finetuning, agent-design-support -->

For a chatbot that only answers, send the model a system prompt, the recent messages and passages found by search, then check the reply and test it on real questions. If it should also act, such as change an order, see [Design a customer support agent that can take actions](../llm-agents/system-design.md#design-a-customer-support-agent-that-can-take-actions).

## How would you design a system that turns plain-language descriptions into code?
<!-- id: llm-code-generation | related: llm-applications, llm-evaluation, agent-design-coding -->

_No answer yet._

## How could LLMs power personalized content recommendations?
<!-- id: llm-recommendations | related: llm-applications -->

_No answer yet._

## Which future uses of LLMs are being researched?
<!-- id: llm-future-applications | related: llm-applications -->

_No answer yet._
