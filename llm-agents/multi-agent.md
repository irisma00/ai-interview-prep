# Multi-agent systems

## When do several agents work better than one?
<!-- id: agent-multi-agent-when | related: agent-multi-agent-patterns, agent-multi-agent-failures, agent-context-engineering, agent-cost-latency, agent-design-research -->

Use several agents when the task splits into independent parts that can run in parallel, when the material is too large for one context, or when parts need different tools or rights. Use one agent when the steps depend on each other or on shared details, as in most coding tasks. Start with one agent and split only when a measurement shows the need.

| Sign | One agent | Several agents |
| --- | --- | --- |
| Structure | Each step builds on the last | Parts do not need each other |
| Main work | Writing one consistent result | Reading and searching widely |
| Context | Fits into one window | Far larger than one window |
| Value of the task | Low or medium | High enough to pay for many more tokens |

Published results support both sides. Anthropic reports that a lead agent with subagents beat a single agent by 90.2% on its internal research test, and that its multi-agent systems use about 15 times the tokens of a chat. A study with 260 configurations found changes from +80.8% on financial reasoning that splits well to −70.0% on sequential planning, compared with one agent.

**Example:** "Find the opening hours and ticket prices of 60 museums" splits into 60 lookups, so parallel agents help. "Refactor this module" does not: two agents that edit related functions make choices that do not fit together.

**Mock interview:**

**Interviewer:** A team shows you a design with a planner, a coder, a tester and a reviewer agent. What do you say?

**Candidate:** I ask what a single agent with the same tools achieves. The roles copy a human team, but people split work because each knows and can do only so much. One model can do all four jobs. The split only adds places where information gets lost.

**Interviewer:** So there is no use for the reviewer?

**Candidate:** That one I might keep. A reviewer with a fresh context has not seen the reasoning of the coder, so it is less likely to accept a mistake for the same reason. It reads the result and the requirements and returns comments. It does not need to edit anything.

**Interviewer:** When would you use parallel agents?

**Candidate:** For reading. If a question needs 50 documents, five agents read ten each and return short findings. The lead agent sees five summaries and not 50 documents. Reading in parallel is safe because nobody changes anything. Writing in parallel is where conflicts start.

**Interviewer:** What do you lose?

**Candidate:** Details and money. The lead sees only what the others report, so each must return sources, and I let it open the original when something matters. The token cost is a multiple. For a question worth a few cents, that makes no sense.

**Interviewer:** How would you decide it with data?

**Candidate:** Same tasks, same tools and, this matters, the same token budget. Otherwise I only show that more tokens help. I compare success, cost and time, and split the results by task type.

**Follow-ups:**

- *"Does adding a stronger model beat adding agents?"* Often it is the simpler thing to try first. The study above also found that coordination brings less once a single agent is already good at the task.
- *"What do subagents protect the main agent from?"* From noise. Failed searches and long pages stay in the subagent's context.

**Sources:** [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system), [Towards a science of scaling agent systems](https://arxiv.org/abs/2512.08296), [Don't build multi-agents](https://cognition.com/blog/dont-build-multi-agents)

## How can agents be organized, and what is a handoff?
<!-- id: agent-multi-agent-patterns | related: agent-multi-agent-when, agent-workflow-patterns, agent-a2a, agent-design-support -->

The main choice is who owns the conversation. With a manager, one agent stays in charge and calls the others like tools. With a handoff, control moves to another agent, which then talks to the user itself. A manager gives one consistent answer. A handoff keeps each agent's instructions short.

| Pattern | Control | Good for |
| --- | --- | --- |
| Manager with specialists as tools | Stays with the manager | One answer from several results |
| Handoff | Moves to the specialist | Support with separate topics |
| Pipeline | Fixed order in code | Stages that never change |
| Parallel with merge | Code or a lead agent | Independent parts |
| Shared board | Agents read and write common state | Open-ended work, hard to predict |

**Example:** A triage agent finds out that the user wants a refund and hands off to the refund agent. The handoff contains the order number, the reason and what the user has already tried, so that nobody asks twice.

**Follow-ups:**

- *"What must a task for a subagent contain?"* The goal, what is out of scope, which sources and tools to use, the format of the result, and a budget. "Research the chip market" is too vague: two agents will do the same work.
- *"How do agents share large results?"* Through files or a database, and they pass a reference. Text that is retold by each agent on the way loses details.
- *"What prevents endless handoffs?"* A limit on their number, and a rule that an agent may not hand back without new information. After that, a person takes over.

**Sources:** [Orchestrating multiple agents, OpenAI Agents SDK](https://openai.github.io/openai-agents-python/multi_agent/), [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)

## Why do multi-agent systems fail?
<!-- id: agent-multi-agent-failures | related: agent-multi-agent-when, agent-multi-agent-patterns, agent-tracing, agent-failures -->

Mostly because of the system around the models: unclear tasks, information that is not passed on, and missing checks of the result. A study of more than 1,600 annotated runs from seven frameworks groups the failures into 14 types in three categories.

| Category | Typical failures | What helps |
| --- | --- | --- |
| System design | Ignores the task or role, repeats steps, does not know when to stop | Clear task text, limits, stop conditions in code |
| Agents work against each other | Wrong assumptions instead of questions, withheld information, drifting off topic | Structured messages, shared facts, a way to ask |
| Checking the result | Stops too early, no check, wrong check | Tests or a checker that looks at the goal, not only at the form |

**Example:** One agent books a room for an event and reads that the building closes at 18:00. It reports only "room booked". Another agent plans the closing talk for 18:30. Each agent looks fine alone. The failure is only visible in the full trace.

**Follow-ups:**

- *"How do you find the agent that caused a failure?"* Trace the whole run with parent and child steps. Go back from the wrong result to the first step whose input was right and whose output was wrong.
- *"Will a better model fix it?"* Only in part. A missing message or a missing check stays missing.
- *"How do errors spread?"* If agents only pass on results, a mistake is taken as fact by the next one. A central check before merging catches more.

**Sources:** [Why do multi-agent LLM systems fail?](https://arxiv.org/abs/2503.13657), [Towards a science of scaling agent systems](https://arxiv.org/abs/2512.08296)

## What is the A2A protocol, and how does it relate to MCP?
<!-- id: agent-a2a | related: agent-mcp, agent-multi-agent-patterns -->

Agent2Agent (A2A) is an open protocol with which agents from different teams or vendors find each other and exchange tasks. MCP connects one agent to tools and data. A2A connects an agent to another agent that keeps its own tools, memory and reasoning private. A system can use both.

| | MCP | A2A |
| --- | --- | --- |
| Other side | Tool or data source | Independent agent |
| Unit of work | A request, such as one tool call | A task with an id and a state |
| Discovery | List of tools | Agent card: a JSON file with skills, address and login method |
| Long work and questions back | Through extra requests and an extension for tasks | Built in: a task can wait for input, stream updates, or fail |

As of December 2026, the released version of the A2A specification is 1.0.

**Example:** A travel agent books hotels through its own MCP tools. For the visa, it sends a task to the agent of a visa service. That agent answers "input required: passport number". The travel agent asks the user and continues the same task.

**Follow-ups:**

- *"Could you offer the other agent as a tool?"* Yes, and for a short call with one answer that is simpler. A2A pays off for long tasks, questions back and agents that you do not control.
- *"Do agents inside one application need A2A?"* Usually not. Function calls or a queue do the job.
- *"What about trust?"* An answer from another agent is untrusted input. Check it, limit what it can trigger, and use normal service authentication.

**Sources:** [A2A specification](https://a2a-protocol.org/latest/specification/), [A2A and MCP](https://a2a-protocol.org/latest/topics/a2a-and-mcp/)
