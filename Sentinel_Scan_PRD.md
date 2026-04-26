# PRD: Project Sentinel-Scan
**Automated Attack Surface Management & Vulnerability Notifier**

## 1. Executive Summary
**Sentinel-Scan** is a CLI-based Python framework designed for **Attack Surface Management (ASM)**. It automates the discovery of subdomains, probes for live web services, and performs targeted vulnerability checks focusing on misconfigurations and exposed secrets. The goal is to provide a "set-and-forget" security monitoring tool that alerts users via Slack/Discord when new assets or vulnerabilities are detected.

## 2. Problem Statement
Security teams often struggle to keep track of "Shadow IT"—assets deployed by developers without formal security review. Manual recon is time-consuming, and existing heavy enterprise scanners are often too slow for agile environments. There is a need for a lightweight, modular, and fast tool that focuses on **high-impact, low-effort** vulnerabilities.

## 3. Target Audience
* **Security Interns/Junior Analysts:** For automating daily recon tasks.
* **Bug Bounty Hunters:** For monitoring targets for new subdomains.
* **Small Dev Teams:** To ensure they aren't accidentally exposing sensitive files.

## 4. Functional Requirements

### 4.1 Asset Discovery
* **REQ-1:** The system must accept a root domain (e.g., `example.com`) as input.
* **REQ-2:** The system must perform passive subdomain enumeration using APIs (e.g., crt.sh, Subfinder wrappers).
* **REQ-3:** The system must verify host "liveness" via HTTP/HTTPS probing.

### 4.2 Vulnerability Modules (The "Scanners")
* **REQ-4 (Secret Leakage):** Check for common sensitive files: `.env`, `.git/config`, `docker-compose.yml`, `phpinfo()`.
* **REQ-5 (Subdomain Takeover):** Identify "fingerprints" of dangling CNAME records.
* **REQ-6 (Security Headers):** Audit for missing `Content-Security-Policy` and `X-Frame-Options`.

### 4.3 Data Management & Alerting
* **REQ-7:** Use a local database (SQLite) to store discovered assets to prevent duplicate alerts.
* **REQ-8:** Integration with Webhooks (Discord/Slack) to push real-time notifications.
* **REQ-9:** A formatted CLI dashboard using `rich` for real-time progress.

## 5. Technical Specifications

| Component | Specification |
| :--- | :--- |
| **Language** | Python 3.10+ |
| **Networking** | `httpx` (Asynchronous HTTP) |
| **Concurrency** | `asyncio` |
| **Storage** | `SQLite3` |
| **CLI Library** | `Typer` and `Rich` |

## 6. User Interface (CLI) Design
The tool supports a simple command structure:
* `python sentinel.py scan --domain example.com`
* `python sentinel.py list --vulnerable`
* `python sentinel.py config --webhook <url>`

## 7. Success Metrics (KPIs)
* **Speed:** Scan 100 subdomains for "Secret Leakage" in under 60 seconds.
* **Accuracy:** Zero false positives on `.env` file detection.
* **Usability:** New users can run a full scan with a single command.

## 8. Future Roadmap (v2.0)
* **Port Scanning:** Integration with Nmap/Masscan.
* **Screenshotting:** Capture images of new web pages using Playwright.
* **CI/CD:** GitHub Actions integration for scheduled monitoring.
