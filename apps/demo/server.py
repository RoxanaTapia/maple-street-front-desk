"""Serve the chat page and the /reply endpoint.

Story: the browser loads the page, then posts one message at a time.
Steps: send a file, or read JSON, ask for a reply, and send JSON back.
"""

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
_SCRIPTS = ROOT / "scripts"
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

import answer_reply
import chat_limit

if __package__:
    from .chat_page import chat_page
    from .files import content_type, static_file
    from .reply import safe_reply, trace_fields
else:
    from chat_page import chat_page
    from files import content_type, static_file
    from reply import safe_reply, trace_fields

_MAX_BODY = 8000


def _json_bytes(payload):
    text = json.dumps(payload, ensure_ascii=False)
    # Keep the reply as data. A browser that sniffs the body still sees text.
    text = text.replace("<", "\\u003c").replace(">", "\\u003e")
    return text.encode("utf-8")


class DemoServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, address, base_url):
        self.base_url = base_url
        super().__init__(address, DemoHandler)


class DemoHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = unquote(urlsplit(self.path).path)
        file_path = static_file(path)
        if file_path is None:
            self._send_text(404, "Not found\n")
            return
        if path in ("/", "/index.html"):
            try:
                body = chat_page().encode("utf-8")
            except ValueError:
                self._send_text(500, "The booking page address is missing.\n")
                return
            self._send_bytes(200, body, content_type(file_path))
            return
        self._send_bytes(200, file_path.read_bytes(), content_type(file_path))

    def do_POST(self):
        try:
            self._post()
        except Exception:
            self._send_json(200, {"reply": answer_reply.outage_reply()})

    def _post(self):
        path = unquote(urlsplit(self.path).path)
        if path != "/reply":
            self._send_json(404, {"reply": ""})
            return
        payload = self._read_json()
        if not isinstance(payload, dict):
            self._send_json(400, {"reply": ""})
            return
        message = payload.get("message")
        if not isinstance(message, str) or not message.strip():
            self._send_json(400, {"reply": ""})
            return
        want_trace = payload.get("trace") is True
        trace = {} if want_trace else None
        reply = safe_reply(message, self.server.base_url, visitor=self._visitor(), trace=trace)
        body = {"reply": reply}
        if want_trace:
            body.update(trace_fields(trace, reply))
        self._send_json(200, body)

    def _visitor(self):
        connected = self.client_address[0] if self.client_address else ""
        return chat_limit.visitor_key(self.headers.get("X-Forwarded-For", ""), connected)

    def _read_json(self):
        raw_length = self.headers.get("Content-Length", "")
        if not raw_length.isdigit():
            return None
        length = int(raw_length)
        if length > _MAX_BODY:
            return None
        data = self.rfile.read(length)
        try:
            return json.loads(data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None

    def _send_json(self, status, payload):
        self._send_bytes(status, _json_bytes(payload), "application/json; charset=utf-8")

    def _send_text(self, status, text):
        self._send_bytes(status, text.encode("utf-8"), "text/plain; charset=utf-8")

    def _send_bytes(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'self'; script-src 'self'",
        )
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        return


def make_server(host, port, base_url):
    return DemoServer((host, port), base_url)
