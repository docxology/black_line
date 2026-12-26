"""Exact calendar-date enforcement at the intake boundary."""

from __future__ import annotations

from datetime import date

import pytest

from black_line import (
    EvidenceItem,
    WorkAttempt,
    evaluate_work,
    evaluation_record,
    replay_evaluation_record,
)
from black_line.intake import dated_intake, dated_labels, resolve_review_date

RESEARCH = frozenset({"research"})


@pytest.mark.parametrize(
    "value", ["20260718", "2026-W29-6", "2026-7-18", "2026-07-18T00:00:00"]
)
def test_resolve_review_date_rejects_non_calendar_iso_forms(value: str) -> None:
    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        resolve_review_date(value)


def test_resolve_review_date_accepts_exact_calendar_date() -> None:
    assert resolve_review_date("2026-07-18") == date(2026, 7, 18)


@pytest.mark.parametrize("noted_on", ["20260718", "2026-W29-6", "2026-7-18"])
def test_dated_intake_marks_non_calendar_dates_unreadable(noted_on: str) -> None:
    rows = dated_intake((EvidenceItem("data_origin", noted_on),), date(2026, 7, 18), 30)
    assert rows[0].category == "unreadable"
    assert rows[0].noted is None
    fresh, stale, notes = dated_labels(
        (EvidenceItem("data_origin", noted_on),), date(2026, 7, 18), 30
    )
    assert fresh == stale == frozenset()
    assert any("unreadable date" in note for note in notes)


def test_dated_intake_accepts_exact_calendar_date_as_fresh() -> None:
    rows = dated_intake(
        (EvidenceItem("data_origin", "2026-07-18"),), date(2026, 7, 18), 30
    )
    assert rows[0].category == "fresh"
    assert rows[0].noted == date(2026, 7, 18)


@pytest.mark.parametrize("value", ["20260718", "2026-W29-6"])
def test_evaluation_rejects_non_calendar_review_date(value: str) -> None:
    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        evaluate_work(WorkAttempt("work", RESEARCH), as_of=value)


def test_valid_calendar_review_date_reaches_the_assessment() -> None:
    assessment = evaluate_work(WorkAttempt("work", RESEARCH), as_of="2026-07-18")
    assert assessment.evaluated_as_of == "2026-07-18"


def test_evaluation_record_and_replay_agree_on_exact_calendar_date() -> None:
    attempt = WorkAttempt("work", RESEARCH)
    record = evaluation_record(attempt, as_of="2026-07-18")
    assessment, _surfaces = replay_evaluation_record(record)
    assert record.as_of == assessment.evaluated_as_of == "2026-07-18"


@pytest.mark.parametrize("value", ["20260718", "2026-W29-6"])
def test_evaluation_record_rejects_non_calendar_date(value: str) -> None:
    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        evaluation_record(WorkAttempt("work", RESEARCH), as_of=value)
