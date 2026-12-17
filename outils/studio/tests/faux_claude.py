import json
import sys
import time

message = sys.stdin.buffer.read().decode("utf-8")
if "lent" in message:
    time.sleep(30)
if "attends" in message:
    time.sleep(1)
reprise = sys.argv[sys.argv.index("--resume") + 1] if "--resume" in sys.argv else "aucune"
print(json.dumps({"type": "result", "is_error": "echec" in message,
                  "result": f"recu {message} reprise {reprise}", "session_id": "s1"}))
