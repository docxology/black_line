#!/usr/bin/env python3
"""Generate or check the Black Line API index from the package AST.

The committed ``docs/api/index.md`` names every public module, its exported
symbols, their signatures, and their summaries. It is derived with the standard
library AST only, so a checkout can validate the page offline and deterministic
bytes follow from the same source.
"""

from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "src" / "black_line"
INDEX_PATH = ROOT / "docs" / "api" / "index.md"

CURATED_PAGES = (
    ("analysis.md", "Analysis and review comparison"),
    ("archives.md", "Archives and transport"),
    ("evaluation.md", "Evaluation and model records"),
    ("tooling.md", "Registry and project tooling"),
)


def _module_name(path: Path) -> str:
    parts = list(path.relative_to(ROOT / "src").with_suffix("").parts)
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def _public_modules() -> list[tuple[str, Path]]:
    modules: list[tuple[str, Path]] = []
    for path in sorted(PACKAGE.rglob("*.py")):
        relative = path.relative_to(PACKAGE)
        if "__pycache__" in relative.parts:
            continue
        if any(part.startswith("_") for part in relative.parts[:-1]):
            continue
        if path.name.startswith("_") and path.name != "__init__.py":
            continue
        modules.append((_module_name(path), path))
    return sorted(modules, key=lambda pair: pair[0])


def _summary(node: ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    docstring = ast.get_docstring(node, clean=True) or ""
    for line in docstring.splitlines():
        if line.strip():
            return line.strip()
    return ""


def _signature(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    prefix = "async def" if isinstance(node, ast.AsyncFunctionDef) else "def"
    arguments = ast.unparse(node.args)
    returns = f" -> {ast.unparse(node.returns)}" if node.returns is not None else ""
    return f"{prefix} {node.name}({arguments}){returns}"


def _class_signature(node: ast.ClassDef) -> str:
    arguments = [ast.unparse(base) for base in node.bases]
    arguments.extend(
        f"{keyword.arg}={ast.unparse(keyword.value)}"
        if keyword.arg is not None
        else f"**{ast.unparse(keyword.value)}"
        for keyword in node.keywords
    )
    suffix = f"({', '.join(arguments)})" if arguments else ""
    return f"class {node.name}{suffix}"


def _exported_names(tree: ast.Module) -> list[str] | None:
    for node in tree.body:
        if isnode_assign_all(node):
            raw = ast.literal_eval(node.value)
            if isinstance(raw, (list, tuple)):
                return [item for item in raw if isinstance(item, str)]
    return None


def isnode_assign_all(node: ast.AST) -> bool:
    return isinstance(node, ast.Assign) and any(
        isinstance(target, ast.Name) and target.id == "__all__"
        for target in node.targets
    )


def _constant_signature(node: ast.Assign | ast.AnnAssign) -> str:
    if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
        if node.value is not None:
            rendered = ast.unparse(node.value)
            if "\n" not in rendered and len(rendered) <= 88:
                return f"{node.target.id}: {ast.unparse(node.annotation)} = {rendered}"
        return f"{node.target.id}: {ast.unparse(node.annotation)}"
    if isinstance(node, ast.Assign):
        names = [target.id for target in node.targets if isinstance(target, ast.Name)]
        rendered = ast.unparse(node.value)
        if names and "\n" not in rendered and len(rendered) <= 88:
            return f"{', '.join(names)} = {rendered}"
    return "constant"


def _module_lines(module: str, path: Path) -> list[str]:
    relative = path.relative_to(ROOT).as_posix()
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=relative)
    exported = _exported_names(tree)
    lines = [
        f"### `{module}`",
        "",
        f"Source: [`{relative}`](../../{relative})",
        "",
    ]
    if module == "black_line":
        excerpt = (ast.get_docstring(tree, clean=True) or "").splitlines()
        if excerpt:
            lines.extend([excerpt[0], ""])
        if exported:
            names = ", ".join(f"`{name}`" for name in sorted(exported))
            lines.extend([f"Package exports: {names}.", ""])
        return lines
    docstring = ast.get_docstring(tree, clean=True)
    if docstring:
        lines.extend([docstring.strip(), ""])
    admitted = set(exported) if exported is not None else None
    entries: list[tuple[str, str]] = []
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            if admitted is None or node.name in admitted:
                entries.append(
                    (
                        _class_signature(node),
                        _summary(node),
                    )
                )
        elif isinstance(
            node, (ast.FunctionDef, ast.AsyncFunctionDef)
        ) and not node.name.startswith("_"):
            if admitted is None or node.name in admitted:
                entries.append((_signature(node), _summary(node)))
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            name = node.target.id
            if not name.startswith("_") and (admitted is None or name in admitted):
                constant = _constant_signature(node)
                entries.append((constant, ""))
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and not target.id.startswith("_"):
                    if admitted is None or target.id in admitted:
                        entries.append((_constant_signature(node), ""))
                    break
    if entries:
        lines.extend(["| Symbol | Summary |", "| --- | --- |"])
        for symbol, summary in sorted(entries):
            escaped = symbol.replace("|", "\\|")
            lines.append(f"| `{escaped}` | {summary} |")
        lines.append("")
    return lines


def render_index() -> str:
    lines = [
        "<!-- Generated by scripts/build_api_docs.py from src/black_line. "
        "Do not edit by hand. -->",
        "",
        "# Black Line API index",
        "",
        "This index is generated from the package source. It lists every public",
        "module, exported symbol, and top-level definition with its signature.",
        "See the [API overview](README.md) and [usage guide](../usage.md) for",
        "worked examples and scope boundaries.",
        "",
        "## Curated API pages",
        "",
    ]
    for filename, title in CURATED_PAGES:
        lines.append(f"- [{title}]({filename})")
    lines.extend(["", "## Public modules", ""])
    for module, path in _public_modules():
        lines.extend(_module_lines(module, path))
    return "\n".join(lines).rstrip() + "\n"


def check_index() -> list[str]:
    expected = render_index()
    if not INDEX_PATH.is_file():
        return [f"missing generated API index: {INDEX_PATH.relative_to(ROOT)}"]
    current = INDEX_PATH.read_text(encoding="utf-8")
    if current != expected:
        return [f"stale generated API index: {INDEX_PATH.relative_to(ROOT)}"]
    if "Generated-by-hand starting point" in current:
        return ["docs/api/index.md still contains the hand-written placeholder"]
    return []


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="build_api_docs.py",
        description="Generate or validate docs/api/index.md from src/black_line.",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--write",
        action="store_true",
        help="write the generated API index instead of checking it",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="fail if the committed API index is stale (the default)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.write and args.check:
        print("build_api_docs.py: choose --write or --check, not both", file=sys.stderr)
        return 2
    if args.write:
        INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
        INDEX_PATH.write_text(render_index(), encoding="utf-8")
        print(f"wrote {INDEX_PATH.relative_to(ROOT)}")
        return 0
    problems = check_index()
    if problems:
        for problem in problems:
            print(f"FAIL {problem}")
        return 1
    print("PASS API index current")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
