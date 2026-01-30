#!/usr/bin/env python3
"""
MOBILE AND IOT SUPPORT MODULE
Handles interaction with mobile devices (Android) and IoT devices.

Features:
- Android device interaction via ADB
- IoT device discovery and basic vulnerability scanning
- App data extraction (Android)

Author: Red Team Framework
Classification: Professional Use Only
"""

import asyncio
import subprocess
import logging
import os
from typing import List, Dict, Optional
from core.logger import logger

class MobileIoTSupport:
    """
    Handles interaction with mobile and IoT devices.
    """
    
    def __init__(self):
        self.adb_path = self._find_adb()
        self.adb_available = self.adb_path is not None

    def _find_adb(self) -> Optional[str]:
        """Find the ADB executable."""
        try:
            result = subprocess.run(['which', 'adb'], capture_output=True, text=True)
            if result.returncode == 0:
                return result.stdout.strip()
        except:
            pass
        return None

    async def connect_to_android(self, device_id: str) -> bool:
        """Connect to an Android device via ADB."""
        if not self.adb_available:
            return False
        try:
            result = await asyncio.create_subprocess_exec(
                self.adb_path, 'connect', device_id,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE
            )
            stdout, stderr = await result.communicate()
            return b'connected' in stdout
        except Exception as e:
            logger.error(f"ADB connection error: {e}")
            return False

    async def scan_iot_devices(self, network_range: str) -> List[Dict]:
        """
        Scan for common IoT devices using service discovery.
        Looks for RTSP, mDNS, UPnP, and other common IoT ports.
        """
        logger.info(f"Scanning {network_range} for IoT devices...")
        discovered_devices = []
        
        # Common IoT ports: 
        # 554 (RTSP), 8008 (Chromecast), 1900 (UPnP), 5000 (Synology/others), 
        # 8080 (Common Web Admin), 3478 (STUN), 5353 (mDNS)
        iot_ports = "554,1900,5000,5353,8008,8080"
        
        try:
            # Use nmap for service discovery on common IoT ports
            cmd = [
                "nmap", "-p", iot_ports, "--open", "-sV", 
                "--script", "banner,http-title", network_range
            ]
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            output = stdout.decode()
            
            # Simple parsing of nmap output
            current_ip = None
            for line in output.split('\n'):
                if "Nmap scan report for" in line:
                    current_ip = line.split()[-1].strip('()')
                elif "/tcp" in line and "open" in line and current_ip:
                    # Identify based on port or service name
                    service_info = line.split(maxsplit=2)
                    port = service_info[0]
                    service = service_info[2] if len(service_info) > 2 else "Unknown"
                    
                    dev_type = "IoT Device"
                    if "554" in port: dev_type = "IP Camera / RTSP"
                    elif "5353" in port: dev_type = "mDNS Service"
                    elif "8008" in port: dev_type = "Chromecast / Google Home"
                    elif "1900" in port: dev_type = "UPnP Device"
                    
                    discovered_devices.append({
                        'ip': current_ip,
                        'port': port,
                        'service': service,
                        'type': dev_type,
                        'status': 'detected'
                    })
            
            logger.info(f"Discovered {len(discovered_devices)} potential IoT devices")
            return discovered_devices
            
        except Exception as e:
            logger.error(f"Error scanning for IoT devices: {e}")
            return []
