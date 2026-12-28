# SPDX-License-Identifier: MIT
"""Synthetic priority lists only. No local profile, agenda file or service."""
import copy
import json
from datetime import date, timedelta

import pytest

from assistant_core.agenda import agenda_overview

TODAY = date(2028, 1, 31)


def state(**changes):
    item = {
        "id": "A1", "text": "Résumé für März", "status": "pending", "weight": 86,
        "plans": [{"path": "/internal/plan", "sha256": "a" * 64}], "owner": "internal",
        "timeframe": "2028-Q1", "category": "project",
    }
    return {"schema": "agent-agenda.v1", "revision": 3, "enabled": False, "name": "internal",
            "agenda_id": "internal", "updated_at": "2028-01-30T12:00:00Z", "items": [dict(item, **changes)]}


def project(*items, horizon="all"):
    return agenda_overview({"items": list(items)}, horizon, today=TODAY)


def test_projection_has_only_display_fields_and_does_not_mutate_input():
    document = state()
    original = copy.deepcopy(document)
    result = agenda_overview(document, today=TODAY)
    assert result == {
        "available": True, "source": "agenda_json", "updated_at": document["updated_at"],
        "horizons": ["short", "mid", "long"], "count": 1,
        "items": [{"id": "A1", "title": "Résumé für März", "category": "project", "weight": 86,
                   "priority": "P1", "horizon": "mid", "status": "pending", "progress": 0, "deadline": "2028-Q1"}],
    }
    assert "internal" not in json.dumps(result)
    assert original == document
    assert project()["items"] == [] and project()["available"] is True


def test_fallbacks_sort_before_filter_and_empty_selection():
    rows = [
        {"text": "Done", "weight": 100, "status": "done"},
        {"name": "対象", "priority": "P2", "status": "in_progress"},
        {"title": "Écrire", "weight": 75, "due_date": "2028-02-02", "progress": 27},
        {"text": "أولوية", "weight": 12, "horizon": "kurzfristig"},
    ]
    result = project(*rows)
    assert [r["id"] for r in result["items"]] == ["A3", "A2", "A4", "A1"]
    assert [r["progress"] for r in result["items"]] == [27, 50, 0, 100]
    assert project(*rows, horizon="short")["count"] == 3
    assert project(*rows, horizon="long")["count"] == 0


@pytest.mark.parametrize(("days", "expected"), [(-1, "short"), (30, "short"), (31, "mid"),
                                                (180, "mid"), (181, "long")])
def test_deadline_boundaries(days, expected):
    deadline = (TODAY + timedelta(days=days)).isoformat()
    result = project({"title": "Plan", "target_date": deadline, "weight": 1})
    assert result["items"][0]["horizon"] == expected


@pytest.mark.parametrize(("frame", "expected"), [
    ("2028-02", "short"), ("2028-Q1", "mid"), ("2028-H1", "mid"), ("2028", "long"),
    ("2027-12..2028-02", "short"), ("2027-01+", "long"), ("ongoing", "long"),
])
def test_timeframe(frame, expected):
    assert agenda_overview(state(timeframe=frame), today=TODAY)["items"][0]["horizon"] == expected


def test_explicit_choice_global_deadline_and_weight_boundaries():
    document = state(timeframe=None)
    document["deadline"] = "2028-12-01T00:00:00+00:00"
    assert agenda_overview(document, today=TODAY)["items"][0]["horizon"] == "long"
    assert project({"title": "A", "timeframe": "ongoing", "horizon": "short"})["items"][0]["horizon"] == "short"
    assert [project({"text": "A", "weight": w})["items"][0]["horizon"] for w in (80, 79, 40, 39)] == [
        "short", "mid", "mid", "long"]


@pytest.mark.parametrize("bad", [
    None, [], {}, {"items": {}}, {"schema": "foreign", "items": []}, {"schema": "agent-agenda.v1", "items": []},
    {"items": [{"text": "Demo"}] * 101}, {"items": [None]}, {"items": [{"name": "a", "id": "x"}] * 2},
    {"items": [{"title": "Synthetic"}], "source": "bach_tasks"}, {"items": [], "available": False},
    state(weight=True), state(weight=0), state(weight=101), state(weight=float("inf")), state(id="A0"),
    state(text=" "), state(text="a" * 2001), state(text="internal\x00"), state(text="internal\ud800"),
    state(text="Open /internal/example"), state(text=r"See C:\internal\file"), state(text="file:///internal"),
    state(text="<script>internal</script>"), state(category="../internal"), state(status="internal"),
    state(timeframe="2028-Q5"), state(timeframe="2029..2028"), state(timeframe="2028-13"),
    {"items": [{"title": "A", "progress": float("nan")}]}, {"items": [{"title": "A", "weight": 10**400}]},
    {"items": [{"title": "A", "deadline": "2028-02-30"}]}, {"items": [{"title": "A", "horizon": "other"}]},
    {"items": [], "updated_at": "internal"},
])
def test_invalid_input_rejected_without_echo(bad):
    with pytest.raises(ValueError, match="^invalid agenda$"):
        agenda_overview(bad, today=TODAY)


def test_invalid_filter_and_hidden_invalid_rows_are_rejected():
    with pytest.raises(ValueError, match="^invalid agenda$"):
        project(horizon="internal")
    with pytest.raises(ValueError, match="^invalid agenda$"):
        project({"title": "A", "horizon": "long", "progress": True}, horizon="short")


@pytest.mark.parametrize("bad", [
    state(plans=[{}]), state(plans=[{"path": "/internal", "sha256": "wrong"}]),
    state(owner="../internal"), state(category="not a tag"), state(timeframe="2028-02-01"),
    state(horizon="short", timeframe="not a date"), dict(state(), deadline="2028-02-29T04:05:06"),
])
def test_strict_skill_contract_does_not_fall_back_to_legacy(bad):
    with pytest.raises(ValueError, match="^invalid agenda$") as exc:
        agenda_overview(bad, today=TODAY)
    assert exc.value.__context__ is None


def test_maximum_display_size_and_tie_break():
    result = project(*[{"id": f"A{i:03}", "text": "é" * 2000} for i in range(100, 0, -1)])
    assert result["count"] == 100
    assert [row["id"] for row in result["items"]] == sorted(row["id"] for row in result["items"])
