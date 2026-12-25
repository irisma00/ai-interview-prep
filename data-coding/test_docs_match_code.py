"""Check that the .md files and the .py files agree.

1. Every function, class and constant in a ```python block equals the one in the .py file.
2. Every public definition in the .py file appears in the .md file.
3. Every ```pycon example gives the printed output.

A block with "<!-- buggy -->" on the line before it is a broken version. It is left out of
check 1, and buggy ```pycon examples run against the buggy code.
"""
import ast
import doctest
import importlib
import re
from pathlib import Path

import pytest

HERE = Path(__file__).parent
DOCS = [p for p in sorted(HERE.glob("*.md")) if p.name != "README.md"]
BLOCK = re.compile(r"(<!-- buggy -->\n)?```(python|pycon)\n(.*?)\n```", re.S)


def module_name(doc):
    return doc.stem.replace("-", "_")


def blocks(doc, kind, buggy=False):
    for match in BLOCK.finditer(doc.read_text()):
        if match[2] == kind and bool(match[1]) == buggy:
            yield match[3]


def definitions(source):
    """Map each top-level function, class or constant to its exact source text."""
    lines = source.splitlines()
    found = {}
    for node in ast.parse(source).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            name = node.name
        elif isinstance(node, ast.Assign):
            name = node.targets[0].id
        else:
            continue
        found[name] = "\n".join(lines[node.lineno - 1:node.end_lineno])
    return found


def run_examples(examples, namespace, name):
    runner = doctest.DocTestRunner(verbose=False)
    for text in examples:
        test = doctest.DocTestParser().get_doctest(text + "\n", namespace, name, name, 0)
        namespace = test.globs
        runner.run(test, clear_globs=False)
    assert runner.failures == 0


def test_docs_exist():
    assert DOCS


@pytest.mark.parametrize("doc", DOCS, ids=lambda p: p.stem)
def test_code_is_the_same(doc):
    code = definitions((HERE / f"{module_name(doc)}.py").read_text())
    shown = {}
    for block in blocks(doc, "python"):
        shown.update(definitions(block))
    assert shown == code


@pytest.mark.parametrize("doc", DOCS, ids=lambda p: p.stem)
def test_examples_give_the_printed_output(doc):
    module = importlib.import_module(module_name(doc))
    run_examples(blocks(doc, "pycon"), dict(vars(module)), doc.stem)


@pytest.mark.parametrize("doc", DOCS, ids=lambda p: p.stem)
def test_buggy_examples_give_the_printed_output(doc):
    namespace = {}
    for block in blocks(doc, "python", buggy=True):
        exec(block, namespace)
    run_examples(blocks(doc, "pycon", buggy=True), namespace, doc.stem)
