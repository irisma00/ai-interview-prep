# Contributing

Pull requests are welcome. Use your own words, link to sources, and add tests for code. Do not paste problem statements or text from other sites. If you adapt work from another project, add a row to "Credits" in `README.md`. Its license must allow use under GPL-3.0. Without a license, write it new and still credit it. Your contribution is under [GPL-3.0](LICENSE), like the rest of the repo. Do not share questions from a confidential interview.

## Add a question

```
python tools/add_question.py "What is beam search?" --group llm/transformer-basics
python tools/add_question.py --help
```

It writes the format below, finds questions that look alike, and rebuilds the index and the page. An answer can come later.

## Coding problem

```
coding/<pattern>/<4-digit number>-<short-name>/
  README.md
  <short_name>.py
  test_<short_name>.py
```

`README.md` starts with:

```
# 207. Course Schedule
<!-- id: lc-207 | difficulty: Medium | related: lc-200, lc-778 -->
```

Sections, in order: `Problem`, `Ask first`, `Key idea`, `Approaches`, `Pitfalls`, `Follow-ups`, `Mock interview`. `Follow-ups` holds only questions that the mock interview does not answer. Leave it out if there are none.

## Concept question

One file per group, for example `machine-learning/evaluation.md`. Each question is:

```
## How can you tell that a model overfits?
<!-- id: ml-overfitting | related: ml-regularization, ml-bias-variance -->
```

What a good answer holds: a direct answer in 2 to 5 sentences, an example with numbers, and a mock interview if you like. The full steps, also for coding problems, SQL and transcripts, are in [prompts/](prompts).

## No answer yet

Write `_No answer yet._` in place of the answer.

## Checks

```
pip install -r requirements.txt
python -m pytest
python tools/build_index.py
python tools/build_page.py
```

The last two rebuild the index, the page data and the group pages, and report broken ids and links. Commit what they change.
