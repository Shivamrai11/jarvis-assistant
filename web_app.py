"""Web app version of the assistant. Run: python web_app.py

It runs on your own computer only (127.0.0.1), because it controls that computer.
"""
import json
import os
import secrets
import subprocess
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import openai
import psutil

import config
import skills
from brain import Brain

HOST, PORT = "127.0.0.1", 8765
URL = f"http://{HOST}:{PORT}"
PAGE = Path(__file__).with_name("web") / "index.html"
TOKEN = secrets.token_urlsafe(32)  # proves a request came from our own page
LOCK = threading.Lock()            # handle one command at a time
brain = None


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(data)

    def _local_host(self):
        # Blocks other websites that point their own domain at your computer.
        return self.headers.get("Host") == f"{HOST}:{PORT}"

    def _has_token(self):
        token = self.headers.get("X-Token", "")
        return secrets.compare_digest(token.encode(), TOKEN.encode())

    def do_GET(self):
        if self._local_host() and self.path == "/stats" and self._has_token():
            battery = psutil.sensors_battery()
            return self._send(200, {
                "cpu": psutil.cpu_percent(),
                "ram": psutil.virtual_memory().percent,
                "battery": battery.percent if battery else None,
            })
        if not self._local_host() or self.path != "/":
            return self._send(404, {"error": "Not found"})
        html = PAGE.read_text(encoding="utf-8")
        html = html.replace("__TOKEN__", TOKEN).replace(
            "__SETTINGS__",
            json.dumps({"lang": config.STT_LANGUAGE, "wake": config.WAKE_WORDS}))
        self._send(200, html.encode(), "text/html; charset=utf-8")

    def do_POST(self):
        if not self._local_host() or self.path != "/ask" or not self._has_token():
            return self._send(403, {"error": "Refused. Reload the page."})
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= 10_000:
                raise ValueError
            text = str(json.loads(self.rfile.read(length))["text"]).strip()
            if not text:
                raise ValueError
        except (ValueError, KeyError, TypeError):
            return self._send(400, {"error": "Invalid request"})
        try:
            with LOCK:
                reply = brain.ask(text)
        except openai.APIError as exc:
            print(f"API error: {exc}")
            return self._send(502, {"error": "I can't reach the AI service. Check the terminal."})
        self._send(200, {"reply": reply})

    def log_message(self, *args):
        pass  # keep the terminal readable


class Server(ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"  # stops two copies sharing a port on Windows


def open_window():
    """Open in an app-style Edge window on Windows, otherwise the default browser."""
    if os.name == "nt":
        done = subprocess.run(["cmd", "/c", "start", "", "msedge", f"--app={URL}"])
        if done.returncode == 0:
            return
    webbrowser.open(URL)


def main():
    global brain
    if not config.API_KEY:
        sys.exit("No API key. Copy .env.example to .env and paste your key into it.")
    skills.load_all()
    brain = Brain()
    try:
        server = Server((HOST, PORT), Handler)
    except OSError:
        sys.exit(f"Port {PORT} is busy. Is the app already running?")
    print(f"Running at {URL}  (press Ctrl+C to stop)")
    open_window()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
