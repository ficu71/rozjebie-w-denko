# Red Team Framework (RTF)

![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.9+-yellow.svg)
![License](https://img.shields.io/badge/license-Pro-red.svg)

**Professional A-Tier Red Team Operations Framework** designed for advanced adversaries and security professionals.

## 🚀 Features

### Core Capabilities

- **A-Tier Network Scanner**: Multi-method discovery (ARP, ICMP, TCP/UDP), OS fingerprinting, service detection, CVE integration.
- **Exploitation Engine**: Plugin-based system with 20+ modules (SQLi, LFI, RCE, Brute-force).
- **C2 Information**: Multi-protocol Command & Control (HTTP/S, WebSocket) with encrypted communications and agent builder.

### Advanced Modules

- **Attack Suite**: MITM (ARP/DNS spoofing), WiFi attacks (Evil Twin, PMKID), Credential Sniffing.
- **Stealth Framework**: ML-driven behavioral analysis, VM/Sandbox evasion, Timing attacks, LOLBins.
- **Cloud Security**: AWS S3 / Azure Blob / GCP Bucket enumeration and misconfiguration scanning.
- **Web Application Testing**: OWASP Top 10 scanner, CMS detection, API security testing.
- **Social Engineering**: Phishing campaigns, USB payloads, Clone site generator.

### 🖥️ Modern GUI

- **Dashboard**: Real-time operational statistics and activity logs.
- **Interactive Scanning**: Visual network topology and vulnerability mapping.
- **C2 Panel**: Drag-and-drop agent management and tasking.
- **Dark Mode**: Cyber-aesthetic interface built with TailwindCSS.

## 📦 Installation

```bash
# Clone the repository
git clone https://github.com/ficu71/rozjebie-w-denko.git
cd rozjebie-w-denko

# Install dependencies
pip install -r requirements.txt
```

## 🛠️ Usage

### Command Line Interface

```bash
# Set python path
export PYTHONPATH=$PYTHONPATH:$(pwd)

# Run main framework
python redteam_framework/main.py --help
```

### Web GUI

```bash
# Start the GUI server
python redteam_framework/gui/server.py --port 5000
```

Then navigate to `http://localhost:5000` in your browser.

## 📚 Modules

### Scanning

```python
from redteam_framework.modules.scanning import NetworkScanner
scanner = NetworkScanner()
results = await scanner.scan_ports("192.168.1.10")
```

### Exploitation

```python
from redteam_framework.modules.exploitation import ExploitationEngine
engine = ExploitationEngine()
engine.exploit_host("192.168.1.10", [80, 443])
```

### Stealth

```python
from redteam_framework.modules.ml_stealth import AdaptiveStealth
stealth = AdaptiveStealth()
stealth.initialize()
# Operations will automatically adapt to environment
```

## ⚠️ Disclaimer

This tool is for educational purposes and professional security assessments only. The authors are not responsible for any misuse.
