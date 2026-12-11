import json
from http.server import BaseHTTPRequestHandler, HTTPServer

# 保存当前异步回合状态（示例：囚徒困境 / 合作博弈）
state = {
    "round": 1,
    "player1_choice": None,
    "player2_choice": None,
    "last_result": "Waiting for choices..."
}

def settle_round(c1, c2):
    # 简单计分：双方合作各 +3，背叛者 +5、合作者 +0，双方背叛各 +1
    if c1 == "Cooperate" and c2 == "Cooperate":
        return "Both Cooperated (+3 each)"
    if c1 == "Defect" and c2 == "Cooperate":
        return "P1 Defected (+5), P2 Cooperated (0)"
    if c1 == "Cooperate" and c2 == "Defect":
        return "P1 Cooperated (0), P2 Defected (+5)"
    return "Both Defected (+1 each)"

class AsyncTurnHandler(BaseHTTPRequestHandler):
    def _send_json(self, code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        # Unity 轮询当前回合状态
        if self.path == "/status":
            self._send_json(200, state)
        else:
            self._send_json(404, {"error": "Not found"})

    def do_POST(self):
        # Unity 提交某位玩家的选择
        if self.path == "/submit":
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            player = data.get("player")
            choice = data.get("choice")

            if player == "P1":
                state["player1_choice"] = choice
            elif player == "P2":
                state["player2_choice"] = choice

            # 双方都提交后结算并进入下一回合
            if state["player1_choice"] and state["player2_choice"]:
                state["last_result"] = settle_round(state["player1_choice"], state["player2_choice"])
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