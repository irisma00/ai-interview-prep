"""Build the question page's data, page/questions.js, from the Markdown files.
Also the plain group pages and sitemap.xml (tools/build_site.py).

Questions in my-questions/ go to page/my-questions.js, which git ignores.

python tools/build_page.py          write the files
python tools/build_page.py --check  exit 1 if a file is out of date
"""
import json
import posixpath
import re
import sys

from build_index import NO_ANSWER, ROOT, blank_code, collect, collect_private

OUT = ROOT / "page" / "questions.js"
MINE = ROOT / "page" / "my-questions.js"
SECTION = re.compile(r"^## (.+)$", re.M)
MOCK = re.compile(r"^\*\*Mock interview:?\*\*:?[ \t]*$", re.M)
AFTER_MOCK = re.compile(r"^\*\*(?!Interviewer|Candidate)[^*\n]+\*\*", re.M)
LINK = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)")


def sections(body):
    """Split a coding note into {heading: text}."""
    heads = list(SECTION.finditer(blank_code(body)))
    return {m.group(1): body[m.end():(heads[i + 1].start() if i + 1 < len(heads) else len(body))].strip()
            for i, m in enumerate(heads)}


def split(q):
    """Return the question text, the answer and the mock interview."""
    body = q["body"].replace(NO_ANSWER, "").strip()
    if q["topic"] == "Coding":
        parts = sections(body)
        problem, mock = parts.pop("Problem", ""), parts.pop("Mock interview", "")
        problem = re.sub(r"\n*^Code: \[[^\]]*\]\([^)]*\)\.?$", "", problem, flags=re.M)  # the page has a Code tab
        return problem, "\n\n".join(f"## {k}\n\n{v}" for k, v in parts.items()), mock
    mock = question = ""
    if q["topic"] == "Data coding":
        hidden = re.search(r"<details>\s*<summary>Answer</summary>(.*?)</details>", body, re.S)
        if hidden:  # a bug hunt: the broken code belongs to the question
            question, body = body[:hidden.start()].strip(), (hidden.group(1) + body[hidden.end():]).strip()
    start = MOCK.search(blank_code(body))
    if start:
        end = AFTER_MOCK.search(blank_code(body), start.end())
        stop = end.start() if end else len(body)
        mock = body[start.end():stop].strip()
        body = f"{body[:start.start()].strip()}\n\n{body[stop:].strip()}".strip()
    if q["topic"] == "Data coding":
        if not question and body.startswith("**Task:**"):
            question, _, body = body.partition("\n\n")
        question = question.replace("**Task:** ", "").replace("<!-- buggy -->\n", "")
    return question, body.replace("<!-- buggy -->\n", "").strip(), mock


def fix_links(text, path, by_link):
    """Point links between files at questions on the page. Other local links become plain text."""
    def swap(m):
        label, target = m.groups()
        if re.match(r"[a-z]+:", target):
            return m.group()
        where, _, tag = target.partition("#")
        full = posixpath.normpath(posixpath.join(posixpath.dirname(path), where)) if where else path
        full = full if full.endswith(".md") or "." in posixpath.basename(full) else f"{full}/README.md"
        found = by_link.get(f"{full}#{tag}" if tag else full)
        if not found and tag and by_link.get(full, "").startswith("guide-"):
            found = f"{by_link[full]}~{tag}"  # a section of a guide
        return f"[{label}](#{found})" if found else label
    plain = blank_code(text)
    out, last = [], 0
    for m in LINK.finditer(plain):
        out += [text[last:m.start()], swap(LINK.match(text, m.start()))]
        last = m.end()
    return "".join(out) + text[last:]


def as_js(rows):
    return "[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n]"


def page_row(q, by_link):
    row = {k: q[k] for k in ("id", "title", "topic", "group", "difficulty", "related", "answered", "path")}
    for name, text in zip(("question", "answer", "mock"), split(q)):
        row[name] = fix_links(text, q["path"], by_link)
    if q["topic"] == "Coding":
        code = [p for p in sorted((ROOT / q["path"]).parent.glob("*.py")) if not p.name.startswith("test_")]
        row["code"] = "\n\n".join(p.read_text() for p in code)
    return {k: v for k, v in row.items() if v not in ("", [])}


def build_rows():
    questions = collect()
    guides = sorted((ROOT / "coding/guides").glob("*.md"))
    by_link = {q["link"]: q["id"] for q in questions}
    by_link |= {g.relative_to(ROOT).as_posix(): f"guide-{g.stem}" for g in guides}
    rows = []
    for g in guides:
        title, _, body = g.read_text().partition("\n")
        path = g.relative_to(ROOT).as_posix()
        rows.append({"id": f"guide-{g.stem}", "title": title.lstrip("# "), "topic": "Coding", "group": "Guides",
                     "kind": "guide", "answered": True, "path": path, "answer": fix_links(body.strip(), path, by_link)})
    rows += [page_row(q, by_link) for q in questions]
    return rows


def build():
    return f"// Built by tools/build_page.py. Do not edit.\nwindow.QUESTIONS = {as_js(build_rows())};\n"


def build_private():
    questions = collect_private()
    by_link = {q["link"]: q["id"] for q in collect() + questions}
    rows = [page_row(q, by_link) | {"private": True} for q in questions]
    return f"// Private. Built by tools/build_page.py.\nwindow.QUESTIONS.push(...{as_js(rows)});\n"


def site(check):
    """Build the group pages, or list the ones that are out of date."""
    try:
        import build_site
    except ImportError:
        print("group pages skipped: run pip install -r requirements.txt first")
        return []
    return build_site.main(build_rows(), check)


def main(check=False):
    new = build()
    if check:
        old = [] if OUT.exists() and OUT.read_text() == new else [OUT.relative_to(ROOT).as_posix()]
        old += site(check)
        print("OK" if not old else f"out of date, run python tools/build_page.py: {', '.join(old[:5])}")
        return not old
    OUT.write_text(new)
    if collect_private():
        MINE.write_text(build_private())
        print(f"wrote {MINE.relative_to(ROOT)}, private: only your local page shows it")
    else:
        MINE.unlink(missing_ok=True)
    print(f"wrote {OUT.relative_to(ROOT)}, {len(new) // 1024} KB, and {len(site(check))} other changed files")
    return True


if __name__ == "__main__":
    sys.exit(0 if main("--check" in sys.argv) else 1)
