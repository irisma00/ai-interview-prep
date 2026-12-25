"""Add questions to the repo in the right format, then rebuild the index and the page.

python tools/add_question.py --groups
python tools/add_question.py "What is beam search?" --group llm/transformer-basics
python tools/add_question.py "Flood Fill" --group coding/graphs --number 733 --difficulty Easy
python tools/add_question.py --file found.txt --group llm-agents/safety
python tools/add_question.py --file found.json
python tools/add_question.py "What is beam search?" --group llm --private

--file takes a text file with one question per line, or a JSON list of objects with the
same names as the options: question, group, id, number, difficulty, source, related,
summary, private. Nothing is written if any question in the file has a problem.
"""
import argparse
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

import build_index
import build_page
from build_index import NO_ANSWER, PRIVATE, ROOT, TOPICS, anchor, group_title

PREFIX = {"data-coding": "dc", "machine-learning": "ml", "statistics": "stat", "nlp": "nlp",
          "llm": "llm", "llm-agents": "agent", PRIVATE: "my"}
FILLER = set("a an and are as at be by can do does for from how in is it its of on or the "
             "to use used using what when which who why with you your would".split())
FIELDS = {"question", "group", "id", "number", "difficulty", "source", "related", "summary", "private"}


class Problem(Exception):
    """The input cannot be added. The text says how to fix it."""


def groups():
    """Every place a question can go: coding patterns and concept files."""
    found = [f"coding/{p.name}" for p in sorted((ROOT / "coding").iterdir()) if p.is_dir() and p.name != "guides"]
    for folder, _ in TOPICS[1:]:
        found += [f"{folder}/{p.stem}" for p in sorted((ROOT / folder).glob("*.md"))]
    return found


def words(title):
    title = re.sub(r"^\d+\. ", "", title.lower())
    return [w for w in re.findall(r"[a-z0-9]+", title) if w not in FILLER]


def likeness(a, b):
    """1.0 for the same words. The higher of shared words and shared spelling."""
    x, y = words(a), words(b)
    if not x or not y:
        return 0.0
    shared = len(set(x) & set(y)) / len(set(x) | set(y))
    return max(shared, SequenceMatcher(None, " ".join(x), " ".join(y)).ratio())


def similar(title, questions, least=0.6):
    scored = sorted(((likeness(title, q["title"]), q["id"], q["title"]) for q in questions), reverse=True)
    return [row for row in scored[:3] if row[0] >= least]


def slug(title):
    return "-".join(re.findall(r"[a-z0-9]+", title.lower()))


def plan(item, questions, force=False):
    """Check one question. Return its file, the text to add and its entry for later checks."""
    unknown = set(item) - FIELDS
    if unknown:
        raise Problem(f"unknown field {', '.join(sorted(unknown))}. Use: {', '.join(sorted(FIELDS))}")
    title = " ".join((item.get("question") or "").split())
    group = (item.get("group") or "").strip("/").removesuffix(".md")
    private, number = bool(item.get("private")), item.get("number")
    if not title:
        raise Problem("the question is empty. Give its text")
    if "<!--" in title or "-->" in title:
        raise Problem(f'"{title}" contains a comment mark. Remove it')
    if not group:
        raise Problem(f'"{title}" has no group. Add --group, see --groups for the list')
    coding = group.startswith("coding/") and not private
    if private:
        name = slug(group.split("/")[-1])
        file, prefix = ROOT / PRIVATE / f"{name}.md", PREFIX[PRIVATE]
    else:
        if group not in groups():
            raise Problem(f'there is no group "{group}". See --groups for the list. A new group needs a new '
                          'file with a "# Heading", or a new folder in coding/')
        file, prefix = ROOT / f"{group}.md", PREFIX.get(group.split("/")[0])
    if coding:
        title = re.sub(r"^\d+\. ", "", title)
        if not number:
            raise Problem(f'"{title}" needs its LeetCode number. Add --number. A question without one '
                          "belongs in data-coding/")
        number = int(number)
        if item.get("difficulty") not in ("Easy", "Medium", "Hard"):
            raise Problem(f'"{title}" needs --difficulty Easy, Medium or Hard')
        key, heading = f"lc-{number}", f"# {number}. {title}"
        file = ROOT / group / f"{number:04d}-{slug(title)}" / "README.md"
    else:
        key = item.get("id") or f"{prefix}-" + "-".join(words(title)[:4])
        heading = f"## {title}"
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)+", key):
        raise Problem(f'"{key}" is not a valid id. Use small letters, digits and "-", such as llm-beam-search')
    by_id = {q["id"]: q for q in questions}
    if key in by_id:
        raise Problem(f'id {key} is taken by "{by_id[key]["title"]}" in {by_id[key]["path"]}. If it is the '
                      "same question, do not add it. If not, choose another --id")
    path = file.relative_to(ROOT).as_posix()
    if any(q["path"] == path and anchor(q["title"]) == anchor(title) for q in questions):
        raise Problem(f'{path} already has the heading "{title}". Reword the question')
    close = similar(title, questions)
    if close and not force:
        rows = "\n".join(f"    {i}  {t}" for _, i, t in close)
        raise Problem(f'"{title}" looks like:\n{rows}\n  If it is a different question, add --force')
    related = item.get("related") or []
    if isinstance(related, str):
        related = [x.strip() for x in related.split(",") if x.strip()]
    missing = [r for r in related if r not in by_id]
    if missing:
        raise Problem(f"related id {', '.join(missing)} does not exist. Find ids with grep, or leave it out")
    source = item.get("source") or ""
    if source and not re.fullmatch(r"https?://[^\s()]+", source):
        raise Problem(f'source "{source}" is not a link. It starts with https:// and has no spaces or brackets')
    meta = [f"id: {key}"]
    if item.get("difficulty"):
        meta.append(f"difficulty: {item['difficulty']}")
    if related:
        meta.append(f"related: {', '.join(related)}")
    text = f"{heading}\n<!-- {' | '.join(meta)} -->\n\n"
    if coding:
        link = source or f"https://leetcode.com/problems/{slug(title)}/"
        summary = (item.get("summary") or "").strip()
        text += f"## Problem\n\n{summary + ' ' if summary else ''}[Full problem on LeetCode]({link}).\n\n{NO_ANSWER}\n"
    else:
        if item.get("summary"):
            text += f"{item['summary'].strip()}\n\n"
        if source:
            text += f"Source: [{re.sub(r'^https?://(www[.])?', '', source).split('/')[0]}]({source})\n\n"
        text += f"{NO_ANSWER}\n"
    return {"file": file, "text": text, "id": key, "title": title, "path": path, "group": group}


def write(p):
    p["file"].parent.mkdir(parents=True, exist_ok=True)
    if p["file"].exists():
        old = p["file"].read_text().rstrip()
    else:
        old = "" if p["file"].name == "README.md" else f"# {group_title(p['file'].stem)}"
    p["file"].write_text(f"{old}\n\n{p['text']}" if old else p["text"])


def read_items(file):
    try:
        text = Path(file).read_text()
    except OSError as e:
        raise Problem(f"cannot read {file}: {e.strerror}") from e
    if Path(file).suffix != ".json":
        return [{"question": line.strip()} for line in text.splitlines() if line.strip()]
    try:
        items = json.loads(text)
    except json.JSONDecodeError as e:
        raise Problem(f"{file} is not valid JSON: {e}") from e
    if not isinstance(items, list) or not all(isinstance(i, dict) for i in items):
        raise Problem(f'{file} must hold a list, such as [{{"question": "...", "group": "llm/applications"}}]')
    return items


def add(items, force=False):
    """Check all items first, then write them. Return what was added."""
    questions = build_index.collect() + build_index.collect_private()
    plans, errors = [], []
    for item in items:
        try:
            p = plan(item, questions, force)
        except Problem as e:
            errors.append(str(e))
            continue
        plans.append(p)
        questions.append({"id": p["id"], "title": p["title"], "path": p["path"]})
    if errors:
        raise Problem("\n- ".join(errors))
    for p in plans:
        write(p)
    return plans


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("question", nargs="?")
    ap.add_argument("--groups", action="store_true", help="list the groups")
    ap.add_argument("--file", help="add many questions from a .txt or .json file")
    ap.add_argument("--group", help="where it goes, such as llm/applications")
    ap.add_argument("--id", help="default: made from the question")
    ap.add_argument("--number", type=int, help="LeetCode number")
    ap.add_argument("--difficulty", choices=["Easy", "Medium", "Hard"])
    ap.add_argument("--source", help="link to where you found it")
    ap.add_argument("--related", help="ids, separated by commas")
    ap.add_argument("--summary", help="one or two sentences in your own words")
    ap.add_argument("--private", action="store_true", help=f"keep it in {PRIVATE}/, which git ignores. --group can be any name")
    ap.add_argument("--force", action="store_true", help="add it although a question looks alike")
    args = ap.parse_args()
    if args.groups:
        print("\n".join(groups()))
        return
    if bool(args.question) == bool(args.file):
        ap.error("give one question, or --file with many")
    given = {k: v for k, v in vars(args).items() if k in FIELDS and v}
    try:
        if args.file and args.id:
            raise Problem('--id works for one question. In a JSON file, give each question its own "id"')
        items = [given | i for i in read_items(args.file)] if args.file else [given]
        added = add(items, args.force)
    except Problem as e:
        sys.exit(f"Nothing was added.\n- {e}")
    for p in added:
        print(f"added {p['id']} to {p['path']}")
    questions = build_index.collect()
    readme = ROOT / "README.md"
    readme.write_text(build_index.with_index(readme.read_text(), questions))
    build_page.main()
    found = build_index.problems(questions)
    mine = len(build_index.collect_private())
    note = f", and {mine} private ones only on your local page" if mine else ""
    print("\n".join(found) or f"OK: {len(questions)} questions in the index{note}")
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
