<div align="center">
  <h1>🛡️ SENTINEL-SCAN</h1>
  <p><strong>Automated Attack Surface Management & Vulnerability Discovery Platform</strong></p>
  <br />
</div>

## 📖 Overview

**Sentinel-Scan** is a production-grade, full-stack cybersecurity platform designed to automate attack surface reconnaissance and vulnerability probing. Built on an "Assume Breach" and "Fail-Closed" philosophy following OWASP 2025 guidelines, Sentinel-Scan is engineered for high-performance execution.

Transitioned from a simple CLI tool, it now utilizes an asynchronous Python backend and a stunning, immersive 3D dashboard.

---

## ✨ Key Features

- **⚡ High-Speed Reconnaissance**: Implements a Producer-Consumer pipeline using Python's `asyncio.Queue` to achieve lightning-fast subdomain enumeration (via `crt.sh`).
- **🎯 Targeted Vulnerability Probing**: Asynchronous liveness checks and module-based scanning for:
  - Secret Leakage (`.env`, `.git/config` exposure)
  - Subdomain Takeover (Dangling CNAME records)
  - Missing Security Headers (CSP, X-Frame-Options)
- **🗄️ Smart State Management**: Local SQLite tracking prevents alert fatigue by managing `first_seen` and `last_seen` timestamps, ensuring duplicate alerts are never sent.
- **🌌 Immersive 3D Dashboard**: A visually striking "Dark Cybersecurity" UI built with Next.js, Tailwind CSS v4, and React Three Fiber.
- **🔔 Real-time Alerts**: Webhook integration ready for Slack/Discord notifications.

---

## 🏗️ Architecture

```mermaid
graph TD
    A[Next.js 3D UI] -->|HTTP POST /api/scan| B(FastAPI Orchestrator)
    B -->|Task| C{asyncio.Queue}
    C -->|Consume| D[crt.sh Enumerator]
    D -->|Push| E[Liveness Prober]
    E -->|Push| F[Vulnerability Modules]
    F -->|Log| G[(SQLite Database)]
    F -->|Alert| H[Discord/Slack Webhook]
    A -->|HTTP GET /api/results| G
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+

### 1. Clone the Repository
```bash
git clone https://github.com/Swayam-jhaa/SENTINEL-SCAN.git
cd SENTINEL-SCAN
```

### 2. Backend Setup (FastAPI)
```bash
cd backend
python -m venv venv

# Windows (Command Prompt)
venv\Scripts\activate
# Windows (PowerShell)
venv\Scripts\Activate.ps1
# Linux/macOS
source venv/bin/activate

# Install Dependencies (Assuming requirements.txt exists)
pip install -r requirements.txt
# Or manually: pip install fastapi uvicorn httpx aiosqlite typer rich pydantic

# Start the Backend Server
uvicorn main:app --reload
```
*The backend will run on `http://localhost:8000`*

### 3. Frontend Setup (Next.js)
Open a new terminal window:
```bash
cd frontend
npm install
npm run dev
```
*The frontend dashboard will run on `http://localhost:3000`*

---

## ⚙️ Configuration

To enable Discord/Slack notifications, create a `.env` file in the `backend/` directory or export the environment variable:

```bash
export SENTINEL_WEBHOOK_URL="https://discord.com/api/webhooks/your-webhook-url"
```

---

## 🛡️ Security Posture

Sentinel-Scan is built with security-first principles:
- **Fail-Closed Operations**: All probing mechanisms utilize strict `try/except` blocks with granular timeouts.
- **No Alert Fatigue**: Tracks existing assets and vulnerabilities locally to prevent spamming webhooks.

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! 
If you find a bug or have a feature idea, please open an issue.

## 📄 License

This project is licensed under the MIT License.
