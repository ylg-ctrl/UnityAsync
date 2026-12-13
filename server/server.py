import csv
import json
import os
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "experiment_log.csv")

# 是否默认开启机器人对手（设为 False 可切回纯双人手动模式）
BOT_ENABLED = True

# 保存当前异步回合状态（示例：重复社会困境 / 囚徒困境博弈）
state = {
    "round": 1,
    "player1_choice": None,
    "player2_choice": None,
    "last_p1_choice": None,
    "last_result": "Waiting for choices..."
}


def choose_bot_action(last_p1_choice):
    """Tit-for-Tat（以牙还牙）策略：第 1 轮默认合作，之后模仿 P1 上一轮的选择。"""
    if last_p1_choice is None:
        return "Cooperate"
    return last_p1_choice


def settle_round(c1, c2):
    # 返回 (结算描述, P1得分, P2得分)
    if c1 == "Cooperate" and c2 == "Cooperate":
        return "Both Cooperated (+3 each)", 3, 3
    if c1 == "Defect" and c2 == "Cooperate":
        return "P1 Defected (+5), P2 Cooperated (0)", 5, 0
    if c1 == "Cooperate" and c2 == "Defect":
        return "P1 Cooperated (0), P2 Defected (+5)", 0, 5
    return "Both Defected (+1 each)", 1, 1


def append_round_to_csv(round_num, c1, c2, p1_score, p2_score, result_text):
    file_exists = os.path.exists(CSV_PATH) and os.path.getsize(CSV_PATH) > 0
    timestamp = datetime.now(timezone.utc).isoformat()

    with open(CSV_PATH, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow([
                "timestamp_utc",
                "round",
                "player1_choice",
                "player2_choice",
                "player1_score",
                "player2_score",
                "result"
            ])
        writer.writerow([
            timestamp,
            round_num,
            c1,
            c2,
            p1_score,
            p2_score,
            result_text
        ])


class AsyncTurnHandler(BaseHTTPRequestHandler):
    def _send_json(self, code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/status":
            self._send_json(200, state)
        else:
            self._send_json(404, {"error": "Not found"})

    def do_POST(self):
        if self.path == "/submit":
            length = int(self.headers.get("Content-Length", 0))
            raw_body = self.rfile.read(length).decode("utf-8")
            data = json.loads(raw_body) if raw_body else {}

            player = data.get("player")
            choice = data.get("choice")
            use_bot = data.get("use_bot", BOT_ENABLED)

            if player == "P1":
                state["player1_choice"] = choice
                # 若开启机器人且 P2 尚未手动提交，则由机器人自动作为 P2 决策
                if use_bot and state["player2_choice"] is None:
                    state["player2_choice"] = choose_bot_action(state["last_p1_choice"])
            elif player == "P2":
                state["player2_choice"] = choice

            # 双方都提交后结算、写 CSV 并进入下一回合
            if state["player1_choice"] and state["player2_choice"]:
                c1 = state["player1_choice"]
                c2 = state["player2_choice"]
                completed_round = state["round"]

                result_text, p1_score, p2_score = settle_round(c1, c2)
                append_round_to_csv(
                    round_num=completed_round,
                    c1=c1,
                    c2=c2,
                    p1_score=p1_score,
                    p2_score=p2_score,
                    result_text=result_text
                )

                state["last_p1_choice"] = c1
                state["last_result"] = result_text
                state["round"] += 1
                state["player1_choice"] = None
                state["player2_choice"] = None

            self._send_json(200, state)
        else:
            self._send_json(404, {"error": "Not found"})


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 5000), AsyncTurnHandler)
    print("Server running at http://127.0.0.1:5000")
    server.serve_forever()
