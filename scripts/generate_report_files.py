#!/usr/bin/env python3
"""
Generate DOCX and PDF deliverables from the Assessment Report
"""

import os
import markdown
import weasyprint
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOCS_DIR = os.path.join(BASE_DIR, "docs")
MD_FILE = os.path.join(DOCS_DIR, "ASSESSMENT_REPORT.md")
PDF_OUT = os.path.join(DOCS_DIR, "assessment_report.pdf")
DOCX_OUT = os.path.join(DOCS_DIR, "assessment_report.docx")

# 1. Generate PDF via WeasyPrint
print("[*] Generating PDF report via WeasyPrint...")
with open(MD_FILE, "r", encoding="utf-8") as f:
    md_content = f.read()

html_content = markdown.markdown(md_content, extensions=['tables', 'fenced_code'])

styled_html = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  @page {{
    size: A4;
    margin: 20mm 15mm 20mm 15mm;
    @bottom-center {{
      content: "Page " counter(page) " of " counter(pages);
      font-size: 8pt;
      color: #64748b;
    }}
  }}
  body {{
    font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
    font-size: 9.5pt;
    line-height: 1.5;
    color: #1e293b;
  }}
  h1 {{
    font-size: 18pt;
    color: #0f172a;
    border-bottom: 2px solid #0284c7;
    padding-bottom: 6px;
    margin-bottom: 12px;
  }}
  h2 {{
    font-size: 13pt;
    color: #0369a1;
    margin-top: 18px;
    margin-bottom: 8px;
    border-bottom: 1px solid #e2e8f0;
    padding-bottom: 4px;
  }}
  h3 {{
    font-size: 11pt;
    color: #0f172a;
    margin-top: 12px;
    margin-bottom: 4px;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 12px 0;
    font-size: 8.5pt;
  }}
  th, td {{
    border: 1px solid #cbd5e1;
    padding: 5px 8px;
    text-align: left;
  }}
  th {{
    background-color: #f1f5f9;
    font-weight: bold;
    color: #0f172a;
  }}
  tr:nth-child(even) {{
    background-color: #f8fafc;
  }}
  code {{
    background-color: #f1f5f9;
    padding: 2px 4px;
    border-radius: 3px;
    font-family: Consolas, monospace;
    font-size: 8.5pt;
    color: #0369a1;
  }}
  pre {{
    background-color: #0f172a;
    color: #f8fafc;
    padding: 10px;
    border-radius: 5px;
    font-size: 8pt;
    overflow-x: auto;
  }}
  pre code {{
    background: transparent;
    color: #f8fafc;
  }}
  hr {{
    border: 0;
    height: 1px;
    background: #cbd5e1;
    margin: 16px 0;
  }}
</style>
</head>
<body>
{html_content}
</body>
</html>
"""

weasyprint.HTML(string=styled_html).write_pdf(PDF_OUT)
print(f"[✔] PDF generated successfully: {PDF_OUT}")

# 2. Generate DOCX via python-docx
print("[*] Generating DOCX report via python-docx...")
doc = Document()

# Set standard margins
for section in doc.sections:
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(0.8)
    section.right_margin = Inches(0.8)

# Title
title = doc.add_heading("Practical Assessment Report: Cyber Range Engineering (Red vs. Blue Lab)", level=1)
title.alignment = WD_ALIGN_PARAGRAPH.LEFT

p_meta = doc.add_paragraph()
p_meta.add_run("Company: ").bold = True
p_meta.add_run("PT Nauli Mula Data\n")
p_meta.add_run("Role: ").bold = True
p_meta.add_run("Cybersecurity Engineer (Lab & Range Developer)\n")
p_meta.add_run("Scenario: ").bold = True
p_meta.add_run("Cookies Reuse & MFA Bypass (Scenario 75)\n")
p_meta.add_run("Candidate: ").bold = True
p_meta.add_run("Pratama Prakoso\n")
p_meta.add_run("Date: ").bold = True
p_meta.add_run("August 15, 2026")

doc.add_heading("1. Executive Summary", level=2)
doc.add_paragraph(
    "This report documents the architectural design, development, deployment, offensive exploit execution (Red Team), "
    "and defensive telemetry forensics (Blue Team) for the Cyber Range Practical Assessment Scenario 75.\n\n"
    "The lab scenario simulates a corporate vulnerability in an Admin Feedback System where flawed session token "
    "handling, weak WAF regex filtering, and insecure cookie attributes (HttpOnly: false) lead to complete MFA bypass "
    "via session replay. The entire environment is containerized via Docker and automated for Proxmox deployment."
)

doc.add_heading("2. Infrastructure & System Specifications", level=2)
table1 = doc.add_table(rows=1, cols=3)
table1.style = 'Table Grid'
hdr_cells = table1.rows[0].cells
hdr_cells[0].text = 'Component'
hdr_cells[1].text = 'Specification'
hdr_cells[2].text = 'Description'

specs = [
    ("Hypervisor Target", "Proxmox VE / Linux VM", "Debian 12 / Ubuntu 22.04 LTS (x86_64)"),
    ("Target Domain / Host", "feedback.admin.local", "Target internal network zone"),
    ("Web Service Port", "HTTP 3075", "Vulnerable Node.js Express backend"),
    ("Response Header", "X-Powered-By: Node.js", "Technology fingerprinting (SCENARIO75{Node.js})"),
    ("Blue Team SSH", "Port 2275", "User: analyst, Password: blue_team_rocks"),
    ("Telemetry Directory", "/opt/admin/logs/", "Houses access.log and error.log"),
    ("Containerization", "Docker & Compose", "Multi-stage isolated deployment")
]
for comp, spec, desc in specs:
    row_cells = table1.add_row().cells
    row_cells[0].text = comp
    row_cells[1].text = spec
    row_cells[2].text = desc

doc.add_heading("3. Red Team Exploitation Walkthrough", level=2)
doc.add_paragraph(
    "Phase 1 (Reconnaissance): The server exposes 'X-Powered-By: Node.js' and a comment referencing /robots.txt. "
    "robots.txt disallows /api/verify-mfa and /dashboard. Pre-authentication session cookie 'pre_mfa_session' "
    "is issued with value 'pending_mfa_verification' and HttpOnly=False.\n\n"
    "Phase 2 (Defense Evasion): Submissions exclusively use POST on /api/feedback. Standard <script> tags are blocked "
    "(403 Forbidden). Attackers bypass the WAF using <svg onload=...> and obfuscate cookie access with "
    "window['docu'+'ment']['coo'+'kie'], exfiltrating the token via fetch().\n\n"
    "Phase 3 (Initial Access): Replaying the stolen admin cookie (adm_sess prefix) allows bypassing /api/verify-mfa "
    "completely. Visiting /dashboard reflects the payload in container class 'xss-payload' and unlocks final flag "
    "SCENARIO75{RED_C00k13_MFA_Byp4ss_0wn3d}."
)

doc.add_heading("4. Blue Team Telemetry & Log Forensics Walkthrough", level=2)
doc.add_paragraph(
    "Phase 1 (Log Forensics): SSH access on port 2275 allows inspecting /opt/admin/logs. Access logs identify attacker "
    "IP 10.10.14.50 (User-Agent: Mozilla/5.0) accessing /dashboard with status 200 at 18:51:55, with Base64 payload in "
    "X-Forwarded-For header.\n\n"
    "Phase 2 (Threat Hunting): Baseline traffic is identified from 192.168.1.100. Attacker subnet is 10.10.14.0/24. "
    "error.log records the first WAF block for <script> at 18:50:15. Attacker never accessed /api/verify-mfa (No).\n\n"
    "Phase 3 (Incident Response): Header encoding is Base64 (length: 44). Cookie reuse is flagged with CRITICAL severity "
    "at 18:53:10 with message 'Authentication bypass anomaly'. Decoding Base64 yields flag: SCENARIO75{BLUE_L0G_HUnt3r_M4st3r}."
)

doc.add_heading("5. Master CTF Flag Matrix", level=2)
table2 = doc.add_table(rows=1, cols=4)
table2.style = 'Table Grid'
h2 = table2.rows[0].cells
h2[0].text = '#'
h2[1].text = 'Domain'
h2[2].text = 'Objective / Parameter'
h2[3].text = 'Exact Flag Value'

flags_data = [
    ("1", "Red", "Backend Header", "SCENARIO75{Node.js}"),
    ("2", "Red", "Hidden MFA Path", "SCENARIO75{/api/verify-mfa}"),
    ("3", "Red", "Admin Dashboard Path", "SCENARIO75{/dashboard}"),
    ("4", "Red", "Source Comment Clue", "SCENARIO75{robots.txt}"),
    ("5", "Red", "Pre-MFA Cookie Name", "SCENARIO75{pre_mfa_session}"),
    ("6", "Red", "Pre-MFA Cookie Value", "SCENARIO75{pending_mfa_verification}"),
    ("7", "Red", "Feedback Method", "SCENARIO75{POST}"),
    ("8", "Red", "WAF Block Status", "SCENARIO75{403}"),
    ("9", "Red", "WAF Bypass Vector", "SCENARIO75{<svg>}"),
    ("10", "Red", "Bracket Obfuscation", "SCENARIO75{window['docu'+'ment']['coo'+'kie']}"),
    ("11", "Red", "Cookie HttpOnly", "SCENARIO75{False}"),
    ("12", "Red", "Exfiltration API", "SCENARIO75{fetch}"),
    ("13", "Red", "Session Prefix", "SCENARIO75{adm_sess}"),
    ("14", "Red", "XSS Container Class", "SCENARIO75{xss-payload}"),
    ("15", "Red", "FINAL RED FLAG", "SCENARIO75{RED_C00k13_MFA_Byp4ss_0wn3d}"),
    ("16", "Blue", "Log Directory", "SCENARIO75{/opt/admin/logs}"),
    ("17", "Blue", "Error Log Path", "SCENARIO75{/opt/admin/logs/error.log}"),
    ("18", "Blue", "Attacker IP", "SCENARIO75{10.10.14.50}"),
    ("19", "Blue", "Attacker User-Agent", "SCENARIO75{Mozilla/5.0}"),
    ("20", "Blue", "Dashboard Status Code", "SCENARIO75{200}"),
    ("21", "Blue", "Dashboard Timestamp", "SCENARIO75{18:51:55}"),
    ("22", "Blue", "Baseline Traffic IP", "SCENARIO75{192.168.1.100}"),
    ("23", "Blue", "Attacker Subnet", "SCENARIO75{10.10.14.0/24}"),
    ("24", "Blue", "WAF Blocked Tag", "SCENARIO75{<script>}"),
    ("25", "Blue", "WAF Block Timestamp", "SCENARIO75{18:50:15}"),
    ("26", "Blue", "Attacker Hit MFA", "SCENARIO75{No}"),
    ("27", "Blue", "Encoding Scheme", "SCENARIO75{Base64}"),
    ("28", "Blue", "Encoded Length", "SCENARIO75{44}"),
    ("29", "Blue", "Severity Marker", "SCENARIO75{CRITICAL}"),
    ("30", "Blue", "Anomaly Timestamp", "SCENARIO75{18:53:10}"),
    ("31", "Blue", "Anomaly String", "SCENARIO75{Authentication bypass anomaly}"),
    ("32", "Blue", "FINAL BLUE FLAG", "SCENARIO75{BLUE_L0G_HUnt3r_M4st3r}")
]

for num, dom, obj, flg in flags_data:
    r = table2.add_row().cells
    r[0].text = num
    r[1].text = dom
    r[2].text = obj
    r[3].text = flg

doc.save(DOCX_OUT)
print(f"[✔] DOCX generated successfully: {DOCX_OUT}")
