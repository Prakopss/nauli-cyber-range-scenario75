# Cyber Range Lab Architecture: Scenario 75
**System Title**: Admin Feedback System - Cookies Reuse & MFA Bypass  
**Target Platform**: Proxmox VE (Linux Virtual Machine) / Docker Container Stack  
**Author**: Cybersecurity Engineer (Lab & Range Developer)

---

## 1. System & Network Architecture

```mermaid
flowchart TB
    subgraph External_Network ["External / Attacker Network Zone (10.10.14.0/24)"]
        Attacker["Red Team Attacker / Student<br>IP: 10.10.14.50<br>User-Agent: Mozilla/5.0"]
    end

    subgraph Internal_Network ["Internal Admin Network Zone (192.168.1.0/24)"]
        AdminUser["Legitimate Admin Workstation<br>IP: 192.168.1.100"]
        Analyst["Blue Team SOC Analyst<br>SSH :2275 (analyst/blue_team_rocks)"]
    end

    subgraph Proxmox_VM ["Proxmox Hypervisor Target VM (feedback.admin.local)"]
        direction TB
        SSH_Service["OpenSSH Server<br>Port: 2275 (Custom)"]
        
        subgraph Docker_Stack ["Docker Compose Stack"]
            WebApp["Node.js Express Web Service<br>Port: 3075<br>X-Powered-By: Node.js"]
            WAF["Rudimentary WAF Engine<br>&lt;script&gt; / cookie keyword filter"]
            AuthEngine["Session & MFA Controller<br>(adm_sess / pre_mfa_session)"]
        end

        subgraph Telemetry_Storage ["Telemetry Storage (/opt/admin/logs)"]
            AccessLog["access.log (Nginx-format + XFF)"]
            ErrorLog["error.log (WAF & Security Alerts)"]
        end
    end

    Attacker -->|HTTP :3075 Feedback XSS| WebApp
    Attacker -->|Replay Stolen adm_sess| WebApp
    AdminUser -->|Normal Admin Access & MFA| WebApp
    Analyst -->|SSH :2275 Forensics & Log Hunt| SSH_Service
    SSH_Service --> Telemetry_Storage
    WebApp --> WAF
    WAF --> AuthEngine
    WebApp -->|Write logs| Telemetry_Storage
```

---

## 2. Port & Service Mapping

| Service | Protocol | Port | Bind Interface | Access Role / Purpose |
|---------|----------|------|----------------|------------------------|
| **Vulnerable Web App** | HTTP | `3075` | `0.0.0.0` (All interfaces) | Red Team attack target & Student interaction portal |
| **Blue Team SSH** | SSH | `2275` | `0.0.0.0` (Custom port) | SOC analyst incident response & forensic log inspection |
| **Management SSH** | SSH | `22` | Host / Internal | Lab maintenance and Proxmox template orchestration |

---

## 3. Vulnerability Deep Dive (Root Cause Analysis)

### Flaw 1: Missing `HttpOnly` on Sensitive Session Tokens
- **Vulnerable Code**: `res.cookie('pre_mfa_session', 'pending_mfa_verification', { httpOnly: false })`
- **Impact**: Client-side JavaScript executing in the browser context can read the document cookie directly.
- **Remediation**: Always set `httpOnly: true`, `secure: true`, and `sameSite: 'strict'`.

### Flaw 2: Flawed WAF Pattern Matching (Blacklist vs Whitelist)
- **Vulnerable Code**: Only regex matching for `<script>` and exact keyword `.cookie`.
- **Impact**: Attackers can utilize HTML5 event vectors (`<svg onload=...>`, `<img onerror=...>`) and JavaScript bracket notation (`window['docu'+'ment']['coo'+'kie']`).
- **Remediation**: Implement contextual output encoding (e.g. DOMPurify, Content Security Policy headers).

### Flaw 3: Insecure Session Token Verification (Broken Access Control)
- **Vulnerable Code**: Checking only if cookie prefix starts with `adm_sess` without validating cryptographic signatures or binding the session token to the verified MFA session state in the database/Redis.
- **Impact**: Attackers replaying stolen session cookies completely skip MFA challenge steps.
- **Remediation**: Bind session tokens to hardware MFA verification status, enforce session re-authentication for privileged endpoints, and bind tokens to IP/TLS fingerprint hashes.

---

## 4. Log Telemetry Specifications

The logging engine generates structured telemetry adhering to standard Nginx Combined format with custom header preservation:

1. **Access Log (`/opt/admin/logs/access.log`)**:
   `$remote_addr - $remote_user [$time_local] "$request" $status $body_bytes_sent "$http_referer" "$http_user_agent" "$http_x_forwarded_for"`

2. **Error & Anomaly Log (`/opt/admin/logs/error.log`)**:
   `$time_local [$log_level] $pid#$tid: *$connection [SECURITY] [$severity] $message, client: $client_ip`
