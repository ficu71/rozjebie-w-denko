#!/usr/bin/env python3
"""
Advanced Xbox One Security Assessment
Deep scan for Android_WM9ZMM9Q - Microsoft Xbox One
"""

import sys
import os
import socket
import subprocess
import json
from datetime import datetime
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import new security tools
try:
    import nmap
    NMAP_AVAILABLE = True
except ImportError:
    NMAP_AVAILABLE = False

try:
    from scapy.all import *
    SCAPY_AVAILABLE = True
except ImportError:
    SCAPY_AVAILABLE = False

try:
    from impacket import smb
    from impacket.smbconnection import SMBConnection
    from impacket.dcerpc.v5 import transport, scmr
    IMPACKET_AVAILABLE = True
except ImportError:
    IMPACKET_AVAILABLE = False

class XboxSecurityScanner:
    """Advanced scanner for Xbox devices"""
    
    def __init__(self, target):
        self.target = target
        self.results = {
            "target": target,
            "device_info": {
                "name": "Android_WM9ZMM9Q",
                "brand": "Microsoft", 
                "model": "Xbox One",
                "type": "Gaming Console/IoT"
            },
            "timestamp": datetime.now().isoformat(),
            "connectivity": {},
            "ports": {},
            "services": {},
            "vulnerabilities": [],
            "xbox_specific": {},
            "iot_analysis": {}
        }
    
    def check_connectivity(self):
        """Enhanced connectivity check"""
        print("🏓 [XBOX] Enhanced Connectivity Check")
        
        # Multiple methods to check if host is alive
        methods = {
            "icmp": False,
            "tcp_80": False,
            "tcp_443": False,
            "tcp_2869": False,  # Xbox Live port
            "tcp_3074": False   # Xbox Live port
        }
        
        # ICMP ping
        try:
            result = subprocess.run(['ping', '-c', '2', '-W', '1', self.target], 
                                  capture_output=True, text=True, timeout=5)
            methods["icmp"] = result.returncode == 0
            if methods["icmp"]:
                print("✅ ICMP: Host responsive")
        except:
            print("❌ ICMP: No response")
        
        # TCP connectivity checks on common Xbox ports
        xbox_ports = [80, 443, 2869, 3074, 5357, 10243]
        
        for port in xbox_ports:
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                    sock.settimeout(1)
                    result = sock.connect_ex((self.target, port))
                    if result == 0:
                        methods[f"tcp_{port}"] = True
                        print(f"✅ TCP/{port}: Responsive")
                    else:
                        print(f"❌ TCP/{port}: No response", end='\r')
            except:
                print(f"⚠️ TCP/{port}: Error", end='\r')
        
        self.results["connectivity"] = methods
        
        # Overall status
        alive_methods = sum(1 for v in methods.values() if v)
        if alive_methods > 0:
            print(f"\n✅ Device detected via {alive_methods} methods")
            return True
        else:
            print(f"\n❌ Device not responding to any probes")
            return False
    
    def xbox_port_scan(self):
        """Xbox-specific port scan"""
        print(f"\n🎮 [XBOX] Gaming Console Port Scan")
        
        # Xbox-specific ports
        xbox_ports = {
            80: "HTTP/Web Interface",
            443: "HTTPS/Secure Web",
            2869: "Xbox Live/UPnP", 
            3074: "Xbox Live Gaming",
            5357: "WS-Discovery",
            10243: "Xbox Live Party",
            1900: "SSDP/UPnP Discovery",
            5353: "mDNS/Bonjour",
            8080: "HTTP Alt/Web Manager",
            16000: "Xbox Live Media",
            1819: "Xbox Live Chat",
            3659: "Xbox Live Matchmaking",
            5000: "UPnP/Discovery",
            7000: "Xbox Live Streaming",
            8612: "Xbox Live Download",
            10001: "Xbox Live Telemetry",
            11460: "Xbox Live Voice",
            15745: "Xbox Live Data",
            21328: "Xbox Live Content"
        }
        
        open_ports = {}
        
        print(f"📡 Scanning {len(xbox_ports)} Xbox-specific ports...")
        
        with ThreadPoolExecutor(max_workers=50) as executor:
            future_to_port = {executor.submit(self.scan_port, port, desc): port 
                            for port, desc in xbox_ports.items()}
            
            for future in as_completed(future_to_port):
                port = future_to_port[future]
                try:
                    is_open, service_info = future.result()
                    if is_open:
                        open_ports[port] = service_info
                        print(f"✅ Port {port}: OPEN - {xbox_ports[port]}")
                except Exception as e:
                    print(f"⚠️  Port {port}: Error - {e}")
        
        self.results["ports"]["xbox_specific"] = open_ports
        print(f"\n📊 Found {len(open_ports)} Xbox-specific ports open")
        
        return open_ports
    
    def scan_port(self, port, description):
        """Scan individual port"""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(0.5)
                result = sock.connect_ex((self.target, port))
                
                if result == 0:
                    # Try to grab banner
                    banner = self.grab_banner(port)
                    return True, {
                        "description": description,
                        "banner": banner,
                        "detected": True
                    }
                else:
                    return False, {"detected": False}
                    
        except Exception as e:
            return False, {"error": str(e)}
    
    def grab_banner(self, port):
        """Grab service banner"""
        banners = {
            80: b"GET / HTTP/1.1\r\nHost: localhost\r\n\r\n",
            443: b"GET / HTTP/1.1\r\nHost: localhost\r\n\r\n",
            2869: b"GET /upnp/rootDesc.xml HTTP/1.1\r\nHost: localhost\r\n\r\n",
            3074: b"\x00\x00\x00\x00",  # Xbox Live handshake
            5357: b"GET / HTTP/1.1\r\nHost: localhost\r\n\r\n"
        }
        
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(2)
                sock.connect((self.target, port))
                
                if port in banners:
                    sock.send(banners[port])
                    banner = sock.recv(1024).decode('utf-8', errors='ignore').strip()
                    return banner[:200] if banner else "No banner"
                else:
                    banner = sock.recv(1024).decode('utf-8', errors='ignore').strip()
                    return banner[:200] if banner else "No banner"
                    
        except Exception as e:
            return f"Banner grab failed: {str(e)}"
    
    def xbox_service_detection(self):
        """Detect Xbox-specific services"""
        print(f"\n🔍 [XBOX] Service Detection")
        
        services = {}
        open_ports = self.results["ports"].get("xbox_specific", {})
        
        for port, info in open_ports.items():
            print(f"🔍 Analyzing service on port {port}...")
            
            # Xbox Live detection
            if port == 3074:
                services["xbox_live"] = self.detect_xbox_live()
            elif port == 2869:
                services["upnp"] = self.detect_upnp_service()
            elif port == 80 or port == 443:
                services["web_interface"] = self.detect_web_interface(port)
            elif port == 5357:
                services["ws_discovery"] = self.detect_ws_discovery()
            
            time.sleep(0.1)  # Small delay between service checks
        
        self.results["services"] = services
        return services
    
    def detect_xbox_live(self):
        """Detect Xbox Live service specifics"""
        print("🎮 Detecting Xbox Live service...")
        
        try:
            # Xbox Live uses custom protocol on port 3074
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(3)
                sock.connect((self.target, 3074))
                
                # Send Xbox Live handshake probe
                xbox_probe = b"\x00\x00\x00\x00\x01\x00\x00\x00\x00\x00\x00\x00"
                sock.send(xbox_probe)
                
                response = sock.recv(1024)
                
                if len(response) > 0:
                    return {
                        "detected": True,
                        "response_size": len(response),
                        "response_hex": response.hex()[:50],
                        "service": "Xbox Live Gaming"
                    }
                else:
                    return {
                        "detected": False,
                        "note": "Port open but no Xbox Live response"
                    }
                    
        except Exception as e:
            return {
                "detected": False,
                "error": str(e)
            }
    
    def detect_upnp_service(self):
        """Detect UPnP service"""
        print("📡 Detecting UPnP service...")
        
        try:
            # UPnP discovery
            upnp_request = (
                "GET /upnp/rootDesc.xml HTTP/1.1\r\n"
                "Host: {}:2869\r\n"
                "User-Agent: Xbox/1.0\r\n"
                "Accept: text/xml\r\n"
                "\r\n"
            ).format(self.target)
            
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(3)
                sock.connect((self.target, 2869))
                sock.send(upnp_request.encode())
                
                response = sock.recv(4096).decode('utf-8', errors='ignore')
                
                if "UPnP" in response or "root" in response:
                    return {
                        "detected": True,
                        "service": "UPnP Device Discovery",
                        "response_contains_upnp": "UPnP" in response,
                        "response_preview": response[:200]
                    }
                else:
                    return {
                        "detected": False,
                        "note": "Port open but not standard UPnP"
                    }
                    
        except Exception as e:
            return {
                "detected": False,
                "error": str(e)
            }
    
    def detect_web_interface(self, port):
        """Detect web management interface"""
        print(f"🌐 Detecting web interface on port {port}...")
        
        try:
            # Try to access web interface
            response = requests.get(f"http://{self.target}:{port}", 
                                  timeout=5, 
                                  headers={'User-Agent': 'XboxConsole/1.0'})
            
            return {
                "detected": True,
                "port": port,
                "status_code": response.status_code,
                "server": response.headers.get('Server', 'Unknown'),
                "title": self.extract_title(response.text),
                "content_length": len(response.content)
            }
            
        except requests.exceptions.RequestException as e:
            return {
                "detected": False,
                "error": str(e)
            }
    
    def detect_ws_discovery(self):
        """Detect WS-Discovery service"""
        print("🔍 Detecting WS-Discovery service...")
        
        try:
            # WS-Discovery is common on Xbox for network discovery
            ws_request = (
                "GET / HTTP/1.1\r\n"
                "Host: {}:5357\r\n"
                "User-Agent: XboxConsole/1.0\r\n"
                "Accept: */*\r\n"
                "\r\n"
            ).format(self.target)
            
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(3)
                sock.connect((self.target, 5357))
                sock.send(ws_request.encode())
                
                response = sock.recv(4096).decode('utf-8', errors='ignore')
                
                if response:
                    return {
                        "detected": True,
                        "service": "WS-Discovery",
                        "response_preview": response[:150]
                    }
                else:
                    return {
                        "detected": False,
                        "note": "Port open but no WS-Discovery response"
                    }
                    
        except Exception as e:
            return {
                "detected": False,
                "error": str(e)
            }
    
    def extract_title(self, html_content):
        """Extract title from HTML"""
        try:
            import re
            title_match = re.search(r'<title[^>]*>([^<]+)</title>', html_content, re.IGNORECASE)
            if title_match:
                return title_match.group(1).strip()
            return "No title"
        except:
            return "Error extracting title"
    
    def xbox_vulnerability_scan(self):
        """Scan for Xbox-specific vulnerabilities"""
        print(f"\n🛡️ [XBOX] Vulnerability Assessment")
        
        vulnerabilities = []
        services = self.results["services"]
        
        # Check for common Xbox vulnerabilities
        if "upnp" in services and services["upnp"]["detected"]:
            vulnerabilities.append({
                "type": "upnp_exposure",
                "severity": "medium",
                "description": "UPnP service exposed - potential for UPnP attacks",
                "port": 2869,
                "recommendation": "Disable UPnP if not needed"
            })
        
        if "xbox_live" in services and services["xbox_live"]["detected"]:
            vulnerabilities.append({
                "type": "xbox_live_exposure",
                "severity": "low",
                "description": "Xbox Live gaming port exposed",
                "port": 3074,
                "recommendation": "Ensure latest Xbox firmware"
            })
        
        # Check for weak web interface
        if "web_interface" in services and services["web_interface"]["detected"]:
            web_info = services["web_interface"]
            if web_info["status_code"] == 200:
                vulnerabilities.append({
                    "type": "web_interface_exposed",
                    "severity": "medium",
                    "description": f"Web interface accessible on port {web_info['port']}",
                    "port": web_info["port"],
                    "recommendation": "Secure web interface with authentication"
                })
        
        # Check for default services
        open_ports = self.results["ports"]["xbox_specific"]
        high_risk_ports = [23, 135, 139, 445, 1433, 3306]  # Common high-risk ports
        
        for port in high_risk_ports:
            if port in open_ports:
                vulnerabilities.append({
                    "type": "high_risk_service",
                    "severity": "high",
                    "description": f"High-risk service on port {port}",
                    "port": port,
                    "recommendation": "Disable or secure this service"
                })
        
        self.results["vulnerabilities"] = vulnerabilities
        
        print(f"📊 Found {len(vulnerabilities)} potential vulnerabilities")
        for vuln in vulnerabilities:
            severity_emoji = "🔴" if vuln["severity"] == "high" else "🟡" if vuln["severity"] == "medium" else "🟢"
            print(f"  {severity_emoji} {vuln['type']} (port {vuln['port']}): {vuln['description']}")
        
        return vulnerabilities
    
    def iot_security_analysis(self):
        """IoT-specific security analysis"""
        print(f"\n🔍 [IoT] Security Analysis")
        
        iot_analysis = {
            "device_type": "Gaming Console (Xbox One)",
            "communication_protocols": [],
            "security_features": [],
            "risks": [],
            "recommendations": []
        }
        
        # Analyze communication protocols
        open_ports = self.results["ports"]["xbox_specific"]
        
        if 80 in open_ports or 443 in open_ports:
            iot_analysis["communication_protocols"].append("HTTP/HTTPS Web Interface")
        
        if 2869 in open_ports:
            iot_analysis["communication_protocols"].append("UPnP Device Discovery")
        
        if 3074 in open_ports:
            iot_analysis["communication_protocols"].append("Xbox Live Gaming Protocol")
        
        if 5357 in open_ports:
            iot_analysis["communication_protocols"].append("WS-Discovery")
        
        # Security features analysis
        if len(open_ports) == 0:
            iot_analysis["security_features"].append("Minimal attack surface")
        
        if 443 in open_ports and 80 not in open_ports:
            iot_analysis["security_features"].append("HTTPS-only web interface")
        
        # Risk assessment
        if 23 in open_ports:
            iot_analysis["risks"].append("Telnet service exposed (unencrypted)")
        
        if 2869 in open_ports:
            iot_analysis["risks"].append("UPnP exposure (potential for attacks)")
        
        if len(open_ports) > 10:
            iot_analysis["risks"].append("Excessive service exposure")
        
        # Recommendations
        if 2869 in open_ports:
            iot_analysis["recommendations"].append("Disable UPnP if not needed")
        
        if 80 in open_ports:
            iot_analysis["recommendations"].append("Enable HTTPS-only access")
        
        iot_analysis["recommendations"].append("Keep Xbox firmware updated")
        iot_analysis["recommendations"].append("Use strong Xbox Live password")
        iot_analysis["recommendations"].append("Enable two-factor authentication")
        
        self.results["iot_analysis"] = iot_analysis
        
        print(f"📋 IoT Analysis Complete:")
        print(f"  🔧 Protocols: {', '.join(iot_analysis['communication_protocols'])}" if iot_analysis['communication_protocols'] else "  🔧 No protocols detected")
        print(f"  🛡️  Security Features: {len(iot_analysis['security_features'])}")
        print(f"  ⚠️  Risks: {len(iot_analysis['risks'])}")
        print(f"  💡 Recommendations: {len(iot_analysis['recommendations'])}")
        
        return iot_analysis
    
    def generate_report(self):
        """Generate comprehensive security report"""
        print(f"\n📄 [REPORT] Generating Security Assessment")
        
        report = {
            "scan_info": {
                "target": self.target,
                "device_name": "Android_WM9ZMM9Q",
                "device_brand": "Microsoft",
                "device_model": "Xbox One",
                "scan_type": "Advanced Security Assessment",
                "timestamp": self.results["timestamp"],
                "scanner_version": "1.0.0"
            },
            "executive_summary": {
                "overall_risk": self.calculate_overall_risk(),
                "key_findings": len(self.results["vulnerabilities"]),
                "open_services": len(self.results["ports"]["xbox_specific"]),
                "recommendations": len(self.results["iot_analysis"]["recommendations"])
            },
            "detailed_results": self.results
        }
        
        # Save report
        report_file = f"xbox_security_report_{self.target}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            with open(report_file, 'w') as f:
                json.dump(report, f, indent=2)
            print(f"✅ Report saved: {report_file}")
            return report_file
        except Exception as e:
            print(f"❌ Report save failed: {e}")
            return None
    
    def calculate_overall_risk(self):
        """Calculate overall risk level"""
        vulnerabilities = self.results["vulnerabilities"]
        
        if not vulnerabilities:
            return "LOW"
        
        high_risk_count = sum(1 for v in vulnerabilities if v["severity"] == "high")
        medium_risk_count = sum(1 for v in vulnerabilities if v["severity"] == "medium")
        
        if high_risk_count > 0:
            return "HIGH"
        elif medium_risk_count > 2:
            return "MEDIUM"
        else:
            return "LOW"
    
    def run_full_assessment(self):
        """Run complete Xbox security assessment"""
        print("🔴 XBOX ONE SECURITY ASSESSMENT")
        print("=" * 50)
        print(f"🎯 Target: {self.target}")
        print(f"📱 Device: Android_WM9ZMM9Q (Microsoft Xbox One)")
        print("⚠️  Advanced gaming console security scan")
        print()
        
        try:
            # Phase 1: Connectivity
            device_alive = self.check_connectivity()
            
            if not device_alive:
                print("\n❌ Device not responding - cannot continue scan")
                print("💡 This might mean:")
                print("  🔌 Device is powered off")
                print("  🛡️  Device is firewalled")
                print("  🌐 Network connectivity issues")
                print("  🔒 Device is on different network segment")
                return None
            
            # Phase 2: Xbox-specific port scan
            open_ports = self.xbox_port_scan()
            
            # Phase 3: Service detection
            services = self.xbox_service_detection()
            
            # Phase 4: Vulnerability assessment
            vulnerabilities = self.xbox_vulnerability_scan()
            
            # Phase 5: IoT analysis
            iot_analysis = self.iot_security_analysis()
            
            # Phase 6: Generate report
            report_file = self.generate_report()
            
            # Final summary
            print(f"\n🎉 Xbox Security Assessment Complete!")
            print(f"📊 Risk Level: {self.calculate_overall_risk()}")
            print(f"🔧 Services Found: {len(services)}")
            print(f"⚠️  Vulnerabilities: {len(vulnerabilities)}")
            print(f"📄 Report: {report_file}")
            
            return self.results
            
        except KeyboardInterrupt:
            print("\n🛑 Assessment interrupted by user")
            return None
        except Exception as e:
            print(f"\n❌ Assessment failed: {e}")
            return None

def main():
    target = "10.34.26.6"  # IP of Android_WM9ZMM9Q Xbox device
    
    print("🎮 MICROSOFT XBOX ONE SECURITY SCANNER")
    print("=" * 60)
    print(f"🎯 Target IP: {target}")
    print(f"📱 Device Name: Android_WM9ZMM9Q")
    print(f"🏢 Manufacturer: Microsoft")
    print(f"🎮 Model: Xbox One")
    print("⚠️  Advanced gaming console penetration test")
    print("⚠️  For authorized security testing only!")
    print()
    
    print("🔧 Available Tools:")
    print(f"  {'✅' if NMAP_AVAILABLE else '❌'} Nmap Integration")
    print(f"  {'✅' if SCAPY_AVAILABLE else '❌'} Scapy Packet Crafting")
    print(f"  {'✅' if IMPACKET_AVAILABLE else '❌'} Impacket Protocol Testing")
    print()
    
    scanner = XboxSecurityScanner(target)
    results = scanner.run_full_assessment()
    
    if results:
        print(f"\n🎉 Scan completed successfully!")
        print(f"📊 Overall Risk: {scanner.calculate_overall_risk()}")
        
        # Quick summary
        open_services = len(results["ports"]["xbox_specific"])
        vulnerabilities = len(results["vulnerabilities"])
        
        print(f"\n📋 Quick Summary:")
        print(f"  🔌 Xbox Services Found: {open_services}")
        print(f"  ⚠️  Security Issues: {vulnerabilities}")
        print(f"  🛡️  Device Status: {'Accessible' if results['connectivity']['icmp'] else 'Firewalled'}")
        
    else:
        print(f"\n❌ Xbox device not accessible from current network")
        print(f"💡 Try scanning from same network segment as the Xbox")

if __name__ == "__main__":
    main()