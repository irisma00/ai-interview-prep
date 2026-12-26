"""Write one plain HTML page per question group, page/groups/ and sitemap.xml. tools/build_page.py runs this.

Search engines can link to these pages, and they work without JavaScript.
"""
import datetime
import html
import re

from markdown_it import MarkdownIt

from build_index import ROOT, anchor

SITE = "https://irisma00.github.io/ai-interview-prep/"
PAGE = ROOT / "page"
SITEMAP = ROOT / "sitemap.xml"
LIBS = "https://cdnjs.cloudflare.com/ajax/libs/"
MATH = re.compile(r"(^```[\s\S]*?^```[ \t]*$|`[^`\n]+`)", re.M)
KIND = {"Coding": "coding", "Data coding": "data coding", "Machine learning": "machine learning",
        "Statistics": "statistics", "LLM agents": "LLM agent"}
md = MarkdownIt("commonmark", {"html": False}).enable(["table", "strikethrough"])


def markdown(text, links):
    """Markdown to HTML. Formulas stay as TeX for KaTeX. A link to #id becomes a link to that question's page."""
    tex = []

    def keep(t, block):
        tex.append(f'<span class="tex" data-block="{int(block)}">{html.escape(t)}</span>')
        return f"\ue000{len(tex) - 1}\ue001"

    parts = MATH.split(re.sub(r"<!--.*?-->\n?", "", text))
    for i, p in enumerate(parts):
        m = re.match(r"```math\n([\s\S]*?)\n```", p)
        if m:
            parts[i] = keep(m.group(1), True)
        elif not p.startswith("`"):
            p = re.sub(r"\$\$([\s\S]+?)\$\$", lambda m: keep(m.group(1), True), p)
            parts[i] = re.sub(r"\$(?!\s)([^$\n]+?)(?<!\s)\$(?!\d)", lambda m: keep(m.group(1), False), p)
    out = md.render("".join(parts))
    out = re.sub(r"<(/?)h([1-6])>", lambda m: f"<{m[1]}h{min(6, max(3, int(m[2]) + 1))}>", out)
    out = re.sub(r'href="#([^"]+)"', lambda m: f'href="{links(m[1])}"', out)
    return re.sub("\ue000(\\d+)\ue001", lambda m: tex[int(m[1])], out)


def slug(row):
    """page/<this>/index.html"""
    folder, *rest = row["path"].split("/")
    return f"{folder}/{rest[0].removesuffix('.md')}"


def shell(title, description, path, body):
    up = "../" * (path.count("/"))
    title, description = html.escape(title), html.escape(description)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{SITE}page/{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{SITE}page/{path}">
<meta property="og:image" content="{SITE}page/social.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{LIBS}KaTeX/0.16.9/katex.min.css">
<link rel="stylesheet" href="{up}group.css">
<script>try {{ document.documentElement.dataset.theme = localStorage.getItem("interview-questions-theme") || ""; }} catch (_) {{}}</script>
</head>
<body>
{body}
<script src="{LIBS}highlight.js/11.9.0/highlight.min.js"></script>
<script src="{LIBS}KaTeX/0.16.9/katex.min.js"></script>
<script src="{up}group.js"></script>
</body>
</html>
"""


def group_page(rows, where):
    topic, group, path = rows[0]["topic"], rows[0]["group"], slug(rows[0]) + "/"
    up = "../" * path.count("/")

    def links(target):
        name = target.split("~")[0]
        return f"#{name}" if where.get(name) == path else f"{up}{where[name]}#{name}" if name in where else f"{up}#{target}"

    kind = KIND.get(topic, topic)
    title = f"{group}: {kind} interview questions" if group.lower() != kind.lower() else f"{kind} interview questions"
    n = len(rows)
    extra = ", with answers and mock interviews" if any("mock" in r for r in rows) else \
        ", with answers" if any(r["answered"] for r in rows) else ""
    description = f"{n} {kind} interview question{'s' * (n > 1)} on {group}{extra}: "
    for r in rows:
        if len(description) + len(r["title"]) > 200:
            break
        description += r["title"].rstrip(".") + ("" if r["title"].endswith("?") else ".") + " "
    out = [f'<header><a href="{up}">Questions</a><a href="{up}groups/">All groups</a></header>\n<main>',
           f"<h1>{html.escape(title)}</h1>",
           '<ul class="toc">' + "".join(f'<li><a href="#{r["id"]}">{html.escape(r["title"])}</a></li>' for r in rows) + "</ul>"]
    for r in rows:
        level = f' <small>{r["difficulty"]}</small>' if r.get("difficulty") else ""
        out.append(f'<section id="{r["id"]}">\n<h2>{html.escape(r["title"])}{level}</h2>')
        if "question" in r:
            out.append(markdown(r["question"], links))
        if not r["answered"]:
            out.append("<p>No answer yet.</p>")
        for key, label in (("answer", "Answer"), ("mock", "Mock interview")):
            if key in r:
                out.append(f"<details><summary>{label}</summary>\n{markdown(r[key], links)}</details>")
        if r.get("code"):
            code = html.escape(r["code"])
            out.append(f'<details><summary>Code</summary>\n<pre><code class="language-python">{code}</code></pre></details>')
        out.append(f'<p><a href="{up}#{r["id"]}">Mark done or take notes</a></p>\n</section>')
    out.append("</main>")
    return path, shell(f"{title} | AI interview prep", description.strip(), path, "\n".join(out))


def files(rows):
    """Return {path: text} for all generated pages."""
    groups = {}
    for r in rows:
        if r.get("kind") != "guide":
            groups.setdefault(slug(r), []).append(r)
    where = {r["id"]: f"{key}/" for key, rs in groups.items() for r in rs}
    pages = dict(group_page(rs, where) for rs in groups.values())
    topics = {}
    for key, rs in groups.items():
        topics.setdefault(rs[0]["topic"], []).append(f'<li><a href="../{key}/">{html.escape(rs[0]["group"])}</a> <small>{len(rs)}</small></li>')
    body = '<header><a href="../">Questions</a></header>\n<main>\n<h1>All question groups</h1>\n' + "\n".join(
        f'<h2 id="{anchor(t)}">{html.escape(t)}</h2>\n<ul class="toc">{"".join(items)}</ul>' for t, items in topics.items()) + "\n</main>"
    pages["groups/"] = shell("All question groups | AI interview prep",
                             "Interview questions by group: LLMs, AI agents, machine learning, statistics, NLP and coding.", "groups/", body)
    return pages


def main(rows, check=False):
    """Write the pages. With check, return the names of the files that are out of date."""
    pages = files(rows)
    old_map = SITEMAP.read_text() if SITEMAP.exists() else ""
    dates = dict(re.findall(r"<loc>(.*?)</loc><lastmod>(.*?)</lastmod>", old_map))
    today = datetime.date.today().isoformat()
    entries = []
    targets = {PAGE / path / "index.html": text for path, text in pages.items()}
    changed = {p for p, text in targets.items() if not p.exists() or p.read_text() != text}
    gone = [p for p in PAGE.glob("*/**/index.html") if p not in targets]
    for path in ["", *pages]:
        url = f"{SITE}page/{path}"
        new = bool(changed) if not path else PAGE / path / "index.html" in changed
        entries.append(f"<url><loc>{url}</loc><lastmod>{dates.get(url, today) if not new else today}</lastmod></url>")
    new_map = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               + "\n".join(entries) + "\n</urlset>\n")
    stale = [*sorted(changed), *gone] + ([SITEMAP] if new_map != old_map else [])
    if not check:
        for p in changed:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(targets[p])
        for p in gone:
            p.unlink()
            p.parent.rmdir()
        SITEMAP.write_text(new_map)
    return [p.relative_to(ROOT).as_posix() for p in stale]
