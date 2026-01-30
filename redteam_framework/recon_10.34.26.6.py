#!/usr/bin/env python3
"""
Reconnaissance scan for 10.34.26.6
Let's see what this "gówno" really is 😉
"""

import sys
import os
import subprocess
import socket
import requests
from datetime import datetime

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def basic_recon(target):
    """Basic reconnaissance of the target"""
    print(f"🔍 Reconnaissance scan for: {target}")
    print("=" * 50)
    print(f"⏰ Started at: {datetime.now()}")
    print()
    
    results = {
        "target": target,
        "timestamp": datetime.now().isoformat(),
        "hostname_info": {},
        "ping_test": {},
        "port_scan": {},
        "web_services": {},
        "ssl_info": {},
        "whois_info": {}
    }
    
    # 1. Hostname resolution
    print("📋 [PHASE 1] Hostname Resolution")
    try:
        hostname = socket.gethostbyaddr(target)
        results["hostname_info"] = {
            "hostname": hostname[0],
            "aliases": hostname[1],
            "ips": hostname[2]
        }
        print(f"✅ Hostname: {hostname[0]}")
        print(f"📋 Aliases: {hostname[1]}")
        print(f"🌐 IPs: {hostname[2]}")
    except socket.herror:
        print(f"❌ No hostname found for {target}")
        results["hostname_info"] = {"error": "No hostname found"}
    except Exception as e:
        print(f"❌ Hostname lookup failed: {e}")
        results["hostname_info"] = {"error": str(e)}
    
    print()
    
    # 2. Ping test
    print("🏓 [PHASE 2] Connectivity Test")
    try:
        result = subprocess.run(['ping', '-c', '3', target], 
                              capture_output=True, text=True, timeout=15)
        if result.returncode == 0:
            print("✅ Host is alive!")
            # Parse ping output
            lines = result.stdout.split('\n')
            for line in lines:
                if 'time=' in line:
                    print(f"📝 {line.strip()}")
            results["ping_test"] = {"status": "alive", "output": result.stdout}
        else:
            print("❌ Host appears to be down")
            results["ping_test"] = {"status": "down", "error": result.stderr}
    except subprocess.TimeoutExpired:
        print("❌ Ping timeout")
        results["ping_test"] = {"status": "timeout", "error": "Request timed out"}
    except Exception as e:
        print(f"❌ Ping failed: {e}")
        results["ping_test"] = {"status": "error", "error": str(e)}
    
    print()
    
    # 3. Port scan
    print("🔌 [PHASE 3] Port Scanning")
    common_ports = [
        (21, 'FTP'),
        (22, 'SSH'),
        (23, 'Telnet'),
        (25, 'SMTP'),
        (53, 'DNS'),
        (80, 'HTTP'),
        (110, 'POP3'),
        (135, 'RPC'),
        (139, 'NetBIOS'),
        (143, 'IMAP'),
        (443, 'HTTPS'),
        (993, 'IMAPS'),
        (995, 'POP3S'),
        (1433, 'MSSQL'),
        (3306, 'MySQL'),
        (3389, 'RDP'),
        (5432, 'PostgreSQL'),
        (5900, 'VNC'),
        (8080, 'HTTP-Alt'),
        (8443, 'HTTPS-Alt')
    ]
    
    open_ports = []
    for port, service in common_ports:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(1.0)
                result = sock.connect_ex((target, port))
                if result == 0:
                    open_ports.append((port, service))
                    print(f"✅ {service} (port {port}): OPEN")
                else:
                    print(f"❌ {service} (port {port}): closed")
        except Exception as e:
            print(f"⚠️  {service} (port {port}): error - {e}")
    
    results["port_scan"] = {
        "open_ports": open_ports,
        "total_scanned": len(common_ports),
        "found": len(open_ports)
    }
    
    print(f"\n📊 Found {len(open_ports)} open ports out of {len(common_ports)} scanned")
    
    # 4. Web service reconnaissance
    print("\n🌐 [PHASE 4] Web Service Analysis")
    
    web_ports = [80, 443, 8080, 8443, 8000, 3000, 5000, 9000]
    web_services = []
    
    for port in web_ports:
        if any(p[0] == port for p in open_ports):
            print(f"🌐 Testing web service on port {port}...")
            try:
                protocol = "https" if port in [443, 8443] else "http"
                url = f"{protocol}://{target}:{port}"
                
                response = requests.get(url, timeout=5, verify=False, 
                                      headers={'User-Agent': 'Mozilla/5.0 (compatible; ReconBot/1.0)'})
                
                web_info = {
                    "port": port,
                    "url": url,
                    "status_code": response.status_code,
                    "server": response.headers.get('Server', 'Unknown'),
                    "title": "Unknown"
                }
                
                # Try to extract title
                if 'text/html' in response.headers.get('Content-Type', ''):
                    import re
                    title_match = re.search(r'<title[^>]*>([^<]+)</title>', response.text, re.IGNORECASE)
                    if title_match:
                        web_info["title"] = title_match.group(1).strip()
                
                web_services.append(web_info)
                print(f"✅ Port {port}: {response.status_code} - {web_info['server']} - {web_info['title']}")
                
            except requests.exceptions.RequestException as e:
                print(f"❌ Port {port}: {str(e)}")
            except Exception as e:
                print(f"⚠️  Port {port}: {str(e)}")
    
    results["web_services"] = web_services
    
    # 5. SSL/TLS analysis
    print("\n🔒 [PHASE 5] SSL/TLS Analysis")
    if any(p[0] == 443 for p in open_ports):
        try:
            import ssl
            context = ssl.create_default_context()
            
            with socket.create_connection((target, 443), timeout=5) as sock:
                with context.wrap_socket(sock, server_hostname=target) as ssock:
                    cert = ssock.getpeercert()
                    
                    ssl_info = {
                        "subject": dict(x[0] for x in cert['subject']),
                        "issuer": dict(x[0] for x in cert['issuer']),
                        "version": cert['version'],
                        "serial_number": cert['serialNumber'],
                        "not_before": cert['notBefore'],
                        "not_after": cert['notAfter']
                    }
                    
                    results["ssl_info"] = ssl_info
                    print(f"✅ SSL certificate found")
                    print(f"📋 Subject: {ssl_info['subject']}")
                    print(f"📋 Issuer: {ssl_info['issuer']}")
                    print(f"📅 Valid: {ssl_info['not_before']} to {ssl_info['not_after']}")
                    
        except Exception as e:
            print(f"❌ SSL analysis failed: {e}")
            results["ssl_info"] = {"error": str(e)}
    else:
        print("ℹ️  HTTPS not available, skipping SSL analysis")
    
    # 6. WHOIS information
    print("\n🕵️ [PHASE 6] WHOIS Information")
    try:
        import whois
        domain_info = whois.whois(target)
        if domain_info:
            results["whois_info"] = {
                "domain": domain_info.domain_name,
                "registrar": domain_info.registrar,
                "creation_date": str(domain_info.creation_date) if domain_info.creation_date else None,
                "expiration_date": str(domain_info.expiration_date) if domain_info.expiration_date else None,
                "organization": domain_info.org
            }
            print(f"✅ WHOIS data retrieved")
            if results["whois_info"]["organization"]:
                print(f"🏢 Organization: {results['whois_info']['organization']}")
            if results["whois_info"]["registrar"]:
                print(f"📋 Registrar: {results['whois_info']['registrar']}")
        else:
            print("ℹ️  No WHOIS data available")
    except ImportError:
        print("⚠️  WHOIS module not available")
        results["whois_info"] = {"error": "WHOIS module not available"}
    except Exception as e:
        print(f"❌ WHOIS lookup failed: {e}")
        results["whois_info"] = {"error": str(e)}
    
    return results

def analyze_results(results):
    """Analyze the results and provide insights"""
    print("\n" + "="*50)
    print("🔬 ANALYSIS & RECOMMENDATIONS")
    print("="*50)
    
    target = results["target"]
    open_ports = results["port_scan"]["open_ports"]
    web_services = results["web_services"]
    
    print(f"\n🎯 Target Analysis: {target}")
    
    # Security assessment
    risk_level = "LOW"
    if len(open_ports) > 5:
        risk_level = "HIGH"
    elif len(open_ports) > 2:
        risk_level = "MEDIUM"
    
    print(f"\n🛡️  Security Risk Level: {risk_level}")
    
    # Service analysis
    if open_ports:
        print(f"\n🔌 Open Services ({len(open_ports)}):")
        for port, service in open_ports:
            risk = "🟢" if port in [80, 443] else "🟡" if port in [22, 3389] else "🔴"
            print(f"  {risk} {service} (port {port})")
    else:
        print("\n🔒 No open ports detected - host appears secure")
    
    # Web service analysis
    if web_services:
        print(f"\n🌐 Web Services Found ({len(web_services)}):")
        for service in web_services:
            emoji = "🔒" if service["port"] == 443 else "🌐"
            print(f"  {emoji} Port {service['port']}: {service['status_code']} - {service['server']}")
            if service["title"] != "Unknown":
                print(f"     📋 Title: {service['title']}")
    
    # Recommendations
    print("\n💡 Recommendations:")
    if len(open_ports) == 0:
        print("  ✅ Host appears well-secured with no exposed services")
    else:
        if any(p[0] == 23 for p in open_ports):
            print("  ⚠️  Telnet is open - consider disabling (unencrypted)")
        if any(p[0] == 3389 for p in open_ports):
            print("  ⚠️  RDP is open - ensure strong passwords and monitoring")
        if any(p[0] == 22 for p in open_ports):
            print("  ⚠️  SSH is open - consider key-based authentication only")
        if len(web_services) > 0:
            print("  🔍 Web services detected - consider web application testing")
    
    return risk_level

def save_report(results, risk_level):
    """Save detailed report to file"""
    report_file = f"recon_report_{results['target']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    final_report = {
        "scan_info": {
            "target": results["target"],
            "timestamp": results["timestamp"],
            "risk_level": risk_level,
            "scan_duration": "completed"
        },
        "results": results
    }
    
    try:
        with open(report_file, 'w') as f:
            import json
            json.dump(final_report, f, indent=2)
        print(f"\n📄 Detailed report saved to: {report_file}")
        return report_file
    except Exception as e:
        print(f"\n❌ Failed to save report: {e}")
        return None

def main():
    target = "10.34.26.6"
    
    print("🔴 RED TEAM RECONNAISSANCE")
    print("=" * 50)
    print(f"🎯 Target: {target}")
    print("⚠️  For authorized testing only!")
    print()
    
    try:
        # Run reconnaissance
        results = basic_recon(target)
        
        # Analyze results
        risk_level = analyze_results(results)
        
        # Save report
        report_file = save_report(results, risk_level)
        
        print(f"\n🎉 Reconnaissance completed!")
        print(f"📊 Risk Level: {risk_level}")
        if report_file:
            print(f"📄 Report: {report_file}")
        
    except KeyboardInterrupt:
        print("\n🛑 Reconnaissance interrupted by user")
    except Exception as e:
        print(f"\n❌ Reconnaissance failed: {e}")

if __name__ == "__main__":
    main()