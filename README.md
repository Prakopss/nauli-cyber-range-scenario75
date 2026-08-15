# Practical Assessment: Cyber Range Engineering (Red vs. Blue Lab)
**Company**: PT Nauli Mula Data  
**Role**: Cybersecurity Engineer (Lab & Range Developer)  
**Scenario**: "Cookies Reuse & MFA Bypass" (Scenario 75)  
**Format**: Git Repository + Documentation + Live Presentation  

---

## 📌 Project Overview
This repository contains a production-ready, self-contained **"Red vs. Blue" Cyber Range CTF Lab** built for deployment on a **Proxmox Virtual Machine** or standalone Linux environment.

The scenario simulates a critical authentication and session management vulnerability in an internal **Admin Feedback System**:
- **Red Team Attack Path**: Attackers conduct reconnaissance on exposed headers and `robots.txt`, bypass a naive Web Application Firewall (WAF) using HTML5 `<svg>` tags and bracket notation obfuscation to exfiltrate cookies, and perform a session replay attack to bypass Multi-Factor Authentication (MFA) and seize administrative control.
- **Blue Team Telemetry & Forensics**: Security analysts connect via custom SSH port 2275, investigate Nginx access logs and error logs in `/opt/admin/logs`, isolate attacker activity from normal baseline traffic, analyze WAF alerts, identify security anomalies, and decode exfiltrated data.

---

## 📁 Repository Structure

```
nauli-security-assessment/
├── README.md                          # Master documentation & quickstart
├── app/                               # Vulnerable Web Application (Node.js backend)
│   ├── server.js                      # Express server (Port 3075, MFA logic, Session Replay)
│   ├── waf.js                         # Rudimentary WAF filter engine (<script> & cookie keyword check)
│   ├── logger.js                      # Dual-stream logging engine (/opt/admin/logs)
│   ├── views/                         # HTML UI views (index.html, mfa.html, dashboard.html)
│   └── public/                        # Static assets & robots.txt
├── docker/                            # Containerization Stack
│   ├── Dockerfile                     # Node.js production image
│   └── docker-compose.yml             # Service orchestration & log volume persistence
├── scripts/                           # Telemetry & Automation Scripts
│   ├── inject_mock_logs.py            # Generates realistic forensic baseline in /opt/admin/logs
│   ├── generate_traffic.py            # Live traffic simulation script for demo
│   └── generate_report_files.py       # Compiles PDF and DOCX reports
├── provisioning/                      # Proxmox VM & System Provisioning
│   ├── setup_vm.sh                    # Complete Proxmox / Ubuntu VM provisioning automation
│   ├── setup_ssh.sh                   # SSH daemon on port 2275 for user 'analyst'/'blue_team_rocks'
│   ├── cloud-init.yaml                # Cloud-init template for Proxmox VM deployment
│   └── deploy.sh                      # Quick deployment runner
├── test/                              # Automated Exploit & Forensic Validation Suite
│   ├── test_red_team.py               # Automated Red Team exploit validator
│   ├── test_blue_team.py              # Automated Blue Team log forensics analyzer
│   └── run_all_tests.sh               # Master test runner validating all flags
└── docs/                              # Detailed Guides & Submission Deliverables
    ├── CTF_FLAGS_MASTER.md            # Complete Master CTF Flag Reference Table
    ├── WALKTHROUGH_RED_TEAM.md        # Red Team step-by-step CTF guide
    ├── WALKTHROUGH_BLUE_TEAM.md       # Blue Team step-by-step Log Forensics guide
    ├── ARCHITECTURE.md                # Network & System Architecture specifications
    ├── PRESENTATION_DECK.md           # 15-20 min live presentation script & slides
    ├── ASSESSMENT_REPORT.md           # Full written assessment report
    ├── assessment_report.pdf          # Ready-to-submit formatted PDF Report
    └── assessment_report.docx         # Ready-to-submit formatted DOCX Report
```

---

## ⚙️ Service & Network Specifications

| Parameter | Value |
|---|---|
| **Target Hostname / Domain** | `feedback.admin.local` |
| **Web Service Port** | HTTP `3075` |
| **Response Header** | `X-Powered-By: Node.js` |
| **Blue Team SSH Access** | Port `2275` (`analyst` / `blue_team_rocks`) |
| **Telemetry Storage** | `/opt/admin/logs/access.log` and `/opt/admin/logs/error.log` |
| **Attacker IP Profile** | `10.10.14.50` (Subnet `10.10.14.0/24`, User-Agent `Mozilla/5.0`) |
| **Baseline Admin Profile** | `192.168.1.100` |

---

## 🚀 Quickstart & Deployment

### Option 1: Automated Proxmox VM Deployment (Recommended)
Inside your target Debian/Ubuntu VM on Proxmox:
```bash
git clone https://github.com/your-username/nauli-security-assessment.git /opt/scenario75
cd /opt/scenario75
sudo bash provisioning/setup_vm.sh
```

### Option 2: Docker Compose (Local / Staging)
```bash
cd docker
docker compose up -d --build
```

### Option 3: Local Standalone Execution
```bash
cd app
npm install
node server.js
```

---

## 🧪 Automated Testing & Flag Verification

Run the comprehensive test suite to automatically validate all Red Team and Blue Team flag paths:
```bash
bash test/run_all_tests.sh
```

### Output:
```
========================================================================
    PT NAULI MULA DATA - CYBER RANGE SCENARIO 75 AUTOMATED TEST SUITE   
========================================================================
[1/3] Injecting Mock Telemetry Logs...
[+] Successfully injected mock forensic logs to: /opt/admin/logs
[2/3] Executing Blue Team Log Forensics Verification...
[+] Total Blue Team Flags Verified: 18 / 15
[3/3] Launching Web Application & Executing Red Team Exploit Tests...
[+] Total Red Team Flags Verified: 17 / 12
[✔] ALL AUTOMATED VALIDATION CHECKS PASSED SUCCESSFULLY!
```

---

## 🚩 Master Flag Summary

| Flag Objective | Flag Value |
|---|---|
| **Red Team Victory Flag** | `SCENARIO75{RED_C00k13_MFA_Byp4ss_0wn3d}` |
| **Blue Team Victory Flag** | `SCENARIO75{BLUE_L0G_HUnt3r_M4st3r}` |
| *Full Flag Matrix* | See [`docs/CTF_FLAGS_MASTER.md`](docs/CTF_FLAGS_MASTER.md) |

---

## 📊 Deliverables Checklist

- [x] **Source Code**: Node.js backend (`app/server.js`, `app/waf.js`, `app/logger.js`, views).
- [x] **Containerization**: `docker/Dockerfile` & `docker/docker-compose.yml`.
- [x] **Proxmox VM Provisioning**: `provisioning/setup_vm.sh`, `setup_ssh.sh`, `cloud-init.yaml`.
- [x] **Telemetry & Mock Log Injection**: `scripts/inject_mock_logs.py`.
- [x] **Automated Test Suite**: `test/test_red_team.py`, `test/test_blue_team.py`, `test/run_all_tests.sh`.
- [x] **Documentation**: [`README.md`](README.md), [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md), [`docs/WALKTHROUGH_RED_TEAM.md`](docs/WALKTHROUGH_RED_TEAM.md), [`docs/WALKTHROUGH_BLUE_TEAM.md`](docs/WALKTHROUGH_BLUE_TEAM.md).
- [x] **Written Report**: [`docs/assessment_report.pdf`](docs/assessment_report.pdf) & [`docs/assessment_report.docx`](docs/assessment_report.docx).
- [x] **Presentation Deck**: [`docs/PRESENTATION_DECK.md`](docs/PRESENTATION_DECK.md) with slide script and demo timing.
