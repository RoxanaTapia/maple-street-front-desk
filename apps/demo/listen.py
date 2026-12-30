"""Read the host and port the demo chat listens on.

Story: the chat starts on a local address unless DEMO_HOST or DEMO_PORT is set.
Steps: read the host, read the port, reject a value that is not an address.
"""

import os

HOST_ENV = "DEMO_HOST"
PORT_ENV = "DEMO_PORT"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8080


def listen_address():
    """Return the host and port from the environment, or the local default."""
    host = os.environ.get(HOST_ENV, "").strip() or DEFAULT_HOST
    if "://" in host or "/" in host or "\\" in host or any(char.isspace() for char in host):
        raise ValueError(f"Set {HOST_ENV} to a host or an address.")
    raw = os.environ.get(PORT_ENV, "").strip()
    if not raw:
        port = DEFAULT_PORT
    elif raw.isdigit():
        port = int(raw)
    else:
        raise ValueError(f"Set {PORT_ENV} to a port number.")
    if not 1 <= port <= 65535:
        raise ValueError(f"Set {PORT_ENV} to a port number.")
    return host, port
