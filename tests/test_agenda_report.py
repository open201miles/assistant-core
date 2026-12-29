"""Agenda exports are derived from the same projection as the on-screen list."""
from datetime import date

import pytest

from assistant_core.agenda import agenda_overview

TODAY = date(2026, 12, 1)


def sample():
    return {"items": [
        {"id": "A1", "title": "Bücher/Ideen & März (Entwurf)", "weight": 88, "deadline": "2026-12-10",
         "plans": [{"path": "/hidden/example", "sha256": "a" * 64}], "owner": "secret"},
        {"id": "A2", "title": "Später", "weight": 70, "horizon": "long"},
    ]}


def test_normal_title_with_slash():
    assert agenda_overview(sample(), "short", today=TODAY)["items"][0]["title"] == sample()["items"][0]["title"]


@pytest.mark.parametrize("fmt", ["html", "md", "txt", "pdf"])
def test_same_export_items_without_source_details(fmt):
    from assistant_core.agenda_report import agenda_report
    result = agenda_report(sample(), fmt, "short", today=TODAY)
    assert b"A1" in result and b"A2" not in result and b"hidden" not in result and b"secret" not in result
    assert b"Sp\xc3\xa4ter" not in result
    if fmt == "pdf":
        assert result.startswith(b"%PDF-1.4") and result.rstrip().endswith(b"%%EOF")
        assert b"B\\374cher/Ideen" in result and b"M\\344rz" in result
    else:
        text = result.decode("utf-8")
        assert "Bücher/Ideen" in text and "März" in text
        if fmt == "html":
            assert "&amp;" in text and 'lang="de"' in text


def test_empty_agenda_and_export_choices():
    from assistant_core.agenda_report import agenda_report
    for fmt in ("html", "txt", "md", "pdf"):
        assert b"No items" in agenda_report({"items": []}, fmt, language="en")
    for choice in ("ics", "csv", "", None):
        with pytest.raises(ValueError):
            agenda_report({"items": []}, choice)
    with pytest.raises(ValueError):
        agenda_report(sample(), "txt", language="unknown")


def test_reports_do_not_interpret_title_as_actions():
    from assistant_core.agenda_report import agenda_report
    data = {"items": [{"title": "# [Review](example) & **Notes**"}]}
    assert "[Review](example)" not in agenda_report(data, "md").decode()
    assert "# [Review](example) &amp; **Notes**" in agenda_report(data, "html").decode()


def test_unicode_is_never_silently_discarded_by_pdf():
    from assistant_core.agenda_report import PdfTextUnavailable, agenda_report
    data = {"items": [{"title": "例の計画"}]}
    with pytest.raises(PdfTextUnavailable):
        agenda_report(data, "pdf")
    for fmt in ("html", "md", "txt"):
        assert "例の計画" in agenda_report(data, fmt).decode()


def test_pdf_accepts_all_characters_of_its_font():
    from assistant_core.agenda_report import PdfTextUnavailable, agenda_report
    pdf = agenda_report({"items": [{"title": "u\u0308ben Žatec Šumava Œuvre"}]}, "pdf")
    assert rb"\374ben \216atec \212umava \214uvre" in pdf
    with pytest.raises(PdfTextUnavailable):
        agenda_report({"items": [{"title": "Łódź"}]}, "pdf")


def test_pdf_wraps_and_keeps_all_items():
    from assistant_core.agenda_report import agenda_report
    doc = {"items": [{"title": "W" * 1994 + f"X{i:04d}"} for i in range(10)]}
    result = agenda_report(doc, "pdf")
    assert result.count(b"/Type /Page ") >= 5
    assert result.count(b"W" * 20) > 400
    assert b"X0009" in result

@pytest.mark.parametrize("fmt", ["html", "md", "txt", "pdf"])
@pytest.mark.parametrize("horizon", ["SHORT", " short ", "Mid", "LONG", "ALL"])
def test_exports_use_the_same_normalized_filter_as_the_list(fmt, horizon):
    from assistant_core.agenda_report import agenda_report
    normalized = horizon.strip().lower()
    assert agenda_overview(sample(), horizon, today=TODAY) == agenda_overview(sample(), normalized, today=TODAY)
    assert agenda_report(sample(), fmt, horizon, today=TODAY) == agenda_report(sample(), fmt, normalized, today=TODAY)
