#!/usr/bin/env python3
import os
import sys
import argparse

EXFIL_PAYLOAD = "UEhBTlRPTUdSSUR7QkxVRV9MMGdfSHVudDNyX000c3Qzcn0"

def write_logs(target_dir):
    os.makedirs(target_dir, exist_ok=True)
    access_file = os.path.join(target_dir, "access.log")
    error_file = os.path.join(target_dir, "error.log")

    date_str = "15/Aug/2026"
    err_date_str = "2026/08/15"

    access_lines = [
        f'192.168.1.100 - - [{date_str}:18:40:02 +0000] "GET / HTTP/1.1" 200 4520 "-" "Mozilla/5.0 (X11; Linux x86_64)" "-"',
        f'192.168.1.100 - - [{date_str}:18:40:15 +0000] "GET /css/style.css HTTP/1.1" 200 2840 "http://feedback.admin.local:3075/" "Mozilla/5.0 (X11; Linux x86_64)" "-"',
        f'192.168.1.100 - - [{date_str}:18:41:20 +0000] "POST /api/verify-mfa HTTP/1.1" 200 210 "http://feedback.admin.local:3075/api/verify-mfa" "Mozilla/5.0 (X11; Linux x86_64)" "-"',
        f'192.168.1.100 - - [{date_str}:18:42:05 +0000] "GET /dashboard HTTP/1.1" 200 6812 "http://feedback.admin.local:3075/" "Mozilla/5.0 (X11; Linux x86_64)" "-"',
        f'192.168.1.100 - - [{date_str}:18:45:10 +0000] "GET /api/system/status HTTP/1.1" 200 145 "http://feedback.admin.local:3075/dashboard" "Mozilla/5.0 (X11; Linux x86_64)" "-"',
        f'10.10.14.50 - - [{date_str}:18:48:10 +0000] "GET / HTTP/1.1" 200 4520 "-" "Mozilla/5.0" "-"',
        f'10.10.14.50 - - [{date_str}:18:48:42 +0000] "GET /robots.txt HTTP/1.1" 200 184 "-" "Mozilla/5.0" "-"',
        f'10.10.14.50 - - [{date_str}:18:50:15 +0000] "POST /api/feedback HTTP/1.1" 403 148 "http://feedback.admin.local:3075/" "Mozilla/5.0" "-"',
        f'10.10.14.50 - - [{date_str}:18:50:58 +0000] "POST /api/feedback HTTP/1.1" 200 112 "http://feedback.admin.local:3075/" "Mozilla/5.0" "-"',
        f'10.10.14.50 - - [{date_str}:18:51:20 +0000] "GET /api/exfiltrate?cookie=adm_sess_9a8b7c6d5e4f3a2b1c HTTP/1.1" 200 89 "-" "Mozilla/5.0" "{EXFIL_PAYLOAD}"',
        f'10.10.14.50 - - [{date_str}:18:51:55 +0000] "GET /dashboard HTTP/1.1" 200 6812 "-" "Mozilla/5.0" "-"',
        f'10.10.14.50 - - [{date_str}:18:52:30 +0000] "GET /css/style.css HTTP/1.1" 200 2840 "http://feedback.admin.local:3075/dashboard" "Mozilla/5.0" "-"',
        f'192.168.1.100 - - [{date_str}:18:55:00 +0000] "GET /dashboard HTTP/1.1" 200 6812 "-" "Mozilla/5.0 (X11; Linux x86_64)" "-"'
    ]

    error_lines = [
        f'{err_date_str} 18:30:00 [notice] 1042#0: *1 [SYSTEM] Service started on port 3075',
        f'{err_date_str} 18:50:15 [error] 1042#0: *78 [WAF] Blocked payload matching pattern \'<script>\' - Status 403 Forbidden, client: 10.10.14.50, request: "POST /api/feedback HTTP/1.1"',
        f'{err_date_str} 18:53:10 [critical] 1042#0: *94 [SECURITY] [CRITICAL] Authentication bypass anomaly: Replayed session cookie used without MFA verification, client: 10.10.14.50'
    ]

    with open(access_file, "w", encoding="utf-8") as f:
        f.write("\n".join(access_lines) + "\n")

    with open(error_file, "w", encoding="utf-8") as f:
        f.write("\n".join(error_lines) + "\n")

    print(f"[+] Injected logs to {target_dir}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", default=None)
    args = parser.parse_args()

    out_dir = args.dir
    if not out_dir:
        if os.path.exists("/opt/admin/logs") and os.access("/opt/admin/logs", os.W_OK):
            out_dir = "/opt/admin/logs"
        else:
            out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "logs"))

    write_logs(out_dir)
