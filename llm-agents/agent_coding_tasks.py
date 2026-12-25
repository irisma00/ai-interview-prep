"""Working code for coding-tasks.md."""
import math
import random
import re
import time
import unicodedata
from collections import Counter, defaultdict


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
