"""Return the front-desk reply for one chat message, with the key kept off the page.

Story: a visitor sends a message. The front desk answers.
A crash or a leaked key becomes the outage reply.
Steps: count the public chat, ask the front desk, then hide a blank or unsafe reply.
"""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_SCRIPTS = ROOT / "scripts"
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

import answer_reply
import chat_limit
import front_desk

if __package__:
    from .sources import cited_sources
else:
    from sources import cited_sources

# A real key is long. A short setting is left alone so a reply is not damaged.
_KEY_MIN = 20
_STEP_LABELS = {
    "urgent": "Urgent rule",
    "pages": "Page match",
    "price": "Price check",
}
_URGENT_TAG = "Urgent rule · no AI needed"


def trace_fields(trace, reply):
    """Return the step names, the urgent tag, and any page excerpts.

    The page text itself is not included. An urgent reply has no excerpt,
    because the pages were not read.
    """
    steps = trace.get("steps") if isinstance(trace, dict) else None
    if not isinstance(steps, list):
        steps = []
    checks = [_STEP_LABELS[step] for step in steps if step in _STEP_LABELS]
    urgent = "urgent" in steps
    pages = trace.get("pages") if isinstance(trace, dict) else None
    sources = [] if urgent else cited_sources(reply, pages if isinstance(pages, list) else [])
    return {
        "checks": checks,
        "tag": _URGENT_TAG if urgent else "",
        "sources": sources,
    }


def safe_reply(message, base_url, visitor="", trace=None):
    """Return the front-desk reply, with the key kept off the page.

    A crash, a blank reply, or a reply that contains the key becomes
    the outage reply. The key and the customer message are not logged
    and are not sent on. A fact the pages don't cover stays the
    callback reply. This request counts toward the public chat's daily
    limit when it would reach the AI. trace, when it is a dict, records
    which step ran. The reply text is the same either way.
    """
    try:
        with chat_limit.public_chat(visitor):
            if isinstance(trace, dict):
                reply = front_desk.reply_to(message, base_url=base_url, trace=trace)
            else:
                reply = front_desk.reply_to(message, base_url=base_url)
    except Exception:
        return answer_reply.outage_reply()
    if not isinstance(reply, str) or not reply.strip():
        return answer_reply.outage_reply()
    key = os.environ.get(answer_reply.KEY_ENV, "").strip()
    if key and len(key) >= _KEY_MIN and key in reply:
        return answer_reply.outage_reply()
    return reply
