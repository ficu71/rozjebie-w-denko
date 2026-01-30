#!/usr/bin/env python3
"""
Quick reconnaissance for 10.34.26.6
Fast scan to see what we're dealing with
"""

import sys
import os
import subprocess
import socket
from datetime import datetime

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def quick_scan(target):
    """Quick reconnaissance scan"""
    print(f"⚡ QUICK RECON: {target}")
    print("=" * 40)
    print(f"⏰ Started: {datetime.now()}")
    print()
    
    results = {
        "target": target,
        "timestamp": datetime.now().isoformat(),
        "connectivity": {},
        "ports": {},
        "network": {},
        "classification": "unknown"
    }
    
    # 1. Quick connectivity check
    print("🏓 [1] Connectivity Check")
    try:
        # Fast ping with single packet
        result = subprocess.run(['ping', '-c', '1', '-W', '2', target], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ Host is responsive")
            results["connectivity"]["status"] = "alive"
            
            # Extract ping time
            for line in result.stdout.split('\n'):
                if 'time=' in line:
                    print(f"📊 {line.strip()}")
                    break
        else:
            print("❌ Host not responding to ping")
            results["connectivity"]["status"] = "down"
    except Exception as e:
        print(f"❌ Ping failed: {e}")
        results["connectivity"]["status"] = "error"
    
    print()
    
    # 2. Fast port scan (top 20 ports)
    print("🔌 [2] Fast Port Scan")
    top_ports = [21, 22, 23, 25, 53, 80, 110, 135, 139, 143, 443, 993, 995, 1723, 3306, 3389, 5432, 5900, 8080, 8443]
    
    open_ports = []
    for port in top_ports:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(0.5)  # Very short timeout
                result = sock.connect_ex((target, port))
                if result == 0:
                    open_ports.append(port)
                    print(f"✅ Port {port}: OPEN")
                else:
                    print(f"❌ Port {port}: closed", end='\r')
        except:
            print(f"⚠️  Port {port}: error", end='\r')
    
    print(f"\n📊 Found {len(open_ports)} open ports")
    results["ports"]["open"] = open_ports
    results["ports"]["scanned"] = len(top_ports)
    
    print()
    
    # 3. Try nmap with fast settings
    if len(open_ports) > 0:
        print("🔍 [3] Nmap Fast Scan")
        try:
            result = subprocess.run([
                'nmap', '-F', '-T5', '--max-rtt-timeout', '200ms', 
                '--max-retries', '1', target
            ], capture_output=True, text=True, timeout=15)
            
            if result.returncode == 0:
                print("✅ Nmap scan completed")
                # Show interesting lines
                lines = result.stdout.split('\n')
                for line in lines:
                    if any(word in line.lower() for word in ['open', 'service', 'os']):
                        print(f"📋 {line.strip()}")
                        
                results["nmap_output"] = result.stdout
            else:
                print("❌ Nmap scan failed")
                
        except subprocess.TimeoutExpired:
            print("❌ Nmap timeout")
        except Exception as e:
            print(f"❌ Nmap error: {e}")
    
    print()
    
    # 4. Network classification
    print("🕵️ [4] Network Classification")
    try:
        # Check IP range
        ip_parts = target.split('.')
        first_octet = int(ip_parts[0])
        
        if first_octet == 10:
            print("📋 Private network (RFC 1918)")
            results["network"]["type"] = "private"
        elif first_octet == 172 and 16 <= int(ip_parts[1]) <= 31:
            print("📋 Private network (RFC 1918)")
            results["network"]["type"] = "private"
        elif first_octet == 192 and ip_parts[1] == "168":
            print("📋 Private network (RFC 1918)")
            results["network"]["type"] = "private"
        elif first_octet == 127:
            print("📋 Localhost")
            results["network"]["type"] = "localhost"
        else:
            print("📋 Public IP address")
            results["network"]["type"] = "public"
        
        # Check if it's a common provider range
        if target.startswith("10.34."):
            print("⚠️  This appears to be a 10.34.x.x network range")
            print("💡 Could be: Corporate network, VPN, or cloud infrastructure")
            results["network"]["range"] = "10.34.0.0/16"
            
    except Exception as e:
        print(f"❌ Network classification failed: {e}")
    
    print()
    
    # 5. Final classification
    print("🎯 [5] Target Classification")
    if results["connectivity"]["status"] == "alive":
        if len(open_ports) == 0:
            print("🔒 Classification: STEALTH/HARDENED")
            print("💡 No services exposed - likely well-secured")
            results["classification"] = "stealth"
        elif len(open_ports) <= 3:
            print("🟡 Classification: MEDIUM SECURITY")
            print("💡 Some services exposed - standard security")
            results["classification"] = "medium"
        else:
            print("🔴 Classification: HIGH EXPOSURE")
            print("💡 Many services exposed - potential attack surface")
            results["classification"] = "exposed"
    else:
        print("⚫ Classification: UNREACHABLE")
        print("💡 Host not responding - could be down/firewalled")
        results["classification"] = "unreachable"
    
    return results

def classify_target_type(target, results):
    """Try to classify what type of target this is"""
    print("\n" + "="*40)
    print("🕵️ TARGET INTELLIGENCE")
    print("="*40)
    
    print(f"\n🎯 Analyzing: {target}")
    
    # Network range analysis
    if target.startswith("10.34."):
        print("\n📡 Network Analysis:")
        print("🌐 10.34.0.0/16 range detected")
        print("💡 This could be:")
        print("  ☁️  Cloud infrastructure (AWS, Azure, GCP)")
        print("  🏢 Corporate network")
        print("  🏠 University/institutional network")
        print("  🔒 VPN concentrator")
    
    # Connectivity analysis
    if results["connectivity"]["status"] == "down":
        print("\n🔍 Connectivity Analysis:")
        print("❌ Host is not responding")
        print("💡 Possible reasons:")
        print("  🔥 Host is down/powered off")
        print("  🛡️  Firewall blocking ICMP")
        print("  🌐 Network connectivity issues")
        print("  🔒 Host-based firewall")
        print("  🚫 Access control lists")
    
    # Port analysis
    open_ports = results["ports"]["open"]
    if open_ports:
        print(f"\n🔌 Service Analysis:")
        print(f"📊 {len(open_ports)} services exposed")
        
        # Common service patterns
        web_ports = [p for p in open_ports if p in [80, 443, 8080, 8443]]
        mail_ports = [p for p in open_ports if p in [25, 110, 143, 993, 995]]
        db_ports = [p for p in open_ports if p in [3306, 5432, 1433, 1521]]
        remote_ports = [p for p in open_ports if p in [22, 3389, 5900]]
        
        if web_ports:
            print("  🌐 Web server detected")
        if mail_ports:
            print("  📧 Mail server detected")
        if db_ports:
            print("  🗄️  Database server detected")
        if remote_ports:
            print("  💻 Remote access detected")
        
        if len(open_ports) > 5:
            print("  🎯 Multi-service host - likely server")
        elif len(open_ports) <= 2:
            print("  🖥️  Minimal services - could be workstation")
    else:
        print("\n🔒 Security Analysis:")
        print("✅ No exposed services")
        print("💡 This suggests:")
        print("  🛡️  Well-secured host")
        print("  🔥 Host may be down")
        print("  🚫 Firewall blocking access")
    
    # Final assessment
    print(f"\n🎯 INTELLIGENCE SUMMARY:")
    
    if results["classification"] == "unreachable":
        print("⚫ Status: UNREACHABLE")
        print("📝 This 'gówno' appears to be:")
        print("  💀 Down/powered off")
        print("  🛡️  Heavily firewalled")
        print("  🔒 Not accessible from this network")
        print("\n💡 Recommendations:")
        print("  🔄 Try from different network")
        print("  🔍 Check if target IP is correct")
        print("  ⏰ Try at different time")
        print("  🌐 Check network connectivity")
    else:
        print(f"🟢 Status: {results['classification'].upper()}")
        print("📝 Target appears to be active")
        print("💡 Ready for further testing")
    
    return results["classification"]

def save_quick_report(results):
    """Save quick recon report"""
    report_file = f"quick_recon_{results['target']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    try:
        import json
        with open(report_file, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\n📄 Report saved: {report_file}")
        return report_file
    except Exception as e:
        print(f"\n❌ Report save failed: {e}")
        return None

def main():
    target = "10.34.26.6"
    
    print("⚡ QUICK TARGET ASSESSMENT")
    print("=" * 40)
    print(f"🎯 Target: {target}")
    print("⚠️  Fast reconnaissance scan")
    print()
    
    try:
        # Run quick scan
        results = quick_scan(target)
        
        # Analyze target
        classification = classify_target_type(target, results)
        
        # Save report
        report_file = save_quick_report(results)
        
        print(f"\n🎉 Quick assessment completed!")
        print(f"🎯 Classification: {classification.upper()}")
        if report_file:
            print(f"📄 Report: {report_file}")
        
        # Summary
        print(f"\n📊 SUMMARY:")
        print(f"  🎯 Target: {target}")
        print(f"  📡 Network: {results['network'].get('type', 'unknown')}")
        print(f"  🔌 Open ports: {len(results['ports']['open'])}")
        print(f"  🏷️  Classification: {classification}")
        
    except KeyboardInterrupt:
        print("\n🛑 Scan interrupted")
    except Exception as e:
        print(f"\n❌ Scan failed: {e}")

if __name__ == "__main__":
    main()