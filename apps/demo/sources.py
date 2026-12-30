"""Name the pages a reply used, and copy a short excerpt from each one.

Story: when the page asks for a trace, the chat shows which pages the reply named.
Steps: find the From line, match page names, then copy a supporting sentence.
"""

import re

_FROM_TAIL = re.compile(r"\s*From .+?\.\s*$", re.DOTALL)
_WORD = re.compile(r"[a-z0-9$]+")
_EXCERPT_SKIP = {
    "home",
    "services",
    "pricing",
    "service",
    "area",
    "hours",
    "faq",
    "contact",
    "maple",
    "street",
    "plumbing",
    "is",
    "a",
    "fictional",
    "business",
    "and",
    "the",
    "to",
    "of",
    "for",
}


def _reply_body(reply):
    """Return the reply without the closing From line."""
    if not isinstance(reply, str):
        return ""
    return _FROM_TAIL.sub("", reply.strip()).strip()


def _words(text):
    return set(_WORD.findall(text.casefold()))


def _excerpt_for(page, reply):
    """Return a short piece of this page that supports the reply.

    The piece is copied from the page. When the reply's own words sit
    in the page, those words are the excerpt. Otherwise the sentence
    with the most of those words is used.
    """
    text = page.get("text") if isinstance(page, dict) else ""
    if not isinstance(text, str) or not text.strip():
        return ""
    body = _reply_body(reply)
    if body and body in text:
        return body
    body_words = _words(body) - _EXCERPT_SKIP
    if len(body_words) < 2:
        return ""
    best = ""
    best_score = 1
    for piece in re.split(r"(?<=\.)\s+", text):
        sentence = piece.strip()
        if not sentence:
            continue
        score = len(_words(sentence) & body_words)
        if score > best_score:
            best_score = score
            best = sentence
    if not best:
        return ""
    if len(best) > 320:
        best = best[:320].rsplit(" ", 1)[0]
    if best and not best.endswith("."):
        best = best + "."
    return best


def cited_sources(reply, pages):
    """Return a chip for each page named at the end of the reply."""
    if not isinstance(reply, str):
        return []
    match = re.search(r"From (.+)\.\s*$", reply.strip())
    if not match:
        return []
    clause = match.group(1)
    ranked = []
    for page in pages or []:
        if not isinstance(page, dict):
            continue
        name = page.get("name")
        if not isinstance(name, str) or not name:
            continue
        at = clause.find(name)
        if at == -1:
            continue
        ranked.append((at, len(name), page))
    ranked.sort(key=lambda item: (item[0], -item[1]))
    sources = []
    seen = set()
    for _at, _length, page in ranked:
        name = page["name"]
        if any(name != other and name in other for other in seen):
            continue
        seen.add(name)
        excerpt = _excerpt_for(page, reply)
        if not excerpt:
            continue
        sources.append({"label": name + " page", "excerpt": excerpt})
    return sources
