# Agents in production

## An agent is too slow and too expensive. What do you do?
<!-- id: agent-cost-latency | related: agent-prompt-caching, agent-context-engineering, agent-tracing, agent-multi-agent-when, llm-deployment, llm-distillation -->

Measure first: split cost and time by step. In most agents, input tokens dominate the cost, because each step sends the whole history again. So the first moves are fewer steps, a shorter context and prompt caching. After that come smaller models for easy steps and running independent calls in parallel.

| Lever | Cost | Time |
| --- | --- | --- |
| Fewer steps: better tools, code in place of model calls | Lower | Lower |
| Shorter context: cut tool results | Lower | Lower |
| Prompt caching | Lower | Lower for long inputs |
| Smaller model for easy steps | Lower | Usually lower |
| Parallel tool calls | Same | Lower |
| Streaming | Same | Feels faster, total unchanged |
| Batch processing for work that can wait | Lower | Much higher |

**Example:** A run has 20 steps. The fixed part of the prompt has 4,000 tokens. Each step adds 1,500: a reply of 200 and a tool result of 1,300. The input adds up to 20 × 4,000 + 1,500 × (0 + 1 + ... + 19) = 365,000 tokens, although the last prompt has only 32,500. Assume $3 per million input and $15 per million output tokens: $1.10 for input and $0.06 for output. With caching at 1.25 times the price for writing and 0.1 times for reading, the total falls from $1.16 to $0.28.

**Mock interview:**

**Interviewer:** Your agent costs $1.20 per task, and the business can pay 30 cents. Where do you start?

**Candidate:** With the traces. I want the cost by step type and by token type: fresh input, cached input, output. I guess that repeated input is the largest part, but I would check.

**Interviewer:** You are right. 90% is input, and nothing is cached.

**Candidate:** Then caching is first, since it does not change behavior. The stable parts go to the front: tool definitions, system prompt, then the history, which only grows at the end. I look for things that break the match, like a timestamp in the first line.

**Interviewer:** That brings you to 40 cents.

**Candidate:** Next, the number of steps. If the agent always calls the same three lookups at the start, I run them in code and put the results into the first prompt. That removes three model calls. I also cap tool results.

**Interviewer:** Why not switch to a cheaper model right away?

**Candidate:** It can be the biggest win, but it can also lower quality, so I need the test set first. A cheap model that needs twice as many steps may save nothing. I would compare the cost per solved task, not the cost per call.

**Interviewer:** How would you use two models?

**Candidate:** Either a router picks the model by the type of request, or a cascade starts with the small one and moves up if a check fails. The cascade needs a check that I can trust. For code, that is the tests. For open text, it is harder. One detail: changing the model in the middle of a run loses the cache, so I switch at borders between subtasks.

**Interviewer:** Now the time. One task takes 90 seconds.

**Candidate:** I look at the longest chain of steps that wait for each other. Three searches in a row that do not depend on each other can run together. Then I look at slow tools and add time limits. For what remains, I stream progress, so that the user sees that something happens.

**Follow-ups:**

- *"Which latency numbers do you report?"* Time to the first token, total time per task, and the 95th or 99th percentile. The mean hides long runs.
- *"What is a semantic cache, and what is the risk?"* It returns a stored answer for a similar question. "Similar" can be wrong: "flights to Oslo on the 3rd" and "on the 4th" look almost the same. Never share cached answers with private data between users.
- *"How do you stop one user from spending everything?"* Limits per run, per user and per day in code, with an alert before the limit.

**Sources:** [FrugalGPT](https://arxiv.org/abs/2305.05176), [Prompt caching, Claude](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), [Batch API, OpenAI](https://developers.openai.com/api/docs/guides/batch)

## What is prompt caching, and what keeps the hit rate high?
<!-- id: agent-prompt-caching | related: agent-cost-latency, agent-context-engineering, agent-too-many-tools, llm-attention -->

The provider stores the model's internal state (keys and values of attention) for the beginning of a prompt. If the next request begins with exactly the same tokens, that part is not computed again. This makes it cheaper and shortens the time to the first token. The output does not change. Agents gain a lot, since each step repeats the whole history.

Rules for a high hit rate:

1. Stable content first: tools, system prompt, then documents, then the conversation.
2. Only add at the end. Do not edit or reorder earlier messages.
3. No timestamps, random ids or user names near the start.
4. Write JSON with a fixed key order, and list tools in a fixed order.
5. Watch the share of cached input tokens as a metric.

**Example:** The first line of a system prompt is "Current time: 14:03:27". Nothing from that line on can be reused, so the instructions and the whole history are computed again at each step. Only what comes before it, such as the tool definitions, can still hit. Moving the time into the newest user message fixes it.

**Follow-ups:**

- *"What does it cost?"* It varies by provider and model. As of December 2026, a cache write costs 1.25 times the input price on Claude models for a lifetime of 5 minutes, and on OpenAI models from GPT-5.6 on. Reads cost at most a tenth of the input price on most of these models.
- *"When is it not worth it?"* When prompts rarely repeat within the lifetime, or are shorter than the minimum length.
- *"Is it the same as storing answers?"* No. An answer cache skips the model. Prompt caching skips only the repeated input, and the model still writes a new answer.
- *"What if you host the model yourself?"* Servers such as vLLM have prefix caching. In vLLM it is on by default as of December 2026, but check that your version and settings have it on. Send requests of the same session to the same machine, since the cache lives there.

**Sources:** [Prompt caching, Claude](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), [Prompt caching, OpenAI](https://developers.openai.com/api/docs/guides/prompt-caching), [Prefix caching in vLLM](https://github.com/vllm-project/vllm/blob/main/docs/features/automatic_prefix_caching.md), [its default setting](https://github.com/vllm-project/vllm/blob/main/vllm/config/cache.py), [Context engineering lessons from Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus)

## How do you handle failures in an agent?
<!-- id: agent-failures | related: agent-loop, agent-code-retry, agent-durable-execution, agent-tracing, agent-multi-agent-failures -->

Sort the failures first, because each kind needs another answer. Short outages: retry in code. Wrong arguments: show the error to the model, so that it can correct the call. Missing rights or information: ask a person. A run without progress: stop it. In every case, the agent must report what happened and not hide it.

| Failure | Who handles it | Action |
| --- | --- | --- |
| Timeout, rate limit, server error | Code | Retry with growing, random waits, up to a limit |
| Invalid arguments, unknown tool | Model | Return a clear error that says how to fix it |
| Not allowed | Code, then person | Do not retry, explain or ask |
| Tool is down for long | Code | Switch to a fallback, or return a partial result |
| Same step again and again | Harness | Detect, give one hint, then stop |
| Wrong result with no error | Checks | Test the final state |

**Example:** A payment call times out. It may have worked. A blind retry could charge twice. The program sends the retry with the same idempotency key, so the payment service returns the first result and does not charge again.

**Mock interview:**

**Interviewer:** Your agent uses eight external services. One of them fails for 2% of the calls. What do you do?

**Candidate:** First I ask what kind of failure. If it is a timeout or a "too many requests", I retry in code with exponential backoff and jitter. The model does not need to know. It would spend tokens and might draw wrong conclusions.

**Interviewer:** How many times?

**Candidate:** Two or three, and only at one layer. If the client library, my wrapper and the agent each try three times, that can be 27 calls for one request, against a service that already struggles. I also set a deadline for the whole step.

**Interviewer:** All retries fail.

**Candidate:** Then the model gets a short message: the service is not available, do not try again now. It can use another source or finish without this part. The answer must say what is missing.

**Interviewer:** Would you retry any call?

**Candidate:** Reading, yes. Writing only if a repeat has no second effect. I create an idempotency key per intended action and store it before the first attempt. If the service does not support keys, I check the state before I try again.

**Interviewer:** A different case. The agent runs for an hour, uses every tool without an error and returns a wrong result.

**Candidate:** That is the worst kind, since no alarm goes off. I need checks on the result: do the totals match, does the file exist, do the tests pass. In the trace, I look for the first wrong step. Often a tool returned something empty or old, and the model filled the gap with a guess. So I make tools say clearly "no results", and include the date of the data.

**Interviewer:** How do you test all of this?

**Candidate:** I put faults into the test environment: slow answers, errors, empty lists, broken JSON. Then I check that the agent recovers or stops with an honest message, and that no write happens twice.

**Follow-ups:**

- *"What is a circuit breaker?"* After many failures in a row, the program stops calling the service for a while and fails at once. This protects both sides. A few test calls later decide if it opens again for normal use.
- *"The model provider itself is down. What now?"* Have a second model ready that passed the same tests with its own prompt. Otherwise, queue the work or tell the user.

**Sources:** [Timeouts, retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/), [Idempotent requests, Stripe](https://docs.stripe.com/api/idempotent_requests), [Tools in MCP](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)

## The server restarts in the middle of a run. How does the agent continue?
<!-- id: agent-durable-execution | related: agent-failures, agent-long-running, agent-human-approval, agent-loop -->

Save the state after each step, and design each step so that running it twice is harmless. After the restart, a worker loads the last saved state and continues. It uses stored results of finished steps and does not call the model or the tools for them again. This is called durable execution.

What to save: the messages, the results of tool calls, the plan, the counters for limits, open approvals, and the versions of prompt, tools and model.

**Example:** Step 7 sends an email, and the server crashes before the result is saved. After the restart, the log shows "step 7 started" but no result. The program does not know whether the email went out. With a message id stored before the call, it can ask the mail service whether that id was sent. Without one, it should ask a person or accept a possible duplicate.

**Follow-ups:**

- *"Can you get 'exactly once'?"* Not from saving state alone. You get "at least once" from the retries, and make the effect happen once with idempotency keys on the receiving side.
- *"You release a new prompt while runs are open. What happens to them?"* Let old runs finish on the old version, or start them again at a safe point. A run that changes its tools in the middle can break, because its history refers to tools that no longer exist.
- *"How do you keep two workers from taking the same run?"* A lock with a time limit on the run id, and a version number on the state, so that a late writer is rejected. That protects the state. Actions outside also need an idempotency key.

**Sources:** [Persistence in LangGraph](https://docs.langchain.com/oss/python/langgraph/persistence), [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
