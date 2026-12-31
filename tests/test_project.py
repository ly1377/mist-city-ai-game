import json, subprocess, sys, time, urllib.request, unittest

class ProjectTest(unittest.TestCase):
    def test_health_endpoint(self):
        proc = subprocess.Popen([sys.executable, "server.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            time.sleep(0.5)
            with urllib.request.urlopen("http://127.0.0.1:8000/api/health", timeout=3) as r:
                data = json.loads(r.read())
            self.assertTrue(data["ok"])
            self.assertEqual(data["model"], "deepseek-r1:1.5b")
        finally:
            proc.terminate(); proc.wait(timeout=3)

if __name__ == "__main__":
    unittest.main()
