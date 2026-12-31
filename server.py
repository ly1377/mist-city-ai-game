from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import urllib.request
import re

ROOT = Path(__file__).parent
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"

SYSTEM = (
    "你是雾城档案游戏中的NPC助手。只能依据线索回答，回答不超过80字。"
    "如果玩家没有提供足够线索，提示他继续探索，不要编造新地点。"
)

def ask_ollama(message: str, state: dict) -> str:
    prompt = f"{SYSTEM}\n当前 NPC：{state.get('npc', '守夜人顾川')}\n当前线索：{state.get('clues', [])}\n玩家：{message}\nNPC："
    payload = json.dumps({"model": "deepseek-r1:1.5b", "prompt": prompt, "stream": False}).encode()
    req = urllib.request.Request(OLLAMA_URL, data=payload, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=25) as response:
            data = json.loads(response.read().decode("utf-8"))
            text = data.get("response", "").strip()
            text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
            text = text.replace("\n", " ")[:120]
            if text:
                return text
    except Exception:
        pass
    return fallback_reply(message, state)

def fallback_reply(message: str, state: dict) -> str:
    clues = set(state.get("clues", []))
    npc = state.get("npc", "守夜人顾川")
    if "雾潮计划档案" in clues:
        return f"{npc}：你已经拼出雾潮计划。现在的选择会决定这座城记住什么。"
    if "钟表店钥匙" in clues and "旧车站录音" in clues:
        return "你已经掌握两条关键线索。去雾钟塔，把钥匙插入塔门，真相会出现。"
    if "钟表店钥匙" in clues:
        return "钥匙的齿痕和钟塔门锁一致。你还需要找到旧车站的录音。"
    if "旧车站录音" in clues:
        return "录音里提到雾钟塔。去钟表店寻找能打开塔门的钥匙。"
    return "我只知道雾城的钟声在午夜停止。先去旧车站或钟表店调查。"

class Handler(BaseHTTPRequestHandler):
    def _json(self, payload, status=200):
        raw = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/api/health":
            self._json({"ok": True, "model": "deepseek-r1:1.5b", "project": "mist-city-archive"})
            return
        path = ROOT / "static" / ("index.html" if self.path in ("/", "") else self.path.lstrip("/"))
        if path.exists() and path.is_file():
            data = path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/api/chat":
            self._json({"error": "not found"}, 404)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(size).decode("utf-8"))
            message = str(body.get("message", "")).strip()[:500]
            state = body.get("state", {})
            if not message:
                self._json({"error": "message required"}, 400)
                return
            self._json({"reply": ask_ollama(message, state), "model": "deepseek-r1:1.5b"})
        except Exception as exc:
            self._json({"error": str(exc)}, 400)

if __name__ == "__main__":
    print("Mist City Archive running at http://127.0.0.1:8000")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
