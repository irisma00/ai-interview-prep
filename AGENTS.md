# Guide for coding agents

This repo holds interview questions, answers, mock interview transcripts and tested Python solutions. File formats are in [CONTRIBUTING.md](CONTRIBUTING.md).

## Map

| Path | Content |
| --- | --- |
| `coding/<pattern>/<number>-<name>/` | One LeetCode problem: `README.md`, solution, test |
| `coding/guides/` | Pattern guides with reference code |
| `data-coding/` | Statistics, metrics and simulation questions, with code and tests |
| `machine-learning/`, `statistics/`, `nlp/`, `llm/`, `llm-agents/` | Concept questions, one file per group |
| `my-questions/` | The user's private questions, if any. Git ignores the folder. Never commit it |
| `prompts/` | Prompts for adding questions, writing answers and transcripts, and running a mock interview |
| `page/index.html` | The question page: open it in a browser to read questions, mark them done and write notes |
| `tools/build_page.py` | Writes `page/questions.js`, one plain page per group for search engines (`page/<folder>/<group>/`) and `sitemap.xml` |
| `tools/add_question.py` | Adds one or many questions in the right format and rebuilds the index and the page |
| `tools/build_index.py` | Collects all questions, checks ids and links, writes the index in `README.md` |

Every question has an id in a comment under its heading, such as `<!-- id: lc-207 | ... -->`. Find one with `grep -rnE "id: lc-207( |$)" --include="*.md" .`

A question without an answer has the line `_No answer yet._`. List them with `python tools/build_index.py --open`.

## What the user may ask

| Request | Do this |
| --- | --- |
| Set up | `python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt`, then `python -m pytest` |
| "Answer question X" or "solve problem X" | Follow [prompts/solve-coding-problem.md](prompts/solve-coding-problem.md) or [prompts/answer-concept-question.md](prompts/answer-concept-question.md) |
| "Write the transcript for X" | Follow [prompts/write-transcript.md](prompts/write-transcript.md) |
| "Interview me" | Follow [prompts/mock-interview.md](prompts/mock-interview.md). Do not show the answer first |
| "Show me the questions" | Open `page/index.html` in a browser. Marks and notes stay in that browser |
| "Make my own copy of the page" | In Claude, publish `page/index.html` and `page/questions.js` as one private artifact with the `db` and `user` capabilities. Marks and notes are then saved to the user's account |
| "Add these questions I found" (text, link, list or screenshot) | Follow [prompts/add-questions.md](prompts/add-questions.md) |
| "Keep them private" | The same, with `--private` |

## Rules

- Follow the rules at the top of [CONTRIBUTING.md](CONTRIBUTING.md): own words, credits, no confidential questions.
- Keep code, docstrings and comments within 79 columns.
- Run all code before you write down its output. Do not guess numbers.
- Keep ids stable. The question page stores Done marks and notes under them.
- Do not edit the index in `README.md`, `page/questions.js`, the group pages or `sitemap.xml` by hand.
- Keep the user's own progress, notes and interview details out of the repo files.
- After a change, run `python -m pytest`, then `python tools/build_index.py` and `python tools/build_page.py`, and fix what they report.
