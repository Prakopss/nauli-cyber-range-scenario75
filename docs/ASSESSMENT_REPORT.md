# Practical Assessment Report: Cyber Range Engineering (Red vs. Blue Lab)
**Company**: PT Nauli Mula Data  
**Role**: Cybersecurity Engineer (Lab & Range Developer)  
**Scenario**: "Cookies Reuse & MFA Bypass (Scenario 75)"  
**Candidate Name**: Pratama Prakoso  
**Date**: August 15, 2026  
**Deliverables**: Git Repository + Proxmox Provisioning Scripts + Written Report + Live Presentation Guide  

---

## 1. Executive Summary

This report documents the architectural design, development, deployment, offensive exploit execution (Red Team), and defensive telemetry forensics (Blue Team) for the **Cyber Range Practical Assessment Scenario 75**.

The lab scenario simulates a realistic corporate vulnerability within an **Admin Feedback System**. While Multi-Factor Authentication (MFA) was nominally enforced, flaws in pre-authentication cookie security (`HttpOnly: false`), fragile Web Application Firewall (WAF) regex blacklist matching, and flawed session verification logic enabled a full authentication bypass and session replay attack.

The environment is containerized via Docker, automated for single-command provisioning on a Proxmox hypervisor VM, and equipped with realistic dual-stream telemetry writing standard Nginx access logs and security error logs to `/opt/admin/logs`.

---

## 2. Infrastructure & System Specifications

| Component | Specification | Description |
|---|---|---|
| **Hypervisor Target** | Proxmox VE / Linux VM | Debian 12 / Ubuntu 22.04 LTS (x86_64) |
| **Hostname / Domain** | `feedback.admin.local` | Target internal network zone |
| **Web Service Port** | HTTP `3075` | Vulnerable Node.js Express backend |
| **Response Header** | `X-Powered-By: Node.js` | Technology fingerprinting (`SCENARIO75{Node.js}`) |
| **Blue Team SSH** | Port `2275` | User: `analyst`, Password: `blue_team_rocks` |
| **Telemetry Directory** | `/opt/admin/logs/` | Houses `access.log` and `error.log` |
| **Containerization** | Docker & Docker Compose | Multi-stage, persistent volume mounts |

---

## 3. Red Team Exploitation Walkthrough (Offensive Path)

### Phase 1: Reconnaissance
1. **Response Header Analysis**: Sending an initial HTTP `GET` request to `http://feedback.admin.local:3075/` exposes the header `X-Powered-By: Node.js`.
   - **Flag Captured**: `SCENARIO75{Node.js}`
2. **Hidden Routes (`robots.txt`)**: Navigating to `/robots.txt` reveals disallowed entries for `/api/verify-mfa` and the restricted dashboard at `/dashboard`.
   - **Flags Captured**: `SCENARIO75{/api/verify-mfa}`, `SCENARIO75{/dashboard}`
3. **HTML Source Code Comment**: Inspecting the root page source code reveals an ASCII art comment hinting at `robots.txt`.
   - **Flag Captured**: `SCENARIO75{robots.txt}`
4. **Pre-Authentication Cookie Issuance**: The application issues a pre-auth cookie `pre_mfa_session=pending_mfa_verification` with `HttpOnly: false`.
   - **Flags Captured**: `SCENARIO75{pre_mfa_session}`, `SCENARIO75{pending_mfa_verification}`, `SCENARIO75{False}`

### Phase 2: Defense Evasion (WAF & XSS)
1. **Endpoint Method Enforcement**: The feedback submission endpoint `/api/feedback` exclusively accepts `POST` requests (rejects `GET` with HTTP `405`).
   - **Flag Captured**: `SCENARIO75{POST}`
2. **WAF Analysis & Evasion**: Submitting `<script>` payloads triggers an immediate HTTP `403 Forbidden` response from the WAF.
   - **Flags Captured**: `SCENARIO75{403}`, `SCENARIO75{<script>}`
3. **HTML5 Vector Bypass**: The WAF fails to filter HTML5 elements, allowing `<svg onload=...>` to execute cleanly.
   - **Flag Captured**: `SCENARIO75{<svg>}`
4. **Obfuscation & Cookie Exfiltration**: To evade keyword checks on `document.cookie`, JavaScript bracket notation is employed: `window['docu'+'ment']['coo'+'kie']`. Exfiltration is executed via the `fetch()` API.
   - **Flags Captured**: `SCENARIO75{window['docu'+'ment']['coo'+'kie']}`, `SCENARIO75{fetch}`

### Phase 3: Initial Access & MFA Bypass
1. **Session Prefix & Token Extraction**: The attacker captures an active administrator session token bearing the prefix `adm_sess` (e.g. `adm_sess_9a8b7c6d5e4f3a2b1c`).
   - **Flag Captured**: `SCENARIO75{adm_sess}`
2. **MFA Verification Bypass**: Replaying the stolen session cookie directly against `/dashboard` skips the `/api/verify-mfa` challenge entirely.
   - **Flag Captured**: `SCENARIO75{/api/verify-mfa}`
3. **DOM Reflection & Victory Flag**: The stored payload is reflected inside `<div class="xss-payload">`, and the final victory flag is displayed.
   - **Flags Captured**: `SCENARIO75{xss-payload}`, `SCENARIO75{RED_C00k13_MFA_Byp4ss_0wn3d}`

---

## 4. Blue Team Telemetry & Log Forensics (Defensive Path)

### Phase 1: Log Forensics
1. **Log Location**: Logs are located in `/opt/admin/logs/access.log` and `/opt/admin/logs/error.log`.
   - **Flag Captured**: `SCENARIO75{/opt/admin/logs}`
2. **Attacker Identification**: Analysis of `access.log` isolates an external attacker at IP `10.10.14.50` using User-Agent `Mozilla/5.0`.
   - **Flags Captured**: `SCENARIO75{10.10.14.50}`, `SCENARIO75{Mozilla/5.0}`
3. **Dashboard Compromise Event**: Access logs show a successful HTTP `200` status code for `/dashboard` at timestamp `18:51:55`.
   - **Flags Captured**: `SCENARIO75{200}`, `SCENARIO75{18:51:55}`
4. **Exfiltrated Header**: The `X-Forwarded-For` header contains the Base64 string `UEhBTlRPTUdSSUR7QkxVRV9MMGdfSHVudDNyX000c3Qzcn0`.
   - **Flag Captured**: `SCENARIO75{UEhBTlRPTUdSSUR7QkxVRV9MMGdfSHVudDNyX000c3Qzcn0}`

### Phase 2: Threat Hunting
1. **Baseline Traffic**: Legitimate administrative traffic originates from internal IP `192.168.1.100`.
   - **Flag Captured**: `SCENARIO75{192.168.1.100}`
2. **Subnet Mapping**: The attacker IP belongs to subnet `10.10.14.0/24`.
   - **Flag Captured**: `SCENARIO75{10.10.14.0/24}`
3. **WAF Alert Correlation**: Error log `/opt/admin/logs/error.log` records the first WAF block for `<script>` at timestamp `18:50:15`.
   - **Flags Captured**: `SCENARIO75{/opt/admin/logs/error.log}`, `SCENARIO75{<script>}`, `SCENARIO75{18:50:15}`
4. **MFA Verification Audit**: Querying logs confirms the attacker never accessed `/api/verify-mfa` (Answer: `No`).
   - **Flag Captured**: `SCENARIO75{No}`

### Phase 3: Incident Response & Mitigation
1. **Encoding Analysis**: The exfiltrated string uses `Base64` encoding and is exactly `44` characters long.
   - **Flags Captured**: `SCENARIO75{Base64}`, `SCENARIO75{44}`
2. **Severity Markers & Anomaly Timestamps**: An error log entry at timestamp `18:53:10` logged with `CRITICAL` severity contains the warning string `Authentication bypass anomaly`.
   - **Flags Captured**: `SCENARIO75{CRITICAL}`, `SCENARIO75{18:53:10}`, `SCENARIO75{Authentication bypass anomaly}`
3. **Decoded Blue Flag**: Decoding the Base64 exfiltrated string reveals the final victory flag.
   - **Flag Captured**: `SCENARIO75{BLUE_L0G_HUnt3r_M4st3r}`

---

## 5. Master CTF Flag Matrix

| # | Domain | Objective / Artifact | Normalized Flag Format | Status |
|---|---|---|---|---|
| 1 | Red | Backend Header Exposed | `SCENARIO75{Node.js}` | ✅ Verified |
| 2 | Red | Disallowed MFA Path in robots.txt | `SCENARIO75{/api/verify-mfa}` | ✅ Verified |
| 3 | Red | Admin Dashboard Path | `SCENARIO75{/dashboard}` | ✅ Verified |
| 4 | Red | HTML ASCII Comment Clue | `SCENARIO75{robots.txt}` | ✅ Verified |
| 5 | Red | Pre-MFA Cookie Name | `SCENARIO75{pre_mfa_session}` | ✅ Verified |
| 6 | Red | Pre-MFA Cookie Value | `SCENARIO75{pending_mfa_verification}` | ✅ Verified |
| 7 | Red | Feedback Submission Method | `SCENARIO75{POST}` | ✅ Verified |
| 8 | Red | WAF Script Block Status Code | `SCENARIO75{403}` | ✅ Verified |
| 9 | Red | WAF Bypass Element | `SCENARIO75{<svg>}` | ✅ Verified |
| 10 | Red | JS Bracket Obfuscation Syntax | `SCENARIO75{window['docu'+'ment']['coo'+'kie']}` | ✅ Verified |
| 11 | Red | Cookie HttpOnly Status | `SCENARIO75{False}` | ✅ Verified |
| 12 | Red | Exfiltration API | `SCENARIO75{fetch}` | ✅ Verified |
| 13 | Red | Session Prefix | `SCENARIO75{adm_sess}` | ✅ Verified |
| 14 | Red | XSS Reflection Container Class | `SCENARIO75{xss-payload}` | ✅ Verified |
| 15 | Red | **Final Red Team Victory Flag** | `SCENARIO75{RED_C00k13_MFA_Byp4ss_0wn3d}` | ✅ Verified |
| 16 | Blue | Telemetry Storage Directory | `SCENARIO75{/opt/admin/logs}` | ✅ Verified |
| 17 | Blue | Application Error Log File | `SCENARIO75{/opt/admin/logs/error.log}` | ✅ Verified |
| 18 | Blue | Attacker IP Address | `SCENARIO75{10.10.14.50}` | ✅ Verified |
| 19 | Blue | Attacker User-Agent | `SCENARIO75{Mozilla/5.0}` | ✅ Verified |
| 20 | Blue | Attacker Dashboard Access Code | `SCENARIO75{200}` | ✅ Verified |
| 21 | Blue | Attacker Dashboard Timestamp | `SCENARIO75{18:51:55}` | ✅ Verified |
| 22 | Blue | Baseline Admin Traffic IP | `SCENARIO75{192.168.1.100}` | ✅ Verified |
| 23 | Blue | Attacker Subnet CIDR | `SCENARIO75{10.10.14.0/24}` | ✅ Verified |
| 24 | Blue | First WAF Blocked Tag | `SCENARIO75{<script>}` | ✅ Verified |
| 25 | Blue | First WAF Block Timestamp | `SCENARIO75{18:50:15}` | ✅ Verified |
| 26 | Blue | Attacker Reached MFA Endpoint | `SCENARIO75{No}` | ✅ Verified |
| 27 | Blue | Encoding Scheme | `SCENARIO75{Base64}` | ✅ Verified |
| 28 | Blue | Base64 String Length | `SCENARIO75{44}` | ✅ Verified |
| 29 | Blue | Anomaly Severity Marker | `SCENARIO75{CRITICAL}` | ✅ Verified |
| 30 | Blue | Anomaly Timestamp | `SCENARIO75{18:53:10}` | ✅ Verified |
| 31 | Blue | Security Warning Message | `SCENARIO75{Authentication bypass anomaly}` | ✅ Verified |
| 32 | Blue | **Final Blue Team Victory Flag** | `SCENARIO75{BLUE_L0G_HUnt3r_M4st3r}` | ✅ Verified |

---

## 6. Proxmox Deployment & Verification Guide

### Quick Start (Single Command)
```bash
# Clone and run automated provisioning
git clone https://github.com/your-username/nauli-security-assessment.git /opt/scenario75
cd /opt/scenario75
sudo bash provisioning/setup_vm.sh
```

### Automated Testing
Execute the complete test suite to automatically validate all Red and Blue flags:
```bash
bash test/run_all_tests.sh
```
