#!/usr/bin/env python3
"""
A-TIER WEB APPLICATION TESTING MODULE
Comprehensive web security testing framework.

Features:
- OWASP Top 10 vulnerability scanner
- Subdomain enumeration
- Directory/file bruteforcing
- CMS detection and exploitation (WordPress, Drupal, Joomla)
- API security testing (REST, GraphQL)
- XSS/CSRF detection
- Header security analysis
- SSL/TLS analysis

Author: Red Team Framework
Classification: Professional Use Only
"""

import asyncio
import re
import json
import hashlib
import base64
import time
import random
import string
from typing import Dict, List, Any, Optional, Tuple, Set
from dataclasses import dataclass, field
from enum import Enum
from urllib.parse import urljoin, urlparse, parse_qs, urlencode, quote
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict

from redteam_framework.core.logger import logger

# Optional imports
try:
    import aiohttp
    AIOHTTP_AVAILABLE = True
except ImportError:
    AIOHTTP_AVAILABLE = False

try:
    import requests
    from requests.packages.urllib3.exceptions import InsecureRequestWarning
    requests.packages.urllib3.disable_warnings(InsecureRequestWarning)
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False


class VulnSeverity(Enum):
    """Vulnerability severity levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class VulnType(Enum):
    """Types of web vulnerabilities."""
    XSS = "cross_site_scripting"
    SQLI = "sql_injection"
    CSRF = "cross_site_request_forgery"
    SSRF = "server_side_request_forgery"
    LFI = "local_file_inclusion"
    RFI = "remote_file_inclusion"
    RCE = "remote_code_execution"
    IDOR = "insecure_direct_object_reference"
    OPEN_REDIRECT = "open_redirect"
    XXE = "xml_external_entity"
    SSTI = "server_side_template_injection"
    HEADER_INJECTION = "header_injection"
    INFO_DISCLOSURE = "information_disclosure"
    MISCONFIG = "misconfiguration"


@dataclass
class WebVulnerability:
    """Represents a discovered web vulnerability."""
    vuln_type: VulnType
    severity: VulnSeverity
    url: str
    parameter: str = ""
    payload: str = ""
    evidence: str = ""
    description: str = ""
    remediation: str = ""
    
    def to_dict(self) -> Dict:
        return {
            'type': self.vuln_type.value,
            'severity': self.severity.value,
            'url': self.url,
            'parameter': self.parameter,
            'payload': self.payload,
            'evidence': self.evidence[:500] if self.evidence else '',
            'description': self.description,
            'remediation': self.remediation
        }


@dataclass
class WebEndpoint:
    """Represents a discovered web endpoint."""
    url: str
    method: str = "GET"
    parameters: List[str] = field(default_factory=list)
    headers: Dict[str, str] = field(default_factory=dict)
    status_code: int = 0
    content_type: str = ""
    content_length: int = 0
    forms: List[Dict] = field(default_factory=list)


# ==================== COMMON PAYLOADS ====================

class Payloads:
    """Collection of security testing payloads."""
    
    XSS = [
        '<script>alert(1)</script>',
        '"><script>alert(1)</script>',
        "'-alert(1)-'",
        '<img src=x onerror=alert(1)>',
        '<svg onload=alert(1)>',
        '{{constructor.constructor("alert(1)")()}}',
        '<body onload=alert(1)>',
        '<iframe src="javascript:alert(1)">',
        '"><img src=x onerror=alert(1)>',
        "';alert(1)//",
    ]
    
    SQLI = [
        "' OR '1'='1",
        "' OR '1'='1'--",
        "\" OR \"1\"=\"1",
        "1' AND '1'='1",
        "1 AND 1=1",
        "' UNION SELECT NULL--",
        "' UNION SELECT NULL,NULL--",
        "'; DROP TABLE users--",
        "1; WAITFOR DELAY '0:0:5'--",
        "1' AND SLEEP(5)--",
    ]
    
    LFI = [
        "../../../etc/passwd",
        "....//....//....//etc/passwd",
        "..%2f..%2f..%2fetc/passwd",
        "/etc/passwd",
        "php://filter/convert.base64-encode/resource=index.php",
        "....\\....\\....\\windows\\system32\\drivers\\etc\\hosts",
    ]
    
    SSTI = [
        "{{7*7}}",
        "${7*7}",
        "<%= 7*7 %>",
        "#{7*7}",
        "*{7*7}",
        "{{config}}",
        "{{self.__class__}}",
    ]
    
    OPEN_REDIRECT = [
        "//evil.com",
        "///evil.com",
        "\\\\evil.com",
        "/\\evil.com",
        "https://evil.com",
        "//evil.com/%2f..",
        "javascript:alert(1)",
    ]
    
    COMMAND_INJECTION = [
        "; ls",
        "| ls",
        "& ls",
        "`ls`",
        "$(ls)",
        "; cat /etc/passwd",
        "| cat /etc/passwd",
    ]


# ==================== SUBDOMAIN ENUMERATION ====================

class SubdomainEnumerator:
    """Subdomain discovery and enumeration."""
    
    COMMON_SUBDOMAINS = [
        "www", "mail", "ftp", "localhost", "webmail", "smtp", "pop", "ns1", "ns2",
        "dns", "dns1", "dns2", "mx", "mx1", "mx2", "vpn", "admin", "administrator",
        "api", "dev", "staging", "test", "beta", "demo", "portal", "secure", "shop",
        "store", "blog", "forum", "support", "help", "docs", "status", "cdn", "assets",
        "static", "img", "images", "media", "upload", "uploads", "download", "downloads",
        "app", "apps", "mobile", "m", "gateway", "gw", "proxy", "internal", "intranet",
        "git", "gitlab", "github", "bitbucket", "jenkins", "ci", "build", "deploy",
        "docker", "k8s", "kubernetes", "aws", "azure", "cloud", "backup", "db", "database",
        "mysql", "postgres", "redis", "mongo", "elasticsearch", "kibana", "grafana",
    ]
    
    def __init__(self, threads: int = 20):
        self.threads = threads
        self.discovered: List[str] = []
    
    async def enumerate(self, domain: str, wordlist: List[str] = None) -> List[Dict]:
        """Enumerate subdomains for a domain."""
        if not AIOHTTP_AVAILABLE:
            return []
        
        subdomains = wordlist or self.COMMON_SUBDOMAINS
        results = []
        
        async with aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=5),
            connector=aiohttp.TCPConnector(ssl=False)
        ) as session:
            tasks = []
            for sub in subdomains:
                fqdn = f"{sub}.{domain}"
                tasks.append(self._check_subdomain(session, fqdn))
            
            completed = await asyncio.gather(*tasks, return_exceptions=True)
            
            for result in completed:
                if isinstance(result, dict) and result.get('exists'):
                    results.append(result)
                    self.discovered.append(result['subdomain'])
        
        logger.info(f"Subdomain enumeration complete: {len(results)} found")
        return results
    
    async def _check_subdomain(self, session: aiohttp.ClientSession, fqdn: str) -> Dict:
        """Check if a subdomain exists."""
        result = {'subdomain': fqdn, 'exists': False}
        
        for scheme in ['https', 'http']:
            url = f"{scheme}://{fqdn}"
            try:
                async with session.get(url, allow_redirects=False) as resp:
                    result['exists'] = True
                    result['status_code'] = resp.status
                    result['url'] = url
                    result['server'] = resp.headers.get('Server', '')
                    return result
            except:
                continue
        
        return result


# ==================== DIRECTORY BRUTEFORCING ====================

class DirectoryBruteforcer:
    """Directory and file discovery via bruteforcing."""
    
    COMMON_PATHS = [
        "admin", "administrator", "login", "wp-admin", "wp-login.php", "admin.php",
        "panel", "dashboard", "manager", "phpmyadmin", "cpanel", "webmail",
        ".git", ".svn", ".env", ".htaccess", "robots.txt", "sitemap.xml",
        "backup", "backups", "db", "database", "sql", "dump", "config",
        "api", "api/v1", "api/v2", "rest", "graphql", "swagger", "docs",
        "upload", "uploads", "files", "images", "static", "assets", "media",
        "test", "dev", "staging", "debug", "trace", "status", "health",
        "server-status", "server-info", ".well-known", "crossdomain.xml",
        "wp-content", "wp-includes", "xmlrpc.php", "readme.html", "license.txt",
        "info.php", "phpinfo.php", "test.php", "debug.php", "shell.php",
    ]
    
    EXTENSIONS = [
        "", ".php", ".html", ".htm", ".txt", ".json", ".xml", ".js",
        ".bak", ".old", ".orig", ".sql", ".zip", ".tar.gz", ".log"
    ]
    
    def __init__(self, threads: int = 20):
        self.threads = threads
        self.discovered: List[Dict] = []
    
    async def bruteforce(self, base_url: str, paths: List[str] = None,
                        extensions: List[str] = None) -> List[Dict]:
        """Bruteforce directories and files."""
        if not AIOHTTP_AVAILABLE:
            return []
        
        paths = paths or self.COMMON_PATHS
        extensions = extensions or self.EXTENSIONS
        results = []
        
        # Generate all combinations
        urls_to_check = []
        for path in paths:
            for ext in extensions:
                url = urljoin(base_url.rstrip('/') + '/', path + ext)
                urls_to_check.append(url)
        
        async with aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=10),
            connector=aiohttp.TCPConnector(ssl=False)
        ) as session:
            # Process in batches
            batch_size = 50
            for i in range(0, len(urls_to_check), batch_size):
                batch = urls_to_check[i:i+batch_size]
                tasks = [self._check_url(session, url) for url in batch]
                completed = await asyncio.gather(*tasks, return_exceptions=True)
                
                for result in completed:
                    if isinstance(result, dict) and result.get('found'):
                        results.append(result)
                        self.discovered.append(result)
        
        logger.info(f"Directory bruteforce complete: {len(results)} found")
        return results
    
    async def _check_url(self, session: aiohttp.ClientSession, url: str) -> Dict:
        """Check if a URL exists."""
        result = {'url': url, 'found': False}
        
        try:
            async with session.get(url, allow_redirects=False) as resp:
                # Consider 2xx and 3xx as found, exclude 404
                if resp.status != 404 and resp.status < 500:
                    result['found'] = True
                    result['status_code'] = resp.status
                    result['content_length'] = resp.content_length or 0
                    result['content_type'] = resp.headers.get('Content-Type', '')
        except:
            pass
        
        return result


# ==================== CMS DETECTION ====================

class CMSDetector:
    """Content Management System detection."""
    
    CMS_SIGNATURES = {
        'wordpress': {
            'paths': ['/wp-admin/', '/wp-login.php', '/wp-content/'],
            'headers': {'X-Powered-By': 'WordPress'},
            'meta': ['<meta name="generator" content="WordPress'],
            'vulnerabilities': ['xmlrpc.php', 'wp-json/wp/v2/users']
        },
        'drupal': {
            'paths': ['/core/', '/modules/', '/sites/'],
            'headers': {'X-Generator': 'Drupal'},
            'meta': ['<meta name="Generator" content="Drupal'],
            'vulnerabilities': ['CHANGELOG.txt', 'user/password']
        },
        'joomla': {
            'paths': ['/administrator/', '/components/', '/modules/'],
            'headers': {},
            'meta': ['<meta name="generator" content="Joomla'],
            'vulnerabilities': ['administrator/manifests/files/joomla.xml']
        },
        'magento': {
            'paths': ['/skin/', '/js/mage/', '/admin/'],
            'headers': {},
            'meta': ['Mage.js', 'Magento'],
            'vulnerabilities': ['app/etc/local.xml', 'downloader/']
        },
        'shopify': {
            'paths': ['/collections/', '/products/'],
            'headers': {'X-ShopId': ''},
            'meta': ['Shopify.theme', 'cdn.shopify.com'],
            'vulnerabilities': []
        }
    }
    
    async def detect(self, url: str) -> Dict:
        """Detect CMS and version."""
        if not AIOHTTP_AVAILABLE:
            return {'cms': None}
        
        result = {
            'url': url,
            'cms': None,
            'version': None,
            'vulnerabilities': []
        }
        
        try:
            async with aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=10),
                connector=aiohttp.TCPConnector(ssl=False)
            ) as session:
                # Fetch main page
                async with session.get(url) as resp:
                    content = await resp.text()
                    headers = dict(resp.headers)
                
                # Check each CMS
                for cms_name, signatures in self.CMS_SIGNATURES.items():
                    score = 0
                    
                    # Check meta tags
                    for meta in signatures.get('meta', []):
                        if meta.lower() in content.lower():
                            score += 2
                    
                    # Check headers
                    for header, value in signatures.get('headers', {}).items():
                        if header in headers:
                            if not value or value in headers[header]:
                                score += 2
                    
                    # Check paths
                    for path in signatures.get('paths', []):
                        try:
                            check_url = urljoin(url, path)
                            async with session.head(check_url) as path_resp:
                                if path_resp.status != 404:
                                    score += 1
                        except:
                            pass
                    
                    if score >= 3:
                        result['cms'] = cms_name
                        result['score'] = score
                        
                        # Check for known vulnerabilities
                        for vuln_path in signatures.get('vulnerabilities', []):
                            try:
                                vuln_url = urljoin(url, vuln_path)
                                async with session.get(vuln_url) as vuln_resp:
                                    if vuln_resp.status == 200:
                                        result['vulnerabilities'].append({
                                            'path': vuln_path,
                                            'url': vuln_url,
                                            'status': vuln_resp.status
                                        })
                            except:
                                pass
                        break
        
        except Exception as e:
            logger.error(f"CMS detection error: {e}")
        
        return result


# ==================== VULNERABILITY SCANNER ====================

class VulnerabilityScanner:
    """OWASP Top 10 vulnerability scanner."""
    
    def __init__(self, timeout: float = 10.0):
        self.timeout = timeout
        self.vulnerabilities: List[WebVulnerability] = []
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    
    async def scan(self, url: str, full_scan: bool = False) -> List[WebVulnerability]:
        """Scan URL for vulnerabilities."""
        if not AIOHTTP_AVAILABLE:
            return []
        
        self.vulnerabilities = []
        
        # Parse URL and extract parameters
        parsed = urlparse(url)
        params = parse_qs(parsed.query)
        
        async with aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=self.timeout),
            connector=aiohttp.TCPConnector(ssl=False),
            headers={'User-Agent': self.user_agent}
        ) as session:
            # Basic security checks
            await self._check_headers(session, url)
            await self._check_ssl(url)
            
            # Parameter-based tests
            if params:
                await self._test_xss(session, url, params)
                await self._test_sqli(session, url, params)
                await self._test_lfi(session, url, params)
                await self._test_open_redirect(session, url, params)
            
            if full_scan:
                await self._test_ssti(session, url, params)
                await self._discover_endpoints(session, url)
        
        return self.vulnerabilities
    
    async def _check_headers(self, session: aiohttp.ClientSession, url: str):
        """Check security headers."""
        try:
            async with session.get(url) as resp:
                headers = resp.headers
                
                security_headers = {
                    'X-Frame-Options': 'Missing X-Frame-Options header (Clickjacking)',
                    'X-Content-Type-Options': 'Missing X-Content-Type-Options header',
                    'X-XSS-Protection': 'Missing X-XSS-Protection header',
                    'Strict-Transport-Security': 'Missing HSTS header',
                    'Content-Security-Policy': 'Missing Content-Security-Policy header',
                }
                
                for header, description in security_headers.items():
                    if header not in headers:
                        self.vulnerabilities.append(WebVulnerability(
                            vuln_type=VulnType.MISCONFIG,
                            severity=VulnSeverity.LOW if 'XSS' in header else VulnSeverity.INFO,
                            url=url,
                            description=description,
                            remediation=f"Add {header} header to responses"
                        ))
                
                # Check for information disclosure
                if 'Server' in headers:
                    self.vulnerabilities.append(WebVulnerability(
                        vuln_type=VulnType.INFO_DISCLOSURE,
                        severity=VulnSeverity.INFO,
                        url=url,
                        description=f"Server header discloses: {headers['Server']}",
                        remediation="Remove or obfuscate Server header"
                    ))
                
                if 'X-Powered-By' in headers:
                    self.vulnerabilities.append(WebVulnerability(
                        vuln_type=VulnType.INFO_DISCLOSURE,
                        severity=VulnSeverity.INFO,
                        url=url,
                        description=f"X-Powered-By discloses: {headers['X-Powered-By']}",
                        remediation="Remove X-Powered-By header"
                    ))
        except:
            pass
    
    async def _check_ssl(self, url: str):
        """Check SSL/TLS configuration."""
        if not url.startswith('https://'):
            self.vulnerabilities.append(WebVulnerability(
                vuln_type=VulnType.MISCONFIG,
                severity=VulnSeverity.MEDIUM,
                url=url,
                description="Site not using HTTPS",
                remediation="Enable HTTPS with a valid certificate"
            ))
    
    async def _test_xss(self, session: aiohttp.ClientSession, url: str, params: Dict):
        """Test for XSS vulnerabilities."""
        for param in params:
            for payload in Payloads.XSS[:5]:  # Test first 5 payloads
                test_params = params.copy()
                test_params[param] = [payload]
                
                parsed = urlparse(url)
                test_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}?{urlencode(test_params, doseq=True)}"
                
                try:
                    async with session.get(test_url) as resp:
                        content = await resp.text()
                        
                        # Check if payload is reflected
                        if payload in content:
                            self.vulnerabilities.append(WebVulnerability(
                                vuln_type=VulnType.XSS,
                                severity=VulnSeverity.HIGH,
                                url=url,
                                parameter=param,
                                payload=payload,
                                evidence=f"Payload reflected in response",
                                description="Reflected XSS vulnerability",
                                remediation="Encode user input before output"
                            ))
                            break
                except:
                    pass
    
    async def _test_sqli(self, session: aiohttp.ClientSession, url: str, params: Dict):
        """Test for SQL injection vulnerabilities."""
        error_signatures = [
            "sql syntax", "mysql_fetch", "sqlite_", "ORA-", "PostgreSQL",
            "microsoft sql", "ODBC", "syntax error", "unclosed quotation"
        ]
        
        for param in params:
            for payload in Payloads.SQLI[:5]:
                test_params = params.copy()
                test_params[param] = [payload]
                
                parsed = urlparse(url)
                test_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}?{urlencode(test_params, doseq=True)}"
                
                try:
                    async with session.get(test_url) as resp:
                        content = await resp.text()
                        
                        for sig in error_signatures:
                            if sig.lower() in content.lower():
                                self.vulnerabilities.append(WebVulnerability(
                                    vuln_type=VulnType.SQLI,
                                    severity=VulnSeverity.CRITICAL,
                                    url=url,
                                    parameter=param,
                                    payload=payload,
                                    evidence=f"SQL error: {sig}",
                                    description="SQL Injection vulnerability",
                                    remediation="Use parameterized queries"
                                ))
                                return
                except:
                    pass
    
    async def _test_lfi(self, session: aiohttp.ClientSession, url: str, params: Dict):
        """Test for Local File Inclusion."""
        success_signatures = ["root:x:0:0:", "daemon:", "[boot loader]", "127.0.0.1"]
        
        for param in params:
            for payload in Payloads.LFI:
                test_params = params.copy()
                test_params[param] = [payload]
                
                parsed = urlparse(url)
                test_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}?{urlencode(test_params, doseq=True)}"
                
                try:
                    async with session.get(test_url) as resp:
                        content = await resp.text()
                        
                        for sig in success_signatures:
                            if sig in content:
                                self.vulnerabilities.append(WebVulnerability(
                                    vuln_type=VulnType.LFI,
                                    severity=VulnSeverity.HIGH,
                                    url=url,
                                    parameter=param,
                                    payload=payload,
                                    evidence=f"File content: {sig}",
                                    description="Local File Inclusion vulnerability",
                                    remediation="Validate and sanitize file paths"
                                ))
                                return
                except:
                    pass
    
    async def _test_open_redirect(self, session: aiohttp.ClientSession, url: str, params: Dict):
        """Test for open redirect vulnerabilities."""
        redirect_params = ['url', 'redirect', 'next', 'return', 'returnto', 'goto', 'target', 'dest']
        
        for param in params:
            if param.lower() in redirect_params:
                for payload in Payloads.OPEN_REDIRECT:
                    test_params = params.copy()
                    test_params[param] = [payload]
                    
                    parsed = urlparse(url)
                    test_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}?{urlencode(test_params, doseq=True)}"
                    
                    try:
                        async with session.get(test_url, allow_redirects=False) as resp:
                            if resp.status in [301, 302, 303, 307, 308]:
                                location = resp.headers.get('Location', '')
                                if 'evil.com' in location or location.startswith('//'):
                                    self.vulnerabilities.append(WebVulnerability(
                                        vuln_type=VulnType.OPEN_REDIRECT,
                                        severity=VulnSeverity.MEDIUM,
                                        url=url,
                                        parameter=param,
                                        payload=payload,
                                        evidence=f"Redirects to: {location}",
                                        description="Open Redirect vulnerability",
                                        remediation="Validate redirect URLs against whitelist"
                                    ))
                                    return
                    except:
                        pass
    
    async def _test_ssti(self, session: aiohttp.ClientSession, url: str, params: Dict):
        """Test for Server-Side Template Injection."""
        for param in params:
            for payload in Payloads.SSTI:
                test_params = params.copy()
                test_params[param] = [payload]
                
                parsed = urlparse(url)
                test_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}?{urlencode(test_params, doseq=True)}"
                
                try:
                    async with session.get(test_url) as resp:
                        content = await resp.text()
                        
                        # Check for 7*7=49
                        if '49' in content and '{{7*7}}' in payload:
                            self.vulnerabilities.append(WebVulnerability(
                                vuln_type=VulnType.SSTI,
                                severity=VulnSeverity.CRITICAL,
                                url=url,
                                parameter=param,
                                payload=payload,
                                evidence="Template expression evaluated: 7*7=49",
                                description="Server-Side Template Injection",
                                remediation="Avoid passing user input to template engine"
                            ))
                            return
                except:
                    pass
    
    async def _discover_endpoints(self, session: aiohttp.ClientSession, url: str):
        """Discover additional endpoints from page content."""
        try:
            async with session.get(url) as resp:
                content = await resp.text()
                
                if BS4_AVAILABLE:
                    soup = BeautifulSoup(content, 'html.parser')
                    
                    # Find forms
                    for form in soup.find_all('form'):
                        action = form.get('action', '')
                        method = form.get('method', 'GET').upper()
                        
                        if action and not action.startswith(('http://', 'https://', '//')):
                            form_url = urljoin(url, action)
                            logger.debug(f"Found form: {method} {form_url}")
                    
                    # Find links
                    for link in soup.find_all('a', href=True):
                        href = link['href']
                        if href and not href.startswith(('#', 'javascript:', 'mailto:')):
                            logger.debug(f"Found link: {href}")
        except:
            pass


# ==================== API SECURITY TESTER ====================

class APISecurityTester:
    """REST and GraphQL API security testing."""
    
    def __init__(self):
        self.vulnerabilities: List[WebVulnerability] = []
    
    async def test_rest_api(self, base_url: str, endpoints: List[Dict] = None) -> List[WebVulnerability]:
        """Test REST API security."""
        if not AIOHTTP_AVAILABLE:
            return []
        
        self.vulnerabilities = []
        
        # Default API endpoints to test
        common_endpoints = endpoints or [
            {'path': '/api/users', 'method': 'GET'},
            {'path': '/api/v1/users', 'method': 'GET'},
            {'path': '/api/admin', 'method': 'GET'},
            {'path': '/api/config', 'method': 'GET'},
            {'path': '/api/debug', 'method': 'GET'},
            {'path': '/.well-known/openapi.json', 'method': 'GET'},
            {'path': '/swagger.json', 'method': 'GET'},
            {'path': '/api-docs', 'method': 'GET'},
        ]
        
        async with aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=10),
            connector=aiohttp.TCPConnector(ssl=False)
        ) as session:
            for endpoint in common_endpoints:
                url = urljoin(base_url, endpoint['path'])
                method = endpoint.get('method', 'GET')
                
                try:
                    if method == 'GET':
                        async with session.get(url) as resp:
                            await self._analyze_response(url, resp)
                    elif method == 'POST':
                        async with session.post(url, json={}) as resp:
                            await self._analyze_response(url, resp)
                except:
                    pass
        
        return self.vulnerabilities
    
    async def _analyze_response(self, url: str, resp: aiohttp.ClientResponse):
        """Analyze API response for security issues."""
        # Check for exposed sensitive endpoints
        if resp.status == 200:
            content_type = resp.headers.get('Content-Type', '')
            
            if 'json' in content_type:
                try:
                    data = await resp.json()
                    
                    # Check for sensitive data exposure
                    sensitive_keys = ['password', 'secret', 'api_key', 'token', 'private', 'credential']
                    
                    def check_keys(obj, path=""):
                        if isinstance(obj, dict):
                            for key, value in obj.items():
                                current_path = f"{path}.{key}" if path else key
                                if any(s in key.lower() for s in sensitive_keys):
                                    self.vulnerabilities.append(WebVulnerability(
                                        vuln_type=VulnType.INFO_DISCLOSURE,
                                        severity=VulnSeverity.HIGH,
                                        url=url,
                                        description=f"Sensitive field exposed: {current_path}",
                                        remediation="Remove sensitive data from API responses"
                                    ))
                                if isinstance(value, (dict, list)):
                                    check_keys(value, current_path)
                        elif isinstance(obj, list):
                            for i, item in enumerate(obj):
                                check_keys(item, f"{path}[{i}]")
                    
                    check_keys(data)
                except:
                    pass
            
            # Check for swagger/openapi exposure
            if 'swagger' in url.lower() or 'openapi' in url.lower():
                self.vulnerabilities.append(WebVulnerability(
                    vuln_type=VulnType.INFO_DISCLOSURE,
                    severity=VulnSeverity.LOW,
                    url=url,
                    description="API documentation exposed",
                    remediation="Restrict access to API documentation"
                ))
    
    async def test_graphql(self, url: str) -> List[WebVulnerability]:
        """Test GraphQL endpoint security."""
        if not AIOHTTP_AVAILABLE:
            return []
        
        vulnerabilities = []
        
        # Introspection query
        introspection_query = {
            "query": "query { __schema { types { name fields { name } } } }"
        }
        
        async with aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=10),
            connector=aiohttp.TCPConnector(ssl=False)
        ) as session:
            try:
                async with session.post(url, json=introspection_query) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        if 'data' in data and '__schema' in data.get('data', {}):
                            vulnerabilities.append(WebVulnerability(
                                vuln_type=VulnType.INFO_DISCLOSURE,
                                severity=VulnSeverity.MEDIUM,
                                url=url,
                                description="GraphQL introspection enabled",
                                remediation="Disable introspection in production"
                            ))
            except:
                pass
        
        return vulnerabilities


# ==================== MAIN WEBAPP TESTER ====================

class WebAppTester:
    """
    A-Tier Web Application Security Tester.
    """
    
    def __init__(self):
        self.subdomain_enum = SubdomainEnumerator()
        self.dir_bruteforcer = DirectoryBruteforcer()
        self.cms_detector = CMSDetector()
        self.vuln_scanner = VulnerabilityScanner()
        self.api_tester = APISecurityTester()
        
        self.results: Dict[str, Any] = {}
    
    async def full_scan(self, target: str) -> Dict:
        """Run a full web application security scan."""
        logger.info(f"Starting full web scan on: {target}")
        
        # Normalize target URL
        if not target.startswith(('http://', 'https://')):
            target = f"https://{target}"
        
        parsed = urlparse(target)
        domain = parsed.netloc
        
        results = {
            'target': target,
            'domain': domain,
            'scan_time': time.time(),
            'subdomains': [],
            'directories': [],
            'cms': None,
            'vulnerabilities': [],
            'api_issues': []
        }
        
        # Subdomain enumeration
        logger.info("Enumerating subdomains...")
        results['subdomains'] = await self.subdomain_enum.enumerate(domain)
        
        # Directory bruteforcing
        logger.info("Bruteforcing directories...")
        results['directories'] = await self.dir_bruteforcer.bruteforce(target)
        
        # CMS detection
        logger.info("Detecting CMS...")
        results['cms'] = await self.cms_detector.detect(target)
        
        # Vulnerability scanning
        logger.info("Scanning for vulnerabilities...")
        vulns = await self.vuln_scanner.scan(target, full_scan=True)
        results['vulnerabilities'] = [v.to_dict() for v in vulns]
        
        # API testing
        logger.info("Testing API security...")
        api_vulns = await self.api_tester.test_rest_api(target)
        results['api_issues'] = [v.to_dict() for v in api_vulns]
        
        self.results = results
        
        # Summary
        total_vulns = len(results['vulnerabilities']) + len(results['api_issues'])
        logger.info(f"Scan complete: {len(results['subdomains'])} subdomains, "
                   f"{len(results['directories'])} directories, {total_vulns} vulnerabilities")
        
        return results
    
    async def quick_scan(self, url: str) -> List[Dict]:
        """Run a quick vulnerability scan on a specific URL."""
        vulns = await self.vuln_scanner.scan(url, full_scan=False)
        return [v.to_dict() for v in vulns]
    
    def export_results(self, format: str = 'json') -> str:
        """Export scan results."""
        if format == 'json':
            return json.dumps(self.results, indent=2)
        return str(self.results)
