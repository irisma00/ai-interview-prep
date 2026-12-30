# Evaluation and deployment

## How do you evaluate a fine-tuned LLM?
<!-- id: llm-evaluation | related: nlp-evaluation, nlp-perplexity, llm-pretraining-finetuning, llm-ab-testing, stat-bootstrap -->

Compare it with the base model and with a good prompt, on held-out examples of the real task. No single metric is enough, so combine several kinds:

| What to measure | How |
| --- | --- |
| Task success with a clear answer | Accuracy, F1, exact match, passing unit tests |
| Text close to a reference | ROUGE for summaries, BLEU for translation |
| Language modeling | Perplexity on held-out text |
| Open answers | Human ratings with a rubric, or an LLM as judge |
| Truthfulness | Are the claims supported by the source or by known facts? |
| Instruction following | Share of outputs that keep the format and the rules |
| RAG systems | Retrieval quality and answer quality, measured apart |
| Safety | Rates of toxic, biased or refused answers |
| Operation | Latency, cost per request, error rate |

Also run a general benchmark before and after, to see whether fine-tuning damaged other skills.

**Example:** A model fine-tuned to extract invoice fields is scored on 500 held-out invoices: F1 per field, the share of valid JSON, and latency. The base model with a five-example prompt is the baseline. If the fine-tuned model does not beat it, the prompt is the cheaper choice.

**Mock interview:**

**Interviewer:** You fine-tuned a model for support replies. How do you know it is better?

**Candidate:** I set aside real tickets before training. Then I compare three systems on them: the base model with a good prompt, the fine-tuned model and the replies people wrote. Reviewers see the replies without knowing the source and rate correctness, completeness and tone.

**Interviewer:** That is slow. Can you automate it?

**Candidate:** Partly. A language model can judge pairs of replies with the same rubric. First I check how often it agrees with the human reviewers on a sample. If the agreement is close to that between two humans, I use it for daily runs and keep humans for the final decision.

**Interviewer:** What can go wrong with a model as judge?

**Candidate:** It can prefer the first answer it sees, longer answers, and text in its own style. I score each pair in both orders and look at length. It can also miss factual errors, so I check facts separately.

**Interviewer:** The new model wins 54 of 100 comparisons. Do you ship it?

**Candidate:** Not on that. With 100 comparisons, the 95% interval is roughly 44% to 64%, so it could be no better at all. I would collect more comparisons.

**Follow-ups:**

- *"Why not just report a public benchmark?"* It measures general ability, not your task, and its questions may be in the training data. It is useful for checking that fine-tuning did not break general skills.
- *"What do you do after launch?"* Run an A/B test on solved tickets, watch latency and cost, and review a random sample every week. Add the failures to the test set.

## How do you deploy an LLM efficiently in production?
<!-- id: llm-deployment | related: llm-monitoring, llm-distillation -->

_No answer yet._

## How do you monitor and maintain an LLM in production?
<!-- id: llm-monitoring | related: llm-deployment, llm-evaluation -->

_No answer yet._

## How would you A/B test a new version of an LLM application?
<!-- id: llm-ab-testing | related: stat-sample-size, llm-evaluation -->

_No answer yet._

## How do you version models when an LLM in production is updated?
<!-- id: llm-versioning | related: llm-rollback, llm-deployment, agent-arch-rollout -->

Give each deployed combination one version: the weights or the exact model name of the provider, the tokenizer, the prompt and the sampling settings. Store its test results with it, and log the version with every answer, so that a complaint can be traced to it. The steps from test to full traffic are in [How do you version and roll out changes?](../llm-agents/architecture.md#how-do-you-version-and-roll-out-changes-to-prompts-tools-and-models)

## How do you roll back to an earlier model quickly when something fails?
<!-- id: llm-rollback | related: llm-versioning, llm-monitoring, agent-arch-rollout -->

Keep the previous version deployed, or at least loaded on standby, and choose the active one by a setting that changes without a new build. Decide before the release which numbers trigger the switch, such as error rate, delay or failed checks, and practice it. Prompts and caches must go back together with the model, as explained in [How do you version and roll out changes?](../llm-agents/architecture.md#how-do-you-version-and-roll-out-changes-to-prompts-tools-and-models)
