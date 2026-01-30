#!/usr/bin/env python3
"""
Deep reconnaissance for 10.34.26.6
More aggressive scanning techniques
"""

import sys
import os
import subprocess
import socket
import requests
from datetime import datetime
import time

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def aggressive_scan(target):
    """More aggressive scanning techniques"""
    print(f"🔥 DEEP RECONNAISSANCE: {target}")
    print("=" * 60)
    print("⚠️  Using aggressive techniques...")
    print()
    
    results = {
        "target": target,
        "timestamp": datetime.now().isoformat(),
        "network_range": "",
        "nmap_scan": {},
        "traceroute": [],
        "reverse_dns": [],
        "banner_grabbing": {},
        "os_detection": "",
        "firewall_detection": False
    }
    
    # 1. Network range analysis
    print("🌐 [PHASE 1] Network Range Analysis")
    try:
        # Extract network from IP
        ip_parts = target.split('.')
        network = f"{ip_parts[0]}.{ip_parts[1]}.{ip_parts[2]}.0/24"
        results["network_range"] = network
        print(f"📋 Target network: {network}")
        
        # Quick ping sweep of the network
        print(f"🎯 Scanning network {network}...")
        active_hosts = []
        
        for i in range(1, 255, 10):  # Sample every 10th host for speed
            test_ip = f"{ip_parts[0]}.{ip_parts[1]}.{ip_parts[2]}.{i}"
            try:
                result = subprocess.run(['ping', '-c', '1', '-W', '1', test_ip], 
                                      capture_output=True, text=True, timeout=2)
                if result.returncode == 0:
                    active_hosts.append(test_ip)
                    print(f"✅ {test_ip} is alive")
                else:
                    print(f"❌ {test_ip} down", end='\r')
            except:
                pass
        
        print(f"\n📊 Found {len(active_hosts)} active hosts in network")
        results["active_hosts"] = active_hosts
        
    except Exception as e:
        print(f"❌ Network analysis failed: {e}")
    
    print()
    
    # 2. Nmap aggressive scan
    print("🔍 [PHASE 2] Nmap Aggressive Scan")
    try:
        print("🚀 Running nmap -sS -sV -O -Pn...")
        result = subprocess.run([
            'nmap', '-sS', '-sV', '-O', '-Pn', '--top-ports', '1000', 
            '-T4', '--max-rtt-timeout', '500ms', target
        ], capture_output=True, text=True, timeout=120)
        
        if result.returncode == 0:
            print("✅ Nmap scan completed")
            print("📋 Results:")
            
            # Parse nmap output
            nmap_lines = result.stdout.split('\n')
            for line in nmap_lines:
                if any(keyword in line.lower() for keyword in ['open', 'service', 'os', 'running']):
                    print(f"  {line.strip()}")
            
            results["nmap_scan"] = {
                "status": "completed",
                "output": result.stdout,
                "error": result.stderr
            }
        else:
            print(f"❌ Nmap scan failed: {result.stderr}")
            results["nmap_scan"] = {"status": "failed", "error": result.stderr}
            
    except subprocess.TimeoutExpired:
        print("❌ Nmap scan timeout")
        results["nmap_scan"] = {"status": "timeout", "error": "Scan took too long"}
    except Exception as e:
        print(f"❌ Nmap scan error: {e}")
        results["nmap_scan"] = {"status": "error", "error": str(e)}
    
    print()
    
    # 3. Traceroute
    print("🛤️ [PHASE 3] Traceroute Analysis")
    try:
        result = subprocess.run(['traceroute', '-m', '10', '-w', '2', target], 
                              capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("✅ Traceroute completed")
            traceroute_lines = result.stdout.strip().split('\n')[1:]  # Skip header
            
            for i, line in enumerate(traceroute_lines[:5]):  # Show first 5 hops
                print(f"  {line.strip()}")
                
            results["traceroute"] = traceroute_lines
        else:
            print(f"❌ Traceroute failed: {result.stderr}")
            
    except Exception as e:
        print(f"❌ Traceroute error: {e}")
    
    print()
    
    # 4. Reverse DNS lookup
    print("🔍 [PHASE 4] Reverse DNS & WHOIS")
    try:
        # Try reverse DNS for multiple IPs in the range
        ip_parts = target.split('.')
        reverse_dns = []
        
        for i in range(1, 11):  # Check first 10 IPs
            test_ip = f"{ip_parts[0]}.{ip_parts[1]}.{ip_parts[2]}.{i}"
            try:
                hostname = socket.gethostbyaddr(test_ip)
                if hostname[0] != test_ip:  # If we got a real hostname
                    reverse_dns.append({"ip": test_ip, "hostname": hostname[0]})
                    print(f"✅ {test_ip} -> {hostname[0]}")
            except:
                pass
        
        results["reverse_dns"] = reverse_dns
        print(f"📋 Found {len(reverse_dns)} reverse DNS entries")
        
        # Try whois for the IP range
        try:
            import ipwhois
            from ipwhois import IPWhois
            
            obj = IPWhois(target)
            whois_result = obj.lookup_rdap()
            
            if whois_result:
                print(f"🏢 Network: {whois_result.get('network', {}).get('name', 'Unknown')}")
                print(f"📋 Organization: {whois_result.get('network', {}).get('org', 'Unknown')}")
                print(f"🌍 Country: {whois_result.get('network', {}).get('country', 'Unknown')}")
                
                results["whois_info"] = whois_result
                
        except ImportError:
            print("⚠️  ipwhois module not available")
            
            # Fallback to basic whois
            try:
                result = subprocess.run(['whois', target], capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    whois_lines = result.stdout.split('\n')[:10]  # First 10 lines
                    print("📋 Basic WHOIS info:")
                    for line in whois_lines:
                        if any(keyword in line.lower() for keyword in ['netname', 'orgname', 'country', 'descr']):
                            print(f"  {line.strip()}")
                            
                    results["whois_basic"] = result.stdout
            except:
                pass
                
    except Exception as e:
        print(f"❌ Reverse DNS failed: {e}")
    
    print()
    
    # 5. Firewall detection
    print("🛡️ [PHASE 5] Firewall Detection")
    try:
        # Check for common firewall responses
        print("🔍 Testing for firewall presence...")
        
        # Send packets to closed ports and analyze responses
        firewall_detected = False
        closed_port_responses = []
        
        test_ports = [81, 82, 444, 445, 8081, 8082]  # Likely closed ports
        
        for port in test_ports:
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                    sock.settimeout(2)
                    result = sock.connect_ex((target, port))
                    
                    if result == 111:  # Connection refused
                        closed_port_responses.append(f"Port {port}: Connection refused")
                    elif result == 113:  # No route to host
                        closed_port_responses.append(f"Port {port}: No route to host")
                    elif result == 110:  # Timed out
                        closed_port_responses.append(f"Port {port}: Timed out (possible firewall)")
                        firewall_detected = True
                    else:
                        closed_port_responses.append(f"Port {port}: Error {result}")
                        
            except Exception as e:
                closed_port_responses.append(f"Port {port}: Exception - {e}")
        
        if firewall_detected:
            print("⚠️  Firewall detected (timeout responses)")
            results["firewall_detection"] = True
        else:
            print("✅ No obvious firewall detected")
            results["firewall_detection"] = False
            
        print(f"📋 Port response analysis:")
        for response in closed_port_responses[:3]:  # Show first 3
            print(f"  {response}")
            
    except Exception as e:
        print(f"❌ Firewall detection failed: {e}")
    
    return results

def analyze_aggressive_results(results):
    """Analyze aggressive scan results"""
    print("\n" + "="*60)
    print("🔬 AGGRESSIVE ANALYSIS")
    print("="*60)
    
    target = results["target"]
    
    print(f"\n🎯 Deep Analysis: {target}")
    
    # Network analysis
    if "active_hosts" in results:
        active_count = len(results["active_hosts"])
        print(f"\n🌐 Network Activity: {active_count} hosts active")
        if active_count > 0:
            print("📋 Active hosts in subnet:")
            for host in results["active_hosts"][:5]:
                print(f"  ✅ {host}")
    
    # Nmap results analysis
    nmap_output = results["nmap_scan"].get("output", "")
    if nmap_output:
        print(f"\n🔍 Nmap Insights:")
        
        # Look for OS detection
        if "OS:" in nmap_output or "Running:" in nmap_output:
            print("  🖥️  Operating system detected")
            
        # Look for services
        service_lines = [line for line in nmap_output.split('\n') if 'open' in line and '/' in line]
        if service_lines:
            print(f"  🔌 Found {len(service_lines)} services")
            for line in service_lines[:3]:
                print(f"    {line.strip()}")
    
    # Traceroute analysis
    if results["traceroute"]:
        print(f"\n🛤️  Network Path: {len(results['traceroute'])} hops detected")
        
    # Reverse DNS analysis
    if results["reverse_dns"]:
        print(f"\n🔍 DNS Discovery: {len(results['reverse_dns'])} hostnames found")
        for entry in results["reverse_dns"][:3]:
            print(f"  📋 {entry['ip']} -> {entry['hostname']}")
    
    # WHOIS analysis
    whois_info = results.get("whois_info", {})
    if whois_info:
        network_info = whois_info.get('network', {})
        if network_info:
            print(f"\n🏢 Network Ownership:")
            print(f"  📋 Network: {network_info.get('name', 'Unknown')}")
            print(f"  🏪 Organization: {network_info.get('org', 'Unknown')}")
            print(f"  🌍 Country: {network_info.get('country', 'Unknown')}")
            
            # Check if it's a known provider
            org_name = network_info.get('org', '').lower()
            if any(provider in org_name for provider in ['amazon', 'google', 'microsoft', 'cloud']):
                print("  ☁️  Appears to be cloud infrastructure")
            elif any(provider in org_name for provider in ['comcast', 'verizon', 'at&t']):
                print("  🏠 Appears to be ISP/Residential")
            else:
                print("  🏢 Appears to be corporate/educational")
    
    # Firewall analysis
    if results["firewall_detection"]:
        print(f"\n🛡️  Firewall Status: DETECTED")
        print("  ⚠️  Target is protected by firewall")
        print("  💡 Consider advanced evasion techniques")
    else:
        print(f"\n🛡️  Firewall Status: Not detected")
        print("  ✅ Direct access possible")
    
    # Overall assessment
    print(f"\n🎯 OVERALL ASSESSMENT:")
    
    if results["firewall_detection"]:
        print("  🟡 MEDIUM DIFFICULTY - Firewall present")
    elif len(results.get("active_hosts", [])) > 5:
        print("  🟢 EASY TARGET - Active network, no firewall")
    else:
        print("  🔴 HARD TARGET - Minimal attack surface")
    
    return "MEDIUM" if results["firewall_detection"] else "LOW"

def main():
    target = "10.34.26.6"
    
    print("🔥 AGGRESSIVE RED TEAM RECON")
    print("=" * 60)
    print(f"🎯 Target: {target}")
    print("⚠️  Using advanced techniques...")
    print("⚠️  For authorized testing only!")
    print()
    
    try:
        # Run aggressive reconnaissance
        results = aggressive_scan(target)
        
        # Analyze results
        risk_level = analyze_aggressive_results(results)
        
        print(f"\n🎉 Aggressive reconnaissance completed!")
        print(f"📊 Risk Assessment: {risk_level}")
        
        # Save detailed report
        report_file = f"aggressive_report_{target}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        try:
            import json
            with open(report_file, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            print(f"📄 Detailed report saved: {report_file}")
        except Exception as e:
            print(f"❌ Report save failed: {e}")
            
    except KeyboardInterrupt:
        print("\n🛑 Aggressive scan interrupted by user")
    except Exception as e:
        print(f"\n❌ Aggressive scan failed: {e}")

if __name__ == "__main__":
    main()