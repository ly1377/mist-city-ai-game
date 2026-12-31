import json, subprocess, sys, time, urllib.request

def test_health_endpoint():
    proc = subprocess.Popen([sys.executable, "server.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(0.5)
        with urllib.request.urlopen("http://127.0.0.1:8000/api/health", timeout=3) as r:
            data = json.loads(r.read())
        assert data["ok"] is True
        assert data["model"] == "deepseek-r1:1.5b"
    finally:
        proc.terminate(); proc.wait(timeout=3)
