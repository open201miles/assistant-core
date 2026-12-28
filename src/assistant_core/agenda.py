# SPDX-License-Identifier: MIT
"""Project an explicitly supplied shared agenda into the Life display contract. No I/O."""
from __future__ import annotations

import calendar
import re
from datetime import date, datetime, timezone

_HORIZONS = ("short", "mid", "long")
_ALIASES = {"kurz": "short", "kurzfristig": "short", "mittel": "mid", "medium": "mid",
            "mittelfristig": "mid", "lang": "long", "langfristig": "long"}
_DONE = {"done", "completed", "closed", "erledigt"}
_WEIGHTS = {"p1": 95, "critical": 90, "hoch": 80, "p2": 75, "high": 75, "p3": 50,
            "medium": 50, "mittel": 50, "p4": 25, "low": 25, "niedrig": 25}


def _require(ok):
    if not ok:
        raise ValueError("invalid agenda")


def _text(value, limit=64):
    _require(isinstance(value, str) and 0 < len(value) <= limit and value.isprintable() and value.strip())
    # Display values never carry file or network references, markup or invisible controls.
    # A slash in a title such as "Web/App" is ordinary punctuation. Never expose a plan path.
    _require(not re.search(r"[<>\\]|(?:^|\s)file:|://|(?:^|[\s:=(])/(?!\s)|(?:^|\s)(?:\.{1,2}|~)/",
                           value, re.IGNORECASE))
    return value.strip()


def _timestamp(value: str) -> date:
    _require(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}(?:[T ][0-9:.]+(?:Z|[+-][0-9]{2}:[0-9]{2})?)?", value))
    return datetime.fromisoformat(value.replace("Z", "+00:00")).date()


def _period(atom: str) -> tuple[date, date]:
    match = re.fullmatch(r"([0-9]{4})(?:-(0[1-9]|1[0-2]|Q[1-4]|H[12]))?", atom)
    _require(match)
    year, unit = int(match[1]), match[2]
    _require(1900 <= year <= 2999)
    months = {"Q": 3, "H": 6}.get(unit[0], 1) if unit else 12
    end = int(unit.lstrip("QH")) * months if unit else 12
    return date(year, end - months + 1, 1), date(year, end, calendar.monthrange(year, end)[1])


def _anchor(value: str, *, timeframe=False) -> date | None:
    if value == "ongoing":
        return None
    if value.endswith("+"):
        _period(value[:-1])
        return None
    if ".." in value:
        left, right = value.split("..")
        start, end = _period(left)
        other_start, other_end = _period(right)
        _require(start <= other_start and end <= other_end)
        return other_end
    return _timestamp(value) if not timeframe and len(value) >= 10 else _period(value)[1]


def _horizon(item: dict, deadline: str | None, weight: int, today: date) -> str:
    anchor = _anchor(deadline) if deadline else None
    frame = item.get("timeframe")
    ongoing = frame is not None and _anchor(_text(frame, 32), timeframe=True) is None
    if item.get("horizon") is not None:
        raw = _text(item["horizon"]).lower()
        chosen = _ALIASES.get(raw, raw)
        _require(chosen in _HORIZONS)
        return chosen
    if ongoing:
        return "long"
    if anchor:
        days = (anchor - today).days
        return "short" if days <= 30 else "mid" if days <= 180 else "long"
    return "short" if weight >= 80 else "mid" if weight >= 40 else "long"


def _number(value, minimum=0):
    _require(type(value) in (int, float) and minimum <= value <= 100)
    return round(value)


def _project(item: dict, index: int, strict: bool, default_deadline: str | None, today: date) -> dict:
    _require(isinstance(item, dict))
    if strict:
        _require(isinstance(item["plans"], list) and item["status"] in ("pending", "done"))
        _require(type(item["weight"]) is int and re.fullmatch(r"A[1-9][0-9]{0,2}", item["id"]))
        for link in item["plans"]:
            _require(isinstance(link, dict) and isinstance(link["path"], str)
                     and re.fullmatch(r"[a-f0-9]{64}", link["sha256"]))
        for field in ("owner", "category"):
            value = item.get(field)
            if value is not None:
                _require(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,49}", value, 0 if field == "owner" else re.IGNORECASE)
                         and value.lower() != "none")
        title = item["text"]
    else:
        title = item.get("title") or item.get("text") or item.get("name")
    key = _text(item.get("id", f"A{index}"))
    _require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", key))
    status = _text(item.get("status", "pending")).lower()
    _require(status in _DONE or status in ("pending", "open", "active", "in_progress", "blocked", "paused"))
    priority = item.get("priority")
    if priority is not None:
        priority = _text(priority)
        _require(priority.lower() in _WEIGHTS)
    weight = item.get("weight", _WEIGHTS.get((priority or "").lower(), 50))
    if isinstance(weight, str) and re.fullmatch("[0-9]{1,3}", weight):
        weight = int(weight)
    weight = _number(weight, 1)
    if priority is None:
        priority = "P1" if weight >= 85 else "P2" if weight >= 65 else "P3" if weight >= 40 else "P4"
    progress = item.get("progress")
    if progress is None:
        progress = 100 if status in _DONE else 50 if status == "in_progress" else 0
    category = "agenda" if item.get("category") is None else _text(item["category"], 50)
    deadline = next((_text(item[k]) for k in ("deadline", "due_date", "target_date", "timeframe")
                     if item.get(k) is not None), default_deadline)
    return {
        "id": key, "title": _text(title, 2000), "weight": weight, "priority": priority,
        "horizon": _horizon(item, deadline, weight, today), "status": status, "progress": _number(progress),
        "category": category, "deadline": deadline,
    }


def normalize_horizon(value: str) -> str:
    """Return the common time filter used for the list and its report heading."""
    horizon = _text(value).lower()
    _require(horizon in ("all", *_HORIZONS))
    return horizon


def agenda_overview(document: dict, horizon: str = "all", *, today: date | None = None) -> dict:
    """Read agent-agenda.v1 or a legacy unversioned items object. No activation or fallback to personal goals."""
    try:
        _require(isinstance(document, dict) and (today is None or type(today) is date))
        horizon = normalize_horizon(horizon)
        _require(document.get("source", "agenda_json") == "agenda_json" and document.get("available", True) is True)
        strict = "schema" in document
        if strict:
            _require(document["schema"] == "agent-agenda.v1" and type(document["enabled"]) is bool)
            _require(type(document["revision"]) is int and document["revision"] >= 0)
            _require(isinstance(document["name"], str) and 1 <= len(document["name"]) <= 200)
        items = document["items"]
        _require(isinstance(items, list) and len(items) <= 100)
        updated = document.get("updated_at")
        deadline = document.get("deadline")
        for value in (updated, deadline):
            if value is not None:
                _timestamp(_text(value))
        if strict and deadline is not None and len(deadline) > 10:
            _require(datetime.fromisoformat(deadline.replace("Z", "+00:00")).tzinfo is not None)
        day = today or datetime.now(timezone.utc).date()
        rows = [_project(item, i, strict, deadline, day) for i, item in enumerate(items, 1)]
        _require(len({r["id"] for r in rows}) == len(rows))
        if horizon != "all":
            rows = [r for r in rows if r["horizon"] == horizon]
        rows.sort(key=lambda r: (r["status"] in _DONE, -r["weight"], r["deadline"] or "9999-12-31", r["id"]))
        return {"available": True, "source": "agenda_json", "updated_at": updated, "horizons": list(_HORIZONS),
                "items": rows, "count": len(rows)}
    except (ValueError, KeyError, TypeError, OverflowError):
        pass
    raise ValueError("invalid agenda")
