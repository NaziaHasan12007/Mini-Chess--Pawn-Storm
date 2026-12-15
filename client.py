import os, random, sys, time
import requests

URL = os.environ.get("REFEREE_URL", "http://localhost:7070/api/v1")
TOKEN = os.environ.get("REFEREE_TOKEN", "local")
http = requests.Session()
http.headers["Authorization"] = f"Bearer {TOKEN}"


def choose_move(turn, budget_ms):
    """Replace with your minimax + alpha-beta. Return within budget_ms."""
    return random.choice(turn["legal_moves"])   # only present in debug games


def call(method, path, body=None):
    for wait in (0.1, 0.2, 0.4, None):            # retry network errors and 5xx
        try:
            r = http.request(method, URL + path, json=body, timeout=10)
            if r.status_code == 429:               # slow down: wait as told, then try again
                time.sleep(r.json()["error"].get("retry_after_ms", 200) / 1000)
                continue
            if r.status_code < 500:
                return r.status_code, r.json()
        except requests.RequestException:
            pass
        if wait is None:
            print(f"cannot reach {URL} (is the referee running?)")
            sys.exit(1)
        time.sleep(wait)
    return 429, {}


while True:
    status, t = call("GET", "/turn")
    if status != 200 or t.get("status") != "your_turn":
        time.sleep(t.get("retry_after_ms", 1000) / 1000)
        continue
    move = choose_move(t, t["time_left_ms"] - 1000)
    status, r = call("POST", "/move", {"turn_id": t["turn_id"], "move": move,
                                       "info": {"depth": 0, "nodes": 0}})
    if status != 200:
        print("rejected:", r["error"]["code"], r["error"]["message"])
