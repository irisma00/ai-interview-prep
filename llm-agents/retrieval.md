# Retrieval and agentic RAG

## What is agentic RAG, and when is it better than classic RAG?
<!-- id: agent-agentic-rag | related: llm-prompting-rag-finetuning, agent-hybrid-search, agent-multi-hop, agent-rag-debugging, agent-loop -->

Classic RAG (retrieval-augmented generation) searches once with the user's question and answers from the passages found. In agentic RAG, search is a tool: the model decides whether to search, with which words, in which source, and whether the results are good enough. It helps with vague questions, questions with several parts and several sources. It costs more and takes longer, so simple lookups should stay classic.

| | Classic RAG | Agentic RAG |
| --- | --- | --- |
| Searches per question | One, always | None, one or many |
| Query | The user's words, maybe rewritten | Written and revised by the model |
| Bad first result | Goes into the answer | Can trigger another search |
| Latency and cost | Low, stable | Higher, varies |
| Testing | Fixed stages | Paths differ between runs |

**Example:** "Did our parental leave policy change after the merger?" One search for the full question finds the current policy only. An agent searches for the policy, sees a date, searches for the older version, then for the merger date, and compares.

**Mock interview:**

**Interviewer:** You have a RAG system over internal documents. When would you make it agentic?

**Candidate:** When the logs show that one search is not enough. I would sample failed questions and sort them. If the right passage was missing because the index is poor, an agent will not fix that. If the question needed two facts from two documents, or had to be rephrased, a loop can help.

**Interviewer:** Say 15% of the questions are of that kind.

**Candidate:** Then I would not send everything through the agent. A router or the model itself handles the easy 85% with one search. The rest get a loop with a limit of, say, five searches.

**Interviewer:** How does the agent know that it has enough?

**Candidate:** I ask it to list what the question needs and to mark each part as found or open, with the passage that supports it. It stops when all parts are covered or the limit is reached. In the second case, it says what it could not find.

**Interviewer:** Can the model skip the search and answer from memory?

**Candidate:** It can, and for company facts that is dangerous. For those, I require at least one search, and each claim in the answer needs a source from the results. My code checks that the cited passages were really returned in this run.

**Interviewer:** How do you prove that the agentic version is worth it?

**Candidate:** The same question set for both, split into simple and multi-part questions. I compare correct answers, cost and the slow end of latency, like the 95th percentile. If it only wins on multi-part questions, that supports the router.

**Follow-ups:**

- *"What do Self-RAG and CRAG add?"* Self-RAG trains a model to decide when to retrieve and to judge passages and its own answer with special tokens. CRAG adds a small evaluator that grades the retrieved documents, and falls back to web search when they are poor.
- *"With very long context windows, do you still need retrieval?"* For a small collection, putting everything in the prompt can be simpler. For a large or changing one, or with access rights per document, you still need to select.

**Sources:** [RAG](https://arxiv.org/abs/2005.11401), [Self-RAG](https://arxiv.org/abs/2310.11511), [Corrective RAG](https://arxiv.org/abs/2401.15884)

## How do you build a good retrieval step?
<!-- id: agent-hybrid-search | related: agent-agentic-rag, agent-code-bm25, agent-rag-debugging, llm-ir-summarization, nlp-tfidf, nlp-embeddings -->

Combine keyword search with embedding search, merge the two lists, and let a reranker order the top results. Keyword search such as BM25 finds exact names and codes. Embedding search finds the same meaning in other words. Before that, chunking decides what can be found at all.

1. **Chunk** along the structure of the document: sections, functions, table rows with their header. Add the title and section to each chunk.
2. **Index** each chunk for both searches, with metadata such as date, source and access rights.
3. **Search** both indexes with the filters applied, for example 50 results each.
4. **Merge** by rank. Reciprocal rank fusion gives each document the sum of $1 / (60 + \text{rank})$ over the lists, so the scores need not be comparable.
5. **Rerank** the merged list with a model that reads the question and the chunk together, and keep the best few.

**Example:** For "error E42 on startup", keyword search finds the page that contains "E42". Embedding search finds "The device does not boot". The fix is in the second page, and the cause in the first. The merged list has both.

**Follow-ups:**

- *"How large should a chunk be?"* Large enough to make sense alone, small enough to be about one thing. Test a few sizes on your own questions. You can also search small chunks and return the section around them.
- *"A chunk says 'revenue grew by 3%', with no company or year. What now?"* Add context before indexing: a short sentence that says which document and period it is about. On Anthropic's own test sets, adding it before embedding cut failed retrievals in the top 20 from 5.7% to 3.7%. Adding it to the BM25 index as well brought them to 2.9%.
- *"Why not rerank everything?"* A reranker runs a model for each pair of question and chunk. That is fine for 100 candidates, not for a million.
- *"Where do access rights belong?"* In the search filter, with the rights of the user who asks. Filtering after the model has read the text is too late.

**Sources:** [Contextual retrieval](https://www.anthropic.com/engineering/contextual-retrieval), [Reciprocal rank fusion](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf)

## A RAG system gives a wrong answer. How do you find the cause, and which metrics do you track?
<!-- id: agent-rag-debugging | related: agent-hybrid-search, agent-evaluation, agent-tracing, llm-evaluation, ml-precision-recall -->

Look at the passages that were in the prompt. That one check splits the problem in two: either the right passage was missing, which is a retrieval problem, or it was there and the model used it badly, which is a generation problem. Measure the two parts apart for the same reason.

| Stage | Question | Metric |
| --- | --- | --- |
| Source | Is the correct fact in the collection, and current? | Share of test questions that the documents can answer |
| Retrieval | Is the right chunk in the top k? | Recall@k |
| Ranking | Is it near the top? | Mean reciprocal rank, nDCG |
| Context | How much of the prompt is relevant? | Context precision |
| Answer | Is each claim supported by the passages? | Faithfulness (groundedness) |
| Answer | Is it right and does it answer the question? | Correctness, relevance |

**Example:** On 200 test questions, the right chunk is in the top 5 for 150, so recall@5 is 75%. The answer is correct for 135 of these 150 and for 5 of the other 50, so 70% overall. Of the 60 errors, 45 come from retrieval and 15 from generation. Work on retrieval first.

**Mock interview:**

**Interviewer:** Users say that your documentation assistant makes things up. What do you do?

**Candidate:** I take real complaints and open the trace of each: the question, the search query, the passages and the answer. For each one, I note the first stage that went wrong.

**Interviewer:** You find that the right page was not retrieved in most cases.

**Candidate:** Then I look for a pattern. If people use product codes and the search is only by embeddings, I add keyword search. If the chunk was cut in the middle of a table, I change the chunking. If the page is not in the index, the ingestion is broken.

**Interviewer:** And if the page was there?

**Candidate:** Then I check where it was in the prompt and what surrounded it. Too many weak passages distract the model, so I pass fewer and better ones. I also tell the model to answer only from the passages and to say when they do not contain the answer. That needs a test too: questions with no answer in the documents, where the right reply is "I don't know".

**Interviewer:** How do you get test questions?

**Candidate:** First from the logs, since they have the real wording. I let a model write more from random pages, and a person checks them. Generated questions tend to copy the words of the page, so they make the search look better than it is. I would keep the two groups apart in the report.

**Interviewer:** How do you measure faithfulness without reading everything?

**Candidate:** Split the answer into single claims, and ask a judge model for each whether the passages support it. I compare the judge with human labels on a sample before I trust it. An answer can be faithful and still wrong if the source is outdated, so I track correctness as well.

**Follow-ups:**

- *"Two documents contradict each other. What should the system do?"* Prefer the source with more authority or the newer date, using metadata. If that does not decide it, show both with their sources.
- *"How do you keep the index current?"* Update on change events or on a schedule, delete chunks of removed documents, and store the version with each chunk.

**Sources:** [Ragas](https://arxiv.org/abs/2309.15217), [Lost in the middle](https://arxiv.org/abs/2307.03172)

## How do you answer questions that need several documents?
<!-- id: agent-multi-hop | related: agent-agentic-rag, agent-planning, agent-hybrid-search, agent-design-research -->

Split the question or search in steps. If the parts are independent, search them in parallel. If the second search needs the first answer, go one step at a time. Questions about a whole collection need something else: summaries built ahead, since no small set of passages holds the answer.

| Question type | Example | Method |
| --- | --- | --- |
| Unclear wording | "that new travel thing" | Rewrite the query, or ask the user |
| Independent parts | "Compare the warranty of A and B" | Split into two searches |
| Chain | "Who manages the team that owns the billing service?" | Search, read, search again |
| Whole collection | "What are the main complaints this year?" | Summaries of groups, then combine them |
| Counts and totals | "How many contracts end in May?" | A database query, not text search |

**Example:** For the billing question, the first search returns "Billing is owned by team Heron". Only now can the agent search for "team Heron manager". A single search with the full question may find neither page.

**Follow-ups:**

- *"What is HyDE?"* The model writes a made-up answer, and the system searches with the embedding of that text. A made-up answer often looks more like the real document than the question does. The invented facts are thrown away.
- *"What does GraphRAG do?"* It uses a model to extract entities and relations from the documents, groups them into communities and writes a summary for each. Questions about the whole collection are answered from these summaries. The index is expensive to build and update.
- *"How do errors grow over several hops?"* They multiply. If each hop finds the right page 90% of the time, three hops succeed in about 73% of the cases, unless the agent notices a miss and searches again.

**Sources:** [HyDE](https://arxiv.org/abs/2212.10496), [GraphRAG](https://arxiv.org/abs/2404.16130)
