"""Serve a folder on a port, for page_shots.sh and for reading the pages.

    .venv/bin/python series/favorable-games/checks/serve_docs.py docs 8765

A page asks for about fifty files at once. Python's plain http.server keeps only five
requests waiting and drops the others, so now and then a page came up without its labs.
"""

import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


class Server(ThreadingHTTPServer):
    request_queue_size = 256


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


folder, port = sys.argv[1], int(sys.argv[2])
Server(("127.0.0.1", port), partial(Quiet, directory=folder)).serve_forever()
