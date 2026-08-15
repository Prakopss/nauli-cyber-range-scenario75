#!/usr/bin/env python3
"""
Real-time Traffic Generator for Live Demonstration
Simulates periodic legitimate administrator traffic and sporadic Red Team attack probes.
"""

import time
import random
import urllib.request
import urllib.parse
import json
import sys

TARGET = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3075"

ADMIN_IPS = ["192.168.1.100", "192.168.1.105"]
ATTACKER_IP = "10.10.14.50"

def send_request(path, method="GET", ip="192.168.1.100", data=None, ua="Mozilla/5.0"):
    url = f"{TARGET}{path}"
    headers = {
        "X-Forwarded-For": ip,
        "User-Agent": ua
    }
    encoded_data = None
    if data:
        headers["Content-Type"] = "application/json"
        encoded_data = json.dumps(data).encode("utf-8")
    
    req = urllib.request.Request(url, data=encoded_data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=3) as resp:
            return resp.getcode()
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:
        return f"ERR: {e}"

def run_simulation(duration=60):
    print(f"[*] Starting live traffic simulation against {TARGET} for {duration} seconds...")
    start = time.time()
    
    while time.time() - start < duration:
        event = random.choice(["admin_view", "admin_mfa", "recon_probe", "waf_test"])
        
        if event == "admin_view":
            ip = random.choice(ADMIN_IPS)
            code = send_request("/", "GET", ip=ip)
            print(f"[ADMIN TRAFFIC] {ip} -> GET / [{code}]")
        elif event == "admin_mfa":
            ip = random.choice(ADMIN_IPS)
            code = send_request("/api/verify-mfa", "GET", ip=ip)
            print(f"[ADMIN MFA] {ip} -> GET /api/verify-mfa [{code}]")
        elif event == "recon_probe":
            code = send_request("/robots.txt", "GET", ip=ATTACKER_IP)
            print(f"[ATTACK PROBE] {ATTACKER_IP} -> GET /robots.txt [{code}]")
        elif event == "waf_test":
            payload = {"author": "attacker", "comments": "<script>alert(document.cookie)</script>"}
            code = send_request("/api/feedback", "POST", ip=ATTACKER_IP, data=payload)
            print(f"[WAF TRIGGER] {ATTACKER_IP} -> POST /api/feedback [<script>] [{code}]")

        time.sleep(random.uniform(1.5, 3.5))

if __name__ == "__main__":
    dur = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    run_simulation(dur)
