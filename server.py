import os
import random
import time
from threading import Lock
from uuid import uuid4

from flask import Flask, redirect, render_template, request, session

import api
from questions import questions

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or os.urandom(32)

games = {}  # По номеру партии находим её вопросы, жизни и счёт.
lock = Lock()


# 1. Портал передаёт номер сессии. Узнаём, кто играет.
@app.get("/start")
def start():
    games.pop(session.get("key"), None)
    session.clear()
    sid = request.args.get("sessionId")
    if sid:
        session["sid"] = sid
        player = api.get_player(sid)
        if player:
            session["player"] = player
        elif player is None:
            session["warning"] = "Нет связи с порталом. Можно играть гостем."
    return redirect("/")


@app.get("/")
@app.get("/index")
def menu():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if not session.get("sid") or session.get("player"):
        return redirect("/")
    error = ""
    if request.method == "POST":
        name = request.form["login"]
        password = request.form["password"]
        player = api.login_player(session["sid"], name, password)
        if player:
            session["player"] = player
            session["sid"] = player.get("sessionId", session["sid"])
            return redirect("/")
        error = "Не удалось войти. Проверь логин и пароль."
    return render_template("login.html", error=error)


# 2. Создаём новую партию. Для победы нужны 10 ответов, допустимы 2 ошибки.
@app.post("/play")
def play():
    games.pop(session.get("key"), None)
    key = str(uuid4())
    session["key"] = key
    games[key] = {
        "order": random.sample(questions, 12),
        "number": 0,
        "step": 0,
        "lives": 3,
        "message": "",
        "start": time.time(),
        "done": False,
        "player": session.get("player")
    }
    return redirect("/game")


# 3. Показываем вопрос и перемешиваем четыре кнопки.
@app.get("/game")
def game():
    party = games.get(session.get("key"))
    if not party:
        return redirect("/")
    if party["done"]:
        return redirect("/result")

    row = party["order"][party["number"]]
    options = list(row[1:])
    random.shuffle(options)
    return render_template("game.html", g=party, question=row[0], options=options)


# 4. Проверяем ответ. При двойном клике запросы идут по очереди.
@app.post("/answer")
def answer():
    key = session.get("key")
    with lock:
        party = games.get(key)
        if not party:
            return redirect("/")
        if party["done"]:
            return redirect("/result")

        number = party["number"]
        if request.form.get("key") != key or request.form.get("number") != str(number):
            return redirect("/game")

        row = party["order"][number]
        correct = row[1]
        choice = request.form.get("choice")
        if choice not in row[1:]:
            return redirect("/game")

        if choice == correct:
            party["step"] += 1
            party["message"] = "Верно! +10 баллов"
        else:
            party["lives"] -= 1
            party["message"] = "Правильный ответ — " + correct

        party["number"] += 1
        if party["step"] < 10 and party["lives"] > 0:
            return redirect("/game")

        # Сразу закрываем партию, чтобы не начислить баллы дважды.
        party["done"] = True
        party["score"] = party["step"] * 10
        party["status"] = "Гостевая игра. Баллы остаются в игре."

    if party["player"]:
        ok = api.send_points(session["sid"], party["score"], party["start"])
        if ok:
            party["status"] = "Результат принят порталом."
        else:
            party["status"] = "Портал не подтвердил начисление."
    return redirect("/result")


# 5. Здесь только показываем результат, ничего не отправляем.
@app.get("/result")
def result():
    party = games.get(session.get("key"))
    if not party or not party["done"]:
        return redirect("/")
    return render_template("result.html", g=party)


if __name__ == "__main__":
    app.run(port=int(os.getenv("PORT", "5000")))
