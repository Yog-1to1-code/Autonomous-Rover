# =============================================================================
# dashboard/app.py – Flask Web Dashboard (live log streaming via SSE)
# =============================================================================

import time
import json
import queue
import threading
from collections import deque
from flask import Flask, Response, render_template, jsonify

# Per-client subscriber queues (SSE fanout)
_subscribers: list[queue.Queue] = []
_subscribers_lock = threading.Lock()


def _broadcast(message: str):
    """Push a new log line to all connected SSE clients."""
    with _subscribers_lock:
        dead = []
        for q in _subscribers:
            try:
                q.put_nowait(message)
            except queue.Full:
                dead.append(q)
        for d in dead:
            _subscribers.remove(d)


def create_app(log_deque: deque) -> Flask:
    """
    Factory function.  Accepts the shared log_deque from navigation.py
    and wires up the Flask routes.
    """
    app = Flask(__name__, template_folder="templates")
    app.config["log_deque"] = log_deque

    # ── Background watcher thread ─────────────────────────────────────────────
    # Watches the shared deque and broadcasts any new entries to SSE clients.
    _last_seen: list[int] = [0]   # mutable container for closure

    def _watcher():
        while True:
            d: deque = app.config["log_deque"]
            if len(d) > _last_seen[0]:
                new_items = list(d)[_last_seen[0]:]
                for item in new_items:
                    _broadcast(item)
                _last_seen[0] = len(d)
            time.sleep(0.1)   # 10 Hz polling of the deque

    watcher_thread = threading.Thread(target=_watcher, daemon=True)
    watcher_thread.start()

    # ── Routes ────────────────────────────────────────────────────────────────

    @app.route("/")
    def index():
        """Serve the dashboard HTML page."""
        # Pass existing logs so the page shows history on first load
        history = list(app.config["log_deque"])
        return render_template("index.html", history=history)

    @app.route("/stream")
    def stream():
        """
        SSE endpoint.  Clients connect once and receive newline-delimited
        `data: ...` events in real time.
        """
        client_q: queue.Queue = queue.Queue(maxsize=100)
        with _subscribers_lock:
            _subscribers.append(client_q)

        def event_generator():
            # Send a heartbeat comment immediately to confirm connection
            yield ": connected\n\n"
            try:
                while True:
                    try:
                        msg = client_q.get(timeout=15)
                        payload = json.dumps({"log": msg, "ts": time.strftime("%H:%M:%S")})
                        yield f"data: {payload}\n\n"
                    except queue.Empty:
                        # Send heartbeat to keep connection alive
                        yield ": heartbeat\n\n"
            except GeneratorExit:
                with _subscribers_lock:
                    if client_q in _subscribers:
                        _subscribers.remove(client_q)

        return Response(
            event_generator(),
            mimetype="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "X-Accel-Buffering": "no",
            },
        )

    @app.route("/api/logs")
    def api_logs():
        """REST fallback – returns all buffered logs as JSON."""
        return jsonify({"logs": list(app.config["log_deque"])})

    @app.route("/api/status")
    def api_status():
        """Simple health-check endpoint."""
        return jsonify({"status": "ok", "log_count": len(app.config["log_deque"])})

    return app
