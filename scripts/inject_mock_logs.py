#!/usr/bin/env python3
"""
Telemetry & Log Injector for Cyber Range Scenario 75
PT Nauli Mula Data - Security Engineer Practical Assessment

This script generates realistic access.log and error.log entries simulating:
1. Legitimate admin baseline traffic (192.168.1.100)
2. Reconnaissance and WAF blocking of <script> at 18:50:15 from attacker (10.10.14.50)
3. WAF bypass with <svg onload=...> and cookie exfiltration with Base64 payload in X-Forwarded-For
4. Successful dashboard access at 18:51:55 (status 200) without hitting /api/verify-mfa
5. Security anomaly at 18:53:10 with CRITICAL severity: 'Authentication bypass anomaly'
"""

import os
import sys
import argparse

# Base64 string required by scenario specification:
B64_EXFIL_STRING = "UEhBTlRPTUdSSUR7QkxVRV9MMGdfSHVudDNyX000c3Qzcn0"

def generate_logs(target_dir):
    os.makedirs(target_dir, exist_ok=True)
    access_log_path = os.path.join(target_dir, "access.log")
    error_log_path = os.path.join(target_dir, "error.log")

    date_str = "15/Aug/2026"
    err_date_str = "2026/08/15"

    access_entries = [
        # --- BASELINE TRAFFIC: Legitimate Admin (192.168.1.100) ---
        f'192.168.1.100 - - [{date_str}:18:40:02 +0000] "GET / HTTP/1.1" 200 4520 "-" "Mozilla/5.0 (X11; Linux x86_64)" "-"',
        f'192.168.1.100 - - [{date_str}:18:40:15 +0000] "GET /css/style.css HTTP/1.1" 200 2840 "http://feedback.admin.local:3075/" "Mozilla/5.0 (X11; Linux x86_64)" "-"',
        f'192.168.1.100 - - [{date_str}:18:41:20 +0000] "POST /api/verify-mfa HTTP/1.1" 200 210 "http://feedback.admin.local:3075/api/verify-mfa" "Mozilla/5.0 (X11; Linux x86_64)" "-"',
        f'192.168.1.100 - - [{date_str}:18:42:05 +0000] "GET /dashboard HTTP/1.1" 200 6812 "http://feedback.admin.local:3075/" "Mozilla/5.0 (X11; Linux x86_64)" "-"',
        f'192.168.1.100 - - [{date_str}:18:45:10 +0000] "GET /api/system/status HTTP/1.1" 200 145 "http://feedback.admin.local:3075/dashboard" "Mozilla/5.0 (X11; Linux x86_64)" "-"',

        # --- PHASE 1: RECONNAISSANCE (Attacker: 10.10.14.50) ---
        f'10.10.14.50 - - [{date_str}:18:48:10 +0000] "GET / HTTP/1.1" 200 4520 "-" "Mozilla/5.0" "-"',
        f'10.10.14.50 - - [{date_str}:18:48:42 +0000] "GET /robots.txt HTTP/1.1" 200 184 "-" "Mozilla/5.0" "-"',

        # --- PHASE 2: DEFENSE EVASION & WAF BLOCK (<script> Blocked at 18:50:15) ---
        f'10.10.14.50 - - [{date_str}:18:50:15 +0000] "POST /api/feedback HTTP/1.1" 403 148 "http://feedback.admin.local:3075/" "Mozilla/5.0" "-"',

        # Attacker crafts obfuscated SVG payload with bracket notation and fetch
        f'10.10.14.50 - - [{date_str}:18:50:58 +0000] "POST /api/feedback HTTP/1.1" 200 112 "http://feedback.admin.local:3075/" "Mozilla/5.0" "-"',

        # Admin bot views feedback -> Exfiltration triggered with Base64 string in X-Forwarded-For
        f'10.10.14.50 - - [{date_str}:18:51:20 +0000] "GET /api/exfiltrate?cookie=adm_sess_9a8b7c6d5e4f3a2b1c HTTP/1.1" 200 89 "-" "Mozilla/5.0" "{B64_EXFIL_STRING}"',

        # --- PHASE 3: INITIAL ACCESS & MFA BYPASS (Dashboard accessed with 200 OK at exactly 18:51:55) ---
        f'10.10.14.50 - - [{date_str}:18:51:55 +0000] "GET /dashboard HTTP/1.1" 200 6812 "-" "Mozilla/5.0" "-"',

        # Subsequent attacker activity on dashboard
        f'10.10.14.50 - - [{date_str}:18:52:30 +0000] "GET /css/style.css HTTP/1.1" 200 2840 "http://feedback.admin.local:3075/dashboard" "Mozilla/5.0" "-"',

        # Normal background traffic continuing
        f'192.168.1.100 - - [{date_str}:18:55:00 +0000] "GET /dashboard HTTP/1.1" 200 6812 "-" "Mozilla/5.0 (X11; Linux x86_64)" "-"'
    ]

    error_entries = [
        # Normal daemon start
        f'{err_date_str} 18:30:00 [notice] 1042#0: *1 [SYSTEM] Admin Feedback Service daemon started on port 3075, worker process 1042',
        
        # WAF Block Alert for <script> tag at exactly 18:50:15
        f'{err_date_str} 18:50:15 [error] 1042#0: *78 [WAF] Blocked payload matching pattern \'<script>\' - Status 403 Forbidden, client: 10.10.14.50, request: "POST /api/feedback HTTP/1.1"',

        # CRITICAL Security Warning for Cookie Reuse Anomaly at exactly 18:53:10
        f'{err_date_str} 18:53:10 [critical] 1042#0: *94 [SECURITY] [CRITICAL] Authentication bypass anomaly: Replayed session cookie used without MFA verification, client: 10.10.14.50'
    ]

    with open(access_log_path, "w", encoding="utf-8") as f:
        f.write("\n".join(access_entries) + "\n")

    with open(error_log_path, "w", encoding="utf-8") as f:
        f.write("\n".join(error_entries) + "\n")

    print(f"[+] Successfully injected mock forensic logs to: {target_dir}")
    print(f"    - Access Log: {access_log_path} ({len(access_entries)} lines)")
    print(f"    - Error Log : {error_log_path} ({len(error_entries)} lines)")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Inject CTF forensic logs for Scenario 75")
    parser.add_argument("--dir", default=None, help="Directory to write logs into (default /opt/admin/logs or fallback)")
    args = parser.parse_args()

    target_directory = args.dir
    if not target_directory:
        # Check if /opt/admin/logs is accessible
        if os.path.exists("/opt/admin/logs") and os.access("/opt/admin/logs", os.W_OK):
            target_directory = "/opt/admin/logs"
        else:
            # Fallback to local logs directory
            base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "logs"))
            target_directory = base_dir

    generate_logs(target_directory)
