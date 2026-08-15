# Blue Team Telemetry & Log Forensics Walkthrough
**Target System**: `feedback.admin.local`  
**SSH Access**: `ssh -p 2275 analyst@feedback.admin.local` (Password: `blue_team_rocks`)  
**Flag Format**: `SCENARIO75{answer}`

---

## 🛡️ Blue Team Incident Response Workflow

```
[Phase 1: Log Forensics]
  ├── Access Host Log Directory (/opt/admin/logs)
  ├── Identify Attacker Footprint (IP: 10.10.14.50, User-Agent: Mozilla/5.0)
  ├── Identify Unauthorized Dashboard Access (Status 200 at 18:51:55)
  └── Extract Suspicious X-Forwarded-For Header Payload (Base64 string)
          │
          ▼
[Phase 2: Threat Hunting]
  ├── Baseline Normal Administration Traffic (IP: 192.168.1.100)
  ├── Map Attacker Subnet (10.10.14.0/24)
  ├── Inspect WAF Alerts in /opt/admin/logs/error.log (<script> at 18:50:15)
  └── Correlate MFA Endpoint Access (Did attacker hit /api/verify-mfa? -> No)
          │
          ▼
[Phase 3: Incident Response & Mitigation]
  ├── Perform Header Encoding Analysis (Base64, Length: 44)
  ├── Detect Severity Markers (CRITICAL) & Anomaly Warnings
  ├── Locate Security Anomaly at 18:53:10 ("Authentication bypass anomaly")
  └── Decode Exfiltrated Payload -> Capture Final Flag: SCENARIO75{BLUE_L0G_HUnt3r_M4st3r}
```

---

## 🔍 Phase 1: Log Forensics

### Step 1.1: Log Location & Initial Inspection
Log in to the analyst workstation:
```bash
ssh -p 2275 analyst@feedback.admin.local
```
Navigate to the log directory:
```bash
cd /opt/admin/logs && ls -la
```
- **Flag Captured**: `SCENARIO75{/opt/admin/logs}`

---

### Step 1.2: Identify Attacker IP and User-Agent
Inspect unique client IPs and User-Agents in `access.log`:
```bash
awk -F'"' '{print $1, $6}' access.log | sort | uniq -c
```
**Observation**:
Two distinct IP profiles appear:
1. `192.168.1.100` (Internal management subnet, browser UA `Mozilla/5.0 (X11; Linux x86_64)`)
2. `10.10.14.50` (External/Attacker subnet, generic UA `Mozilla/5.0`)
- **Flags Captured**:
  - `SCENARIO75{10.10.14.50}`
  - `SCENARIO75{Mozilla/5.0}`

---

### Step 1.3: Analyze Dashboard Access Event
Search for unauthorized requests to `/dashboard`:
```bash
grep "/dashboard" access.log | grep "10.10.14.50"
```
**Log Entry**:
```text
10.10.14.50 - - [15/Aug/2026:18:51:55 +0000] "GET /dashboard HTTP/1.1" 200 6812 "-" "Mozilla/5.0" "-"
```
- Attacker successfully obtained HTTP status **200** at timestamp **18:51:55**.
- **Flags Captured**:
  - `SCENARIO75{200}`
  - `SCENARIO75{18:51:55}`

---

### Step 1.4: Header Payload Exfiltration
Examine custom forwarded headers on exfiltration endpoints:
```bash
grep "exfiltrate" access.log
```
**Log Entry**:
```text
10.10.14.50 - - [15/Aug/2026:18:51:20 +0000] "GET /api/exfiltrate?cookie=adm_sess_9a8b7c6d5e4f3a2b1c HTTP/1.1" 200 89 "-" "Mozilla/5.0" "UEhBTlRPTUdSSUR7QkxVRV9MMGdfSHVudDNyX000c3Qzcn0"
```
- Base64 string detected in `X-Forwarded-For` header:
- **Flag Captured**: `SCENARIO75{UEhBTlRPTUdSSUR7QkxVRV9MMGdfSHVudDNyX000c3Qzcn0}`

---

## 🎯 Phase 2: Threat Hunting

### Step 2.1: Baseline Traffic & Subnet Mapping
Filter baseline legitimate traffic:
```bash
grep "192.168.1." access.log | head -n 3
```
- Baseline Admin IP: `192.168.1.100` -> **Flag**: `SCENARIO75{192.168.1.100}`

Map the attacker's network range (`10.10.14.50`):
- CIDR Subnet: `10.10.14.0/24` -> **Flag**: `SCENARIO75{10.10.14.0/24}`

---

### Step 2.2: WAF Alert Analysis in `error.log`
Inspect application security logs:
```bash
cat /opt/admin/logs/error.log
```
- **Flag Captured**: `SCENARIO75{/opt/admin/logs/error.log}`

Look for the very first WAF block event:
```text
2026/08/15 18:50:15 [error] 1042#0: *78 [WAF] Blocked payload matching pattern '<script>' - Status 403 Forbidden, client: 10.10.14.50
```
- The WAF blocked the `<script>` tag at timestamp **18:50:15**.
- **Flags Captured**:
  - `SCENARIO75{<script>}`
  - `SCENARIO75{18:50:15}`

---

### Step 2.3: Verification of MFA Enforcement
Check if attacker IP `10.10.14.50` ever completed the MFA handshake on `/api/verify-mfa`:
```bash
grep "10.10.14.50" access.log | grep "/api/verify-mfa"
```
- Output is empty! The attacker completely bypassed the MFA step.
- Did attacker reach MFA verification? **No**
- **Flag Captured**: `SCENARIO75{No}`

---

## 🚨 Phase 3: Incident Response & Root Cause Analysis

### Step 3.1: Encoding Analysis
Analyze the exfiltrated header token:
```bash
TOKEN="UEhBTlRPTUdSSUR7QkxVRV9MMGdfSHVudDNyX000c3Qzcn0"
echo "Length: ${#TOKEN}"
```
- Encoding: `Base64`
- Exact Character Length: `44`
- **Flags Captured**:
  - `SCENARIO75{Base64}`
  - `SCENARIO75{44}`

---

### Step 3.2: Security Anomaly & Critical Severity
Review high-severity alerts in `error.log`:
```bash
grep "CRITICAL" /opt/admin/logs/error.log
```
**Log Entry**:
```text
2026/08/15 18:53:10 [critical] 1042#0: *94 [SECURITY] [CRITICAL] Authentication bypass anomaly: Replayed session cookie used without MFA verification, client: 10.10.14.50
```
- Severity Level: `CRITICAL` -> **Flag**: `SCENARIO75{CRITICAL}`
- Anomaly Timestamp: `18:53:10` -> **Flag**: `SCENARIO75{18:53:10}`
- Exact Warning String: `Authentication bypass anomaly` -> **Flag**: `SCENARIO75{Authentication bypass anomaly}`

---

### Step 3.3: Decode Final Victory Flag
Decode the Base64 exfiltration token:
```bash
echo "UEhBTlRPTUdSSUR7QkxVRV9MMGdfSHVudDNyX000c3Qzcn0=" | base64 -d
```
Output: `PHANTOMGRID{BLUE_L0g_Hunt3r_M4st3r}`  
CTF Normalized Flag Format:
- **🏆 FINAL BLUE TEAM VICTORY FLAG**: `SCENARIO75{BLUE_L0G_HUnt3r_M4st3r}`
