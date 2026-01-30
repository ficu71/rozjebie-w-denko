# Jebie_w_denko - Red Team Framework

> **⚠️ CRITICAL WARNING**: This is a penetration testing framework containing tools for authorized security testing ONLY. Unauthorized use is illegal and unethical. All operations require explicit written permission from the target system owner.

## Project Overview

Jebie_w_denko is a comprehensive, modular Red Team penetration testing framework written in Python. It provides a full suite of tools for authorized security assessments including network scanning, vulnerability exploitation, data extraction, and command & control operations.

**Author**: f1cu (Independent Red Team Consultant)  
**Classification**: Professional Use Only  
**Python Version**: 3.14+  
**Architecture**: Async/await-based modular framework

## Directory Structure

```
Jebie_w_denko/
├── redteam_framework/          # Main modular framework (308KB)
│   ├── main.py                 # Entry point & CLI
│   ├── core/                   # Core infrastructure
│   │   ├── config.py           # DEFAULT_CONFIG, DEFAULT_CREDENTIALS
│   │   ├── logger.py           # Logging setup
│   │   └── secrets.py          # Encryption key management
│   ├── modules/                # Attack & operation modules (357KB)
│   │   ├── scanning.py         # Network discovery & port scanning
│   │   ├── exploitation.py     # Exploit engine (SSH, FTP, Telnet, SQLi)
│   │   ├── c2.py               # Command & Control server
│   │   ├── data_extraction.py  # Sensitive data extraction
│   │   ├── exfiltration.py     # Data exfiltration channels
│   │   ├── stealth.py          # Evasion techniques
│   │   ├── ml_stealth.py       # ML-based behavioral adaptation
│   │   ├── attacks.py          # MITM, ARP poisoning, packet sniffing
│   │   ├── passive_recon.py    # Passive reconnaissance
│   │   ├── privilege_escalation.py  # Linux/Windows privesc
│   │   ├── post_exploitation.py
│   │   ├── mobile_iot.py       # Mobile/IoT support
│   │   ├── social_engineering.py
│   │   ├── cloud.py            # Cloud provider attacks
│   │   ├── webapps.py          # Web application testing
│   │   └── wireless.py         # Wireless attacks
│   ├── reporting/              # Report generation
│   │   └── generator.py        # JSON/Markdown/HTML reports
│   ├── gui/                    # Web GUI components
│   │   └── server.py           # Flask-based web interface
│   └── logs/                   # Operation logs
│
├── tests/                      # Test suite (pytest)
│   ├── test_c2.py              # C2 module tests
│   ├── test_exploitation.py    # Exploitation tests
│   ├── test_scanning.py        # Scanner tests
│   └── test_integration_new.py # Integration tests
│
├── f1.py                       # Monolithic framework (69KB) - legacy
├── c2_server.py                # Standalone C2 server (9KB)
├── data_extraction.py          # Standalone data extraction (8KB)
├── data_categorization_exfiltration.py  # Data processing (9KB)
├── exploitation_engine.py      # Standalone exploitation (8KB)
├── ml_adaptation.py            # Standalone ML module (12KB)
├── mobile_iot_support.py       # Mobile/IoT module (8KB)
├── privilege_escalation_persistence.py  # Privesc module (14KB)
├── stealth_techniques.py       # Standalone stealth (7KB)
│
├── requirements.txt            # Python dependencies
├── secrets.json                # Auto-generated encryption keys
├── wordlists/                  # Credential wordlists
├── logs/                       # Framework logs
├── reports/                    # Generated reports
└── models/                     # ML model storage
```

## Technology Stack

### Core Dependencies
| Package | Version | Purpose |
|---------|---------|---------|
| python | 3.14+ | Runtime |
| aiohttp | >=3.8.0 | Async HTTP client/server |
| scapy | >=2.5.0 | Network packet manipulation |
| paramiko | >=3.0.0 | SSH client/server |
| cryptography | >=41.0.0 | Encryption (Fernet) |
| pyyaml | >=6.0 | Configuration files |
| netifaces | >=0.11.0 | Network interface info |
| psutil | >=5.9.0 | System/process utilities |
| mysql-connector-python | >=8.0.0 | Database connections |
| requests | >=2.28.0 | HTTP requests |
| websockets | >=11.0 | WebSocket support |
| rich | >=13.0.0 | Terminal formatting |
| numpy | (latest) | ML/data processing |
| scikit-learn | (latest) | ML models (IsolationForest) |

### Optional Dependencies
- `reportlab` - PDF report generation
- `python-nmap` - Nmap integration
- `pymupdf` / `pdfplumber` - PDF processing

## Build and Run Commands

### Environment Setup
```bash
# Create and activate virtual environment (recommended)
cd /Users/f1cu_71/Jebie_w_denko
python3 -m venv .venv
source .venv/bin/activate  # On macOS/Linux

# Install dependencies
pip install -r requirements.txt
```

### Framework Initialization
```bash
# Initialize framework (creates directories, generates encryption keys)
python -m redteam_framework.main --init

# Or run from project root
python redteam_framework/main.py --init
```

### Running the Framework

#### Network Scanning
```bash
# Comprehensive scan on a network range
python redteam_framework/main.py --scan 192.168.1.0/24 --verbose

# With custom stealth level
python redteam_framework/main.py --scan 192.168.1.0/24 --stealth-level high

# With custom config
python redteam_framework/main.py --scan 192.168.1.0/24 --config myconfig.yaml
```

#### C2 Server
```bash
# Start C2 server on default port (8080)
python redteam_framework/main.py --c2-server

# Start on custom port
python redteam_framework/main.py --c2-server --port 9090
```

#### Targeted Attacks
```bash
# ARP poisoning attack
python redteam_framework/main.py --target 192.168.1.100 --attack-type arp_poisoning

# Credential harvesting
python redteam_framework/main.py --target 192.168.1.100 --attack-type credential_harvest
```

#### Passive Reconnaissance Only
```bash
python redteam_framework/main.py --scan 192.168.1.0/24 --passive-only
```

### Testing

```bash
# Run all tests
pytest tests/

# Run specific test module
pytest tests/test_c2.py -v
pytest tests/test_scanning.py -v
pytest tests/test_exploitation.py -v

# Run with coverage
pytest tests/ --cov=redteam_framework --cov-report=html
```

## Configuration

### Default Configuration (`redteam_framework/core/config.py`)

```python
DEFAULT_CONFIG = {
    'general': {
        'verbose': True,
        'log_level': "INFO",
        'output_dir': "./reports",
        'temp_dir': "/tmp",
        'max_concurrent_scans': 10,
        'request_delay': 0.5,
        'timeout': 10,
        'allowed_network_range': "127.0.0.1/32"  # Safety: restricted by default
    },
    'stealth': {
        'level': "high",  # 'low', 'medium', 'high'
        'use_proxy': False,
        'proxy_url': "socks5://127.0.0.1:9050",
        'mimic_user_agent': True,
        'random_delay_range': [0.2, 1.0],
        'rotate_ip_on_new_scan': False,
        'interface': "wlan0"
    },
    'exfiltration': {
        'c2_url': "http://127.0.0.1:8080/exfiltrate",
        'method': "https",  # 'https', 'dns', 'icmp', 'email'
    },
    'ml': {
        'window_size': 100,
        'model_path': "./models/behavior_model.pkl",
        'learning_rate': 0.1,
        'stealth_threshold': 0.8,
    },
    'brute_force': {
        'wordlist': "./wordlists/common_creds.txt",
        'max_concurrent': 10,
        'delay_between_attempts': 1.0,
        'max_attempts_per_service': 50
    },
    'c2_server': {
        'host': "0.0.0.0",
        'port': 8080,
    },
    'scanning': {
        'nmap_args': "-sn --host-timeout 300s",
        'ping_sweep': True,
        'arp_scan': True,
        'port_scan_range': "1-1024,8080,8443,3389,5900"
    },
    'reporting': {
        'generate_json': True,
        'generate_pdf': False,
        'include_sensitive_data': False,
        'report_filename_prefix': "pentest_report"
    }
}
```

### Custom Configuration File (YAML)

Create a `config.yaml`:
```yaml
general:
  log_level: DEBUG
  allowed_network_range: "10.0.0.0/8"
  
stealth:
  level: high
  use_proxy: true
  proxy_url: "socks5://127.0.0.1:9050"

brute_force:
  wordlist: "./wordlists/custom_creds.txt"
  max_attempts_per_service: 100

reporting:
  generate_pdf: true
  include_sensitive_data: true
```

## Code Organization

### Module Architecture

The framework follows a modular architecture with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────┐
│                    RedTeamFramework                         │
│                     (main.py - Orchestrator)                │
└──────────────────┬──────────────────────────────────────────┘
                   │
    ┌──────────────┼──────────────┬──────────────┬──────────────┐
    │              │              │              │              │
┌───▼───┐    ┌────▼────┐   ┌────▼────┐   ┌────▼────┐   ┌────▼────┐
│ Core  │    │Modules  │   │Reporting│   │   GUI   │   │  Tests  │
├───────┤    ├─────────┤   ├─────────┤   ├─────────┤   ├─────────┤
│config │    │scanning │   │generator│   │ server  │   │ pytest  │
│logger │    │exploit  │   └─────────┘   └─────────┘   └─────────┘
│secrets│    │c2       │
└───────┘    │exfil    │
             │stealth  │
             │ml_stealth
             │attacks  │
             │privesc  │
             └─────────┘
```

### Key Classes

| Class | Module | Purpose |
|-------|--------|---------|
| `RedTeamFramework` | `main.py` | Main orchestrator class |
| `NetworkScanner` | `modules/scanning.py` | Network discovery & port scanning |
| `ExploitationEngine` | `modules/exploitation.py` | Vulnerability exploitation |
| `C2Server` | `modules/c2.py` | Command & Control server |
| `DataExtractor` | `modules/data_extraction.py` | SSH-based data extraction |
| `DataExfiltrator` | `modules/exfiltration.py` | Data exfiltration channels |
| `StealthTechniques` | `modules/stealth.py` | Evasion & mimicry |
| `MLAdaptationFramework` | `modules/ml_stealth.py` | ML-based adaptation |
| `ReportGenerator` | `reporting/generator.py` | Report generation |
| `SecretsHandler` | `core/secrets.py` | Encryption key management |

## Testing Strategy

### Test Structure
- **Unit Tests**: Individual module testing with mocked dependencies
- **Integration Tests**: Cross-module workflow testing
- **Mocking**: Heavy use of `unittest.mock` for external dependencies (SSH, HTTP, etc.)

### Running Tests
```bash
# All tests
pytest

# With verbose output
pytest -v

# Specific test
pytest tests/test_c2.py::test_agent_builder -v

# Marked as async (requires pytest-asyncio)
pytest tests/test_scanning.py -v
```

### Test Markers
Tests use `@pytest.mark.asyncio` for async test functions.

## Security Considerations

### Encryption Keys
- Keys are auto-generated on first run and stored in `secrets.json`
- File permissions are restricted to `0o600` (owner read/write only)
- Two key types: `c2_encryption_key` and `exfiltration_encryption_key`
- Uses Fernet symmetric encryption from `cryptography` library

### Network Safety
- Default `allowed_network_range` is `127.0.0.1/32` (localhost only)
- Users must explicitly configure this to scan other networks
- Framework prompts for authorization confirmation before execution

### Legal Compliance
- Framework displays prominent warning on startup
- Requires explicit "yes" confirmation to proceed
- All activities are logged with timestamps
- Reports can be generated for audit trails

## Development Guidelines

### Code Style
- **Docstrings**: All classes and public methods have docstrings
- **Type Hints**: Used throughout (`typing` module)
- **Async/Await**: All I/O operations use async/await pattern
- **Logging**: Use the framework logger from `core.logger`
- **Configuration**: Use `DEFAULT_CONFIG` as base, override as needed

### Adding New Modules
1. Create module in `redteam_framework/modules/`
2. Import in `redteam_framework/main.py`
3. Initialize in `RedTeamFramework.__init__()`
4. Add tests in `tests/`
5. Update this AGENTS.md

### Logging
```python
from redteam_framework.core.logger import logger

logger.info("Informational message")
logger.warning("Warning message")
logger.error("Error message")
logger.debug("Debug message")  # Only shown with --verbose
```

### Error Handling
- Use try/except blocks for all external operations (SSH, HTTP, etc.)
- Log errors with `logger.error()`
- Return empty results or False on failure, don't crash the framework

## Report Generation

The framework generates reports in multiple formats:

### JSON Report
- Full structured data
- Machine-parseable
- Located in `./reports/`

### Markdown Report
- Human-readable executive summary
- Risk assessment
- Recommendations

### HTML Report
- Modern web-based report
- Visual styling
- Professional presentation

## CLI Reference

```
usage: main.py [-h] [--scan SCAN] [--target TARGET] [--attack-type ATTACK_TYPE]
               [--config CONFIG] [--c2-server] [--verbose]
               [--stealth-level {low,medium,high}] [--port PORT]
               [--passive-only] [--init]

Comprehensive Red Team Penetration Testing Framework

options:
  -h, --help            show this help message and exit
  --scan SCAN, -s SCAN  Target network range (e.g., 192.168.1.0/24)
  --target TARGET, -t TARGET
                        Target IP for targeted attack
  --attack-type ATTACK_TYPE, -a ATTACK_TYPE
                        Type of targeted attack (arp_poisoning, credential_harvest)
  --config CONFIG, -c CONFIG
                        Path to config file
  --c2-server           Start C2 server instead of scan
  --verbose, -v         Enable verbose logging
  --stealth-level {low,medium,high}
                        Stealth level
  --port PORT           Port for C2 server
  --passive-only        Run only passive reconnaissance
  --init                Initialize framework (create dirs, generate keys)
```

## Troubleshooting

### Common Issues

**ImportError for redteam_framework modules**
```bash
# Ensure you're running from project root
export PYTHONPATH="/Users/f1cu_71/Jebie_w_denko:$PYTHONPATH"
```

**Permission denied on secrets.json**
```bash
chmod 600 secrets.json
```

**Scapy requires root privileges**
```bash
# Network scanning requires root/admin privileges
sudo python redteam_framework/main.py --scan 192.168.1.0/24
```

---

*Last updated: 2026-01-28*
