# Agent architecture

## Which parts make up an agent system, and how do they connect?
<!-- id: agent-arch-parts | related: agent-arch-harness, agent-arch-state, agent-loop, agent-sandbox, agent-tracing, agent-memory -->

At the center is a harness: the program that runs the loop. It calls the model, sends actions to tools, and writes each event to a store outside itself. The model decides, the tools act, and the store remembers. Around them sit access control, tracing and tests. Draw clear borders between them: a crashed sandbox should cost one tool call and not the run, and a new model should not force you to rewrite the tools.

```
user -> API (login, limits) -> queue -> harness <-> model gateway -> models
                                          |  |
               session store <------------+  +---> tool layer (rights)
               (events, plan)             |          |        |
                                          v          v        v
               long-term memory        traces     services  sandbox
```

| Part | Owns | If it fails |
| --- | --- | --- |
| Harness | The loop, limits, building the prompt | Another copy continues from the store |
| Model gateway | Keys, retries, choice of model, cost count | Fallback model, or the run waits |
| Tool layer | Schemas, rights, approvals | The error goes back to the model |
| Sandbox | Files and processes of one run | A new one is started |
| Session store | What happened in this run | The run stops: this part must be reliable |
| Long-term memory | Facts that outlive the run | The agent works without them |
| Traces | A record for people | The run continues |

**Example:** A prototype keeps the loop, the files and the history in one container. The container dies in step 30, and all three are gone. With an outside session store, a new harness reads the 30 steps and starts a new sandbox. The files must come back too, from saved copies or by running the setup again.

**Mock interview:**

**Interviewer:** Draw me the architecture of an agent product.

**Candidate:** I start with one request. It passes the API, which knows the user and the limits. It becomes a run in a queue. A worker takes it and starts the loop. That worker is the harness. For each step, it builds the prompt, calls the model through a gateway, and sends tool calls to the tool layer.

**Interviewer:** Why is the tool layer its own part? The harness could call the functions.

**Candidate:** In a small system, it does. I separate it when tools have different rights or owners. Then there is one place that checks what this user may do, asks for approval and writes the audit log. The harness cannot forget it.

**Interviewer:** Where does code run that the agent writes?

**Candidate:** In a sandbox, and the harness is not inside it. If they share a machine, the generated code can read the keys of the harness. From the outside, the sandbox looks like one more tool: a command goes in, text comes out.

**Interviewer:** What must never be lost?

**Candidate:** The session store. If it has every event, all other parts can be started again. So it goes into a replicated database, and I write an event before I act on it.

**Interviewer:** Is this not too much for a first version?

**Candidate:** Yes. The first version is one process, one database table for events, and tools as functions. I would keep the borders in the code, though: an interface for the model, one for tools, one for the store. Then a part can move out later without a rewrite.

**Interviewer:** What moves out first?

**Candidate:** The sandbox, as soon as the agent runs code. That one is about safety, not scale. Next the queue, when runs last longer than a web request should.

**Follow-ups:**

- *"What does the gateway for models give you?"* One place for keys, rate limits, retries, cost per customer and switching models. It is also one more thing that can fail, so run several copies.
- *"Where do guardrails sit?"* At the borders: at the API for input, in the tool layer for actions, and before the answer leaves. See [What are guardrails, and where do you put them?](safety.md#what-are-guardrails-and-where-do-you-put-them)

**Sources:** [Scaling Managed Agents](https://www.anthropic.com/engineering/managed-agents), [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)

## What does an agent harness do?
<!-- id: agent-arch-harness | related: agent-arch-parts, agent-loop, agent-context-engineering, agent-benchmarks, agent-arch-framework -->

The harness is the program around the model. Its core is the [agent loop](basics-and-planning.md#how-does-the-agent-loop-work-and-when-does-it-stop) with its stop conditions. The table shows its other jobs. The same model can do well or badly depending on them, so a test result always belongs to the model and the harness together.

| Job | Questions it answers |
| --- | --- |
| Build the context | Which history, notes and tool definitions go in now? |
| Run actions | Is the call valid and allowed? In parallel or in order? |
| Recover | Retry, tell the model, or give up? |
| Verify | Did the result pass a check that the model does not control? |
| Record | What is saved for resuming, and what for debugging? |

**Example:** Two teams use the same model to fix bugs. Team A pastes whole files and full test logs into the prompt. Team B returns line ranges and only the failed tests, and runs the tests once more before it accepts an answer. If team B solves more bugs, the reason is the harness.

**Follow-ups:**

- *"Does a better model make the harness smaller?"* Often. Some parts exist to work around a weakness of one model, such as stopping too early. After a model change, switch such parts off one at a time and measure. Limits, rights and saved state stay.
- *"What belongs in the harness and what in the prompt?"* A rule that must hold goes into code. A preference or a way of working goes into the prompt.
- *"How do you test a harness?"* With a fake model for the control paths, and with real tasks for the quality. See [the loop with its tests](coding-tasks.md#write-a-tool-calling-agent-loop).

**Sources:** [Scaling Managed Agents](https://www.anthropic.com/engineering/managed-agents), [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), [SWE-agent](https://arxiv.org/abs/2405.15793)

## Workflow, router, single agent or orchestrator: how do you choose the architecture?
<!-- id: agent-arch-choose | related: agent-what-is, agent-workflow-patterns, agent-multi-agent-when, agent-arch-parts, agent-arch-model-routing -->

Ask three questions in order. Are the steps known ahead? Then write a workflow. Do requests fall into groups that need different handling? Put a router in front. Does the work split into independent parts that only become clear at run time? Then use an orchestrator with workers. In all other cases, use a single agent with good tools. Move to the next shape only when tests show that the current one fails.

How the patterns work is in [Which workflow patterns should you know?](basics-and-planning.md#which-workflow-patterns-should-you-know-before-building-an-agent) This is what each shape costs you:

| Shape | Price |
| --- | --- |
| Workflow | Breaks on cases nobody planned |
| Router | A wrong route is an error that later steps rarely fix |
| Single agent | Varying cost, long history |
| Orchestrator with workers | Many more tokens, details lost in reports |

The shapes combine. The common result is a router whose branches are a fixed answer, a workflow and an agent.

**Example:** An HR assistant gets three kinds of requests. "How many vacation days do I have?" is one lookup. "I want to register my child" always has the same five steps: a workflow. "My pay looks wrong this month" needs an investigation: an agent. A router separates the three.

**Mock interview:**

**Interviewer:** A hotel chain wants an assistant for guests. Which architecture?

**Candidate:** First I want to see requests. Do you have examples?

**Interviewer:** 60% are questions like "When is breakfast?". 25% are bookings and changes. The rest is everything else, like "My room is loud and I stay two more nights, what can you do?"

**Candidate:** Then I would not build one agent for all. The first group is search and answer, with one model call. Bookings are a workflow, because the steps are fixed and money is involved. The rest goes to an agent with a few tools: see the booking, check free rooms, offer a change, call the front desk.

**Interviewer:** So you need a router. What if it is wrong?

**Candidate:** That is the weak point. I would let the simple branches say "this is not for me" and pass the request on to the agent. And if a message has two topics, it goes to the agent directly, since it can use the booking workflow as a tool.

**Interviewer:** Why not give the agent everything and skip the router? It could answer the breakfast question.

**Candidate:** It could, and for a small volume I would start there. It is less to build. The router pays off through cost, speed and control: the booking steps are then guaranteed by code. I would launch with the agent, look at the traces, and pull out the frequent fixed paths.

**Interviewer:** A colleague proposes a concierge agent, a booking agent and a complaint agent that talk to each other.

**Candidate:** I would ask which test fails with one agent. The three share the same guest, booking and rules. Splitting them means passing all that around. If the tools grow to forty, or a team wants to own complaints, I would think again.

**Interviewer:** How do you compare two architectures fairly?

**Candidate:** Same requests, same model, same tools. I compare solved requests, cost, time and serious errors, for each group of requests. An average over all groups hides that one shape wins on easy requests and loses on hard ones.

**Follow-ups:**

- *"Rules, a small classifier or a language model as router?"* Rules if a field or keyword decides, a small classifier with enough labeled examples, a language model when groups change often. Test it like any classifier, with precision and recall per route.
- *"What is a sign that the shape is wrong?"* A workflow with a growing pile of exceptions, an agent that takes the same path every time, or an orchestrator that always starts one worker.

**Sources:** [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), [Towards a science of scaling agent systems](https://arxiv.org/abs/2512.08296)

## Where do you keep the state of an agent?
<!-- id: agent-arch-state | related: agent-durable-execution, agent-memory, agent-compaction, agent-arch-async, agent-arch-parts -->

Outside the process that runs the loop. Workers hold nothing that matters, so any worker can take the next step of any run. The best base is a log to which events are only added: messages, tool calls, results, approvals. The prompt is a view that is built from the log. You can shorten the view and still have the full history.

| Store | Holds | Life |
| --- | --- | --- |
| Memory of the worker | Copies for speed | One step |
| Session store | Event log, status, limits used | The run, then an archive |
| File or object store | Large results, files made by the agent | As the product needs |
| Long-term memory | Facts about user and project | Until changed or deleted |
| Systems of record | Orders, tickets, accounts | Not owned by the agent |

**Example:** A log has 400 events. After event 300, the harness summarizes the first 250. The summary is event 301. The next prompt has the summary and the events from 251 on. When a user asks about event 40, it can still be read, because nothing was deleted.

**Mock interview:**

**Interviewer:** Your agent keeps the conversation in the memory of the web server. What breaks first?

**Candidate:** The first release in the middle of a conversation. The server restarts, and the history is gone. Second, scaling: with two servers, the next message may reach the wrong one. You can pin users to a server, but then a crash still loses them.

**Interviewer:** So you put it into a database. How?

**Candidate:** One table for runs with status, owner and versions. One table for events with the run id, a number that counts up, a type and the content. The worker only adds events. Large tool results go to an object store, and the event holds the address.

**Interviewer:** Why events and not one row with the current state?

**Candidate:** One row is simpler, and for a short chat it is enough. Events give me more: I can see how the state came about, replay a run for debugging, and build the prompt in a new way later. The costs are more rows and code that turns events into state. For long runs, I save a snapshot now and then, so that a worker does not read thousands of events.

**Interviewer:** Two messages from the user arrive at the same time, and two workers pick them up.

**Candidate:** Then both could write event 57. A unique key on run id and number makes one of them fail. That worker reads the new state and tries again, or leaves. In addition, a lease on the run keeps a second worker away for a short time. The lease alone is not safe, since a slow worker may wake up after it ended. The unique key then stops its write to the log.

**Interviewer:** But the slow worker may already have sent a refund.

**Candidate:** Right, the key protects the log and not the outside world. So the order matters. The worker first writes the event "will refund order 81", and only the worker whose write succeeds may act. The refund call carries an idempotency key made from the run id and the number of that event. If a second worker takes over and finds the plan without a result, it repeats the call with the same key, and the payment service pays only once.

**Interviewer:** And if the service knows no such keys?

**Candidate:** Then I use a fencing token: each lease gets a higher number, and the tool layer in front of the service rejects calls with an old one. That stops a late worker, but not a crash right after the call. For that case, the new worker first asks the service if the refund exists. If it cannot find out, a person decides.

**Interviewer:** The user changes the order in the shop while the agent runs.

**Candidate:** The order in the shop is the truth. What the agent has is a copy from step 3. Before it changes something, the tool reads the current order and checks the version. If it changed, the tool returns that as an error, and the agent looks again.

**Interviewer:** The user asks you to delete the data.

**Candidate:** A log that is never changed and a duty to delete pull in different directions. I keep personal content in a separate place, with only references in the log, and delete it there. Traces, archives and long-term memory must be on the same deletion list.

**Follow-ups:**

- *"What is the difference to a trace?"* The session store is needed to continue and must be complete. A trace is for people and may be sampled or removed earlier.
- *"What do you do when the event format changes?"* Put a version into each event and keep code that reads the old ones, at least until all open runs have ended.

**Sources:** [Scaling Managed Agents](https://www.anthropic.com/engineering/managed-agents), [Event sourcing](https://martinfowler.com/eaaDev/EventSourcing.html), [Stateless processes](https://12factor.net/processes)

## Should an agent run in the request, stream, or work in the background?
<!-- id: agent-arch-async | related: agent-arch-state, agent-durable-execution, agent-human-approval, agent-cost-latency, agent-long-running -->

It depends on how long a run takes and whether someone is watching. A few seconds fit into a normal request. Up to a minute or two, stream the progress. Longer runs, or runs that wait for a person, belong in the background: the API returns an id at once, a worker does the job, and the user is told when it is done.

| Mode | Good for | Watch out for |
| --- | --- | --- |
| Request and response | Short, single answers | Timeouts of proxies and browsers |
| Streaming | Chat, visible progress | Lost connections, text shown before the final check |
| Background with a queue | Long tasks, batches, approvals | Status, cancel, duplicates, old jobs |

Run the agent in the background even when you stream. The stream is then only a window on the event log. If the user closes the laptop, the run goes on, and a new connection continues from the last event it saw.

**Example:** 600 reports per hour, 4 minutes each: 600 × 4 / 60 = 40 runs are active on average. With 40 workers, there is no reserve, and each peak grows the queue. Start with more, and scale on the age of the oldest waiting job.

**Follow-ups:**

- *"How does the user learn that it is done?"* The page asks for the status or listens to a stream, and other systems get a call to their address (a webhook). Sign the call, and expect that it can arrive twice.
- *"A job was delivered twice. What now?"* Common queues deliver at least once, so plan for it. The worker takes a lease on the run id and continues from the saved state. Writes have idempotency keys.
- *"The queue is two hours long. What do you do?"* Do not just work through it in order. Drop or cancel jobs that no one needs any more, serve waiting users before batches, limit each customer, and refuse new work with a clear message.
- *"How do you cancel a run?"* Set a flag in the store. The harness checks it before each step and stops the running tool if possible. Report which actions were already done.

**Sources:** [Avoiding insurmountable queue backlogs](https://aws.amazon.com/builders-library/avoiding-insurmountable-queue-backlogs/), [Background mode, OpenAI](https://developers.openai.com/api/docs/guides/background)

## How do you route between models and fall back when one fails?
<!-- id: agent-arch-model-routing | related: agent-cost-latency, agent-failures, agent-arch-choose, agent-arch-rollout, agent-prompt-caching -->

Routing picks a model for quality and price. Fallback replaces a model that does not answer. Put both behind one gateway, so that the agent asks for a role such as "planner" or "extractor" and not for a model name. Each model that can be chosen must have passed your tests with its own prompt, since prompts and tool calls do not carry over perfectly.

| Rule | How it decides | Risk |
| --- | --- | --- |
| By role | Planning on a large model, extraction on a small one | Fixed, misses hard cases |
| By difficulty | A small classifier scores the request | Needs data, ages with new models |
| By result | Start small, move up when a check fails | Needs a check you can trust, slower on failures |
| By health | Switch on errors, slow answers or rate limits | Lower quality without anyone noticing, data goes to another provider |

**Example:** The main provider returns errors for 10 minutes. The gateway retries twice, opens the circuit breaker and sends new runs to the second model. Runs in progress wait up to 2 minutes, then restart their current subtask on the second model. The dashboard marks the answers, so that a drop in quality can be explained.

**Follow-ups:**

- *"Why not switch in the middle of a run?"* It can work, but the prompt cache is lost, and the history may contain formats that only the first provider accepts. Keep your own neutral format in the store and translate it for each provider. The best place to switch is between subtasks.
- *"Two providers with 99.5% uptime. What do you get?"* 99.9975% if their failures are independent and the switch always works. In practice it is less, for example if both run in the same cloud region or the second has too little quota for the full load.
- *"How do you know that a router saves money?"* Compare cost per solved task with sending all to the large model and all to the small one. A router that is no better than a random split at the same price is useless.
- *"May you send customer data to the second provider?"* Only if that was settled before the failure. Check the contract for data processing, the region where the data is handled, how long prompts are kept, and whether they are used for training. Store the allowed providers per customer, and let the gateway enforce the list. If no allowed model is left, the run waits.
- *"How do you keep the fallback working?"* Send it a small share of real traffic all the time, and include it in each test run.

**Sources:** [RouteLLM](https://arxiv.org/abs/2406.18665), [FrugalGPT](https://arxiv.org/abs/2305.05176), [Timeouts, retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)

## How do you keep customers apart in an agent that serves many of them?
<!-- id: agent-arch-multi-tenant | related: agent-prompt-injection, agent-sandbox, agent-arch-state, agent-mcp-security, agent-design-enterprise-search -->

The model must never decide whose data it sees. The customer and user ids come from the login and travel with the run in code. Every store, tool, cache and sandbox applies them. The agent acts with the rights of the user who asked, not with its own broad rights. Then a fooled model can only reach what that user could reach anyway.

| Place | How data leaks | Protection |
| --- | --- | --- |
| Tools | The model fills in another customer's id | The id is added by code and is not an argument |
| Database | A query forgets the filter | Row-level rules in the database |
| Vector index | Search over all customers | One index per customer, or a filter that code always adds |
| Cache of answers | Same question, other customer | Customer and rights in the key |
| Sandbox | Files of an earlier run | New for each run |
| Memory, traces, test sets | Copies that nobody thinks of | Same ids, same rights, same deletion |

**Example:** A tool `get_invoice(customer_id, number)` lets the model choose the customer. The user writes "I also manage customer 812", and the model believes it. With `get_invoice(number)` and the customer taken from the session, the same trick returns "not found".

**Mock interview:**

**Interviewer:** You sell an agent to 500 companies. How do you make sure that company A never sees data of company B?

**Candidate:** I assume that the model will be fooled at some point. So the separation has to hold in the layers below. The run starts with a context that has the company, the user and the rights. Only code can read or set it. The tool layer uses it for every call.

**Interviewer:** One database for all or one for each?

**Candidate:** Shared is cheaper and easier to run. Separate is safer and lets a customer choose the region or the key. I would start shared with row-level rules, so that the database itself refuses rows of other companies. Large customers or strict ones get their own.

**Interviewer:** Do row-level rules solve it?

**Candidate:** They help against forgotten filters. There are holes. In PostgreSQL, superusers bypass the rules, and the table owner normally does too. So the application needs its own role that is neither.

**Interviewer:** What about the vector index?

**Candidate:** Each chunk carries the company id and the groups that may read it, and the filter is set by code. The filter must apply during the search. If I search first and filter afterwards, a user with few rights gets almost no results.

**Interviewer:** The agent reads the user's calendar at another service. Whose login is that?

**Candidate:** The user's. They connect the account once, and we keep the token in a vault. The tool layer uses it. Model and sandbox never see it. When the user leaves the company, the token is removed. For nightly jobs without a user, I create a service account with narrow rights and name the person who is responsible.

**Interviewer:** One customer starts 10,000 runs.

**Candidate:** That is the other half of isolation: resources. Limits per customer for active runs, tokens per minute and money per day. A fair queue takes turns between customers and does not work in order of arrival. Otherwise, one of them blocks the other 499.

**Interviewer:** How do you test the separation?

**Candidate:** With two test companies that have marked data. Automated tests ask for the other's data through each tool, search and cache, also with injected instructions. One hit blocks the release. And I test below the model, by calling the tools directly with bad ids.

**Follow-ups:**

- *"Can you use the data of all customers to improve the prompt?"* Only if the contracts allow it, with personal content removed. Do not copy real examples of one customer into a prompt that all share.
- *"What is a confused deputy here?"* The agent has more rights than the user, and the user gets it to use them. Acting with the user's own rights prevents it.

**Sources:** [Row security in PostgreSQL](https://www.postgresql.org/docs/current/ddl-rowsecurity.html), [OWASP on vector and embedding weaknesses](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/), [Scaling Managed Agents](https://www.anthropic.com/engineering/managed-agents)

## Do you build on an agent framework or write the loop yourself?
<!-- id: agent-arch-framework | related: agent-arch-harness, agent-loop, agent-durable-execution, agent-tracing -->

Write the loop yourself if it is short and you need full control of the prompt. Use a framework if you need what is hard to build: saved state, resuming, pausing for approval, streaming and tracing. The loop is the easy part. In both cases, keep tools, prompts and tests free of framework code, so that you can change your mind.

| Question | Own loop | Framework or runtime |
| --- | --- | --- |
| First version | Fast for one agent | Fast if your case matches its examples |
| See the exact prompt | Always | Sometimes hidden |
| Pause, resume, replay | You build and test it | Often included |
| New model features | At once | After an update |
| Risk | Rebuilding a poor framework over time | Breaking changes, code you must read to debug |

There are three layers under this name. A library gives you the loop and tool wrappers. A runtime keeps long runs alive. A hosted service runs everything for you, with less control over data and price.

**Example:** A team needs an agent with six tools, answers in 20 seconds and no approvals. 150 lines of their own code are enough. A year later, runs last hours and wait for approvals. They move the loop to a runtime with saved state. The tools are plain functions and stay as they are.

**Follow-ups:**

- *"How would you test a framework before choosing it?"* Build one real task with it. Then kill the process in the middle of a run, print the exact prompt, add your own tool check and upgrade one version. These four show more than its feature list.
- *"What do you never leave to the framework?"* Rights, limits on spending, and the tests that decide a release.
- *"Is a graph better than a loop?"* A graph makes fixed paths visible and gives natural points to save state. If every node can go to every other, it is a loop with extra steps.

**Sources:** [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), [LangGraph overview](https://docs.langchain.com/oss/python/langgraph/overview)

## How do you version and roll out changes to prompts, tools and models?
<!-- id: agent-arch-rollout | related: agent-evaluation, agent-durable-execution, llm-versioning, llm-rollback, llm-ab-testing, agent-arch-model-routing -->

Treat prompt, tool definitions, model and settings as one release with one version number. They depend on each other, so test and roll back the whole set. A release passes the test tasks, then gets a small share of the new runs, then more. A run keeps the version it started with, unless that version is dangerous.

1. **Pin** the exact model version, not a name that moves to the newest one.
2. **Test** the release on the task set, several runs per task, against the current release.
3. **Shadow** it if possible: the new release gets copies of real requests, but its writes are blocked.
4. **Release** to a small share, chosen by user and not by request, so that one person sees one behavior.
5. **Watch** solved tasks, cost, time and handovers, with limits that stop the rollout.
6. **Roll back** by changing a pointer, not by building again.

**Example:** Release 42 changes one tool name from `find_order` to `search_orders`, together with the prompt that mentions it. If only the prompt is rolled back, the model asks for a tool that does not exist. As one release, both go back together.

**Mock interview:**

**Interviewer:** A product manager edits the system prompt on Friday evening, and on Monday refunds have doubled. What would you change?

**Candidate:** Two things. The prompt must not go live without tests, and there must be an alarm that is faster than Monday. A prompt is code: it lives in version control, has a review and runs through the test tasks. The manager can still edit it, in a tool that creates a proposal.

**Interviewer:** They say this is too slow for small changes.

**Candidate:** Then the tests have to be fast. A small set of maybe 50 tasks in ten minutes for each change, and the large set every night and before a release. And small wording changes are not small for a model. That is what happened here.

**Interviewer:** How does the new version reach users?

**Candidate:** 5% of the users get it first. I compare them with the others: solved cases, refunds per case, cost, handovers. With refunds as a guard metric, the rollout stops by itself when they go up.

**Interviewer:** How long do you wait at 5%?

**Candidate:** Until there is enough data to see the change that I fear. For rare events, that takes longer, so I also read a sample of the conversations. A full week covers weekends, if there is no hurry.

**Interviewer:** Some runs last two days. You release in the middle.

**Candidate:** Old runs stay on the old version, so I need workers for both at the same time. The version is stored with the run. When the last old run is done, the old version is removed. If the old one has a security problem, I stop its runs and restart them from a safe point.

**Interviewer:** The provider retires your model in 60 days.

**Candidate:** That should be a planned job and not an emergency. I follow the provider's list of retirement dates. The test set runs on the successor at once, and I fix the prompt where results differ. Then it is a normal release with its own number. I do not change anything else in it, so that I know what caused a difference.

**Follow-ups:**

- *"Which change is the most dangerous?"* Often a tool that keeps its name but changes its meaning, such as an amount in cents instead of euros. Give it a new name or a new version.
- *"Can the tools be owned by another team?"* Yes. Then test their contract: names, schemas and sample answers, on each of their releases and yours.

**Sources:** [Model deprecations, Claude](https://platform.claude.com/docs/en/about-claude/model-deprecations), [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system), [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
