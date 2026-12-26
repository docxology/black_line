# Black Line API

Black Line evaluates self-declared evidence coverage against a practice
registry. Use the supported names in [`black_line.__all__`](../../src/black_line/__init__.py)
from a Python 3.11 or newer environment.

| Task | Reference |
| --- | --- |
| Submit an attempt and read its evaluation | [Evaluation](evaluation.md) |
| Compare reviews, freshness windows, and declaration coverage | [Analysis](analysis.md) |
| Archive, replay, and exchange retained assessments | [Archives and transport](archives.md) |
| Validate the registry or build figures and manuscript artifacts | [Project tooling](tooling.md) |

The generated [API index](index.md) lists every public module, exported
symbol, and definition with its signature; regenerate it with
`uv run python scripts/build_api_docs.py --write` and verify it with
`--check`. The [usage guide](../usage.md) provides complete examples. The
[claim ledger](../claims.md) states what the instrument can establish.
A status describes declaration coverage under the supplied registry and review
date. Human review remains responsible for evidence quality and judgment.

The package ships Python imports. The local commands are repository scripts
and the exchange format is a record passed by value. See the
[documentation index](../README.md) and [editing guidance](AGENTS.md).
