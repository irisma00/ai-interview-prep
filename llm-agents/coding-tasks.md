# Agent coding tasks

The code is in [agent_coding_tasks.py](agent_coding_tasks.py) and its tests are in [test_agent_coding_tasks.py](test_agent_coding_tasks.py). No API key is needed: a fake model plays back fixed replies.

## Write a tool-calling agent loop
<!-- id: agent-code-loop | related: agent-loop, agent-tool-calling, agent-code-validate, agent-code-trim -->

**Task:** Write the loop of an agent. `model` is a function that takes the list of messages and returns a reply, which may contain tool calls. `tools` maps names to functions. Return the answer, or a clear status if the step limit is reached.

Each reply goes into the history before its results. Every call gets exactly one result with the same id, even if the tool does not exist or fails. Errors go back to the model as text, so that it can correct itself.

```python
def run_tool(tools, call):
    try:
        if call["name"] not in tools:
            raise ValueError(f"unknown tool, use one of {sorted(tools)}")
        content, failed = str(tools[call["name"]](**call["arguments"])), False
    except Exception as error:
        content, failed = f"{type(error).__name__}: {error}", True
    return {"role": "tool", "call_id": call["id"],
            "content": content, "is_error": failed}


def run_agent(model, tools, task, max_steps=8):
    messages = [{"role": "user", "content": task}]
    for _ in range(max_steps):
        reply = model(messages)
        messages.append({"role": "assistant", **reply})
        calls = reply.get("tool_calls", [])
        if not calls:
            return {"status": "done", "answer": reply["content"],
                    "messages": messages}
        messages += [run_tool(tools, call) for call in calls]
    return {"status": "step_limit", "answer": None, "messages": messages}
```

**Cost:** One model call per step. The history grows with each step, so the input tokens of a run grow with the square of the number of steps.

**Example:** The model asks for `stock(item="lamp")`, receives `4` and answers "There are 4 lamps." The history has four messages: user, assistant, tool, assistant.

**Follow-ups:**

- *"Is it safe to catch every exception?"* It keeps the run alive, but the message may contain secrets or a long trace. In production, map known errors to clear texts and log the rest.
- *"How do you run several calls at the same time?"* Use a thread pool or `asyncio.gather` for calls that only read, and keep the results in the order of the calls. Run calls that write one after the other.
- *"How do you detect a loop?"* Count pairs of tool name and arguments. If the same pair with the same result comes up a third time, tell the model or stop.

## Validate tool arguments against a schema
<!-- id: agent-code-validate | related: agent-tool-calling, agent-structured-output, agent-guardrails, agent-code-loop -->

**Task:** Check the arguments of a tool call against a small part of JSON Schema: one type or a list of types, `null`, required and unknown fields, allowed values, minimum, arrays and nested objects. Return all errors at once, with the path of each.

Check the type first. If it is wrong, the other rules make no sense for this value. Then go down into arrays and objects with a longer path. In Python, `True` is also an `int`, so booleans need their own check. `NaN` is not valid JSON, but Python's parser accepts it, and every comparison with it is false. So it is refused before the minimum is checked.

```python
TYPES = {"string": str, "integer": int, "number": (int, float),
         "boolean": bool, "array": list, "object": dict, "null": type(None)}


def has_type(value, kind):
    if isinstance(value, bool):               # in Python, True is also an int
        return kind == "boolean"
    return isinstance(value, TYPES[kind])


def validate(value, schema, path="arguments"):
    kinds = schema.get("type", list(TYPES))   # no type: all are allowed
    kinds = [kinds] if isinstance(kinds, str) else kinds
    if not any(has_type(value, kind) for kind in kinds):
        expected = " or ".join(kinds)
        return [f"{path}: expected {expected}, got {type(value).__name__}"]
    if isinstance(value, float) and not math.isfinite(value):
        return [f"{path}: must be a finite number"]
    errors = []
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: must be one of {schema['enum']}")
    is_number = has_type(value, "number")
    if is_number and "minimum" in schema and value < schema["minimum"]:
        errors.append(f"{path}: must be at least {schema['minimum']}")
    if isinstance(value, list) and "items" in schema:
        for i, item in enumerate(value):
            errors += validate(item, schema["items"], f"{path}[{i}]")
    if isinstance(value, dict):
        fields = schema.get("properties", {})
        errors += [f"{path}.{name}: missing"
                   for name in schema.get("required", []) if name not in value]
        for name, item in value.items():
            if name in fields:
                errors += validate(item, fields[name], f"{path}.{name}")
            elif schema.get("additionalProperties") is False:
                errors.append(f"{path}.{name}: unknown field")
    return errors
```

**Cost:** O(n) for n values in the arguments, plus the search in the lists of allowed values.

**Example:** For `{"room": "west", "seats": "4"}` it returns `arguments.room: must be one of ['north', 'south']` and `arguments.seats: expected integer, got str`. The model can fix both in one step.

**Follow-ups:**

- *"Why return all errors and not the first?"* Each round costs a model call. With all errors, one correction is enough.
- *"Should you turn the text `4` into the number 4?"* It can save a step if there is only one meaning. Do not guess for dates or amounts.
- *"Would you write this yourself at work?"* No. Use a library such as `jsonschema` or Pydantic. This version leaves out much of the standard. For example, the standard accepts 1.0 as an integer.

## Retry a call with exponential backoff and jitter
<!-- id: agent-code-retry | related: agent-failures, agent-durable-execution -->

**Task:** Call a function again if it fails with an error that may go away. Wait longer after each failure, add randomness, respect a waiting time sent by the server, and give up after a fixed number of attempts.

The upper limit for the wait doubles each time until it reaches a cap. The real wait is random between zero and this limit. Without randomness, all clients that failed together come back together. Other errors, such as a bad request, are not caught, because trying again will not help.

```python
class RetryableError(Exception):
    def __init__(self, message="", retry_after=0.0):
        super().__init__(message)
        self.retry_after = retry_after


def retry(call, attempts=5, base=0.5, cap=30.0,
          sleep=time.sleep, uniform=random.uniform):
    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    for attempt in range(attempts):
        try:
            return call()
        except RetryableError as error:
            if attempt == attempts - 1:
                raise
            delay = uniform(0, min(cap, base * 2 ** attempt))
            sleep(max(delay, error.retry_after))
```

**Cost:** At most `attempts` calls. With base 0.5 and five attempts, the four waits add up to at most 0.5 + 1 + 2 + 4 = 7.5 seconds, unless the server asks for more.

**Example:** With base 1, cap 5 and the largest random value each time, the waits are 1, 2, 4 and 5 seconds.

**Follow-ups:**

- *"Why pass in `sleep` and `uniform`?"* The tests can then run without waiting and with fixed numbers.
- *"Which errors can be retried?"* Timeouts, rate limits (429) and most server errors (5xx). Most other 4xx errors mean that the request itself is wrong.
- *"What is dangerous about retries?"* Repeating a write, unless it has an idempotency key, and adding load to a service that is already overloaded. Retry at one layer only.

**Sources:** [Exponential backoff and jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/)

## Write a small BM25 retriever and merge two rankings
<!-- id: agent-code-bm25 | related: agent-hybrid-search, agent-rag-debugging, nlp-tfidf, llm-ir-summarization -->

**Task:** Rank documents for a query with BM25. Then write a function that merges several rankings, for example from keyword and embedding search, with reciprocal rank fusion.

BM25 adds up a score for each query word. Rare words count more (`idf`). Repeated words count more, but with less gain each time (`k1`). Long documents get a lower score for the same count (`b`). Fusion uses only the positions, so scores on different scales do not matter.

```python
def words(text):
    text = unicodedata.normalize("NFC", text.lower())
    return re.findall(r"[^\W_]+", text)       # runs of letters and digits


class BM25:
    def __init__(self, documents, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.counts = [Counter(words(text)) for text in documents]
        self.lengths = [sum(c.values()) for c in self.counts]
        total = sum(self.lengths)
        self.mean_length = total / len(documents) if total else 1.0
        found_in = Counter(word for c in self.counts for word in c)
        n = len(documents)
        self.idf = {word: math.log(1 + (n - df + 0.5) / (df + 0.5))
                    for word, df in found_in.items()}

    def score(self, query, i):
        counts = self.counts[i]
        length = self.lengths[i] / self.mean_length
        norm = self.k1 * (1 - self.b + self.b * length)
        return sum(self.idf[w] * counts[w] * (self.k1 + 1) / (counts[w] + norm)
                   for w in words(query) if w in counts)

    def search(self, query, k=3):
        scores = [(self.score(query, i), i) for i in range(len(self.counts))]
        ranked = sorted((s for s in scores if s[0] > 0),
                        key=lambda s: (-s[0], s[1]))
        return [i for _, i in ranked[:k]]


def fuse(rankings, k=60):
    scores = defaultdict(float)
    for ranking in rankings:
        for rank, doc in enumerate(ranking, 1):
            scores[doc] += 1 / (k + rank)
    return sorted(scores, key=lambda doc: -scores[doc])
```

**Cost:** Building is O(total words). This search scores every document: O(documents × query words), plus sorting. A real engine keeps a list of documents per word and looks only at those.

**Example:** Three documents: 0 is about passwords, 1 says "Error E42 means the disk is full.", and 2 is a longer text with "disk" twice. The query "disk" gives `[2, 1]` with scores 0.58 and 0.53. The query "what is error e42?" gives `[1]`. Merging `["a", "b", "c"]` and `["b", "d"]` gives `["b", "a", "d", "c"]`, since b is high in both.

**Follow-ups:**

- *"What does this miss?"* Other word forms and synonyms. "Disks" does not match "disk". Stemming helps with the first, embedding search with the second.
- *"Does it work for other languages?"* Only for some. Accents are kept, so "café" does not match "cafe". Chinese and Japanese have no spaces between words, so a whole phrase becomes one word. In Hindi, many vowel signs are combining marks, which `\w` does not match, so words are cut into pieces. These languages need their own tokenizer.
- *"How do you test a retriever?"* Take questions with known documents and compute recall@k and the mean reciprocal rank.
- *"Why 60 in the fusion?"* It dampens the difference between the top ranks. The paper found values around it to work well in a pilot test and kept it fixed.

**Sources:** [Reciprocal rank fusion](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf)

## Trim a conversation to a token budget
<!-- id: agent-code-trim | related: agent-compaction, agent-context-engineering, agent-code-loop -->

**Task:** The history of an agent is too long. Keep the system prompt if there is one, the task and as many of the newest steps as fit into the budget. Never separate a tool call from its results.

Find the head by role, since not every history has a system prompt. Then group the rest: each message that is not a tool result starts a new step, and the results after it belong to it. Walk from the newest step back and stop at the first one that does not fit. Stopping, and not skipping, avoids a gap in the middle of the history.

```python
def trim_history(messages, budget, count_tokens):
    start = 0
    while start < len(messages) and messages[start]["role"] == "system":
        start += 1
    if start < len(messages) and messages[start]["role"] == "user":
        start += 1                            # the task
    head, steps = messages[:start], []
    for message in messages[start:]:
        if message["role"] != "tool":
            steps.append([message])
        elif steps:
            steps[-1].append(message)         # a result stays with its call
        else:
            raise ValueError("a tool result has no call before it")
    used = sum(map(count_tokens, head))
    kept = []
    for step in reversed(steps):
        used += sum(map(count_tokens, step))
        if used > budget:
            break
        kept.append(step)
    if used > budget and not kept:
        raise ValueError("the newest step does not fit the budget")
    return head + [message for step in reversed(kept) for message in step]
```

**Cost:** O(n) calls of `count_tokens` for n messages.

**Example:** The history has the system prompt, the task, step 1 (call, one result) and step 2 (call, two results). If each message counts as 1 token and the budget is 6, the first five fit: the head and step 2. Step 1 is dropped as a whole.

**Follow-ups:**

- *"What if the newest step alone is too large?"* The function raises an error. A better agent cuts long tool results before they enter the history.
- *"How do you count tokens?"* With the tokenizer or the counting endpoint of the model you use. A rough guess by characters needs a safety margin.
- *"What is lost, and how do you keep it?"* Decisions from the dropped steps. Put a summary of them after the task.
