#!/usr/bin/env python3
"""Serve generated pages under the same subpath as GitHub Pages."""
import argparse
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from core import read_yaml


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", default="preview")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    output = (root / args.directory).resolve()
    prefix = urlsplit(read_yaml(root / "site.yml").get("site_url", "")).path.rstrip("/")
    if not output.is_dir():
        parser.error("Build the site first: python3 scripts/build.py --demo")

    class Handler(SimpleHTTPRequestHandler):
        def do_GET(self):
            if prefix and self.path == "/":
                self.send_response(302)
                self.send_header("Location", prefix + "/")
                self.end_headers()
                return
            if prefix and not urlsplit(self.path).path.startswith(prefix + "/"):
                self.send_error(404)
                return
            super().do_GET()

        def translate_path(self, path):
            path = path[len(prefix):] if prefix and path.startswith(prefix + "/") else path
            return super().translate_path(path)

    handler = functools.partial(Handler, directory=str(output))
    print(f"Open http://localhost:{args.port}{prefix}/", flush=True)
    ThreadingHTTPServer(("127.0.0.1", args.port), handler).serve_forever()


if __name__ == "__main__":
    main()
