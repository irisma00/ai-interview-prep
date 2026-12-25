import pytest
from agent_coding_tasks import (
    BM25, RetryableError, fuse, retry, run_agent, trim_history, validate,
)


class FakeModel:
    """Plays back fixed replies and records what it was shown."""

    def __init__(self, *replies):
        self.replies, self.seen = list(replies), []

    def __call__(self, messages):
        self.seen.append(list(messages))
        return self.replies.pop(0)


def use(name, call_id="c1", **arguments):
    call = {"id": call_id, "name": name, "arguments": arguments}
    return {"content": "", "tool_calls": [call]}


STOCK = {"stock": lambda item: {"lamp": 4}[item]}


def test_agent_uses_a_tool_and_answers():
    model = FakeModel(use("stock", item="lamp"),
                      {"content": "There are 4 lamps."})
    result = run_agent(model, STOCK, "How many lamps?")
    assert result["status"] == "done"
    assert result["answer"] == "There are 4 lamps."
    assert [m["role"] for m in result["messages"]] == [
        "user", "assistant", "tool", "assistant"]
    assert model.seen[1][-1] == {
        "role": "tool", "call_id": "c1", "content": "4", "is_error": False}


@pytest.mark.parametrize("call, text", [
    (use("stok", item="lamp"), "unknown tool"),
    (use("stock", item="sofa"), "KeyError"),
    (use("stock", thing="lamp"), "TypeError")])
def test_agent_shows_errors_to_the_model(call, text):
    model = FakeModel(call, {"content": "Sorry."})
    assert run_agent(model, STOCK, "?")["status"] == "done"
    shown = model.seen[1][-1]
    assert shown["is_error"] and text in shown["content"]


def test_agent_answers_every_call_and_stops_at_the_limit():
    one, two = (use("stock", i, item="lamp")["tool_calls"] for i in "ab")
    both = {"content": "", "tool_calls": one + two}
    result = run_agent(FakeModel(*[both] * 3), STOCK, "?", max_steps=3)
    assert result["status"] == "step_limit" and result["answer"] is None
    answered = [m["call_id"] for m in result["messages"]
                if m["role"] == "tool"]
    assert answered == ["a", "b"] * 3


BOOKING = {
    "type": "object", "additionalProperties": False,
    "required": ["room", "seats"],
    "properties": {
        "room": {"type": "string", "enum": ["north", "south"]},
        "seats": {"type": "integer", "minimum": 1},
        "emails": {"type": "array", "items": {"type": "string"}}}}


@pytest.mark.parametrize("value, errors", [
    ({"room": "north", "seats": 4, "emails": ["a@example.com"]}, []),
    ({"room": "north"}, ["arguments.seats: missing"]),
    ({"room": "west", "seats": "4"},
     ["arguments.room: must be one of ['north', 'south']",
      "arguments.seats: expected integer, got str"]),
    ({"room": "north", "seats": 0},
     ["arguments.seats: must be at least 1"]),
    ({"room": "north", "seats": True},
     ["arguments.seats: expected integer, got bool"]),
    ({"room": "north", "seats": 2, "emails": ["a", 5]},
     ["arguments.emails[1]: expected string, got int"]),
    ({"room": "north", "seats": 2, "floor": 3},
     ["arguments.floor: unknown field"]),
    ([], ["arguments: expected object, got list"])])
def test_validate(value, errors):
    assert validate(value, BOOKING) == errors


@pytest.mark.parametrize("value, schema, errors", [
    ("x", {}, []),
    ("x", {"enum": ["a"]}, ["v: must be one of ['a']"]),
    ({"a": 1}, {"properties": {"a": {"type": "string"}}},
     ["v.a: expected string, got int"]),
    (None, {"type": "null"}, []),
    (0, {"type": "null"}, ["v: expected null, got int"]),
    (None, {"type": ["integer", "null"], "minimum": 1}, []),
    (0, {"type": ["integer", "null"], "minimum": 1},
     ["v: must be at least 1"]),
    ("4", {"type": ["integer", "null"]},
     ["v: expected integer or null, got str"]),
    (float("nan"), {"type": "number", "minimum": 1},
     ["v: must be a finite number"]),
    (float("inf"), {"type": "number"}, ["v: must be a finite number"])])
def test_validate_types(value, schema, errors):
    assert validate(value, schema, "v") == errors


def failing(times, error):
    left = [times]

    def call():
        if left[0]:
            left[0] -= 1
            raise error
        return "ok"
    return call


def test_retry_waits_longer_each_time():
    waits = []
    top = lambda low, high: high
    call = failing(4, RetryableError())
    assert retry(call, base=1, cap=5, sleep=waits.append, uniform=top) == "ok"
    assert waits == [1, 2, 4, 5]


def test_retry_respects_the_server_and_gives_up():
    waits = []
    with pytest.raises(RetryableError):
        retry(failing(9, RetryableError(retry_after=7)),
              attempts=3, sleep=waits.append)
    assert waits == [7, 7]


def test_retry_leaves_other_errors_alone():
    waits = []
    with pytest.raises(ValueError):
        retry(failing(1, ValueError("bad request")), sleep=waits.append)
    assert waits == []
    with pytest.raises(ValueError):
        retry(lambda: "ok", attempts=0)


DOCS = ["Reset your password from the login page.",
        "Error E42 means the disk is full.",
        "The disk page shows how much space the disk has left on the page."]


def test_bm25():
    index = BM25(DOCS)
    assert index.search("what is error e42?") == [1]
    assert index.search("password") == [0]
    assert index.search("disk") == [2, 1]
    assert index.search("disk", k=1) == [2]
    assert index.search("holiday") == []


@pytest.mark.parametrize("documents", [[], [""], ["...", "?!"]])
def test_bm25_without_words(documents):
    assert BM25(documents).search("disk") == []


def test_bm25_other_scripts():
    index = BM25(["Le café est fermé.", "Der Zug fährt", "天气 很好"])
    assert index.search("CAFÉ") == [0]
    assert index.search("cafe\u0301") == [0]      # e and a separate accent
    assert index.search("fahrt") == []
    assert index.search("天气") == [2]


def test_fuse():
    assert fuse([["a", "b", "c"], ["b", "d"]]) == ["b", "a", "d", "c"]
    assert fuse([]) == []


def history():
    return [{"role": role, "content": content} for role, content in [
        ("system", "s"), ("user", "task"),
        ("assistant", "call 1"), ("tool", "result 1"),
        ("assistant", "call 2"), ("tool", "result 2a"),
        ("tool", "result 2b")]]


@pytest.mark.parametrize("budget, contents", [
    (7, ["s", "task", "call 1", "result 1",
         "call 2", "result 2a", "result 2b"]),
    (6, ["s", "task", "call 2", "result 2a", "result 2b"]),
    (5, ["s", "task", "call 2", "result 2a", "result 2b"])])
def test_trim_history(budget, contents):
    messages = history()
    kept = trim_history(messages, budget, lambda m: 1)
    assert [m["content"] for m in kept] == contents
    assert messages == history()


def test_trim_the_history_of_a_run():
    calls = [use("stock", f"c{i}", item="lamp") for i in range(3)]
    result = run_agent(FakeModel(*calls), STOCK, "How many?", max_steps=3)
    kept = trim_history(result["messages"], 5, lambda m: 1)
    assert [m["role"] for m in kept] == ["user"] + ["assistant", "tool"] * 2
    assert [m["call_id"] for m in kept if m["role"] == "tool"] == ["c1", "c2"]


def test_trim_history_without_a_task_or_call():
    assert trim_history([], 5, lambda m: 1) == []
    with pytest.raises(ValueError):
        trim_history([{"role": "tool", "content": "4"}], 5, lambda m: 1)


def test_trim_history_too_small():
    with pytest.raises(ValueError):
        trim_history(history(), 4, lambda m: 1)
    with pytest.raises(ValueError):
        trim_history(history()[:2], 1, lambda m: 1)
