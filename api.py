import os
import time

import requests

# Адрес тестового портала. Для настоящего портала меняем RUDZYNG_API.
API = os.getenv("RUDZYNG_API", "http://127.0.0.1:9001/api")


def get_player(sid):
    try:
        response = requests.get(API + "/sessions/" + sid, timeout=5)
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError):
        return None


def login_player(sid, login, password):
    data = {"sessionId": sid, "login": login, "password": password}
    try:
        response = requests.post(API + "/account/login", json=data, timeout=5)
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError):
        return None


def send_points(sid, score, start_time):
    seconds = time.time() - start_time
    duration = time.strftime("%H:%M:%S", time.gmtime(seconds))
    data = {"missionId": 1, "points": score, "deltaTime": duration}
    try:
        url = API + "/sessions/" + sid + "/points"
        response = requests.post(url, json=data, timeout=5)
        return response.status_code == 200
    except requests.RequestException:
        return False
