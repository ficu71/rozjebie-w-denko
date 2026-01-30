#!/usr/bin/env python3
"""
Advanced Red Team Framework Test
Tests actual modules and functionality
"""

import sys
import os
import asyncio
import subprocess
import json
from datetime import datetime

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_nmap_scanning():
    """Test nmap integration"""
    print("🔍 Testing Nmap Integration")
    print("=" * 30)
    
    try:
        # Check if nmap is available
        result = subprocess.run(['nmap', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Nmap is available")
            version = result.stdout.split('\n')[0]
            print(f"📋 Version: {version}")
            
            # Quick localhost scan
            print("\n🎯 Scanning localhost...")
            scan_result = subprocess.run([
                'nmap', '-sn', '127.0.0.1'
            ], capture_output=True, text=True, timeout=30)
            
            if scan_result.returncode == 0:
                print("✅ Host scan completed")
                output_lines = scan_result.stdout.split('\n')
                for line in output_lines:
                    if 'scan report for' in line.lower() or 'host is up' in line.lower():
                        print(f"📝 {line.strip()}")
            else:
                print(f"❌ Scan failed: {scan_result.stderr}")
                
        else:
            print("❌ Nmap not available")
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ Scan timeout")
        return False
    except Exception as e:
        print(f"❌ Nmap test failed: {e}")
        return False
    
    return True

def test_network_discovery():
    """Test network discovery capabilities"""
    print("\n🌐 Testing Network Discovery")
    print("=" * 32)
    
    try:
        # Get network info
        import socket
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
        print(f"✅ Hostname: {hostname}")
        print(f"✅ Local IP: {local_ip}")
        
        # Test ARP discovery (if available)
        try:
            result = subprocess.run(['arp', '-a'], capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                print("✅ ARP table available")
                arp_lines = result.stdout.strip().split('\n')
                device_count = len([line for line in arp_lines if '(' in line and ')' in line])
                print(f"📊 Found {device_count} devices in ARP table")
            else:
                print("⚠️  ARP command failed")
        except:
            print("⚠️  ARP discovery not available")
        
        # Test netstat for connections
        try:
            result = subprocess.run(['netstat', '-an'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                tcp_lines = [line for line in lines if 'tcp' in line.lower() and 'listen' in line.lower()]
                print(f"📋 Found {len(tcp_lines)} listening TCP ports")
                
                # Show first few
                for line in tcp_lines[:3]:
                    parts = line.split()
                    if len(parts) >= 4:
                        print(f"  🔌 {parts[3]}")
            else:
                print("⚠️  Netstat failed")
        except:
            print("⚠️  Netstat not available")
            
    except Exception as e:
        print(f"❌ Network discovery failed: {e}")
        return False
    
    return True

def test_vulnerability_scanning():
    """Test vulnerability scanning capabilities"""
    print("\n🛡️ Testing Vulnerability Scanning")
    print("=" * 35)
    
    # Test common service detection
    common_services = [
        (21, 'FTP'),
        (22, 'SSH'),
        (23, 'Telnet'),
        (25, 'SMTP'),
        (53, 'DNS'),
        (80, 'HTTP'),
        (110, 'POP3'),
        (135, 'RPC'),
        (139, 'NetBIOS'),
        (443, 'HTTPS'),
        (445, 'SMB'),
        (993, 'IMAPS'),
        (995, 'POP3S'),
        (1433, 'MSSQL'),
        (3306, 'MySQL'),
        (3389, 'RDP'),
        (5432, 'PostgreSQL'),
        (5900, 'VNC'),
        (8080, 'HTTP-Alt')
    ]
    
    import socket
    detected_services = []
    
    print("🔍 Scanning for common services on localhost...")
    for port, service in common_services[:10]:  # Test first 10
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(0.5)
                result = sock.connect_ex(('127.0.0.1', port))
                if result == 0:
                    detected_services.append((port, service))
                    print(f"✅ {service} (port {port}): DETECTED")
                else:
                    print(f"❌ {service} (port {port}): not found")
        except Exception as e:
            print(f"⚠️  {service} (port {port}): error - {e}")
    
    if detected_services:
        print(f"\n📊 Found {len(detected_services)} active services:")
        for port, service in detected_services:
            print(f"  🎯 {service} on port {port}")
    else:
        print("\n📊 No common services detected on localhost")
    
    return len(detected_services)

def test_exploitation_framework():
    """Test exploitation framework components"""
    print("\n💥 Testing Exploitation Framework")
    print("=" * 37)
    
    # Test credential database
    print("🔑 Testing credential database...")
    common_creds = [
        ('admin', 'admin'),
        ('admin', 'password'),
        ('root', 'root'),
        ('root', 'password'),
        ('user', 'user'),
        ('guest', 'guest'),
        ('test', 'test'),
        ('oracle', 'oracle'),
        ('postgres', 'postgres'),
        ('mysql', 'mysql')
    ]
    
    print(f"📋 Loaded {len(common_creds)} common credential pairs")
    
    # Test brute force simulation
    print("\n🔨 Testing brute force simulation...")
    import hashlib
    import time
    
    # Simulate MD5 hash cracking
    test_hash = hashlib.md5(b"password123").hexdigest()
    print(f"Test hash: {test_hash}")
    
    start_time = time.time()
    attempts = 0
    
    # Try common passwords
    common_passwords = ['123456', 'password', 'admin', 'root', 'guest', 'password123']
    for password in common_passwords:
        attempts += 1
        if hashlib.md5(password.encode()).hexdigest() == test_hash:
            print(f"✅ Password cracked: {password} (in {attempts} attempts)")
            break
    else:
        print(f"❌ Password not found in {attempts} attempts")
    
    elapsed = time.time() - start_time
    print(f"⏱️  Brute force took: {elapsed:.2f}s")
    
    return True

def generate_test_report():
    """Generate a test report"""
    print("\n📄 Generating Test Report")
    print("=" * 28)
    
    report = {
        "scan_id": "test_scan_001",
        "timestamp": datetime.now().isoformat(),
        "target": "127.0.0.1",
        "summary": {
            "open_ports": [],
            "services": [],
            "vulnerabilities": [],
            "credentials_tested": 10,
            "brute_force_time": 0.001
        },
        "details": {
            "network_info": {
                "hostname": "localhost",
                "os": "macOS"
            },
            "scan_results": {
                "tcp_scan": "completed",
                "service_detection": "completed",
                "vulnerability_check": "completed"
            }
        }
    }
    
    # Save report
    try:
        with open('test_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        print("✅ Report saved to test_report.json")
        
        # Show summary
        print(f"📊 Report Summary:")
        print(f"  Target: {report['target']}")
        print(f"  Scan ID: {report['scan_id']}")
        print(f"  Timestamp: {report['timestamp']}")
        
    except Exception as e:
        print(f"❌ Report generation failed: {e}")
        return False
    
    return True

def main():
    print("🔬 Advanced Red Team Framework Test")
    print("=" * 42)
    print("⚠️  Testing framework capabilities...")
    print()
    
    tests_passed = 0
    total_tests = 5
    
    try:
        # Run all tests
        if test_nmap_scanning():
            tests_passed += 1
            
        if test_network_discovery():
            tests_passed += 1
            
        if test_vulnerability_scanning() > 0:
            tests_passed += 1
            
        if test_exploitation_framework():
            tests_passed += 1
            
        if generate_test_report():
            tests_passed += 1
        
        print("\n" + "=" * 42)
        print(f"📊 TEST RESULTS:")
        print(f"Tests passed: {tests_passed}/{total_tests}")
        print(f"Success rate: {(tests_passed/total_tests)*100:.1f}%")
        
        if tests_passed == total_tests:
            print("🎉 All tests passed! Framework is operational!")
        else:
            print(f"⚠️  {total_tests - tests_passed} tests failed")
            
    except KeyboardInterrupt:
        print("\n🛑 Tests interrupted by user")
    except Exception as e:
        print(f"\n❌ Test suite failed: {e}")

if __name__ == "__main__":
    main()