"""Fill the booking address into the chat page.

Story: docs/portfolio.md holds the booking page. The chat page is served with that address.
Steps: read the Book a call line, then replace the mark in the HTML.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHAT = ROOT / "apps" / "demo" / "chat"
PORTFOLIO = ROOT / "docs" / "portfolio.md"
_BOOKING_MARK = "__BOOKING_URL__"
_BOOKING_PREFIX = "Book a call:"


def booking_page():
    """Return the booking page address from docs/portfolio.md.

    That file is the one place to change it. The chat page fills the
    address in when it is served.
    """
    text = PORTFOLIO.read_text(encoding="utf-8")
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith(_BOOKING_PREFIX):
            continue
        url = stripped[len(_BOOKING_PREFIX) :].strip()
        if url.startswith("https://calendar.google.com/"):
            return url
    raise ValueError("docs/portfolio.md needs a Book a call line with the booking page.")


def chat_page():
    """Return the chat page, with the booking address filled in."""
    html = (CHAT / "index.html").read_text(encoding="utf-8")
    return html.replace(_BOOKING_MARK, booking_page())
