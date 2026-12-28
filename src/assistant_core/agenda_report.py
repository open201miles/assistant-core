# SPDX-License-Identifier: MIT
"""In-memory agenda reports. Never copy a plan path, original record or owner into a download."""
from __future__ import annotations

import html
import re
import textwrap
from datetime import date

from .agenda import agenda_overview, normalize_horizon

_LABELS = {
    "de": ("Kurzfristig", "Mittelfristig", "Langfristig", "Alle Zeiträume", "Keine Einträge",
           "Gewicht", "Fortschritt", "Frist"),
    "en": ("Short term", "Medium term", "Long term", "All horizons", "No items",
           "Weight", "Progress", "Due"),
}


class PdfTextUnavailable(ValueError):
    """The built-in font cannot display this text. HTML retains the full Unicode title."""


def _pdf(heading: str, rows: list[tuple[str, str]]) -> bytes:
    from .kalender.kalender_core import _WINANSI_EXTRA, _assemble_pdf_document, _pdf_encode_str

    def literal(text):
        if not all(32 <= ord(ch) < 127 or 160 <= ord(ch) <= 255 or ch in _WINANSI_EXTRA for ch in text):
            raise PdfTextUnavailable("use a Unicode export")
        return _pdf_encode_str(text)

    # Keep even full-width Helvetica capitals inside the margins. Wrap long labels as well.
    pages = []
    draw = []
    y = 0

    def page():
        nonlocal draw, y
        y = 748
        draw = ["0.07 0.19 0.28 rg", f"BT /F2 17 Tf 46 790 Td {literal(heading)} Tj ET",
                "0.12 0.47 0.48 RG 46 772 m 549 772 l S",
                f"0.3 0.4 0.5 rg BT /F1 9 Tf 46 28 Td (mile201   /   {len(pages) + 1}) Tj ET"]

    page()
    for title, details in rows:
        if y < 94:
            pages.append("\n".join(draw))
            page()
        for value, font, colour, line_size in ((title, "F2 10", "0.07 0.19 0.28", 49),
                                               (details, "F1 9", "0.2 0.34 0.38", 54)):
            for line in textwrap.wrap(value, width=line_size, break_on_hyphens=False):
                if y < 52:
                    pages.append("\n".join(draw))
                    page()
                draw.append(f"{colour} rg BT /{font} Tf 46 {y} Td {literal(line)} Tj ET")
                y -= 14
        y -= 10
    pages.append("\n".join(draw))
    return _assemble_pdf_document(pages, 595, 842)


def agenda_report(document: dict, fmt: str, horizon: str = "all", *,
                  today: date | None = None, language: str = "de") -> bytes:
    """Export the same filtered projection as the GUI. No calendar or task fallback."""
    if fmt not in ("html", "txt", "md", "pdf") or language not in ("de", "en"):
        raise ValueError("invalid agenda report")
    horizon = normalize_horizon(horizon)
    data = agenda_overview(document, horizon, today=today)
    short, medium, long, all_times, empty, weight, progress, due = _LABELS[language]
    labels = {"short": short, "mid": medium, "long": long, "all": all_times}
    heading = "Agenda · " + labels[horizon]
    rows = []
    for row in data["items"]:
        title = f"{row['id']}  {row['title']}"
        info = " · ".join([
            labels[row["horizon"]], row["category"], row["priority"], row["status"],
            f"{weight} {row['weight']}", f"{progress} {row['progress']}%", f"{due} {row['deadline'] or '–'}",
        ])
        rows.append((title, info))
    if not rows:
        rows.append((empty, ""))
    if fmt == "pdf":
        return _pdf(heading, rows)
    if fmt == "html":
        cards = "".join(f"<li><strong>{html.escape(title)}</strong><p>{html.escape(info)}</p></li>"
                        for title, info in rows)
        text = (f'<!doctype html><html lang="{language}"><meta charset="utf-8"><title>{heading}</title>'
                '<style>body{margin:2rem auto;padding:0 1rem;max-width:48rem;color:#122832;'
                'font:1rem/1.5 system-ui;overflow-wrap:anywhere}li{break-inside:avoid;padding:1rem 0;'
                'border-top:1px solid #9db8b9}p{color:#375461;margin:.35rem 0}</style>'
                f'<main><h1>{heading}</h1><ol>{cards}</ol></main></html>\n')
    elif fmt == "md":
        def escape(value):
            return re.sub(r"([\\`*_{}\[\]()#+!|~])", r"\\\1", value).replace("&", "&amp;")
        text = f"# {heading}\n" + "".join(f"\n## {escape(title)}\n\n{escape(info)}\n" for title, info in rows)
    else:
        text = heading + "\n" + "".join(f"\n{title}\n{info}\n" for title, info in rows)
    return text.encode("utf-8")
