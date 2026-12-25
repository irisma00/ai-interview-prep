# Prompt: solve a coding problem

Replace `{problem}` with a LeetCode number, title or link.

```
Solve {problem} in Python and add it to this repo.

1. Read CONTRIBUTING.md, then coding/graphs/0207-course-schedule/ as an example.
2. Use the existing folder of the problem, or create one under the right pattern.
3. Write the solution file: a brute force version and one or more better versions, each with its time and
   space complexity in the docstring.
4. Write the test file: your own examples, edge cases, and a random test that compares the fast versions
   with the brute force version. Run it.
5. Write README.md with these sections:
   - Problem: a short summary in your own words, one small example of your own, a link.
   - Ask first: questions to ask about input, output, limits and edge cases, and why each matters.
   - Key idea: the insight, and why it is correct.
   - Approaches: brute force first, then better ones. Explain each on an example. Say how the limits on
     the input size rule approaches in or out.
   - Pitfalls.
   - Follow-ups that the mock interview does not answer, with short answers.
   - Mock interview: follow prompts/write-transcript.md.
6. Set related ids. Run python -m pytest, python tools/build_index.py and python tools/build_page.py.

For an SQL problem: write the query in README.md, leave out the solution and test files, and run the query
on your example in SQLite.
```
