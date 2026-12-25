# Evaluation and tracing

## How do you evaluate an agent?
<!-- id: agent-evaluation | related: agent-reliability, agent-tracing, agent-benchmarks, agent-rag-debugging, llm-evaluation, llm-ab-testing -->

Give it realistic tasks in a clean environment, and check the final state, not what the agent says about it. Run each task several times, since results vary. Then read traces to learn why it fails. Add cost, time and safety to the success rate, because a better agent that costs ten times more may not be better for the product.

| Grader | Checks | Strength | Weakness |
| --- | --- | --- | --- |
| Code | Tests pass, database row exists, no forbidden call | Fast, exact | Can reject valid solutions it did not expect |
| Model with a rubric | Tone, completeness, claims supported | Handles open answers | Must be compared with people |
| Person | Anything | Best judgment | Slow and expensive |

**Example:** Task: "Cancel the order for the red kettle and refund it to the card." The checks: the order has the status "cancelled", one refund exists with the right amount, and no other order changed. The agent's final message can say anything. If the refund is missing, the task failed.

**Mock interview:**

**Interviewer:** You own a support agent. A colleague changes the prompt and says it is better. How do you check?

**Candidate:** With a fixed set of tasks. Each has a start state, a user goal, and checks on the end state. I run the old and the new version on all of them, several times each, and compare.

**Interviewer:** Where do the tasks come from?

**Candidate:** From real conversations, with personal data removed. I would start with 30 to 50: common requests, past failures, and cases where the right action is to refuse or to pass on to a person. The last group matters. If I only test refunds that should be granted, the best agent is one that always grants them.

**Interviewer:** A user talks back. How do you test a conversation?

**Candidate:** A second model plays the user, with a goal and some facts that it reveals when asked. It adds noise, so I read a sample of its conversations to see that it stays in its role.

**Interviewer:** The old version solves 40 of 50 tasks, the new one 45.

**Candidate:** I would not decide on that alone. The 95% interval for 40 of 50 goes from about 67% to 89%, so the two overlap a lot. Both ran the same tasks, so I compare them task by task and add repeated runs. And I read the tasks that got worse, because five more successes could hide a new serious failure.

**Interviewer:** Do you also check the steps, or only the result?

**Candidate:** The result decides. I would not demand a fixed order of tool calls, since there are often several good ways. But I check rules that always hold: it verified the identity before it opened the account, and it stayed under the cost limit.

**Interviewer:** And after the release?

**Candidate:** Offline tasks do not cover everything. I release to a small share of users first, and watch solved tickets, handovers to people, repeat contacts and cost. I review a random sample every week. Each new kind of failure becomes a test task.

**Follow-ups:**

- *"The success rate is zero on one task. What do you suspect first?"* The task. Maybe the instructions are unclear or the check expects something that was never stated. Solve it by hand once to be sure it can be solved.
- *"What is the difference between a capability test and a regression test?"* The first holds hard tasks with a low pass rate and shows progress. The second holds solved tasks, should stay near 100%, and warns when something breaks.
- *"Can an agent cheat?"* Yes, for example by editing the tests or finding the answer in a leftover file. Hide the checks, reset the environment for each run, and read some of the successes too.

**Sources:** [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), [τ-bench](https://arxiv.org/abs/2406.12045)

## What do pass@k and pass^k measure?
<!-- id: agent-reliability | related: agent-evaluation, agent-benchmarks, stat-bootstrap -->

pass@k is the chance that at least one of k attempts succeeds. pass^k is the chance that all k attempts succeed. The first fits tasks where you can try several times and pick a winner, such as code with tests. The second fits agents that act for customers, where each run counts.

With success rate $p$ for one task and independent attempts:

$$\text{pass@}k = 1 - (1 - p)^k \qquad \text{pass}^k = p^k$$

**Example:** An agent solves a task 80% of the time.

| k | pass@k | pass^k |
| --- | --- | --- |
| 1 | 80.0% | 80.0% |
| 3 | 99.2% | 51.2% |
| 8 | almost 100% | 16.8% |

The same agent looks excellent or unreliable, depending on the metric.

**Follow-ups:**

- *"Can you apply the formula to the average success rate of all tasks?"* No. Compute the value for each task, then average. If half of the tasks always pass and half always fail, pass^8 is 50%. The formula with the average of 50% would give 0.4%.
- *"How do you estimate it from a few runs?"* With n runs and c successes for a task, use $\binom{c}{k} / \binom{n}{k}$, the share of groups of k runs that all pass. For 4 successes in 5 runs and k = 3, that is 4 / 10 = 40%.
- *"Does temperature 0 make an agent reliable?"* It reduces variation, but does not promise identical output, and it does not make a wrong answer right. Small changes in tool results still lead to other paths.

**Sources:** [τ-bench](https://arxiv.org/abs/2406.12045), [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

## Which agent benchmarks should you know, and what are their limits?
<!-- id: agent-benchmarks | related: agent-evaluation, agent-reliability, llm-evaluation, agent-design-coding -->

They differ by what the agent acts on: code, a shell, websites, a desktop, or a conversation with rules. They are useful for comparing models. They do not tell you how your agent does on your tasks, and public ones wear out as their content enters training data.

| Benchmark | Task | How it is graded |
| --- | --- | --- |
| SWE-bench | Fix real GitHub issues in Python projects | The project's tests |
| Terminal-Bench | Hard tasks in a command line | Tests |
| τ-bench | Serve a simulated customer under a policy | Final state of the database, and the replies contain the required information |
| GAIA | Questions that need browsing, files and several steps | Short answer, nearly exact match |
| WebArena | Tasks on working copies of websites | Checks of the final state. Text answers by exact match, required words, or a language model |
| OSWorld | 369 tasks with desktop and web apps | A script for each task |
| BrowseComp | Facts that are hard to find on the web | An AI model judges if the short answer matches the reference |
| AgentDojo | Normal tasks with prompt injection attacks | Task success and attack success |

**Example:** SWE-bench Verified has 500 problems that people had checked. OpenAI stopped reporting it: in an audit of 138 problems that its model often failed, 59.4% had flawed tests or descriptions, and models had seen some solutions in training. It then recommended SWE-bench Pro, but withdrew this in July 2026 after its own audit estimated that about 30% of those tasks are broken too (checked December 2026).

**Follow-ups:**

- *"Two teams report different scores for the same model. Why?"* The score belongs to the model and the harness together: prompt, tools, number of attempts, step limit and budget. Compare only with the same setup.
- *"How do you notice contamination?"* The model solves old tasks much better than new ones of the same difficulty, or repeats details that the task never mentions.
- *"What would you use for your product?"* A small private set from real cases. Public benchmarks help to choose which models to test.

**Sources:** [SWE-bench](https://arxiv.org/abs/2310.06770), [Why OpenAI no longer evaluates SWE-bench Verified](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/), [OpenAI's audit of SWE-bench Pro](https://openai.com/index/separating-signal-from-noise-coding-evaluations/), [τ-bench](https://arxiv.org/abs/2406.12045), [Terminal-Bench](https://arxiv.org/abs/2601.11868), [GAIA](https://arxiv.org/abs/2311.12983), [WebArena](https://arxiv.org/abs/2307.13854), [OSWorld](https://arxiv.org/abs/2404.07972), [BrowseComp](https://arxiv.org/abs/2504.12516), [AgentDojo](https://arxiv.org/abs/2406.13352)

## What do you log so that you can debug an agent?
<!-- id: agent-tracing | related: agent-evaluation, agent-failures, agent-multi-agent-failures, llm-monitoring -->

Log each run as a trace: a tree of steps, with one entry for each model call and each tool call. With the exact input and output of each step, you can find the first step that went wrong. The final answer alone does not show it. Metrics then summarize many traces.

| Level | Fields |
| --- | --- |
| Run | Run id, user or session id, version of prompt, tools and model, result, total cost and time |
| Model call | Full input, output, tokens (also cached ones), latency, stop reason |
| Tool call | Name, arguments, result or error, duration, attempt number |
| Agent call | Parent step, task text, returned result |

OpenTelemetry has conventions for these spans, with names such as `invoke_agent` and `execute_tool`. As of December 2026, they are still marked as in development, so names can change.

**Example:** A user says that the agent "ignored" an attached file. The trace shows that the file tool returned an empty text with no error, because the PDF was a scan. The model never saw the content. The fix belongs in the tool: detect empty text and return an error.

**Follow-ups:**

- *"Traces hold private data. What do you do?"* Remove or mask personal fields before storing, limit who can read them, set a deletion date, and keep only metadata where the content is not needed.
- *"Which alerts would you set?"* Success or handover rate, errors per tool, steps per run, cost per run, slowest 5% of the runs, and runs that hit a limit.
- *"Can you replay a run?"* Yes, if you stored tool results. Feed the saved results back in and change one thing, such as the prompt. As soon as the agent takes another path, you need live or simulated tools.

**Sources:** [OpenTelemetry conventions for generative AI](https://github.com/open-telemetry/semantic-conventions-genai), [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
