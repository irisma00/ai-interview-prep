import json
import subprocess
import sys

import pytest

import add_question
import build_index
import build_page
from add_question import Problem, add


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A small copy of the repo's layout."""
    (tmp_path / "coding/graphs").mkdir(parents=True)
    (tmp_path / "llm").mkdir()
    (tmp_path / "page").mkdir()
    (tmp_path / "llm/basics.md").write_text(
        "# Basics\n\n## What is a token?\n<!-- id: llm-token -->\n\nA piece of text.\n")
    (tmp_path / "README.md").write_text(f"{build_index.START}\n{build_index.END}\n")
    for module in (add_question, build_index, build_page):
        monkeypatch.setattr(module, "ROOT", tmp_path)
    return tmp_path


def ids():
    return [q["id"] for q in build_index.collect()]


def test_adds_a_concept_question(repo):
    add([{"question": "How does beam search work?", "group": "llm/basics", "related": "llm-token",
          "source": "https://www.example.com/a"}])
    new = build_index.collect()[1]
    assert (new["id"], new["answered"], new["related"]) == ("llm-beam-search-work", False, ["llm-token"])
    assert "Source: [example.com](https://www.example.com/a)" in new["body"]
    assert build_index.problems(build_index.collect()) == []


def test_adds_a_coding_problem(repo):
    add([{"question": "733. Flood Fill", "group": "coding/graphs", "number": 733, "difficulty": "Easy"}])
    text = (repo / "coding/graphs/0733-flood-fill/README.md").read_text()
    assert text.startswith("# 733. Flood Fill\n<!-- id: lc-733 | difficulty: Easy -->\n")
    assert "https://leetcode.com/problems/flood-fill/" in text
    assert ids() == ["lc-733", "llm-token"]


@pytest.mark.parametrize("item, message", [
    ({"question": "", "group": "llm/basics"}, "empty"),
    ({"question": "How does beam search work?"}, "no group"),
    ({"question": "How does beam search work?", "group": "llm/none"}, "no group \"llm/none\""),
    ({"question": "Tokens: what are they?", "group": "llm/basics", "id": "llm-token"}, "taken"),
    ({"question": "What's a token", "group": "llm/basics", "id": "llm-token-2"}, "looks like"),
    ({"question": "Flood Fill", "group": "coding/graphs", "difficulty": "Easy"}, "--number"),
    ({"question": "Flood Fill", "group": "coding/graphs", "number": 733}, "--difficulty"),
    ({"question": "How does beam search work?", "group": "llm/basics", "related": "llm-no"}, "llm-no"),
    ({"question": "How does beam search work?", "group": "llm/basics", "source": "a blog"}, "not a link"),
    ({"question": "How does beam search work?", "group": "llm/basics", "topic": "x"}, "unknown field"),
])
def test_refuses_with_a_reason(repo, item, message):
    with pytest.raises(Problem, match=message):
        add([item])
    assert ids() == ["llm-token"]


def test_force_adds_a_question_that_looks_alike(repo):
    add([{"question": "What is a token limit?", "group": "llm/basics"}], force=True)
    assert len(ids()) == 2


def test_one_bad_question_stops_the_whole_file(repo):
    good = {"question": "How does beam search work?", "group": "llm/basics"}
    with pytest.raises(Problem):
        add([good, {"question": "What is a token?", "group": "llm/basics"}])
    with pytest.raises(Problem):
        add([good, good])
    assert ids() == ["llm-token"]


def test_private_questions_stay_out_of_the_index_and_the_public_page(repo):
    add([{"question": "How does beam search work?", "group": "llm", "private": True}])
    assert ids() == ["llm-token"]
    assert "beam" not in build_page.build()
    row = build_page.build_private()
    assert "beam search" in row and '"private": true' in row
    assert (repo / "my-questions/llm.md").read_text().startswith("# LLM\n\n## How does beam")


def test_git_ignores_private_questions():
    root = add_question.Path(__file__).resolve().parent.parent
    lines = (root / ".gitignore").read_text().splitlines()
    assert "my-questions/" in lines and "page/my-questions.js" in lines


def test_reads_text_and_json_files(tmp_path):
    (tmp_path / "a.txt").write_text("One?\n\nTwo?\n")
    (tmp_path / "a.json").write_text(json.dumps([{"question": "One?"}]))
    (tmp_path / "bad.json").write_text("{")
    assert [i["question"] for i in add_question.read_items(tmp_path / "a.txt")] == ["One?", "Two?"]
    assert add_question.read_items(tmp_path / "a.json") == [{"question": "One?"}]
    with pytest.raises(Problem, match="not valid JSON"):
        add_question.read_items(tmp_path / "bad.json")


def test_command_lists_groups():
    out = subprocess.run([sys.executable, add_question.__file__, "--groups"], capture_output=True, text=True)
    assert "coding/graphs" in out.stdout.split() and "llm/applications" in out.stdout.split()
