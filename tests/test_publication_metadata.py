"""Version agreement, canonical citation URLs, licensing, and disclosure boundaries."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from black_line import __version__

ROOT = Path(__file__).resolve().parents[1]
CITATION = ROOT / "CITATION.cff"
ZENODO = ROOT / ".zenodo.json"
CONFIG = ROOT / "docs" / "manuscript" / "config.yaml"
LICENSE = ROOT / "LICENSE"
PUBLICATION = ROOT / "docs" / "publication.md"
README = ROOT / "README.md"
RELEASES = ROOT / "docs" / "releases"

SELF = "black_line"
SIBLINGS = ("red_line", "golden_line", "white_line", "line_set", "witness_register")


def _config_paper_version() -> str:
    text = CONFIG.read_text(encoding="utf-8")
    in_paper = False
    for line in text.splitlines():
        if line.strip() and not line.startswith((" ", "#")):
            in_paper = line.strip() == "paper:"
            continue
        if in_paper:
            match = re.match(r'\s+version:\s*"([^"]+)"\s*$', line)
            if match:
                return match.group(1)
    raise AssertionError("paper.version not found in manuscript/config.yaml")


def _cff_field(name: str) -> str:
    for line in CITATION.read_text(encoding="utf-8").splitlines():
        match = re.match(rf'{name}:\s*"([^"]+)"\s*$', line)
        if match:
            return match.group(1)
    raise AssertionError(f"{name} not found in CITATION.cff")


def test_the_four_version_statements_agree() -> None:
    """Package, manuscript, CITATION.cff, and .zenodo.json state one version."""

    zenodo = json.loads(ZENODO.read_text(encoding="utf-8"))
    assert _cff_field("version") == __version__
    assert zenodo["version"] == __version__
    assert _config_paper_version() == __version__


def test_readme_states_current_version_and_marks_the_archive_historical() -> None:
    """The README header must not label the 0.6.1 ZIP as the current archive."""

    readme = README.read_text(encoding="utf-8")
    header = "\n".join(readme.splitlines()[:8])
    assert f"Current source version: {__version__}" in header
    assert "](CHANGELOG.md)" in header
    archive_lines = [
        line for line in readme.splitlines() if "10.5281/zenodo.24069415" in line
    ]
    assert archive_lines, "README must retain the historical 0.6.1 source ZIP DOI"
    for line in archive_lines:
        lowered = line.lower()
        assert "last deposited source archive" in lowered, line
        assert "historical" in lowered, line
    assert "**Source archive (v0.6.1):**" not in readme


def test_publication_guide_matches_current_source_and_deposited_archive_wording() -> (
    None
):
    publication = PUBLICATION.read_text(encoding="utf-8")
    assert f"For source version {__version__}" in publication
    assert "Last deposited source archive" in publication
    assert "10.5281/zenodo.24069415" in publication


def test_v06_release_records_are_linked_and_fact_bounded() -> None:
    readme = (RELEASES / "README.md").read_text(encoding="utf-8")
    for version in ("0.6.0", "0.6.1", "0.6.2"):
        record = RELEASES / f"v{version}.md"
        assert record.is_file(), record
        assert f"](v{version}.md)" in readme, version
        text = record.read_text(encoding="utf-8")
        assert f"Black Line {version}" in text, version
        assert f"`v{version}`" in text, version


def test_v06_release_records_do_not_assign_unrecorded_dois() -> None:
    doi = re.compile(r"10\.5281/zenodo\.\d+")
    assert not doi.findall((RELEASES / "v0.6.0.md").read_text(encoding="utf-8"))
    assert set(doi.findall((RELEASES / "v0.6.1.md").read_text(encoding="utf-8"))) == {
        "10.5281/zenodo.24069415"
    }
    assert set(doi.findall((RELEASES / "v0.6.2.md").read_text(encoding="utf-8"))) <= {
        "10.5281/zenodo.24069415"
    }


def test_the_citation_names_this_repository_exactly() -> None:
    expected = f"https://github.com/docxology/{SELF}"
    assert _cff_field("repository-code") == expected
    zenodo = json.loads(ZENODO.read_text(encoding="utf-8"))
    supplements = [
        item["identifier"]
        for item in zenodo["related_identifiers"]
        if item["relation"] == "isSupplementTo"
    ]
    assert supplements == [expected]


def test_retained_citation_cohort_uses_canonical_urls() -> None:
    """Every retained citation reference uses its canonical public URL."""

    citation = CITATION.read_text(encoding="utf-8")
    zenodo = json.loads(ZENODO.read_text(encoding="utf-8"))
    identifiers = {item["identifier"] for item in zenodo["related_identifiers"]}
    for sibling in SIBLINGS:
        url = f"https://github.com/docxology/{sibling}"
        assert f'repository-code: "{url}"' in citation, sibling
        assert url in identifiers, sibling


def _publication_companion_dois() -> dict[str, str]:
    dois = {}
    for line in PUBLICATION.read_text(encoding="utf-8").splitlines():
        match = re.match(
            r"^\|\s*`([a-z_]+)`\s*\|.*\|\s*`https://doi\.org/"
            r"(10\.5281/zenodo\.\d+)`\s*\|$",
            line,
        )
        if match:
            dois[match.group(1)] = match.group(2)
    return dois


def _cff_companion_dois() -> dict[str, str]:
    references = CITATION.read_text(encoding="utf-8").split("references:\n", 1)[1]
    dois = {}
    for block in re.split(r"\n  - ", "\n" + references):
        title = re.search(r'title:\s*"([^"]+)"', block)
        doi = re.search(r'doi:\s*"([^"]+)"', block)
        if title and doi and title.group(1) in SIBLINGS:
            dois[title.group(1)] = doi.group(1)
    return dois


def test_companion_dois_agree_across_publication_and_citation_metadata() -> None:
    """The active publication table, CITATION.cff, and .zenodo.json agree."""

    publication = _publication_companion_dois()
    citation = _cff_companion_dois()
    zenodo = json.loads(ZENODO.read_text(encoding="utf-8"))
    cited_dois = {
        item["identifier"]
        for item in zenodo["related_identifiers"]
        if item["scheme"] == "doi" and item["relation"] == "cites"
    }
    assert set(publication) == set(SIBLINGS), publication
    assert set(citation) == set(SIBLINGS), citation
    for sibling in SIBLINGS:
        assert publication[sibling] == citation[sibling], sibling
        assert publication[sibling] in cited_dois, sibling


def test_the_license_declares_both_halves() -> None:
    text = LICENSE.read_text(encoding="utf-8")
    assert "MIT License" in text
    assert "CC BY 4.0" in text or "CC-BY-4.0" in text
    assert "creativecommons.org/licenses/by/4.0" in text
    assert "Permission is hereby granted, free of charge" in text


MIT_PREFIXES = ("src/", "tests/", "scripts/")
MIT_FILES = frozenset({"pyproject.toml", "uv.lock"})
CC_PREFIXES = ("docs/", "data/", ".agents/", ".github/")
CC_FILES = frozenset(
    {
        ".docxology/.sidecar-lock.toml",
        ".docxology/manifest.toml",
        "README.md",
        "AGENTS.md",
        "CHANGELOG.md",
        "CITATION.cff",
        ".zenodo.json",
        ".gitignore",
        ".python-version",
        "LICENSE",
        "CONTRIBUTING.md",
        "codemeta.json",
        "compliance_profile.yaml",
        "run.sh",
    }
)


def _license_bucket(path: str) -> str | None:
    if path in MIT_FILES or path.startswith(MIT_PREFIXES):
        return "MIT"
    if path in CC_FILES or path.startswith(CC_PREFIXES):
        return "CC-BY-4.0"
    return None


def _tracked_paths() -> list[str]:
    if shutil.which("git") is None:
        pytest.skip("git is not installed, so tracked paths cannot be enumerated")
    result = subprocess.run(  # noqa: S603
        ["git", "ls-files", "-z"],
        cwd=ROOT,
        capture_output=True,
        timeout=60,
        check=True,
    )
    return [item.decode("utf-8") for item in result.stdout.split(b"\0") if item]


def test_every_tracked_path_maps_to_exactly_one_license_bucket() -> None:
    """The LICENSE scope must name a bucket for every tracked path."""

    paths = _tracked_paths()
    assert len(paths) >= 100, "a truncated file list would make this vacuous"
    unclassified = [path for path in paths if _license_bucket(path) is None]
    assert unclassified == [], unclassified
    assert _license_bucket("src/black_line/evaluator.py") == "MIT"
    assert _license_bucket("pyproject.toml") == "MIT"
    assert _license_bucket("data/claim_ledger.yaml") == "CC-BY-4.0"
    assert _license_bucket(".agents/skills/black-line/SKILL.md") == "CC-BY-4.0"
    assert _license_bucket(".github/workflows/validate.yml") == "CC-BY-4.0"
    assert _license_bucket(".docxology/manifest.toml") == "CC-BY-4.0"
    assert _license_bucket(".docxology/.sidecar-lock.toml") == "CC-BY-4.0"
    assert _license_bucket(".docxology/unclassified.toml") is None
    assert _license_bucket("unclassified/path.txt") is None


def test_no_absolute_local_path_is_shipped() -> None:
    """A path from the author's machine is both noise and a small leak."""

    skip_dirs = {
        ".git",
        ".venv",
        "output",
        "htmlcov",
        "__pycache__",
        ".pytest_cache",
        ".ruff_cache",
        "node_modules",
    }
    text_suffixes = {
        ".py",
        ".md",
        ".toml",
        ".cff",
        ".json",
        ".yaml",
        ".yml",
        ".bib",
        ".txt",
        ".sh",
        ".cfg",
    }
    offenders = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix not in text_suffixes:
            continue
        if any(part in skip_dirs for part in path.parts):
            continue
        if path.name == "test_publication_metadata.py":
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        # Derive the machine-local prefix at runtime to avoid hardcoding
        # a path literal that would trip the lexical no-local-path guards.
        _home_parent = str(Path.home().parent) + "/"
        if _home_parent in content:
            offenders.append(str(path.relative_to(ROOT)))
    assert not offenders, f"absolute local paths in: {offenders}"


def test_codemeta_matches_pyproject_and_citation_metadata() -> None:
    codemeta = json.loads((ROOT / "codemeta.json").read_text(encoding="utf-8"))
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert codemeta["name"] == SELF
    assert codemeta["version"] == __version__
    assert f'version = "{__version__}"' in pyproject
    assert codemeta["codeRepository"] == f"https://github.com/docxology/{SELF}"
    assert codemeta["license"] == [
        "https://spdx.org/licenses/MIT",
        "https://spdx.org/licenses/CC-BY-4.0",
    ]
    assert (
        codemeta["description"]
        == "A positive practice instrument for concise, inspectable, revisable work"
    )
    assert "datePublished" not in codemeta
    assert (
        "date-released:"
        not in CITATION.read_text(encoding="utf-8").split("references:", 1)[0]
    )
    assert codemeta["dateModified"] == "-".join(__version__.split(".")[:3])
    assert f'  date: "{codemeta["dateModified"]}"' in CONFIG.read_text(encoding="utf-8")
    assert "dateCreated" not in codemeta


def test_zenodo_peer_relations_mark_only_line_set_as_part_of() -> None:
    zenodo = json.loads(ZENODO.read_text(encoding="utf-8"))
    relations = {
        item["identifier"]: item["relation"]
        for item in zenodo["related_identifiers"]
        if item["scheme"] == "url"
    }
    for peer in ("red_line", "golden_line", "white_line"):
        assert relations[f"https://github.com/docxology/{peer}"] == "references"
    assert relations["https://github.com/docxology/line_set"] == "isPartOf"


def test_the_license_listing_names_every_cc_metadata_file_under_the_root() -> None:
    license_text = LICENSE.read_text(encoding="utf-8")
    for filename in (
        "CONTRIBUTING.md",
        "codemeta.json",
        "compliance_profile.yaml",
        "run.sh",
    ):
        assert f"`{filename}`" in license_text, filename
