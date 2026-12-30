"""Choose which files the chat server may send.

Story: a GET asks for the chat page, an icon, a kit file, or the test results.
Steps: reject a path that leaves those folders, then return the file or None.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHAT = ROOT / "apps" / "demo" / "chat"
KIT = ROOT / "vendor" / "demo-kit"
KIT_PREFIX = "/demo-kit/"
_PAGES = {
    "/": "index.html",
    "/index.html": "index.html",
    "/style.css": "style.css",
    "/chat.js": "chat.js",
    "/maple-tour-story.jpg": "maple-tour-story.jpg",
}
_DOCS = {
    "/docs/test-results.md": ROOT / "docs" / "test-results.md",
}
_ROOT_FILES = {
    "/favicon.svg": KIT / "favicon.svg",
    "/favicon-32.png": KIT / "favicon-32.png",
    "/apple-touch-icon.png": KIT / "apple-touch-icon.png",
    "/favicon.ico": CHAT / "favicon.ico",
}
_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".ico": "image/x-icon",
    ".woff2": "font/woff2",
    ".txt": "text/plain; charset=utf-8",
    ".md": "text/plain; charset=utf-8",
}


def content_type(path):
    """Return the Content-Type for a file this server may send."""
    return _TYPES.get(path.suffix.lower(), "application/octet-stream")


def _inside(path, root):
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    return path.is_file()


def static_file(url_path):
    """Return a file this server may send, or None.

    The chat page, the tour story image, the shared kit, and the four icons
    are included. A path that leaves those folders is not.
    """
    if not url_path.startswith("/") or "\\" in url_path or "\x00" in url_path:
        return None
    root_file = _ROOT_FILES.get(url_path)
    if root_file is not None:
        return root_file if _inside(root_file, ROOT) else None
    name = _PAGES.get(url_path)
    if name is not None:
        file_path = CHAT / name
        return file_path if _inside(file_path, CHAT) else None
    doc = _DOCS.get(url_path)
    if doc is not None:
        return doc if _inside(doc, ROOT / "docs") else None
    if not url_path.startswith(KIT_PREFIX):
        return None
    rel = url_path[len(KIT_PREFIX) :]
    if not rel or rel.startswith("/") or any(part == ".." for part in rel.split("/")):
        return None
    file_path = KIT / rel
    return file_path if _inside(file_path, KIT) else None
