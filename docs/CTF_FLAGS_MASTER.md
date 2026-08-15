# Master CTF Flags & Verification Reference Table
**Assessment**: Cyber Range Engineering (Red vs. Blue Lab)  
**Company**: PT Nauli Mula Data  
**Flag Format**: `SCENARIO75{answer}`

---

## 🔴 Part 1: Red Team Attack Path (Offensive Path)

| # | Phase | Question / Objective | Exact Flag Value | Evidence Location |
|---|-------|----------------------|------------------|-------------------|
| 1 | **Phase 1: Recon** | Explicit HTTP response backend header | `SCENARIO75{Node.js}` | `X-Powered-By` Header in HTTP response |
| 2 | **Phase 1: Recon** | Disallowed hidden MFA endpoint in `robots.txt` | `SCENARIO75{/api/verify-mfa}` | `GET /robots.txt` |
| 3 | **Phase 1: Recon** | Strictly restricted administrative dashboard path | `SCENARIO75{/dashboard}` | `GET /robots.txt` |
| 4 | **Phase 1: Recon** | ASCII art source code comment hint file | `SCENARIO75{robots.txt}` | HTML Comment in `GET /` source code |
| 5 | **Phase 1: Recon** | Pre-authentication session cookie name | `SCENARIO75{pre_mfa_session}` | `Set-Cookie` header on `GET /` |
| 6 | **Phase 1: Recon** | Pre-authentication session cookie value | `SCENARIO75{pending_mfa_verification}` | `Set-Cookie` value on `GET /` |
| 7 | **Phase 2: Evasion** | Feedback submission HTTP method required | `SCENARIO75{POST}` | Endpoint method check (`POST /api/feedback`) |
| 8 | **Phase 2: Evasion** | HTTP status code returned by WAF when blocking `<script>` | `SCENARIO75{403}` | Response code for `<script>alert(1)</script>` |
| 9 | **Phase 2: Evasion** | HTML5 element used to bypass WAF filter | `SCENARIO75{<svg>}` | Payload: `<svg onload=...>` |
| 10 | **Phase 2: Evasion** | JavaScript bracket notation cookie obfuscation syntax | `SCENARIO75{window['docu'+'ment']['coo'+'kie']}` | Obfuscated JS payload syntax |
| 11 | **Phase 2: Evasion** | `HttpOnly` flag status on `pre_mfa_session` cookie | `SCENARIO75{False}` | Cookie flags inspection in browser / curl |
| 12 | **Phase 2: Evasion** | Browser API permitted for cookie exfiltration | `SCENARIO75{fetch}` | JavaScript payload execution |
| 13 | **Phase 3: Access** | Endpoint skipped by replaying stolen admin cookie | `SCENARIO75{/api/verify-mfa}` | Session replay directly access `/dashboard` |
| 14 | **Phase 3: Access** | Authenticated session cookie prefix | `SCENARIO75{adm_sess}` | Cookie string (`adm_sess_9a8b7c6d5e4f3a2b1c`) |
| 15 | **Phase 3: Access** | CSS class name containing reflected XSS payload | `SCENARIO75{xss-payload}` | DOM element `<div class="xss-payload">` |
| 16 | **Phase 3: Access** | **FINAL RED TEAM VICTORY FLAG** | `SCENARIO75{RED_C00k13_MFA_Byp4ss_0wn3d}` | Admin Dashboard container at `/dashboard` |

---

## 🔵 Part 2: Blue Team Telemetry & Forensics (Defensive Path)

| # | Phase | Question / Objective | Exact Flag Value | Evidence Location |
|---|-------|----------------------|------------------|-------------------|
| 1 | **Phase 1: Forensics** | Storage directory for access and error logs | `SCENARIO75{/opt/admin/logs}` | Host filesystem `/opt/admin/logs` |
| 2 | **Phase 1: Forensics** | Attacker origin IP address | `SCENARIO75{10.10.14.50}` | First field in `/opt/admin/logs/access.log` |
| 3 | **Phase 1: Forensics** | Attacker User-Agent string | `SCENARIO75{Mozilla/5.0}` | User-Agent column in `access.log` |
| 4 | **Phase 1: Forensics** | HTTP status code for successful `/dashboard` access | `SCENARIO75{200}` | HTTP status column for 10.10.14.50 `/dashboard` |
| 5 | **Phase 1: Forensics** | Timestamp of attacker's successful dashboard access | `SCENARIO75{18:51:55}` | Time field in `access.log` (`15/Aug/2026:18:51:55`) |
| 6 | **Phase 1: Forensics** | Base64 exfiltration string in `X-Forwarded-For` header | `SCENARIO75{UEhBTlRPTUdSSUR7QkxVRV9MMGdfSHVudDNyX000c3Qzcn0}` | Last column (`X-Forwarded-For`) in `access.log` |
| 7 | **Phase 2: Hunting** | Legitimate baseline administrative traffic IP | `SCENARIO75{192.168.1.100}` | Baseline log entries in `access.log` |
| 8 | **Phase 2: Hunting** | Attacker source subnet (CIDR notation) | `SCENARIO75{10.10.14.0/24}` | Subnet calculation from `10.10.14.50` |
| 9 | **Phase 2: Hunting** | File path of application error and security log | `SCENARIO75{/opt/admin/logs/error.log}` | Host filesystem path |
| 10 | **Phase 2: Hunting** | First payload tag blocked by the WAF engine | `SCENARIO75{<script>}` | WAF alert message in `error.log` |
| 11 | **Phase 2: Hunting** | Timestamp of first WAF block event | `SCENARIO75{18:50:15}` | Timestamp in `error.log` |
| 12 | **Phase 2: Hunting** | Did the attacker IP reach `/api/verify-mfa`? | `SCENARIO75{No}` | Absence of `10.10.14.50` on `/api/verify-mfa` |
| 13 | **Phase 3: Response** | Encoding deduced from the exfiltrated header data | `SCENARIO75{Base64}` | Encoding analysis of Base64 pattern |
| 14 | **Phase 3: Response** | Exact character length of the Base64 exfiltration string | `SCENARIO75{44}` | `len("UEhBTlRPTUdSSUR7QkxVRV9MMGdfSHVudDNyX000c3Qzcn0")` |
| 15 | **Phase 3: Response** | Severity level marker for cookie reuse anomalies | `SCENARIO75{CRITICAL}` | Severity tag in `error.log` (`[CRITICAL]`) |
| 16 | **Phase 3: Response** | Timestamp of anomaly entry in `error.log` | `SCENARIO75{18:53:10}` | Log timestamp in `error.log` |
| 17 | **Phase 3: Response** | Exact security warning string in anomaly log | `SCENARIO75{Authentication bypass anomaly}` | Message string in `error.log` entry |
| 18 | **Phase 3: Response** | **FINAL BLUE TEAM VICTORY FLAG** | `SCENARIO75{BLUE_L0G_HUnt3r_M4st3r}` | Decoded Base64 string from `X-Forwarded-For` |
