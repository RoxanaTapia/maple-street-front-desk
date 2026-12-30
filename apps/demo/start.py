"""Start the sample pages, then the chat server.

Story: one command starts both servers. The chat reads the sample pages over HTTP.
Steps: read the listen address, start the pages, then serve the chat until Ctrl+C.
"""

import errno
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_SCRIPTS = ROOT / "scripts"
_DEMO = ROOT / "apps" / "demo"
for path in (str(_SCRIPTS), str(_DEMO)):
    if path not in sys.path:
        sys.path.insert(0, path)

import sample_site
from listen import DEFAULT_HOST, DEFAULT_PORT, HOST_ENV, PORT_ENV, listen_address
from server import make_server

import chat_limit

USAGE = (
    "Usage: python3 scripts/demo_chat.py\n"
    "Serves a chat page that runs each message through the front desk.\n"
    f"Listens on {DEFAULT_HOST} port {DEFAULT_PORT} unless {HOST_ENV} or {PORT_ENV} is set."
)


def start_sample_site():
    """Start the sample pages on a free local port and return the server and address."""
    server = sample_site.make_server(sample_site.DEFAULT_HOST, 0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address[:2]
    return server, f"http://{host}:{port}"


def main(argv=None):
    """Start the sample pages and the chat. The page adds no rules of its own."""
    if argv is None:
        argv = sys.argv[1:]
    if any(arg in {"-h", "--help"} for arg in argv):
        print(USAGE, file=sys.stderr)
        return 2
    if argv:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        # Step 1: listen address
        host, port = listen_address()
        chat_limit.limits()
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    site = None
    try:
        # Step 2: sample pages
        site, base = start_sample_site()
        try:
            # Step 3: chat server
            server = make_server(host, port, base)
        except OSError as error:
            if error.errno != errno.EADDRINUSE:
                raise
            print(
                f"The demo chat is already running on port {port}. "
                f"Stop it with Ctrl+C, or set {PORT_ENV} to another port.",
                file=sys.stderr,
            )
            return 1
        bound_host, bound_port = server.server_address[:2]
        print(f"Demo chat at http://{bound_host}:{bound_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            return 0
        finally:
            server.server_close()
    finally:
        if site is not None:
            site.shutdown()
            site.server_close()
    return 0
