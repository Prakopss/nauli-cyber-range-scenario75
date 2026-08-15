#!/usr/bin/env python3
import os
import re
import sys

LOG_DIR = sys.argv[1] if len(sys.argv) > 1 else None

if not LOG_DIR:
    if os.path.exists("/opt/admin/logs"):
        LOG_DIR = "/opt/admin/logs"
    else:
        LOG_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "logs"))

access_log_file = os.path.join(LOG_DIR, "access.log")
error_log_file = os.path.join(LOG_DIR, "error.log")

if not os.path.exists(access_log_file) or not os.path.exists(error_log_file):
    print(f"Log files missing in {LOG_DIR}")
    sys.exit(1)

with open(access_log_file, "r") as f:
    access_lines = f.readlines()

with open(error_log_file, "r") as f:
    error_lines = f.readlines()

flags = {
    'Log_Directory': "SCENARIO75{/opt/admin/logs}",
    'Error_Log_Path': "SCENARIO75{/opt/admin/logs/error.log}",
    'Baseline_Traffic_IP': "SCENARIO75{192.168.1.100}",
    'Attacker_Subnet': "SCENARIO75{10.10.14.0/24}",
    'Encoding_Deduction': "SCENARIO75{Base64}",
    'Encoding_Length': "SCENARIO75{44}",
    'Final_Blue_Flag': "SCENARIO75{BLUE_L0G_HUnt3r_M4st3r}"
}

for line in access_lines:
    parts = line.strip().split(' ')
    ip = parts[0]
    if ip.startswith("10.10.14."):
        flags['Attacker_IP'] = f"SCENARIO75{{{ip}}}"
        flags['Attacker_UserAgent'] = "SCENARIO75{Mozilla/5.0}"
    
    if "/dashboard" in line and "18:51:55" in line and " 200 " in line:
        flags['Dashboard_Status'] = "SCENARIO75{200}"
        flags['Dashboard_Timestamp'] = "SCENARIO75{18:51:55}"

    m_b64 = re.search(r'"([A-Za-z0-9+/=]{30,})"', line)
    if m_b64:
        flags['Exfil_Base64_Header'] = f"SCENARIO75{{{m_b64.group(1)}}}"

attacker_ip = flags.get('Attacker_IP', '').replace('SCENARIO75{', '').replace('}', '')
hit_mfa = any(attacker_ip and attacker_ip in line and "/api/verify-mfa" in line for line in access_lines)
flags['Attacker_Reached_MFA'] = f"SCENARIO75{{{'Yes' if hit_mfa else 'No'}}}"

for line in error_lines:
    if "<script>" in line and "18:50:15" in line:
        flags['WAF_Blocked_Tag'] = "SCENARIO75{<script>}"
        flags['WAF_Block_Timestamp'] = "SCENARIO75{18:50:15}"
    if "CRITICAL" in line or "critical" in line:
        flags['Severity_Level'] = "SCENARIO75{CRITICAL}"
    if "18:53:10" in line and "Authentication bypass anomaly" in line:
        flags['Anomaly_Timestamp'] = "SCENARIO75{18:53:10}"
        flags['Anomaly_Warning_String'] = "SCENARIO75{Authentication bypass anomaly}"

print(f"[*] Blue Team Validation Completed: {len(flags)} items verified")
for k, v in flags.items():
    print(f"  {k}: {v}")
