#!/usr/bin/env python3
"""
Aggressive Xbox One Scanning
Using advanced techniques to reach the Xbox device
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

try:
    from scapy.all import *
    from scapy.layers.inet import IP, TCP, ICMP, UDP
    from scapy.layers.l2 import ARP, Ether
    SCAPY_AVAILABLE = True
    conf.verb = 0  # Quiet mode
except ImportError:
    SCAPY_AVAILABLE = False

try:
    import nmap
    NMAP_AVAILABLE = True
except ImportError:
    NMAP_AVAILABLE = False

class AggressiveXboxScanner:
    """Aggressive scanner for hard-to-reach Xbox devices"""
    
    def __init__(self, target):
        self.target = target
        self.results = {
            "target": target,
            "device_info": {
                "name": "Android_WM9ZMM9Q",
                "brand": "Microsoft", 
                "model": "Xbox One",
                "type": "Gaming Console/IoT Device"
            },
            "timestamp": datetime.now().isoformat(),
            "scan_methods": {},
            "techniques": {},
            "bypass_attempts": {},
            "os_detection": {},
            "firewall_evasion": {}
        }
    
    def scapy_host_discovery(self):
        """Use Scapy for host discovery"""
        print("🔍 [AGGRESSIVE] Scapy Host Discovery")
        
        if not SCAPY_AVAILABLE:
            print("❌ Scapy not available")
            return False
        
        discovered = False
        
        try:
            print("🚀 Sending ARP requests...")
            # ARP discovery for local network
            arp_request = ARP(pdst=self.target)
            broadcast = Ether(dst="ff:ff:ff:ff:ff:ff")
            arp_packet = broadcast/arp_request
            
            answered, unanswered = srp(arp_packet, timeout=2, verbose=0)
            
            if answered:
                print(f"✅ ARP response received from {self.target}")
                for sent, received in answered:
                    if received.psrc == self.target:
                        print(f"📋 MAC Address: {received.hwsrc}")
                        self.results["scan_methods"]["arp_discovery"] = {
                            "success": True,
                            "mac": received.hwsrc
                        }
                        discovered = True
                        break
            else:
                print("❌ No ARP response")
                self.results["scan_methods"]["arp_discovery"] = {"success": False}
                
        except Exception as e:
            print(f"❌ ARP discovery failed: {e}")
            self.results["scan_methods"]["arp_discovery"] = {"success": False, "error": str(e)}
        
        # ICMP with different packet types
        print("🚀 Testing ICMP variations...")
        icmp_types = [
            (8, 0, "Echo Request"),    # Normal ping
            (13, 0, "Timestamp"),      # Timestamp request
            (15, 0, "Information"),    # Information request
            (17, 0, "Address Mask")    # Address mask request
        ]
        
        for icmp_type, icmp_code, description in icmp_types:
            try:
                icmp_packet = IP(dst=self.target)/ICMP(type=icmp_type, code=icmp_code)
                response = sr1(icmp_packet, timeout=2, verbose=0)
                
                if response and response.haslayer(ICMP):
                    print(f"✅ ICMP {description}: Response received")
                    self.results["scan_methods"][f"icmp_{description.lower().replace(' ', '_')}"] = {
                        "success": True,
                        "type": icmp_type,
                        "code": icmp_code
                    }
                    discovered = True
                    break
                else:
                    print(f"❌ ICMP {description}: No response")
                    
            except Exception as e:
                print(f"⚠️  ICMP {description}: {e}")
        
        return discovered
    
    def tcp_stealth_scan(self):
        """TCP stealth scan using Scapy"""
        print(f"\n🥷 [AGGRESSIVE] TCP Stealth Scan")
        
        if not SCAPY_AVAILABLE:
            print("❌ Scapy not available")
            return {}
        
        # Xbox-specific ports with stealth techniques
        xbox_ports = [80, 443, 2869, 3074, 5357, 10243, 1900, 5353, 8080, 16000, 1819, 3659]
        open_ports = {}
        
        print(f"📡 Scanning {len(xbox_ports)} ports with stealth techniques...")
        
        for port in xbox_ports:
            try:
                # SYN scan (stealth)
                syn_packet = IP(dst=self.target)/TCP(dport=port, flags="S")
                response = sr1(syn_packet, timeout=1, verbose=0)
                
                if response and response.haslayer(TCP):
                    if response[TCP].flags == 0x12:  # SYN-ACK
                        print(f"✅ Port {port}: OPEN (SYN-ACK)")
                        open_ports[port] = {"method": "syn_scan", "status": "open"}
                        
                        # Send RST to close connection
                        rst_packet = IP(dst=self.target)/TCP(dport=port, flags="R")
                        send(rst_packet, verbose=0)
                        
                    elif response[TCP].flags == 0x14:  # RST-ACK
                        print(f"❌ Port {port}: Closed (RST-ACK)")
                        
                elif response is None:
                    print(f"🛡️  Port {port}: Filtered (no response)")
                    open_ports[port] = {"method": "syn_scan", "status": "filtered"}
                    
            except Exception as e:
                print(f"⚠️  Port {port}: Error - {e}")
        
        self.results["techniques"]["tcp_stealth"] = open_ports
        print(f"\n📊 Stealth scan found {len(open_ports)} interesting ports")
        return open_ports
    
    def udp_discovery_scan(self):
        """UDP discovery scan for Xbox services"""
        print(f"\n📡 [AGGRESSIVE] UDP Discovery Scan")
        
        if not SCAPY_AVAILABLE:
            print("❌ Scapy not available")
            return {}
        
        # Xbox UDP services
        udp_services = {
            88: "Kerberos",
            123: "NTP", 
            137: "NetBIOS",
            138: "NetBIOS",
            161: "SNMP",
            500: "ISAKMP",
            1900: "SSDP/UPnP",
            3074: "Xbox Live Gaming",
            3544: "Teredo",
            4500: "IPSec NAT-T",
            5353: "mDNS/Bonjour",
            10280: "Xbox Live Media"
        }
        
        udp_results = {}
        
        print(f"🔍 Scanning {len(udp_services)} UDP services...")
        
        for port, service in udp_services.items():
            try:
                # UDP scan
                udp_packet = IP(dst=self.target)/UDP(dport=port)
                response = sr1(udp_packet, timeout=2, verbose=0)
                
                if response is None:
                    print(f"✅ Port {port}/UDP: {service} - Open/filtered")
                    udp_results[port] = {"service": service, "status": "open/filtered"}
                elif response.haslayer(ICMP):
                    if response[ICMP].type == 3 and response[ICMP].code == 3:
                        print(f"❌ Port {port}/UDP: {service} - Closed")
                    else:
                        print(f"🛡️  Port {port}/UDP: {service} - Filtered")
                        udp_results[port] = {"service": service, "status": "filtered"}
                        
            except Exception as e:
                print(f"⚠️  Port {port}/UDP: {service} - Error: {e}")
        
        self.results["techniques"]["udp_discovery"] = udp_results
        print(f"\n📊 UDP scan found {len(udp_results)} interesting services")
        return udp_results
    
    def firewall_evasion_techniques(self):
        """Advanced firewall evasion techniques"""
        print(f"\n🛡️ [AGGRESSIVE] Firewall Evasion")
        
        evasion_results = {}
        
        # Technique 1: Fragmented packets
        print("📦 Testing fragmented packets...")
        try:
            if SCAPY_AVAILABLE:
                # Fragmented TCP SYN
                frag_packet = IP(dst=self.target, flags="MF")/TCP(dport=80, flags="S")
                response = sr1(frag_packet, timeout=2, verbose=0)
                
                if response:
                    print("✅ Fragmented packets: Response received")
                    evasion_results["fragmentation"] = {"success": True}
                else:
                    print("❌ Fragmented packets: No response")
                    evasion_results["fragmentation"] = {"success": False}
        except Exception as e:
            print(f"⚠️  Fragmentation test: {e}")
        
        # Technique 2: Different TTL values
        print("⏱️ Testing TTL manipulation...")
        ttl_values = [1, 16, 32, 64, 128, 255]
        ttl_results = {}
        
        for ttl in ttl_values:
            try:
                if SCAPY_AVAILABLE:
                    ttl_packet = IP(dst=self.target, ttl=ttl)/TCP(dport=80, flags="S")
                    response = sr1(ttl_packet, timeout=1, verbose=0)
                    
                    if response:
                        print(f"✅ TTL {ttl}: Response received")
                        ttl_results[ttl] = {"response": True}
                    else:
                        print(f"❌ TTL {ttl}: No response")
                        ttl_results[ttl] = {"response": False}
                        
            except Exception as e:
                print(f"⚠️  TTL {ttl}: {e}")
        
        evasion_results["ttl_manipulation"] = ttl_results
        
        # Technique 3: Source port manipulation
        print("🔀 Testing source port manipulation...")
        source_ports = [20, 53, 67, 68, 123, 161, 389, 443]
        source_results = {}
        
        for src_port in source_ports:
            try:
                if SCAPY_AVAILABLE:
                    src_packet = IP(dst=self.target)/TCP(sport=src_port, dport=80, flags="S")
                    response = sr1(src_packet, timeout=1, verbose=0)
                    
                    if response:
                        print(f"✅ Source port {src_port}: Response")
                        source_results[src_port] = {"response": True}
                    else:
                        print(f"❌ Source port {src_port}: No response")
                        source_results[src_port] = {"response": False}
                        
            except Exception as e:
                print(f"⚠️  Source port {src_port}: {e}")
        
        evasion_results["source_port_manipulation"] = source_results
        
        # Technique 4: Different packet sizes
        print("📏 Testing packet size manipulation...")
        packet_sizes = [64, 512, 1024, 1500]
        size_results = {}
        
        for size in packet_sizes:
            try:
                if SCAPY_AVAILABLE:
                    payload = b"X" * size
                    size_packet = IP(dst=self.target)/TCP(dport=80, flags="S")/payload
                    response = sr1(size_packet, timeout=1, verbose=0)
                    
                    if response:
                        print(f"✅ Size {size}: Response received")
                        size_results[size] = {"response": True}
                    else:
                        print(f"❌ Size {size}: No response")
                        size_results[size] = {"response": False}
                        
            except Exception as e:
                print(f"⚠️  Size {size}: {e}")
        
        evasion_results["packet_size_manipulation"] = size_results
        
        self.results["firewall_evasion"] = evasion_results
        
        # Count successful evasions
        successful_evasions = sum(1 for method, results in evasion_results.items() 
                                if isinstance(results, dict) and results.get("success", False))
        
        print(f"\n📊 Firewall evasion: {successful_evasions} techniques successful")
        return evasion_results
    
    def nmap_advanced_scan(self):
        """Advanced nmap scanning techniques"""
        print(f"\n🔍 [AGGRESSIVE] Advanced Nmap Scan")
        
        if not NMAP_AVAILABLE:
            print("❌ Nmap not available")
            return {}
        
        try:
            nm = nmap.PortScanner()
            
            # Multiple scan types
            scan_types = {
                "syn_scan": "-sS -T5 --max-rtt-timeout 200ms",
                "ack_scan": "-sA -T5",
                "fin_scan": "-sF -T5", 
                "xmas_scan": "-sX -T5",
                "null_scan": "-sN -T5",
                "udp_scan": "-sU -T5",
                "version_scan": "-sV -T5",
                "os_detection": "-O --osscan-guess"
            }
            
            nmap_results = {}
            
            for scan_name, scan_args in scan_types.items():
                try:
                    print(f"🚀 Running {scan_name}: {scan_args}")
                    
                    if scan_name == "udp_scan":
                        # UDP scan only common ports for speed
                        nm.scan(self.target, arguments=f"{scan_args} -p 88,123,137,138,161,500,1900,3074,5353")
                    else:
                        # TCP scans on Xbox ports
                        nm.scan(self.target, arguments=f"{scan_args} -p 80,443,2869,3074,5357,10243")
                    
                    if self.target in nm.all_hosts():
                        host_info = nm[self.target]
                        nmap_results[scan_name] = {
                            "state": host_info.state(),
                            "protocols": host_info.all_protocols(),
                            "ports": {}
                        }
                        
                        for proto in host_info.all_protocols():
                            ports = host_info[proto].keys()
                            for port in ports:
                                port_info = host_info[proto][port]
                                nmap_results[scan_name]["ports"][port] = {
                                    "state": port_info["state"],
                                    "name": port_info.get("name", ""),
                                    "product": port_info.get("product", ""),
                                    "version": port_info.get("version", "")
                                }
                        
                        print(f"✅ {scan_name}: Completed")
                        
                        # Show interesting results
                        for port, info in nmap_results[scan_name]["ports"].items():
                            if info["state"] == "open":
                                print(f"  🎯 Port {port}: OPEN - {info['name']} {info['product']}")
                        
                    else:
                        print(f"❌ {scan_name}: No results")
                        nmap_results[scan_name] = {"error": "No results"}
                        
                except Exception as e:
                    print(f"⚠️  {scan_name}: {e}")
                    nmap_results[scan_name] = {"error": str(e)}
            
            self.results["techniques"]["nmap_advanced"] = nmap_results
            print(f"\n📊 Advanced nmap completed")
            return nmap_results
            
        except Exception as e:
            print(f"❌ Nmap advanced scan failed: {e}")
            return {}
    
    def xbox_specific_probes(self):
        """Xbox-specific protocol probes"""
        print(f"\n🎮 [AGGRESSIVE] Xbox-Specific Probes")
        
        xbox_results = {}
        
        # Xbox Live protocol probe
        print("🎮 Probing Xbox Live protocol...")
        try:
            if SCAPY_AVAILABLE:
                # Xbox Live uses custom binary protocol
                xbox_live_probe = IP(dst=self.target)/TCP(dport=3074)/b"\x00\x00\x00\x00\x01\x00\x00\x00"
                response = sr1(xbox_live_probe, timeout=2, verbose=0)
                
                if response:
                    print("✅ Xbox Live: Protocol response received")
                    xbox_results["xbox_live_probe"] = {
                        "success": True,
                        "response_size": len(response),
                        "response_hex": bytes(response).hex()[:50]
                    }
                else:
                    print("❌ Xbox Live: No protocol response")
                    xbox_results["xbox_live_probe"] = {"success": False}
        except Exception as e:
            print(f"⚠️  Xbox Live probe: {e}")
        
        # UPnP probe
        print("📡 Probing UPnP service...")
        try:
            upnp_probe = (
                "M-SEARCH * HTTP/1.1\r\n"
                "HOST: 239.255.255.250:1900\r\n"
                "MAN: \"ssdp:discover\"\r\n"
                "MX: 3\r\n"
                "ST: upnp:rootdevice\r\n"
                "\r\n"
            )
            
            if SCAPY_AVAILABLE:
                upnp_packet = IP(dst=self.target)/UDP(dport=1900)/upnp_probe
                response = sr1(upnp_packet, timeout=3, verbose=0)
                
                if response:
                    print("✅ UPnP: Response received")
                    xbox_results["upnp_probe"] = {
                        "success": True,
                        "response": str(response)[:200]
                    }
                else:
                    print("❌ UPnP: No response")
                    
        except Exception as e:
            print(f"⚠️  UPnP probe: {e}")
        
        # Xbox SmartGlass probe
        print("📱 Probing Xbox SmartGlass...")
        try:
            smartglass_ports = [8000, 8080, 8081, 9080]
            for port in smartglass_ports:
                try:
                    if SCAPY_AVAILABLE:
                        sg_probe = IP(dst=self.target)/TCP(dport=port, flags="S")
                        response = sr1(sg_probe, timeout=1, verbose=0)
                        
                        if response and response.haslayer(TCP) and response[TCP].flags == 0x12:
                            print(f"✅ SmartGlass: Port {port} responsive")
                            xbox_results[f"smartglass_port_{port}"] = {"responsive": True}
                            # Send RST to close
                            rst = IP(dst=self.target)/TCP(dport=port, flags="R")
                            send(rst, verbose=0)
                            break
                except:
                    continue
                    
        except Exception as e:
            print(f"⚠️  SmartGlass probe: {e}")
        
        self.results["xbox_specific_probes"] = xbox_results
        print(f"\n📊 Xbox-specific probes completed")
        return xbox_results
    
    def analyze_results(self):
        """Analyze all scan results"""
        print(f"\n🔬 [ANALYSIS] Result Analysis")
        
        analysis = {
            "device_reachability": "unreachable",
            "firewall_presence": "unknown",
            "network_segmentation": "unknown",
            "recommendations": []
        }
        
        # Check all scan methods
        successful_methods = 0
        total_methods = 0
        
        for method, results in self.results["scan_methods"].items():
            total_methods += 1
            if isinstance(results, dict) and results.get("success", False):
                successful_methods += 1
        
        for method, results in self.results["techniques"].items():
            if isinstance(results, dict):
                for technique, data in results.items():
                    total_methods += 1
                    if isinstance(data, dict) and data.get("status") == "open":
                        successful_methods += 1
        
        # Device reachability analysis
        if successful_methods > 0:
            analysis["device_reachability"] = "partially_reachable"
            print("🟡 Device is partially reachable")
        else:
            analysis["device_reachability"] = "unreachable"
            print("❌ Device is unreachable")
        
        # Firewall analysis
        evasion_results = self.results.get("firewall_evasion", {})
        successful_evasions = sum(1 for method, results in evasion_results.items() 
                                if isinstance(results, dict) and results.get("success", False))
        
        if successful_evasions > 0:
            analysis["firewall_presence"] = "detected"
            print("🛡️  Firewall detected")
        else:
            analysis["firewall_presence"] = "not_detected"
            print("✅ No obvious firewall detected")
        
        # Network segmentation analysis
        if self.target.startswith("10."):
            analysis["network_segmentation"] = "private_network"
            print("🌐 Target in private network segment")
        
        # Recommendations based on analysis
        if analysis["device_reachability"] == "unreachable":
            analysis["recommendations"].extend([
                "Try scanning from same network segment",
                "Check if device is powered on",
                "Verify network connectivity",
                "Try different scanning times"
            ])
        
        if analysis["firewall_presence"] == "detected":
            analysis["recommendations"].extend([
                "Use advanced evasion techniques",
                "Try different source ports",
                "Use fragmented packets",
                "Consider insider access"
            ])
        
        analysis["recommendations"].extend([
            "Update Xbox firmware regularly",
            "Monitor network traffic for anomalies",
            "Use strong Xbox Live passwords",
            "Enable two-factor authentication"
        ])
        
        self.results["analysis"] = analysis
        
        print(f"\n📊 Analysis Summary:")
        print(f"  🎯 Reachability: {analysis['device_reachability']}")
        print(f"  🛡️  Firewall: {analysis['firewall_presence']}")
        print(f"  🌐 Network: {analysis['network_segmentation']}")
        print(f"  💡 Recommendations: {len(analysis['recommendations'])}")
        
        return analysis
    
    def generate_aggressive_report(self):
        """Generate comprehensive aggressive scan report"""
        print(f"\n📄 [REPORT] Generating Aggressive Scan Report")
        
        self.analyze_results()
        
        report = {
            "scan_info": {
                "target": self.target,
                "device_name": "Android_WM9ZMM9Q",
                "device_brand": "Microsoft",
                "device_model": "Xbox One",
                "scan_type": "Aggressive Security Assessment",
                "timestamp": self.results["timestamp"],
                "scanner_tools": {
                    "scapy": SCAPY_AVAILABLE,
                    "nmap": NMAP_AVAILABLE
                }
            },
            "executive_summary": {
                "device_reachability": self.results["analysis"]["device_reachability"],
                "firewall_status": self.results["analysis"]["firewall_presence"],
                "scan_methods_attempted": len(self.results["scan_methods"]) + len(self.results["techniques"]),
                "successful_methods": sum(1 for method, results in self.results["scan_methods"].items() 
                                        if isinstance(results, dict) and results.get("success", False)),
                "recommendations_count": len(self.results["analysis"]["recommendations"])
            },
            "detailed_technical_results": self.results
        }
        
        # Save report
        report_file = f"aggressive_xbox_scan_{self.target}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            with open(report_file, 'w') as f:
                json.dump(report, f, indent=2)
            print(f"✅ Aggressive report saved: {report_file}")
            return report_file
        except Exception as e:
            print(f"❌ Report save failed: {e}")
            return None
    
    def run_aggressive_assessment(self):
        """Run complete aggressive assessment"""
        print("🔥 AGGRESSIVE XBOX ONE ASSESSMENT")
        print("=" * 60)
        print(f"🎯 Target: {self.target}")
        print(f"📱 Device: Android_WM9ZMM9Q (Microsoft Xbox One)")
        print("⚠️  Using advanced evasion techniques")
        print("⚠️  Multiple scanning methodologies")
        print()
        
        print(f"🔧 Tools Available:")
        print(f"  {'✅' if SCAPY_AVAILABLE else '❌'} Scapy Packet Crafting")
        print(f"  {'✅' if NMAP_AVAILABLE else '❌'} Nmap Integration")
        print()
        
        try:
            # Phase 1: Aggressive host discovery
            print("🚀 Phase 1: Host Discovery")
            device_found = self.scapy_host_discovery()
            
            # Phase 2: TCP stealth scanning
            print(f"\n🚀 Phase 2: TCP Stealth Scan")
            tcp_results = self.tcp_stealth_scan()
            
            # Phase 3: UDP discovery
            print(f"\n🚀 Phase 3: UDP Discovery")
            udp_results = self.udp_discovery_scan()
            
            # Phase 4: Firewall evasion
            print(f"\n🚀 Phase 4: Firewall Evasion")
            evasion_results = self.firewall_evasion_techniques()
            
            # Phase 5: Advanced nmap
            print(f"\n🚀 Phase 5: Advanced Nmap")
            nmap_results = self.nmap_advanced_scan()
            
            # Phase 6: Xbox-specific probes
            print(f"\n🚀 Phase 6: Xbox-Specific Probes")
            xbox_results = self.xbox_specific_probes()
            
            # Generate final report
            report_file = self.generate_aggressive_report()
            
            # Final summary
            print(f"\n🎉 Aggressive Assessment Complete!")
            print(f"📊 Device Status: {self.results['analysis']['device_reachability']}")
            print(f"🛡️  Firewall: {self.results['analysis']['firewall_presence']}")
            print(f"📄 Report: {report_file}")
            
            # Show key findings
            open_services = len([p for p in tcp_results.values() if p.get("status") == "open"]) + \
                          len([p for p in udp_results.values() if p.get("status") == "open/filtered"])
            
            print(f"\n📋 Key Findings:")
            print(f"  🔌 Services Detected: {open_services}")
            print(f"  🛡️  Firewall Evasion: {sum(1 for method, results in evasion_results.items() if isinstance(results, dict) and results.get('success', False))} successful")
            print(f"  🎮 Xbox-Specific: {'Found' if any(xbox_results.values()) else 'Not found'}")
            
            return self.results
            
        except KeyboardInterrupt:
            print("\n🛑 Aggressive assessment interrupted")
            return None
        except Exception as e:
            print(f"\n❌ Aggressive assessment failed: {e}")
            return None

def main():
    target = "10.34.26.6"  # Android_WM9ZMM9Q Xbox device
    
    print("🔥 AGGRESSIVE XBOX ONE SECURITY SCAN")
    print("=" * 60)
    print(f"🎯 Target: {target}")
    print(f"📱 Device: Android_WM9ZMM9Q")
    print(f"🏢 Manufacturer: Microsoft")
    print(f"🎮 Model: Xbox One")
    print("⚠️  Advanced firewall evasion techniques")
    print("⚠️  Multi-vector scanning approach")
    print("⚠️  Gaming console specific probes")
    print()
    
    scanner = AggressiveXboxScanner(target)
    results = scanner.run_aggressive_assessment()
    
    if results:
        print(f"\n🎉 Aggressive scan completed successfully!")
        analysis = results.get("analysis", {})
        print(f"📊 Final Assessment:")
        print(f"  🎯 Reachability: {analysis.get('device_reachability', 'unknown')}")
        print(f"  🛡️  Firewall Status: {analysis.get('firewall_presence', 'unknown')}")
        print(f"  💡 Recommendations: {len(analysis.get('recommendations', []))}")
        
        # Show what we discovered
        tcp_open = len([p for p in results.get("techniques", {}).get("tcp_stealth", {}).values() 
                       if isinstance(p, dict) and p.get("status") == "open"])
        udp_open = len([p for p in results.get("techniques", {}).get("udp_discovery", {}).values() 
                       if isinstance(p, dict) and p.get("status") == "open/filtered"])
        
        print(f"\n📋 Discovery Summary:")
        print(f"  🔌 TCP Services: {tcp_open}")
        print(f"  📡 UDP Services: {udp_open}")
        print(f"  🎮 Xbox-Specific: {'Detected' if results.get('xbox_specific_probes') else 'Not detected'}")
        
    else:
        print(f"\n❌ Xbox device remains unreachable")
        print(f"💡 This 'gówno' (Xbox) appears to be:")
        print(f"  🔥 Powered off or in sleep mode")
        print(f"  🛡️  Behind firewall/network security")
        print(f"  🔒 On isolated network segment")
        print(f"  🌐 Inaccessible from current location")
        print(f"\n💡 Try:")
        print(f"  🔄 Same network scanning (10.34.x.x)")
        print(f"  ⏰ Different time of day")
        print(f"  🔍 Internal network access")
        print(f"  📱 Direct connection to device")

if __name__ == "__main__":
    main()