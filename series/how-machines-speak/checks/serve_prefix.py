"""Serve the rendered site the way GitHub Pages does: under the /ml-blog/ prefix.

    .venv/bin/python series/how-machines-speak/checks/serve_prefix.py docs 8766

A request outside the prefix gets a 404, so a link or an asset that forgets the prefix
fails here as it would in production. The request queue is long because a page asks for
about fifty files at once and the plain server drops what it cannot queue.
"""

from __future__ import annotations

import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

PREFIX = "/ml-blog"


class Server(ThreadingHTTPServer):
    """A threading server with room for a page's burst of requests."""

    request_queue_size = 256


class Prefixed(SimpleHTTPRequestHandler):
    """Map /ml-blog/<path> onto the folder and refuse everything else."""

    def translate_path(self, path: str) -> str:
        """Strip the prefix; send any other path to a name that cannot exist."""
        if path == PREFIX or path.startswith(PREFIX + "/"):
            return super().translate_path(path[len(PREFIX) :] or "/")
        return super().translate_path("/__outside_the_prefix__")

    def log_message(self, *args: object) -> None:
        """Stay quiet: the browser driver reports failed requests itself."""


def main() -> None:
    """Serve argv[1] on port argv[2]."""
    folder, port = sys.argv[1], int(sys.argv[2])
    Server(("127.0.0.1", port), partial(Prefixed, directory=folder)).serve_forever()


if __name__ == "__main__":
    main()
