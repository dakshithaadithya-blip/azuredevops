import os
import socket
import datetime
from flask import Flask, jsonify, request, render_template_string

app = Flask(__name__)

APP_ENV = os.getenv("APP_ENV", "dev")
APP_BANNER = os.getenv("APP_BANNER", "AKS + Helm + Azure DevOps Lab (v2 Rolling Update)")
BUILD_TAG = os.getenv("BUILD_TAG", "local")
START_TIME = datetime.datetime.now(datetime.timezone.utc).isoformat()

tasks = [
    {"id": 1, "title": "Provision AKS with Standard_D2s_v4 nodepool", "done": True},
    {"id": 2, "title": "Push Docker image to ACR", "done": True},
    {"id": 3, "title": "Deploy release via Helm chart", "done": True},
    {"id": 4, "title": "Verify zero-downtime rolling update via CI/CD", "done": True},
]

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
  <title>{{ banner }}</title>
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 40px; background: #f4f6f9; color: #222; }
    .card { background: #fff; padding: 24px; border-radius: 8px; box-shadow: 0 2px 6px rgba(0,0,0,0.08); max-width: 760px; margin-bottom: 20px; }
    .badge { display: inline-block; padding: 4px 10px; border-radius: 12px; background: #0078d4; color: #fff; font-size: 12px; font-weight: bold; }
    table { width: 100%; border-collapse: collapse; margin-top: 12px; }
    th, td { text-align: left; padding: 8px; border-bottom: 1px solid #eee; }
    input[type=text] { padding: 8px; width: 70%; border: 1px solid #ccc; border-radius: 4px; }
    button { padding: 8px 14px; background: #0078d4; color: white; border: none; border-radius: 4px; cursor: pointer; }
  </style>
</head>
<body>
  <div class="card">
    <span class="badge">{{ env | upper }}</span>
    <h1>{{ banner }}</h1>
    <p><strong>Pod Hostname:</strong> {{ hostname }} | <strong>Image Tag:</strong> {{ build_tag }}</p>
    <p><strong>Started (UTC):</strong> {{ start_time }}</p>
  </div>
  <div class="card">
    <h2>Deployment Checklist (Live API)</h2>
    <form method="POST" action="/add">
      <input type="text" name="title" placeholder="Add a new lab step..." required />
      <button type="submit">Add Item</button>
    </form>
    <table>
      <tr><th>ID</th><th>Task</th><th>Status</th></tr>
      {% for t in tasks %}
      <tr>
        <td>{{ t.id }}</td>
        <td>{{ t.title }}</td>
        <td>{{ "Done" if t.done else "Pending" }}</td>
      </tr>
      {% endfor %}
    </table>
    <p style="margin-top:16px; font-size: 13px;">
      Endpoints: <a href="/healthz">/healthz</a> | <a href="/readyz">/readyz</a> | <a href="/api/info">/api/info</a> | <a href="/api/tasks">/api/tasks</a>
    </p>
  </div>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(
        HTML_PAGE,
        banner=APP_BANNER,
        env=APP_ENV,
        hostname=socket.gethostname(),
        build_tag=BUILD_TAG,
        start_time=START_TIME,
        tasks=tasks,
    )

@app.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()
    if title:
        tasks.append({"id": len(tasks) + 1, "title": title, "done": False})
    return index()

@app.route("/healthz")
def healthz():
    return jsonify({"status": "healthy", "pod": socket.gethostname()}), 200

@app.route("/readyz")
def readyz():
    return jsonify({"status": "ready"}), 200

@app.route("/api/info")
def info():
    return jsonify({
        "environment": APP_ENV,
        "banner": APP_BANNER,
        "build_tag": BUILD_TAG,
        "pod": socket.gethostname(),
        "started_utc": START_TIME,
    })

@app.route("/api/tasks")
def get_tasks():
    return jsonify(tasks)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
