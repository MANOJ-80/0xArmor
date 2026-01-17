# 0xArmor 🛡️

### Next-Gen Security Hardening & Compliance Platform

![License](https://img.shields.io/badge/license-MIT-blue.svg) ![Python](https://img.shields.io/badge/Backend-FastAPI-green) ![React](https://img.shields.io/badge/Frontend-React-blue) ![Docker](https://img.shields.io/badge/Deployment-Docker-blue)

**0xArmor** is an automated security platform designed to harden Linux infrastructure, detect configuration drift, and ensure continuous compliance with security policies. It replaces manual scripts with a centralized, agent-based architecture offering real-time visibility.

![Dashboard Preview](assets/dashboard.png)

---

## 🚀 Key Features

### 🔒 Automated Hardening

Apply industry-standard security policies (SSH, Firewall, Kernel Sysctl) with a single click. No more maintaining fragile bash scripts across 100 servers.

### 🕵️ Real-Time Drift Detection

The **Agent** continuously monitors the system state (every 60s). If a config changes (e.g., someone creates a backdoor user or opens a port), 0xArmor detects it and flags the node as **Non-Compliant**.

### 🧩 Policy Locking & Management

Once a system is verified as compliant, specific policies are **Locked** 🛡️ to prevent accidental re-execution. The UI clearly visualizes "Active & Verified" protections.

### 🔌 Scalable Agent Architecture

Built on a robust **Pull-Based Model**:

- Agents are lightweight (Python + Standard Lib).
- Agents initiate all connections (Firewall friendly).
- Supports Multi-Node management out of the box.

---

## 🛠️ Tech Stack

| Component    | Technology          | Description                                  |
| ------------ | ------------------- | -------------------------------------------- |
| **Frontend** | React + Vite        | Fast, responsive dashboard with TailwindCSS  |
| **Backend**  | FastAPI (Python)    | High-performance Async API & Orchestrator    |
| **Agent**    | Python 3.11         | Self-contained, zero-dependency deployment   |
| **Database** | SQLite + SQLAlchemy | Reliable persistence for logs and node state |
| **Infra**    | Docker Compose      | One-command deployment for the entire stack  |

---

## 🏗️ System Architecture

```mermaid
sequenceDiagram
    participant User as Admin
    participant Frontend as Dashboard
    participant Backend as API Server
    participant Agent as Node Agent
    participant System as Linux OS

    Note over Agent, Backend: Heartbeat Loop (10s)
    Agent->>Backend: Poll for Tasks
    Backend-->>Agent: { "command": "harden_ssh" }

    Note over Agent, System: Execution Phase
    Agent->>System: Apply ssh.sh
    System-->>Agent: "Success"

    Note over Agent, Backend: Reporting Phase
    Agent->>Backend: Report Execution Log (Persistent)
    Backend->>Frontend: Update Activity Log

    Note over Agent, System: Validation Phase (60s)
    Agent->>System: Run check_ssh.sh
    System-->>Agent: "Compliant"
    Agent->>Backend: Update Compliance Score
    Backend->>Frontend: Turn Button Green ✅
```

---

## ⚡ Quick Start

### Prerequisites

- Docker & Docker Compose

### Installation

1. **Clone the Repository**

   ```bash
   git clone https://github.com/MANOJ-80/0xArmor.git
   cd 0xArmor
   ```

2. **Start the Platform**

   ```bash
   docker compose up --build -d
   ```

3. **Access the Dashboard**
   - Frontend: [http://localhost:5173](http://localhost:5173)
   - Backend API: [http://localhost:8000/docs](http://localhost:8000/docs)

4. **Add a Second Node (Optional)**
   To test multi-node capabilities:

   ````bash
   ```bash
   docker compose up -d agent-2
   ````

5. **Production Setup (Adding Remote Nodes)**
   To connect a real remote server to your 0xArmor backend:

   ```bash
   # Run this on your target Ubuntu server
   curl -sL https://raw.githubusercontent.com/MANOJ-80/0xArmor/main/agent/install.sh | sudo bash -s -- "http://YOUR_BACKEND_IP:8000"
   ```

   _(Replace `YOUR_BACKEND_IP` with the public IP/Domain of your backend server)_

---

## 🗺️ Roadmap

- [x] **Core Agent & API**
- [x] **Basic Hardening Library (SSH, UFW, Sysctl)**
- [x] **Drift Detection & Compliance UI**
- [x] **Persistent Logging**
- [ ] **User Authentication (JWT)**
- [ ] **AI Security Assistant (RAG)**
- [ ] **Windows Support (PowerShell)**

---

## 📝 License

Distributed under the MIT License. See `LICENSE` for more information.
