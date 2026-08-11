#!/usr/bin/env python3
"""
Minimal local server for the phishing-simulation *test* page.

This exists so the inert index.html can be served over http for detection /
awareness testing. It intentionally adds:

  * a /healthz endpoint      -> for uptime / smoke checks
  * an X-Test-Surface header -> so proxies, SIEM, and reviewers can positively
                                identify this as an authorized test surface.

It does NOT collect form data. The page never submits anything; this server
only serves static files from the current directory.

Usage:
    python3 serve.py [--port 8080] [--bind 127.0.0.1]
"""
import argparse
import http.server
import socketserver


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # Mark every response as an authorized test surface.
        self.send_header("X-Test-Surface", "authorized-security-test")
        self.send_header("X-Robots-Tag", "noindex, nofollow")
        super().end_headers()

    def do_GET(self):
        if self.path.rstrip("/") == "/healthz":
            body = b'{"status":"ok","surface":"phishing-simulation-test"}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def log_message(self, fmt, *args):
        # Keep logs quiet but present; never log request bodies.
        super().log_message(fmt, *args)


def main():
    ap = argparse.ArgumentParser(description="Serve the inert phishing-test page.")
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--bind", default="127.0.0.1",
                    help="Bind address. Defaults to loopback; set 0.0.0.0 only "
                         "inside an isolated, access-controlled test network.")
    args = ap.parse_args()

    with socketserver.TCPServer((args.bind, args.port), Handler) as httpd:
        print(f"Serving authorized test surface on http://{args.bind}:{args.port}")
        print("  page:     /            (inert simulated sign-in)")
        print("  health:   /healthz")
        print("Ctrl+C to stop.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped.")


if __name__ == "__main__":
    main()
