"""Collect every question, check ids and links, and write the index into README.md.

python tools/build_index.py          update README.md
python tools/build_index.py --check  only check, exit 1 on a problem
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOPICS = [("coding", "Coding"), ("data-coding", "Data coding"), ("machine-learning", "Machine learning"),
          ("statistics", "Statistics"), ("nlp", "NLP"), ("llm", "LLM"),
          ("llm-agents", "LLM agents")]
PRIVATE = "my-questions"  # git ignores this folder. The index and the published page leave it out.
NO_ANSWER = "_No answer yet._"
START, END = "<!-- index:start -->", "<!-- index:end -->"
HEAD = re.compile(r"^(#{1,2}) (.+)\n+<!-- (id: .+?) -->[ \t]*$", re.M)
FENCE = re.compile(r"^(```|~~~).*?^\1[ \t]*$", re.M | re.S)
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def blank_code(text):
    """Replace code blocks by spaces, so that text in code is not read as headings or links."""
    return FENCE.sub(lambda m: re.sub(r"[^\n]", " ", m.group()), text)


def anchor(title):
    """The id GitHub gives a heading."""
    return re.sub(r"[^\w\- ]", "", title.replace("`", "").lower()).strip().replace(" ", "-")


def group_title(name):
    words = name.replace("-", " ")
    return {"sql": "SQL", "greedy and dp": "Greedy and DP", "nlp": "NLP", "llm": "LLM"}.get(words, words[:1].upper() + words[1:])


def parse(text, path, topic, group):
    """Return the questions of one file. Each is a heading followed by its id comment."""
    plain = blank_code(text)
    heads = list(HEAD.finditer(plain))
    found = []
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        meta = dict(part.split(":", 1) for part in m.group(3).split(" | "))
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        body = text[m.end():end].strip()
        found.append({
            "id": meta["id"], "title": m.group(2).strip(), "topic": topic, "group": group,
            "difficulty": meta.get("difficulty", ""),
            "related": [x.strip() for x in meta.get("related", "").split(",") if x.strip()],
            "answered": NO_ANSWER not in body, "body": body, "path": path,
            "link": path if m.group(1) == "#" else f"{path}#{anchor(m.group(2))}",
        })
    return found


def file_group(file, text):
    """A concept file's group is its first heading."""
    first = re.search(r"^# (.+)$", text, re.M)
    return first.group(1).strip() if first else file.stem


def collect():
    questions = []
    for folder, topic in TOPICS:
        base = ROOT / folder
        files = sorted(base.glob("*/*/README.md")) if folder == "coding" else sorted(base.glob("*.md"))
        for file in files:
            text = file.read_text()
            if folder == "coding":
                group = group_title(file.parent.parent.name)
            else:
                group = file_group(file, text)
            questions += parse(text, file.relative_to(ROOT).as_posix(), topic, group)
    return questions


def collect_private():
    """Return the visitor's own questions. They are never in the index."""
    questions = []
    for file in sorted((ROOT / PRIVATE).glob("*.md")):
        text = file.read_text()
        questions += parse(text, file.relative_to(ROOT).as_posix(), "My questions", file_group(file, text))
    return questions


def problems(questions):
    out, ids = [], {}
    for q in questions:
        if q["id"] in ids:
            out.append(f"{q['path']}: id {q['id']} is also in {ids[q['id']]}")
        ids[q["id"]] = q["path"]
        if not q["body"]:
            out.append(f"{q['path']}: {q['id']} is empty")
    for q in questions:
        out += [f"{q['path']}: {q['id']} points to unknown id {r}" for r in q["related"] if r not in ids]
    for file in ROOT.rglob("*.md"):
        if any(part.startswith(".") for part in file.relative_to(ROOT).parts):
            continue
        name = file.relative_to(ROOT).as_posix()
        if name.startswith(PRIVATE + "/"):
            continue
        text = file.read_text()
        plain = blank_code(text)
        for target in LINK.findall(plain):
            if re.match(r"[a-z]+:", target):
                continue
            where, _, tag = target.partition("#")
            other = (file.parent / where).resolve() if where else file
            if not other.exists():
                out.append(f"{name}: broken link {target}")
            elif tag and other.suffix == ".md":
                heads = re.findall(r"^#{1,6} (.+)$", blank_code(other.read_text()), re.M)
                if tag not in {anchor(h) for h in heads}:
                    out.append(f"{name}: no heading for {target}")
        if name.split("/")[0] in dict(TOPICS) and "/guides/" not in name:
            level = "^# " if name.startswith("coding/") else "^## "
            if len(re.findall(level, plain, re.M)) != len(HEAD.findall(plain)):
                out.append(f"{name}: a question heading has no id comment")
    return out


def index(questions):
    mocks = sum("**Interviewer:**" in q["body"] for q in questions)
    lines = [f"{len(questions)} questions, {sum(q['answered'] for q in questions)} with an answer, "
             f"{mocks} with a mock interview. "
             "Questions marked ○ are blank: they have no answer yet.", ""]
    for _, topic in TOPICS:
        mine = [q for q in questions if q["topic"] == topic]
        if not mine:
            continue
        lines += [f"### {topic}", ""]
        for group in dict.fromkeys(q["group"] for q in mine):
            members = [q for q in mine if q["group"] == group]
            lines += [f"<details><summary>{group} ({len(members)})</summary>", ""]
            for q in members:
                level = f" ({q['difficulty']})" if q["difficulty"] else ""
                lines.append(f"- [{q['title']}]({q['link']}){level}{'' if q['answered'] else ' ○'}")
            lines += ["", "</details>", ""]
    return "\n".join(lines)


def with_index(text, questions):
    """Return the README text with a new index."""
    before, after = text.split(START)[0], text.split(END)[1]
    return f"{before}{START}\n{index(questions)}{END}{after}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--open", action="store_true", help="list the questions without an answer")
    args = ap.parse_args()
    check = args.check
    questions = collect()
    if args.open:
        print("\n".join(f"{q['id']}  {q['title']}  ({q['path']})" for q in questions if not q["answered"]))
        return
    readme = ROOT / "README.md"
    text = readme.read_text()
    new = with_index(text, questions)
    if not check:
        readme.write_text(new)
    found = problems(questions)
    if check and new != text:
        found.append("README.md: index is out of date, run python tools/build_index.py")
    print("\n".join(found) or f"OK: {len(questions)} questions")
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
