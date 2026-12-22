"""Локальная учебная имитация API Рудзынга."""
from uuid import uuid4

from flask import Flask, jsonify, redirect, request

app = Flask(__name__)
app.json.ensure_ascii = False
users = {"chert": dict(userId=1, name="Вася", points=6),
         "test": dict(userId=2, name="Ломатель", points=0)}
sessions = {}
results = []


@app.get("/")
def index():
    return """<meta charset="utf-8"><h1>Тестовый портал</h1>
    <p><a href="/launch?mode=logged">Играть как Вася</a></p>
    <p><a href="/launch?mode=anonymous">Играть анонимно</a></p>
    <a href="/api/results">История начислений</a>"""


@app.get("/launch")
def launch():
    sid = str(uuid4())
    sessions[sid] = "chert" if request.args.get("mode") == "logged" else None
    return redirect("http://127.0.0.1:5000/start?sessionId=" + sid)


@app.get("/api/sessions/<sid>")
def info(sid):
    return jsonify(users.get(sessions.get(sid), {}))


@app.post("/api/account/login")
def login():
    data = request.json
    sid = data["sessionId"]
    name = data["login"]
    if sid in sessions and name in users and data["password"] == "123":
        sessions[sid] = name
        return jsonify(sessionId=sid, **users[name])
    return jsonify({})


@app.post("/api/sessions/<sid>/points")
def points(sid):
    name = sessions.get(sid)
    if not name:
        return jsonify(error="Нет игрока"), 404
    users[name]["points"] += request.json["points"]
    results.append(dict(login=name, **request.json))
    return jsonify(points=users[name]["points"])


@app.get("/api/results")
def history():
    return jsonify(results)


if __name__ == "__main__":
    app.run(port=9001)
