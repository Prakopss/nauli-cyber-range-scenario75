#!/usr/bin/env python3
import time
import random
import urllib.request
import json
import sys

TARGET = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3075"

def send_req(path, method="GET", ip="192.168.1.100", data=None):
    url = f"{TARGET}{path}"
    headers = {
        "X-Forwarded-For": ip,
        "User-Agent": "Mozilla/5.0"
    }
    encoded = None
    if data:
        headers["Content-Type"] = "application/json"
        encoded = json.dumps(data).encode("utf-8")
    
    req = urllib.request.Request(url, data=encoded, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=3) as resp:
            return resp.getcode()
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:
        return f"ERR: {e}"

def main():
    print(f"Simulating traffic to {TARGET}...")
    for _ in range(15):
        action = random.choice(["home", "robots", "waf_block", "mfa"])
        if action == "home":
            send_req("/", "GET", "192.168.1.100")
        elif action == "robots":
            send_req("/robots.txt", "GET", "10.10.14.50")
        elif action == "waf_block":
            send_req("/api/feedback", "POST", "10.10.14.50", {"author": "guest", "comments": "<script>alert(1)</script>"})
        elif action == "mfa":
            send_req("/api/verify-mfa", "GET", "192.168.1.100")
        time.sleep(1)
    print("Simulation finished.")

if __name__ == "__main__":
    main()
