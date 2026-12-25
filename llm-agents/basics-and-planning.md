# Agent basics and planning

## What is an LLM agent, and how is it different from a workflow?
<!-- id: agent-what-is | related: agent-loop, agent-workflow-patterns, agent-tool-calling, llm-what-is, llm-chatbots -->

An agent is a language model that uses tools in a loop and decides itself what to do next, until the task is finished. In a workflow, the developer writes the path in code, and the model only fills in single steps. The difference is who controls the flow. Agents handle tasks whose steps are unknown in advance, but they cost more, take longer and are harder to test.

| | Single model call | Workflow | Agent |
| --- | --- | --- | --- |
| Who picks the next step | There is none | Your code | The model |
| Number of steps | 1 | Known or bounded by the code | Varies per task |
| Good for | Classify, rewrite, extract | Tasks with clear stages | Open tasks with feedback from tools |
| Main risk | Wrong text | A case that no branch covers | Errors that build up over many steps |

Use the simplest one that meets the quality target. An agent makes sense if the steps cannot be listed ahead, the result can be checked, and mistakes can be undone or caught.

**Example:** "Sort this email into one of six folders" is one call. "Read an invoice, check it against the order, then write a summary" is a workflow, since the three stages never change. "Find out why last night's data job failed" fits an agent: the next log file to open depends on what the last one said.

**Follow-ups:**

- *"Is a chatbot an agent?"* Not by itself. It becomes one when the model can choose actions, see their results and act again.
- *"Why not always use an agent?"* Every extra step adds cost, delay and a chance to fail. If each of 20 steps works 95% of the time and nothing gets repaired, only about 36% of the runs succeed.
- *"Can you mix the two?"* Yes, and that is common. A workflow handles the fixed parts and calls an agent for the one stage that needs judgment.

**Sources:** [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)

## How does the agent loop work, and when does it stop?
<!-- id: agent-loop | related: agent-what-is, agent-tool-calling, agent-failures, agent-code-loop -->

The program sends the model the task, the tool descriptions and the history so far. The model answers with text or with tool calls. The program runs the calls, adds the results to the history and asks again. The loop ends when the model answers without a tool call, or when a limit set by the program is reached.

The code around the model is often called the harness. It owns everything the model cannot be trusted to do alone:

| Stop condition | Why it is needed |
| --- | --- |
| Final answer without tool calls | The normal end |
| A check passes, such as the tests | Better evidence than the model saying it is done |
| Maximum steps, tokens, money or time | Bounds the damage of a run that goes nowhere |
| Same call repeated, or no progress | Catches loops before the budget is gone |
| Approval or missing information needed | The run pauses for a person |

**Example:** An agent must rename a function in a code base. Step 1: search for the name, 7 hits. Steps 2 to 4: edit three files. Step 5: run the tests, one fails. Step 6: fix the missed import. Step 7: run the tests, all pass. Step 8: answer. The program allowed up to 30 steps.

**Mock interview:**

**Interviewer:** Describe what happens inside an agent between the user's request and the answer.

**Candidate:** It is a while loop. I send the model the request with a list of tools. If it asks for a tool, my code runs it and appends the result to the messages. Then I call the model again with the longer history. When it replies without asking for a tool, that reply is the answer.

**Interviewer:** So the model decides when to stop. Do you trust that?

**Candidate:** Only partly. It can stop too early and claim success, or never stop. For the first case I check the result where I can. If the task was to fix a bug, the harness runs the tests itself and sends failures back into the loop. For the second case I set hard limits on steps, tokens and time.

**Interviewer:** Your logs show a run with 40 identical search calls. What happened?

**Candidate:** The search probably returned something the model could not use, like an empty list with no explanation, so it tried again. I would make the tool say why there were no hits and what to change. I would also count identical calls in the harness. After three, it tells the model that repeating will not help. If that fails, it ends the run.

**Interviewer:** What does the user see when a limit is hit?

**Candidate:** Not an invented answer. I return a clear status, what was finished and what is open. And I save the state, so that a person or a later run can continue instead of starting over.

**Interviewer:** How would you test this loop without paying for a model?

**Candidate:** I replace the model with a fake that plays back a fixed list of replies. Then I can test each path: a normal answer, an unknown tool, a tool that raises an error, two calls in one reply, and the step limit.

**Follow-ups:**

- *"What does the model remember between two calls?"* A plain model call keeps no state. The program sends the history again, or a server stores it and does so for you.
- *"How do you choose the step limit?"* Look at the number of steps in successful runs and set the limit somewhat above the longest useful ones.

**Sources:** [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)

## Which workflow patterns should you know before building an agent?
<!-- id: agent-workflow-patterns | related: agent-what-is, agent-multi-agent-patterns, agent-planning -->

Five patterns cover most cases: chaining, routing, parallel calls, orchestrator with workers, and generator with evaluator. The first three have a path fixed in code. In the fourth, a model decides which subtasks exist. All of them are easier to test than a free agent, because each stage has its own input and output.

| Pattern | How it works | Use it when |
| --- | --- | --- |
| Chaining | Output of one call feeds the next, with checks between them | The stages are always the same |
| Routing | A classifier sends the input to a special prompt or model | Inputs fall into clear groups |
| Parallel calls | Split the work, or ask several times and vote | Parts are independent, or one answer is not reliable enough |
| Orchestrator with workers | A model splits the task and merges the results | The parts depend on the input |
| Generator with evaluator | One call writes, another criticizes, repeat | Quality criteria are clear and feedback helps |

**Example:** A shop receives 5,000 messages a day. Routing sends "Where is my order?" to a small model with one lookup, and complaints to a larger model. A chain then handles each complaint: extract the facts, check the policy, draft a reply. No step needs an agent.

**Follow-ups:**

- *"How do you decide that a workflow is no longer enough?"* When the list of special cases keeps growing, or when the right next step depends on results you cannot predict.
- *"What is the check between two stages in a chain?"* Plain code where possible: valid JSON, all fields present, total equals the sum of the lines. Stop early if it fails.
- *"Do you need a framework?"* No. Each pattern is a few functions around a model call. A framework helps with saved state, tracing and streaming, but it can hide the prompts that you need to see when something breaks.

**Sources:** [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)

## What is ReAct?
<!-- id: agent-react | related: agent-loop, agent-planning, agent-reflection, llm-few-shot -->

ReAct (reasoning and acting) is a pattern in which the model alternates between a written thought, an action and an observation from the environment. The thought helps it plan and recover, and the observation gives it facts it does not have. The 2022 paper did this with prompts and examples. Today many models return tool calls as structured data, but the loop is the same.

| | Reasoning only | Acting only | ReAct |
| --- | --- | --- | --- |
| New facts during the task | No | Yes | Yes |
| Explicit plan | Yes | No | Yes |
| Typical failure | Invents a fact and builds on it | Loses the goal | Repeats steps, or is misled by a bad observation |

**Example:** The question is "Which of these two bridges is older?"

```
Thought: I need the opening year of each bridge.
Action: search("Bridge A opening year")
Observation: Opened in 1932.
Thought: Now the other one.
Action: search("Bridge B opening year")
Observation: Opened in 1937.
Thought: 1932 is before 1937, so Bridge A is older.
Answer: Bridge A
```

**Follow-ups:**

- *"What did the paper show?"* On question answering and fact checking with a simple Wikipedia API, ReAct reduced the made-up facts and error propagation seen with reasoning alone.
- *"What are its weak points?"* It decides one step at a time, so it can wander. The whole history is sent again at each step, which costs tokens.
- *"Are the thoughts a true explanation of what the model did?"* Not necessarily. Treat them as a useful log, and judge the run by its actions and results.

**Sources:** [ReAct](https://arxiv.org/abs/2210.03629)

## Should an agent plan first or decide step by step?
<!-- id: agent-planning | related: agent-react, agent-loop, agent-workflow-patterns, agent-long-running, agent-design-research -->

Deciding step by step suits short tasks and tasks where each result changes what to do next. A plan first suits longer tasks with parts that are known early: it keeps the goal visible, allows parallel work and can be reviewed before anything happens. In practice, combine them: write a short plan, act, and update the plan when a result contradicts it.

| | Step by step | Plan, then execute |
| --- | --- | --- |
| Reacts to surprises | At once | Only if it plans again |
| Model calls | One per step | Can be fewer, since steps run without a new decision |
| Parallel steps | Only the calls requested in one turn | Independent steps of the plan |
| Review by a person | Hard, the path appears as it goes | Easy, the plan is a document |
| Effect of an injected instruction | Can change the next action | Cannot add actions if the plan is fixed |

**Example:** "Compare the refund rules of four airlines." The four lookups are independent, so a plan with four parallel searches and one summary is faster than eight decisions in a row. "Find out why the site is slow" is different: there is no useful plan beyond the first measurement.

**Mock interview:**

**Interviewer:** You are building an agent that moves a customer's data from one system to another. Does it plan first?

**Candidate:** Yes. The task is long, some steps depend on others, and mistakes are expensive. I want a written plan that someone can approve: export, map the fields, import a sample, compare counts, import the rest.

**Interviewer:** Halfway, it finds that one table has a different format than expected.

**Candidate:** Then the plan is wrong and has to change. After each step, the harness compares the result with what the plan expected. A mismatch triggers a new plan for the remaining steps, with the finished steps and the surprise as input.

**Interviewer:** Why not let the model decide freely at every step?

**Candidate:** For ten steps that may work. For a hundred, the goal gets buried under tool results, and the agent drifts. The plan gives it a fixed point. I keep it as a checklist outside the history and show the current version near the end of the prompt.

**Interviewer:** Does planning cost more?

**Candidate:** It adds a call at the start. It can save calls later. One paper, ReWOO, plans all tool calls in advance and fills in the results afterwards. It reports five times better token efficiency on a multi-step question set, because the history is not sent again for each step. The weakness is clear too: a plan made without seeing any result can be wrong from step two.

**Interviewer:** How would you know that your planner is good?

**Candidate:** I would measure the task success with and without it on the same tasks. A nice plan is not the goal. I would also track how often plans get revised: never could mean it ignores surprises, always means the planning is wasted.

**Follow-ups:**

- *"What is tree search over plans?"* The model proposes several next steps, scores them and explores the best ones, with the option to go back. Tree of Thoughts does this for reasoning puzzles. It needs many more calls and a way to score or undo steps.
- *"What is a dependency graph good for?"* It lists which steps need which results, so that the harness can run all steps that are ready at the same time.

**Sources:** [ReWOO](https://arxiv.org/abs/2305.18323), [Plan-and-Solve](https://arxiv.org/abs/2305.04091), [Tree of Thoughts](https://arxiv.org/abs/2305.10601), [Design patterns against prompt injection](https://arxiv.org/abs/2506.08837)

## Does it help when an agent criticizes its own work?
<!-- id: agent-reflection | related: agent-react, agent-evaluation, agent-workflow-patterns, llm-evaluation -->

It helps when the criticism rests on outside evidence, such as a failed test, a compiler error or a source document. It helps much less when the model only rereads its own answer. Published results point both ways for this reason.

| Source of feedback | Example | Value |
| --- | --- | --- |
| Program | Unit tests, schema check, database state | High: it is hard to argue with |
| Another source | The cited page does not contain the claim | High if the source is right |
| Separate judge with a rubric | "Does the summary cover all three risks?" | Medium, check it against people |
| Same model, no new information | "Are you sure?" | Low, it can turn a right answer into a wrong one |

**Example:** A coding agent writes a date parser. Asked "Is this correct?", it says yes. A test with "29 February 2023" fails. The agent reads the error, adds the leap year check, and the test passes.

**Follow-ups:**

- *"What is Reflexion?"* A method in which the agent turns feedback from a failed attempt into a short written lesson and reads it before the next attempt. The model's weights do not change.
- *"What is the evidence against self-correction?"* A 2023 study found that models struggle to correct their reasoning without external feedback, and that performance sometimes drops.
- *"How many rounds should it get?"* Few. Stop when the check passes or when a round brings no improvement, and measure how much each extra round adds.

**Sources:** [Reflexion](https://arxiv.org/abs/2303.11366), [Large language models cannot self-correct reasoning yet](https://arxiv.org/abs/2310.01798)
