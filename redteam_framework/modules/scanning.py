#!/usr/bin/env python3
"""
A-TIER NETWORK SCANNER MODULE
Comprehensive network discovery and vulnerability assessment.

Features:
- Multi-method discovery (ARP, ICMP, TCP SYN, UDP, mDNS, SSDP)
- Adaptive port scanning with evasion techniques
- Service fingerprinting with banner grabbing
- OS detection via TTL/Window size analysis
- CVE database integration (offline + NVD API)
- Concurrent async scanning for performance

Author: Red Team Framework
Classification: Professional Use Only
"""

import asyncio
import socket
import ipaddress
import subprocess
import re
import os
import struct
import time
import json
import hashlib
from typing import Dict, List, Any, Optional, Tuple, Set
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import threading

from redteam_framework.core.logger import logger
from redteam_framework.core.config import DEFAULT_CREDENTIALS

# Optional imports with graceful fallback
try:
    import scapy.all as scapy
    scapy.conf.verb = 0  # Silence scapy
    SCAPY_AVAILABLE = True
except ImportError:
    SCAPY_AVAILABLE = False

try:
    import paramiko
    PARAMIKO_AVAILABLE = True
except ImportError:
    PARAMIKO_AVAILABLE = False

try:
    import aiohttp
    AIOHTTP_AVAILABLE = True
except ImportError:
    AIOHTTP_AVAILABLE = False

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False


class ScanType(Enum):
    """Scan type enumeration."""
    STEALTH = "stealth"
    NORMAL = "normal"
    AGGRESSIVE = "aggressive"
    PARANOID = "paranoid"


@dataclass
class ScanConfig:
    """Configuration for scanning operations."""
    scan_type: ScanType = ScanType.NORMAL
    timeout: float = 2.0
    max_concurrent: int = 100
    port_delay_ms: int = 10
    discovery_methods: List[str] = field(default_factory=lambda: ['arp', 'icmp', 'tcp_syn'])
    custom_ports: Optional[List[int]] = None
    os_detection: bool = True
    service_detection: bool = True
    vuln_scan: bool = True
    cve_lookup: bool = True


@dataclass
class HostInfo:
    """Comprehensive host information."""
    ip: str
    mac: Optional[str] = None
    hostname: Optional[str] = None
    vendor: Optional[str] = None
    os_guess: Optional[str] = None
    os_confidence: float = 0.0
    ttl: Optional[int] = None
    open_ports: List[int] = field(default_factory=list)
    services: Dict[int, Dict] = field(default_factory=dict)
    vulnerabilities: List[Dict] = field(default_factory=list)
    discovery_method: str = "unknown"
    first_seen: float = field(default_factory=time.time)
    last_seen: float = field(default_factory=time.time)
    
    def to_dict(self) -> Dict:
        return {
            'ip': self.ip,
            'mac': self.mac,
            'hostname': self.hostname,
            'vendor': self.vendor,
            'os_guess': self.os_guess,
            'os_confidence': self.os_confidence,
            'ttl': self.ttl,
            'open_ports': self.open_ports,
            'services': self.services,
            'vulnerabilities': self.vulnerabilities,
            'discovery_method': self.discovery_method,
            'first_seen': self.first_seen,
            'last_seen': self.last_seen
        }


class OSFingerprinter:
    """OS detection via network characteristics."""
    
    # TTL-based OS detection
    TTL_SIGNATURES = {
        (64, 5840): ('Linux', 0.9),
        (64, 65535): ('Linux/FreeBSD', 0.8),
        (64, 5720): ('Android', 0.85),
        (128, 65535): ('Windows', 0.9),
        (128, 8192): ('Windows XP/2000', 0.85),
        (255, 65535): ('Cisco/Network Device', 0.8),
        (255, 4128): ('Cisco IOS', 0.85),
    }
    
    # TCP option signatures
    TCP_OPTION_SIGNATURES = {
        'MSS,NOP,WS,NOP,NOP,TS,NOP,NOP,SACK': ('Linux 2.6+', 0.9),
        'MSS,NOP,NOP,SACK,NOP,WS': ('Windows Vista+', 0.85),
        'MSS,NOP,WS,SACK,TS': ('BSD/macOS', 0.8),
    }
    
    @classmethod
    def fingerprint_from_ttl(cls, ttl: int, window_size: int = 0) -> Tuple[str, float]:
        """Determine OS from TTL and window size."""
        # Normalize TTL to initial value
        if ttl <= 64:
            initial_ttl = 64
        elif ttl <= 128:
            initial_ttl = 128
        else:
            initial_ttl = 255
        
        key = (initial_ttl, window_size)
        if key in cls.TTL_SIGNATURES:
            return cls.TTL_SIGNATURES[key]
        
        # Fallback based on TTL alone
        if initial_ttl == 64:
            return ('Linux/Unix', 0.6)
        elif initial_ttl == 128:
            return ('Windows', 0.6)
        elif initial_ttl == 255:
            return ('Network Device', 0.5)
        
        return ('Unknown', 0.0)


class ServiceFingerprinter:
    """Service identification via banner grabbing and protocol analysis."""
    
    # Common service signatures
    SIGNATURES = {
        'SSH-': ('SSH', lambda b: b.split(b'-')[1].decode() if b'-' in b else 'Unknown'),
        'HTTP/': ('HTTP', lambda b: 'HTTP Server'),
        '220 ': ('FTP/SMTP', lambda b: 'FTP' if b'ftp' in b.lower() else 'SMTP'),
        'MySQL': ('MySQL', lambda b: b.decode()[:50]),
        '+OK': ('POP3', lambda b: 'POP3 Server'),
        '* OK': ('IMAP', lambda b: 'IMAP Server'),
        'RFB ': ('VNC', lambda b: f"VNC {b[4:7].decode()}"),
        'redis_version': ('Redis', lambda b: 'Redis Server'),
        'MongoDB': ('MongoDB', lambda b: 'MongoDB'),
    }
    
    # Protocol probes for services that don't send banners
    PROBES = {
        'http': b'GET / HTTP/1.1\r\nHost: localhost\r\n\r\n',
        'https': b'',  # SSL handshake handled separately
        'redis': b'*1\r\n$4\r\nPING\r\n',
        'mysql': b'',  # MySQL sends banner automatically
        'smtp': b'EHLO test\r\n',
        'ftp': b'',
    }
    
    @classmethod
    async def grab_banner(cls, ip: str, port: int, timeout: float = 3.0) -> Dict:
        """Grab service banner from port."""
        result = {
            'port': port,
            'service': 'unknown',
            'version': '',
            'banner': '',
            'ssl': False
        }
        
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(ip, port),
                timeout=timeout
            )
            
            # Try to read initial banner
            try:
                banner = await asyncio.wait_for(reader.read(1024), timeout=2.0)
            except asyncio.TimeoutError:
                # Service doesn't send banner, send probe
                probe = cls._get_probe_for_port(port)
                if probe:
                    writer.write(probe)
                    await writer.drain()
                    try:
                        banner = await asyncio.wait_for(reader.read(1024), timeout=2.0)
                    except:
                        banner = b''
                else:
                    banner = b''
            
            writer.close()
            await writer.wait_closed()
            
            if banner:
                result['banner'] = banner[:200].decode('utf-8', errors='ignore')
                service_info = cls._identify_service(banner)
                result['service'] = service_info[0]
                result['version'] = service_info[1]
                
        except Exception as e:
            logger.debug(f"Banner grab failed for {ip}:{port}: {e}")
        
        return result
    
    @classmethod
    def _get_probe_for_port(cls, port: int) -> Optional[bytes]:
        """Get appropriate probe for port."""
        port_probes = {
            80: cls.PROBES['http'],
            8080: cls.PROBES['http'],
            6379: cls.PROBES['redis'],
            25: cls.PROBES['smtp'],
        }
        return port_probes.get(port)
    
    @classmethod
    def _identify_service(cls, banner: bytes) -> Tuple[str, str]:
        """Identify service from banner."""
        for sig, (service, version_func) in cls.SIGNATURES.items():
            if sig.encode() in banner:
                try:
                    version = version_func(banner)
                    return (service, version)
                except:
                    return (service, '')
        return ('unknown', '')


class CVEDatabase:
    """CVE vulnerability database integration."""
    
    # Offline CVE signatures for common services (subset for demo)
    KNOWN_VULNS = {
        ('SSH', 'OpenSSH 7.2'): [
            {'cve': 'CVE-2016-6210', 'severity': 'MEDIUM', 'description': 'User enumeration via timing attack'},
        ],
        ('SSH', 'OpenSSH 7.4'): [
            {'cve': 'CVE-2018-15473', 'severity': 'MEDIUM', 'description': 'User enumeration vulnerability'},
        ],
        ('Apache', '2.4.49'): [
            {'cve': 'CVE-2021-41773', 'severity': 'CRITICAL', 'description': 'Path traversal and RCE'},
        ],
        ('Apache', '2.4.50'): [
            {'cve': 'CVE-2021-42013', 'severity': 'CRITICAL', 'description': 'Path traversal bypass'},
        ],
        ('vsftpd', '2.3.4'): [
            {'cve': 'CVE-2011-2523', 'severity': 'CRITICAL', 'description': 'Backdoor command execution'},
        ],
        ('ProFTPd', '1.3.5'): [
            {'cve': 'CVE-2015-3306', 'severity': 'HIGH', 'description': 'mod_copy RCE'},
        ],
        ('SMB', 'Windows'): [
            {'cve': 'CVE-2017-0144', 'severity': 'CRITICAL', 'description': 'EternalBlue - MS17-010'},
        ],
        ('Redis', ''): [
            {'cve': 'CVE-2022-0543', 'severity': 'CRITICAL', 'description': 'Lua sandbox escape RCE'},
        ],
    }
    
    # Vulnerable port patterns
    VULN_PORTS = {
        23: {'severity': 'HIGH', 'reason': 'Telnet - Unencrypted, deprecated'},
        21: {'severity': 'MEDIUM', 'reason': 'FTP - Often misconfigured'},
        445: {'severity': 'HIGH', 'reason': 'SMB - Common attack vector'},
        3389: {'severity': 'MEDIUM', 'reason': 'RDP - BlueKeep potential'},
        6379: {'severity': 'HIGH', 'reason': 'Redis - Often exposed without auth'},
        27017: {'severity': 'HIGH', 'reason': 'MongoDB - Often exposed without auth'},
        9200: {'severity': 'HIGH', 'reason': 'Elasticsearch - Often exposed'},
    }
    
    @classmethod
    def check_service(cls, service: str, version: str) -> List[Dict]:
        """Check for known CVEs for a service version."""
        vulns = []
        key = (service, version)
        if key in cls.KNOWN_VULNS:
            vulns.extend(cls.KNOWN_VULNS[key])
        
        # Partial match
        for (svc, ver), cves in cls.KNOWN_VULNS.items():
            if svc.lower() in service.lower() and (not ver or ver in version):
                for cve in cves:
                    if cve not in vulns:
                        vulns.append(cve)
        
        return vulns
    
    @classmethod
    def check_port(cls, port: int) -> Optional[Dict]:
        """Check if port is inherently risky."""
        return cls.VULN_PORTS.get(port)
    
    @classmethod
    async def lookup_nvd(cls, cve_id: str) -> Optional[Dict]:
        """Look up CVE in NVD (requires internet)."""
        if not REQUESTS_AVAILABLE:
            return None
        try:
            url = f"https://services.nvd.nist.gov/rest/json/cve/1.0/{cve_id}"
            # In production, use aiohttp for async
            # This is simplified for demo
            return None  # Disabled by default to avoid rate limits
        except:
            return None


class NetworkScanner:
    """
    A-Tier Network Scanner with comprehensive discovery and assessment.
    """
    
    # Extended vendor database (OUI prefixes)
    VENDORS = {
        '000C29': 'VMware', '005056': 'VMware', '001C14': 'VMware',
        '0003FF': 'Microsoft', '00155D': 'Microsoft Hyper-V',
        '001A2B': 'Cisco', '000C41': 'Cisco', '001BFC': 'Cisco',
        '0050F2': 'Microsoft', '00155D': 'Microsoft',
        '001A79': 'Netgear', '00146C': 'Netgear',
        '00248C': 'D-Link', '1CAFF7': 'D-Link',
        '001DD8': 'TP-Link', '54C80F': 'TP-Link',
        '00221C': 'Apple', '0017F2': 'Apple', '3C0754': 'Apple',
        'B827EB': 'Raspberry Pi', 'DCA632': 'Raspberry Pi',
        '00E04C': 'Realtek', '525400': 'QEMU/KVM',
        '080027': 'VirtualBox', '0A0027': 'VirtualBox',
    }
    
    # Common ports by category
    PORT_PROFILES = {
        'quick': list(range(1, 100)) + [443, 445, 3389, 8080, 8443],
        'common': list(range(1, 1025)) + [3306, 3389, 5432, 5900, 6379, 8080, 8443, 9200, 27017],
        'full': list(range(1, 65536)),
        'web': [80, 443, 8000, 8080, 8443, 8888, 9000, 9090],
        'database': [1433, 1521, 3306, 5432, 5984, 6379, 9200, 27017, 28017],
        'remote_access': [22, 23, 3389, 5900, 5901, 5902],
    }
    
    def __init__(self, config: Optional[ScanConfig] = None, wordlist_path: Optional[str] = None):
        self.config = config or ScanConfig()
        self.credentials = self._load_credentials(wordlist_path)
        self.discovered_hosts: Dict[str, HostInfo] = {}
        self._scan_semaphore = asyncio.Semaphore(self.config.max_concurrent)
        self._executor = ThreadPoolExecutor(max_workers=20)
        
        # Apply scan type settings
        self._apply_scan_type()
    
    def _apply_scan_type(self):
        """Apply settings based on scan type."""
        if self.config.scan_type == ScanType.STEALTH:
            self.config.timeout = 4.0
            self.config.max_concurrent = 10
            self.config.port_delay_ms = 100
        elif self.config.scan_type == ScanType.AGGRESSIVE:
            self.config.timeout = 1.0
            self.config.max_concurrent = 500
            self.config.port_delay_ms = 0
        elif self.config.scan_type == ScanType.PARANOID:
            self.config.timeout = 10.0
            self.config.max_concurrent = 1
            self.config.port_delay_ms = 1000
    
    def _load_credentials(self, wordlist_path: Optional[str] = None) -> List[Dict[str, str]]:
        """Load credentials from wordlist file."""
        if wordlist_path and os.path.exists(wordlist_path):
            try:
                with open(wordlist_path, 'r') as f:
                    creds = []
                    for line in f:
                        line = line.strip()
                        if ':' in line:
                            user, pwd = line.split(':', 1)
                            creds.append({'username': user, 'password': pwd})
                    return creds
            except Exception as e:
                logger.error(f"Error loading credentials: {e}")
        return DEFAULT_CREDENTIALS
    
    # ==================== DISCOVERY METHODS ====================
    
    async def discover_devices(self, network_range: str) -> List[Dict[str, Any]]:
        """
        Comprehensive device discovery using multiple methods.
        """
        logger.info(f"Starting A-Tier discovery on {network_range} (mode: {self.config.scan_type.value})")
        
        discovery_tasks = []
        
        if 'arp' in self.config.discovery_methods:
            discovery_tasks.append(self._discover_arp(network_range))
        if 'icmp' in self.config.discovery_methods:
            discovery_tasks.append(self._discover_icmp(network_range))
        if 'tcp_syn' in self.config.discovery_methods:
            discovery_tasks.append(self._discover_tcp_syn(network_range))
        if 'udp' in self.config.discovery_methods:
            discovery_tasks.append(self._discover_udp(network_range))
        if 'mdns' in self.config.discovery_methods:
            discovery_tasks.append(self._discover_mdns())
        if 'ssdp' in self.config.discovery_methods:
            discovery_tasks.append(self._discover_ssdp())
        if 'netbios' in self.config.discovery_methods:
            discovery_tasks.append(self._discover_netbios(network_range))
        
        # Run all discovery methods concurrently
        results = await asyncio.gather(*discovery_tasks, return_exceptions=True)
        
        # Merge results
        for result in results:
            if isinstance(result, list):
                for host in result:
                    ip = host.get('ip')
                    if ip and ip not in self.discovered_hosts:
                        self.discovered_hosts[ip] = HostInfo(
                            ip=ip,
                            mac=host.get('mac'),
                            hostname=host.get('hostname'),
                            vendor=host.get('vendor'),
                            ttl=host.get('ttl'),
                            discovery_method=host.get('method', 'unknown')
                        )
                    elif ip:
                        # Merge additional info
                        existing = self.discovered_hosts[ip]
                        if not existing.mac and host.get('mac'):
                            existing.mac = host['mac']
                        if not existing.hostname and host.get('hostname'):
                            existing.hostname = host['hostname']
        
        # Resolve hostnames for discovered hosts
        await self._resolve_hostnames()
        
        # Detect vendors from MACs
        self._detect_vendors()
        
        logger.info(f"Discovery complete: {len(self.discovered_hosts)} hosts found")
        return [h.to_dict() for h in self.discovered_hosts.values()]
    
    async def _discover_arp(self, network_range: str) -> List[Dict]:
        """ARP-based discovery (layer 2)."""
        hosts = []
        if not SCAPY_AVAILABLE:
            logger.warning("Scapy unavailable, skipping ARP discovery")
            return hosts
        
        try:
            arp = scapy.ARP(pdst=network_range)
            ether = scapy.Ether(dst="ff:ff:ff:ff:ff:ff")
            answered, _ = scapy.srp(ether/arp, timeout=self.config.timeout, verbose=False)
            
            for _, rcv in answered:
                hosts.append({
                    'ip': rcv.psrc,
                    'mac': rcv.hwsrc,
                    'method': 'arp'
                })
            logger.debug(f"ARP discovered {len(hosts)} hosts")
        except Exception as e:
            logger.error(f"ARP discovery failed: {e}")
        
        return hosts
    
    async def _discover_icmp(self, network_range: str) -> List[Dict]:
        """ICMP echo (ping) discovery."""
        hosts = []
        
        try:
            network = ipaddress.IPv4Network(network_range, strict=False)
            tasks = []
            
            for ip in network.hosts():
                tasks.append(self._ping_host(str(ip)))
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for result in results:
                if isinstance(result, dict) and result.get('alive'):
                    hosts.append(result)
            
            logger.debug(f"ICMP discovered {len(hosts)} hosts")
        except Exception as e:
            logger.error(f"ICMP discovery failed: {e}")
        
        return hosts
    
    async def _ping_host(self, ip: str) -> Dict:
        """Ping a single host."""
        async with self._scan_semaphore:
            try:
                # Use scapy for ICMP if available
                if SCAPY_AVAILABLE:
                    pkt = scapy.IP(dst=ip)/scapy.ICMP()
                    reply = scapy.sr1(pkt, timeout=self.config.timeout, verbose=False)
                    if reply:
                        return {
                            'ip': ip,
                            'alive': True,
                            'ttl': reply.ttl,
                            'method': 'icmp'
                        }
                else:
                    # Fallback to system ping
                    proc = await asyncio.create_subprocess_exec(
                        'ping', '-c', '1', '-W', '1', ip,
                        stdout=asyncio.subprocess.DEVNULL,
                        stderr=asyncio.subprocess.DEVNULL
                    )
                    await asyncio.wait_for(proc.wait(), timeout=2)
                    if proc.returncode == 0:
                        return {'ip': ip, 'alive': True, 'method': 'icmp'}
            except:
                pass
        return {'ip': ip, 'alive': False}
    
    async def _discover_tcp_syn(self, network_range: str, ports: List[int] = None) -> List[Dict]:
        """TCP SYN discovery (half-open scan)."""
        hosts = []
        if not SCAPY_AVAILABLE:
            return hosts
        
        ports = ports or [22, 80, 443, 445, 3389]  # Common ports for discovery
        
        try:
            network = ipaddress.IPv4Network(network_range, strict=False)
            
            for ip in network.hosts():
                ip_str = str(ip)
                for port in ports:
                    try:
                        pkt = scapy.IP(dst=ip_str)/scapy.TCP(dport=port, flags='S')
                        reply = scapy.sr1(pkt, timeout=0.5, verbose=False)
                        if reply and reply.haslayer(scapy.TCP):
                            if reply[scapy.TCP].flags == 0x12:  # SYN-ACK
                                # Send RST to close
                                scapy.send(scapy.IP(dst=ip_str)/scapy.TCP(dport=port, flags='R'), verbose=False)
                                if not any(h['ip'] == ip_str for h in hosts):
                                    hosts.append({
                                        'ip': ip_str,
                                        'ttl': reply.ttl,
                                        'method': 'tcp_syn'
                                    })
                                break
                    except:
                        continue
            
            logger.debug(f"TCP SYN discovered {len(hosts)} hosts")
        except Exception as e:
            logger.error(f"TCP SYN discovery failed: {e}")
        
        return hosts
    
    async def _discover_udp(self, network_range: str) -> List[Dict]:
        """UDP discovery via common services."""
        hosts = []
        if not SCAPY_AVAILABLE:
            return hosts
        
        try:
            network = ipaddress.IPv4Network(network_range, strict=False)
            
            for ip in network.hosts():
                ip_str = str(ip)
                # DNS probe
                try:
                    pkt = scapy.IP(dst=ip_str)/scapy.UDP(dport=53)/scapy.DNS(rd=1, qd=scapy.DNSQR(qname="google.com"))
                    reply = scapy.sr1(pkt, timeout=0.5, verbose=False)
                    if reply:
                        if not any(h['ip'] == ip_str for h in hosts):
                            hosts.append({'ip': ip_str, 'method': 'udp'})
                except:
                    pass
            
            logger.debug(f"UDP discovered {len(hosts)} hosts")
        except Exception as e:
            logger.error(f"UDP discovery failed: {e}")
        
        return hosts
    
    async def _discover_mdns(self) -> List[Dict]:
        """mDNS/Bonjour discovery."""
        hosts = []
        if not SCAPY_AVAILABLE:
            return hosts
        
        try:
            # Send mDNS query
            pkt = scapy.Ether(dst="01:00:5e:00:00:fb")/scapy.IP(dst="224.0.0.251")/scapy.UDP(dport=5353)/scapy.DNS(rd=1, qd=scapy.DNSQR(qname="_services._dns-sd._udp.local", qtype="PTR"))
            answered, _ = scapy.srp(pkt, timeout=2, verbose=False)
            
            for _, rcv in answered:
                if rcv.haslayer(scapy.IP):
                    ip = rcv[scapy.IP].src
                    if not any(h['ip'] == ip for h in hosts):
                        hosts.append({'ip': ip, 'method': 'mdns'})
            
            logger.debug(f"mDNS discovered {len(hosts)} hosts")
        except Exception as e:
            logger.debug(f"mDNS discovery failed: {e}")
        
        return hosts
    
    async def _discover_ssdp(self) -> List[Dict]:
        """SSDP/UPnP discovery."""
        hosts = []
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(2)
            sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
            
            ssdp_request = (
                "M-SEARCH * HTTP/1.1\r\n"
                "HOST: 239.255.255.250:1900\r\n"
                "MAN: \"ssdp:discover\"\r\n"
                "MX: 1\r\n"
                "ST: ssdp:all\r\n"
                "\r\n"
            )
            
            sock.sendto(ssdp_request.encode(), ('239.255.255.250', 1900))
            
            while True:
                try:
                    data, addr = sock.recvfrom(1024)
                    ip = addr[0]
                    if not any(h['ip'] == ip for h in hosts):
                        hosts.append({'ip': ip, 'method': 'ssdp'})
                except socket.timeout:
                    break
            
            sock.close()
            logger.debug(f"SSDP discovered {len(hosts)} hosts")
        except Exception as e:
            logger.debug(f"SSDP discovery failed: {e}")
        
        return hosts
    
    async def _discover_netbios(self, network_range: str) -> List[Dict]:
        """NetBIOS name discovery."""
        hosts = []
        
        try:
            network = ipaddress.IPv4Network(network_range, strict=False)
            
            for ip in network.hosts():
                ip_str = str(ip)
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                    sock.settimeout(0.5)
                    
                    # NetBIOS name query
                    query = b'\x00\x00\x00\x10\x00\x01\x00\x00\x00\x00\x00\x00 CKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA\x00\x00!\x00\x01'
                    sock.sendto(query, (ip_str, 137))
                    
                    try:
                        data, _ = sock.recvfrom(1024)
                        if data:
                            hosts.append({
                                'ip': ip_str,
                                'method': 'netbios'
                            })
                    except socket.timeout:
                        pass
                    
                    sock.close()
                except:
                    continue
            
            logger.debug(f"NetBIOS discovered {len(hosts)} hosts")
        except Exception as e:
            logger.debug(f"NetBIOS discovery failed: {e}")
        
        return hosts
    
    async def _resolve_hostnames(self):
        """Resolve hostnames for discovered hosts."""
        for ip, host in self.discovered_hosts.items():
            if not host.hostname:
                try:
                    hostname, _, _ = await asyncio.get_event_loop().run_in_executor(
                        self._executor,
                        socket.gethostbyaddr,
                        ip
                    )
                    host.hostname = hostname
                except:
                    pass
    
    def _detect_vendors(self):
        """Detect vendors from MAC addresses."""
        for host in self.discovered_hosts.values():
            if host.mac and not host.vendor:
                mac_prefix = host.mac.replace(':', '').upper()[:6]
                host.vendor = self.VENDORS.get(mac_prefix, 'Unknown')
    
    # ==================== PORT SCANNING ====================
    
    async def scan_ports(self, target: str, ports: Optional[List[int]] = None, 
                         profile: str = 'common') -> Dict[str, Any]:
        """
        Comprehensive port scanning with service detection.
        """
        if ports is None:
            ports = self.PORT_PROFILES.get(profile, self.PORT_PROFILES['common'])
        
        logger.info(f"Scanning {len(ports)} ports on {target} (profile: {profile})")
        
        open_ports = []
        services = {}
        
        # Concurrent port scanning
        tasks = [self._scan_port(target, port) for port in ports]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for result in results:
            if isinstance(result, dict) and result.get('open'):
                port = result['port']
                open_ports.append(port)
                
                # Service detection
                if self.config.service_detection:
                    svc_info = await ServiceFingerprinter.grab_banner(target, port, self.config.timeout)
                    services[port] = svc_info
        
        # OS detection from responses
        os_guess = None
        os_confidence = 0.0
        if self.config.os_detection and target in self.discovered_hosts:
            host = self.discovered_hosts[target]
            if host.ttl:
                os_guess, os_confidence = OSFingerprinter.fingerprint_from_ttl(host.ttl)
        
        # Update host info
        if target in self.discovered_hosts:
            self.discovered_hosts[target].open_ports = open_ports
            self.discovered_hosts[target].services = services
            self.discovered_hosts[target].os_guess = os_guess
            self.discovered_hosts[target].os_confidence = os_confidence
        
        return {
            'target': target,
            'open_ports': open_ports,
            'services': services,
            'os_guess': os_guess,
            'os_confidence': os_confidence,
            'total_scanned': len(ports)
        }
    
    async def _scan_port(self, ip: str, port: int) -> Dict:
        """Scan a single port."""
        async with self._scan_semaphore:
            try:
                if self.config.port_delay_ms > 0:
                    await asyncio.sleep(self.config.port_delay_ms / 1000)
                
                reader, writer = await asyncio.wait_for(
                    asyncio.open_connection(ip, port),
                    timeout=self.config.timeout
                )
                writer.close()
                await writer.wait_closed()
                return {'port': port, 'open': True}
            except:
                return {'port': port, 'open': False}
    
    # ==================== VULNERABILITY ASSESSMENT ====================
    
    async def assess_vulnerabilities(self, device: Dict[str, Any]) -> List[Dict]:
        """
        Comprehensive vulnerability assessment.
        """
        vulns = []
        ip = device.get('ip')
        services = device.get('services', {})
        open_ports = device.get('open_ports', [])
        
        # Check service-based CVEs
        for port, svc_info in services.items():
            service = svc_info.get('service', '')
            version = svc_info.get('version', '')
            
            # CVE lookup
            if self.config.cve_lookup:
                cves = CVEDatabase.check_service(service, version)
                for cve in cves:
                    vulns.append({
                        'type': 'cve',
                        'port': port,
                        'service': service,
                        **cve
                    })
        
        # Check risky ports
        for port in open_ports:
            port_risk = CVEDatabase.check_port(port)
            if port_risk:
                vulns.append({
                    'type': 'risky_port',
                    'port': port,
                    **port_risk
                })
        
        # Protocol-specific checks
        if 21 in open_ports:
            if await self._check_ftp_anon(ip):
                vulns.append({
                    'type': 'misconfiguration',
                    'port': 21,
                    'severity': 'HIGH',
                    'description': 'Anonymous FTP access enabled'
                })
        
        if 22 in open_ports:
            weak_creds = await self._check_ssh_weak(ip)
            if weak_creds:
                vulns.append({
                    'type': 'weak_credentials',
                    'port': 22,
                    'severity': 'CRITICAL',
                    'description': f'Weak SSH credentials: {weak_creds}'
                })
        
        if 6379 in open_ports:
            if await self._check_redis_noauth(ip):
                vulns.append({
                    'type': 'misconfiguration',
                    'port': 6379,
                    'severity': 'CRITICAL',
                    'description': 'Redis accessible without authentication'
                })
        
        # Update host info
        if ip in self.discovered_hosts:
            self.discovered_hosts[ip].vulnerabilities = vulns
        
        return vulns
    
    async def _check_ftp_anon(self, ip: str) -> bool:
        """Check for anonymous FTP access."""
        try:
            import ftplib
            ftp = ftplib.FTP()
            ftp.connect(ip, 21, timeout=3)
            ftp.login()
            ftp.quit()
            return True
        except:
            return False
    
    async def _check_ssh_weak(self, ip: str) -> Optional[str]:
        """Check for weak SSH credentials."""
        if not PARAMIKO_AVAILABLE:
            return None
        
        for cred in self.credentials[:10]:  # Limit attempts
            try:
                client = paramiko.SSHClient()
                client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
                client.connect(ip, port=22, username=cred['username'], 
                             password=cred['password'], timeout=3)
                client.close()
                return f"{cred['username']}:{cred['password']}"
            except:
                continue
        return None
    
    async def _check_redis_noauth(self, ip: str) -> bool:
        """Check for unauthenticated Redis access."""
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(ip, 6379),
                timeout=3
            )
            writer.write(b'PING\r\n')
            await writer.drain()
            response = await asyncio.wait_for(reader.read(100), timeout=2)
            writer.close()
            await writer.wait_closed()
            return b'+PONG' in response
        except:
            return False
    
    # ==================== UTILITY METHODS ====================
    
    def detect_gateway(self) -> str:
        """Detect the network gateway."""
        try:
            import netifaces
            gateways = netifaces.gateways()
            default = gateways.get('default', {})
            if netifaces.AF_INET in default:
                return default[netifaces.AF_INET][0]
        except:
            pass
        
        # Fallback: parse route table
        try:
            result = subprocess.run(['route', '-n', 'get', 'default'], 
                                  capture_output=True, text=True)
            match = re.search(r'gateway: ([\d.]+)', result.stdout)
            if match:
                return match.group(1)
        except:
            pass
        
        return "192.168.1.1"
    
    def get_local_ip(self) -> str:
        """Get local IP address."""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"
    
    def export_results(self, format: str = 'json') -> str:
        """Export scan results."""
        data = {
            'scan_config': {
                'type': self.config.scan_type.value,
                'timeout': self.config.timeout
            },
            'hosts': [h.to_dict() for h in self.discovered_hosts.values()]
        }
        
        if format == 'json':
            return json.dumps(data, indent=2)
        else:
            return str(data)
