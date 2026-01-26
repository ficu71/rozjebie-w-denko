import pytest
import asyncio
from unittest.mock import MagicMock, patch
from redteam_framework.modules.scanning import NetworkScanner, ScanConfig, ScanType

@pytest.mark.asyncio
async def test_scanner_init():
    scanner = NetworkScanner()
    assert scanner.config.scan_type == ScanType.NORMAL
    assert len(scanner.config.discovery_methods) > 0

@pytest.mark.asyncio
async def test_scan_config():
    config = ScanConfig(scan_type=ScanType.STEALTH)
    assert config.scan_type == ScanType.STEALTH
    
    scanner = NetworkScanner(config=config)
    assert scanner.config.timeout == 4.0  # Stealth timeout
    assert scanner.config.max_concurrent == 10

@pytest.mark.asyncio
async def test_os_fingerprinting():
    from redteam_framework.modules.scanning import OSFingerprinter
    
    os_guess, confidence = OSFingerprinter.fingerprint_from_ttl(64, 5840)
    assert os_guess == 'Linux'
    assert confidence == 0.9
    
    os_guess, confidence = OSFingerprinter.fingerprint_from_ttl(128, 65535)
    assert os_guess == 'Windows'
    assert confidence == 0.9

@pytest.mark.asyncio
async def test_service_fingerprinting():
    from redteam_framework.modules.scanning import ServiceFingerprinter
    
    # Test SSH banner
    svc, ver = ServiceFingerprinter._identify_service(b"SSH-2.0-OpenSSH_8.2p1")
    assert svc == "SSH"
    assert "OpenSSH" in ver
    
    # Test HTTP banner
    svc, ver = ServiceFingerprinter._identify_service(b"HTTP/1.1 200 OK")
    assert svc == "HTTP"

@pytest.mark.asyncio
async def test_cve_lookup():
    from redteam_framework.modules.scanning import CVEDatabase
    
    vulns = CVEDatabase.check_service("Apache", "2.4.49")
    assert len(vulns) > 0
    assert any("CVE-2021-41773" in v['cve'] for v in vulns)
