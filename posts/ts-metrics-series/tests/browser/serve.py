"""Serve a folder of rendered pages to the browser check.

    <interpreter> serve.py <folder> <port>

A plain ``http.server`` holds five waiting connections and drops the rest, and a
page that opens many at once then loses a stylesheet on one run and not the next.
This one holds 256.
"""

import functools
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


class Server(ThreadingHTTPServer):
    request_queue_size = 256
    daemon_threads = True


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):  # one line per request would drown the check
        pass


if __name__ == "__main__":
    folder, port = sys.argv[1], int(sys.argv[2])
    handler = functools.partial(Quiet, directory=folder)
    Server(("127.0.0.1", port), handler).serve_forever()
