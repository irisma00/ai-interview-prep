# Memory and context

## What is context engineering?
<!-- id: agent-context-engineering | related: agent-compaction, agent-memory, agent-prompt-caching, agent-too-many-tools, llm-context -->

Context engineering means choosing what the model sees at each step: instructions, tool definitions, examples, retrieved text, history and notes. Prompt engineering writes one good instruction. Context engineering manages the whole input over many steps. The aim is the smallest set of tokens that lets the model take the next step well.

More is not better. Studies find that models use information less reliably as the input grows, and that facts in the middle can be missed more often than those at the start or the end.

| Move | What it does |
| --- | --- |
| Select | Load a file or passage when it is needed, and keep only its path until then |
| Shorten | Cut long tool results, drop old ones, summarize finished work |
| Store outside | Write notes, plans and large results to files |
| Separate | Give a subtask to an agent with its own clean context |
| Order | Stable parts first, current goal and newest facts at the end |

**Example:** A log search returns 80,000 tokens. Instead, the tool saves the output to a file and returns the path, the number of lines and the 20 lines around the first error. The agent can open more if it needs to.

**Mock interview:**

**Interviewer:** Your agent works well for ten steps and gets confused after fifty. The context window is not full. What is going on?

**Candidate:** The window is a hard limit, but quality drops earlier. After fifty steps, most of the input is old tool output. The goal is one line far away at the top. I would first look at what fills the context, by type.

**Interviewer:** It is 85% tool results.

**Candidate:** Then I start there. Most old results are never used again. I replace them with a short line: which call it was, and where the full output is stored. The agent can fetch it again. That loses little, compared with a summary of everything.

**Interviewer:** And the goal?

**Candidate:** I keep a checklist of the task and place the current version near the end of the input. The agent updates it as it works. This helps against drift.

**Interviewer:** Would a model with a larger window solve it?

**Candidate:** It would delay the hard limit, and I would pay more per step. It does not remove the noise. I might still use it, but I would test on the long tasks first.

**Interviewer:** If you edit old messages, what happens to your prompt cache?

**Candidate:** Right, that is the cost. The cache matches from the start of the prompt, so a change in the middle means everything after it is processed again. I would not clear results at each step. I would do it rarely and in large batches, when a threshold is reached.

**Interviewer:** How do you know that your cleaning does not hurt?

**Candidate:** I run long tasks with and without it and compare success, tokens and cost. I also check how often the agent repeats a call whose result I removed. If that happens a lot, I am removing too much.

**Follow-ups:**

- *"Should failed attempts stay in the context?"* Usually yes, in short form. If the model sees what failed, it is less likely to try it again.
- *"How long should the system prompt be?"* As short as it can be while still covering the behavior you need. Test it with the shortest version first, and add a rule when a real failure shows the need.

**Sources:** [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), [Context rot](https://www.trychroma.com/research/context-rot), [Lost in the middle](https://arxiv.org/abs/2307.03172), [Context engineering lessons from Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus)

## The conversation no longer fits the context window. What are the options?
<!-- id: agent-compaction | related: agent-context-engineering, agent-memory, agent-long-running, agent-code-trim -->

Start with the cheapest loss: remove old tool results, since they can be fetched again. If that is not enough, summarize the older part and continue with the summary plus the newest messages. Keep the system prompt, the task and open decisions word for word. Cutting the oldest messages blindly is simple, but it can remove the goal or split a tool call from its result.

| Option | Keeps | Risk |
| --- | --- | --- |
| Sliding window | Newest messages | Forgets early decisions |
| Clear old tool results | All reasoning and decisions | Agent may fetch the same data again |
| Summary (compaction) | Main facts and decisions | A detail that matters later is lost |
| Notes in files | What the agent chose to write down | Notes are incomplete or never read |
| Subagent | Only the result of the subtask | Caller cannot see how it was reached |

**Example:** A coding agent reaches 80% of its window. The summary keeps the goal, the files changed, the failing test, the two approaches that did not work and the user's rule "do not touch the public API". It drops the full text of 30 files, because they are still on disk.

**Follow-ups:**

- *"What does a good summary contain?"* The goal, constraints from the user, decisions with reasons, current state, open problems, next step, and paths to the details.
- *"How do you test it?"* Compact real long runs in the middle and continue. Compare the success rate with runs that were not compacted, and ask questions about facts from the removed part.
- *"When should it start?"* Before the window is full, since the summary itself needs room, and quality may already be falling.

**Sources:** [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), [Context editing](https://platform.claude.com/docs/en/build-with-claude/context-editing)

## Which kinds of memory does an agent need, and how do you build them?
<!-- id: agent-memory | related: agent-context-engineering, agent-compaction, agent-long-running, agent-agentic-rag, llm-chatbots -->

Short-term memory is the current context: the task, the history and recent results. Long-term memory is stored outside the model and loaded when it is relevant, so it survives the session. Building the storage is easy. The hard parts are deciding what to write, finding it at the right moment, and correcting or deleting it.

| Type | Holds | Example | Typical storage |
| --- | --- | --- | --- |
| Working | The current task | Plan, last results | Context window |
| Episodic | What happened | "Last week's import failed on empty dates" | Log with search |
| Semantic | Facts and preferences | "Prefers metric units" | Key and value, documents, vector index |
| Procedural | How to do things | Steps of the release process | Instruction files, code |

**Example:** A user tells a travel agent: "I am allergic to nuts." The agent stores this as a fact with the date and the source. Three months later, it books a flight and adds the allergy to the meal request. When the user says "that was a wrong diagnosis", the entry is replaced, not joined by a second one.

**Mock interview:**

**Interviewer:** Design a memory for an assistant that talks to the same person for months.

**Candidate:** First I would ask what it should remember. I see three things: stable facts and preferences, open tasks, and past conversations that the user may refer to.

**Interviewer:** Take the preferences.

**Candidate:** A small structured profile: a key, a value, when it was said, and in which conversation. It is short, so I can load it at the start of each session with no search.

**Interviewer:** And the past conversations?

**Candidate:** Too long to load. After each session, I store a summary and index it with the full text behind it. The assistant gets a search tool for it. If the user says "the restaurant we talked about", it searches.

**Interviewer:** How do you rank what the search returns?

**Candidate:** By relevance to the current message first, then by age and importance. The Generative Agents paper adds up these three scores. For a personal assistant, I would mark importance with rules at first, for example health and money are high.

**Interviewer:** The user moved from Rome to Oslo. Your memory has both cities.

**Candidate:** That is an update problem. When I write a new fact, I look for existing entries with the same key. If they conflict, the newer statement by the user wins, and the old one is closed with an end date. Hmm, and "I'm in Oslo this week" is not a move, so the step that writes must tell a temporary state from a lasting fact. If unsure, it asks.

**Interviewer:** What can go wrong with memory that would not happen without it?

**Candidate:** Errors become permanent. A wrong guess in one chat affects all later ones. An attacker can also plant an instruction through a web page that the assistant reads and stores. So I store only facts from the user, not from tool results, unless the user confirms. The user can see, edit and delete everything, and one user's memory is never searched for another.

**Interviewer:** How do you evaluate it?

**Candidate:** With long scripted conversations and questions at the end: facts said once, facts that changed, facts that were never said. For the last group, the right answer is that it does not know. I also measure whether answers get worse when unrelated memories are loaded.

**Follow-ups:**

- *"Is a vector database required?"* No. A file or a table is enough for a small memory, and it is easier to read and fix. Add search when it no longer fits into the context.
- *"What did MemGPT propose?"* It treats the context window like the fast memory of an operating system. The model moves information between the window and outside storage with function calls.
- *"When should memory be written?"* Either during the conversation through a tool, which is immediate but distracts, or afterwards in a separate step, which can look at the whole session.

**Sources:** [Generative Agents](https://arxiv.org/abs/2304.03442), [MemGPT](https://arxiv.org/abs/2310.08560), [Persistence in LangGraph](https://docs.langchain.com/oss/python/langgraph/persistence)

## How does an agent work for hours, over many context windows?
<!-- id: agent-long-running | related: agent-compaction, agent-memory, agent-durable-execution, agent-planning, agent-design-coding -->

Keep the state of the work outside the model, in a form that a fresh context can pick up. Each session reads the state, finishes one small piece, checks it, and writes down what changed. The model may forget everything between sessions, but the files, the task list and the version history do not.

What to keep outside:

- A list of work items, each with a check that shows when it is done.
- A progress note: what was done, what failed, what comes next.
- The work itself, saved after each finished item, for example as commits.
- A script that starts the environment and runs a basic test.

**Example:** An agent has to move 120 pages to a new design. The list has 120 entries, all open. Each session takes the next open page, moves it, compares a screenshot, commits, and marks it. A crash on page 57 loses at most that one page.

**Follow-ups:**

- *"Which failures are typical?"* The agent tries to do everything at once and runs out of context half way, or a later session sees some progress and declares the whole job done. Small items with checks work against both.
- *"Who may mark an item as done?"* Best the harness, after the check passes. If the agent does it, it should not be able to change the check.
- *"When should a person look in?"* At milestones, and when the agent is blocked or its assumptions have changed. A short report with evidence is easier to review than a transcript.

**Sources:** [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
