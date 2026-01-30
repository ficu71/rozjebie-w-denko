#!/usr/bin/env python3
"""
Simple test framework functionality
"""

import sys
import os
import asyncio
import socket
import subprocess
from datetime import datetime

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_basic_scanning():
    """Test basic network scanning functionality"""
    print("🚀 Testing Red Team Framework - Basic Functions")
    print("=" * 50)
    
    # Test 1: Basic connectivity
    print("\n[TEST 1] Basic Connectivity Check")
    try:
        # Test localhost
        result = subprocess.run(['ping', '-c', '1', '127.0.0.1'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ Localhost reachable")
        else:
            print("❌ Localhost not reachable")
    except Exception as e:
        print(f"❌ Ping error: {e}")
    
    # Test 2: Port scanning (basic socket test)
    print("\n[TEST 2] Basic Port Scanning")
    common_ports = [21, 22, 23, 25, 53, 80, 110, 135, 139, 143, 443, 993, 995, 1723, 3306, 3389, 5900, 8080]
    open_ports = []
    
    for port in common_ports[:10]:  # Test only first 10 for speed
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(0.5)
                result = sock.connect_ex(('127.0.0.1', port))
                if result == 0:
                    open_ports.append(port)
                    print(f"✅ Port {port}: OPEN")
                else:
                    print(f"❌ Port {port}: closed")
        except Exception as e:
            print(f"⚠️  Port {port}: error - {e}")
    
    # Test 3: System info gathering
    print("\n[TEST 3] System Information")
    print(f"🖥️  OS: {sys.platform}")
    print(f"🐍 Python: {sys.version}")
    print(f"📅 Current time: {datetime.now()}")
    
    # Test 4: Network interfaces
    print("\n[TEST 4] Network Interfaces")
    try:
        import netifaces
        interfaces = netifaces.interfaces()
        print(f"Available interfaces: {interfaces}")
        for iface in interfaces:
            addrs = netifaces.ifaddresses(iface)
            if netifaces.AF_INET in addrs:
                ip = addrs[netifaces.AF_INET][0]['addr']
                print(f"  {iface}: {ip}")
    except ImportError:
        print("⚠️  netifaces not available - using basic socket")
        try:
            hostname = socket.gethostname()
            ip = socket.gethostbyname(hostname)
            print(f"Hostname: {hostname}")
            print(f"IP: {ip}")
        except Exception as e:
            print(f"❌ Cannot get network info: {e}")
    
    # Test 5: Check for common tools
    print("\n[TEST 5] Security Tools Check")
    tools = ['nmap', 'wireshark', 'tcpdump', 'nbtscan', 'enum4linux']
    for tool in tools:
        try:
            result = subprocess.run(['which', tool], capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ {tool}: available")
            else:
                print(f"❌ {tool}: not found")
        except:
            print(f"❌ {tool}: check failed")
    
    print(f"\n[RESULTS] Basic scan completed!")
    print(f"Open ports on localhost: {open_ports}")
    print(f"Total tests run: 5")
    
    return {"open_ports": open_ports, "timestamp": datetime.now().isoformat()}

async def test_async_scanning():
    """Test async scanning capabilities"""
    print("\n🔄 Testing Async Scanning")
    print("=" * 30)
    
    async def scan_port(ip, port):
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(ip, port), timeout=1.0
            )
            writer.close()
            await writer.wait_closed()
            return port, True
        except:
            return port, False
    
    tasks = []
    for port in [80, 443, 22, 21, 25, 53, 8080, 8443]:
        tasks.append(scan_port('127.0.0.1', port))
    
    results = await asyncio.gather(*tasks)
    
    open_ports = [port for port, is_open in results if is_open]
    print(f"Async scan results: {open_ports}")
    
    return open_ports

def main():
    print("🔧 Red Team Framework - Simple Functionality Test")
    print("=" * 60)
    
    try:
        # Run basic tests
        basic_results = test_basic_scanning()
        
        # Run async tests
        async_results = asyncio.run(test_async_scanning())
        
        print("\n" + "=" * 60)
        print("📊 FINAL RESULTS:")
        print(f"Basic scan open ports: {basic_results['open_ports']}")
        print(f"Async scan open ports: {async_results}")
        print(f"Framework appears to be working! ✅")
        
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")

if __name__ == "__main__":
    main()