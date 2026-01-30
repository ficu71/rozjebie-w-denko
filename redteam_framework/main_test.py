#!/usr/bin/env python3
"""
COMPREHENSIVE RED TEAM FRAMEWORK - MODULAR VERSION
Full penetration testing framework with all modules integrated.

Authors: f1cu Independent Red Team Consultant
Classification: Professional Use Only
⚠️ WARNING: For authorized penetration testing only.
"""

import argparse
import asyncio
import sys
import os
import logging
from datetime import datetime
from typing import Dict, Any, Optional

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False

# Framework imports - relative imports
from core.config import DEFAULT_CONFIG, DEFAULT_CREDENTIALS
from core.logger import setup_logging, logger

from modules.stealth import StealthTechniques
from modules.scanning import NetworkScanner
from modules.exploitation import ExploitationEngine
from modules.data_extraction import DataExtractor, DataCategorizer
from modules.exfiltration import DataExfiltrator
from modules.ml_stealth import MLAdaptationFramework
from modules.c2 import C2Server
from modules.attacks import AdvancedNetworkAttacks
from modules.passive_recon import PassiveRecon, SideChannelCollector
from modules.privilege_escalation import PrivEscPersistenceFramework
from reporting.generator import ReportGenerator

class RedTeamFramework:
    """
    Main orchestrator for the Red Team framework.
    """
    
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or DEFAULT_CONFIG
        self.results = {
            "scan_time": datetime.now().isoformat(),
            "target_network": None,
            "devices": [],
            "summary": {}
        }
        
        # Initialize core modules
        self.stealth_techniques = StealthTechniques(self.config.get('stealth', {}))
        self.exploitation_engine = ExploitationEngine(
            wordlist_path=self.config.get('brute_force', {}).get('wordlist', None)
        )
        # Manually updating credentials if custom ones are needed, otherwise uses default from module
        
        self.data_categorizer = DataCategorizer()
        self.data_exfiltrator = DataExfiltrator(self.config.get('exfiltration', {}))
        self.ml_adaptation = MLAdaptationFramework(self.config.get('ml', {}))
        self.network_scanner = NetworkScanner(
            wordlist_path=self.config.get('brute_force', {}).get('wordlist', None)
        )
        self.advanced_network_attacks = AdvancedNetworkAttacks(
            interface=self.config.get('stealth', {}).get('interface', 'wlan0')
        )
        self.passive_recon = PassiveRecon(
            interface=self.config.get('stealth', {}).get('interface', 'wlan0')
        )
        self.side_channel_collector = SideChannelCollector()
        self.report_generator = ReportGenerator(self.config.get('reporting', {}))

    async def run_basic_scan(self, target: str) -> Dict:
        """Basic scanning for demonstration."""
        logger.info(f"Starting basic scan on {target}")
        
        results = {
            "target": target,
            "scan_time": datetime.now().isoformat(),
            "open_ports": [],
            "services": [],
            "vulnerabilities": []
        }
        
        try:
            # Basic port scan
            logger.info("Running basic port scan...")
            scan_result = await self.network_scanner.async_scan_host(target, "1-1000")
            results["open_ports"] = scan_result.get("open_ports", [])
            results["services"] = scan_result.get("services", [])
            
            # Basic vulnerability check
            logger.info("Checking for common vulnerabilities...")
            vuln_result = await self.exploitation_engine.check_common_vulns(target)
            results["vulnerabilities"] = vuln_result
            
            logger.info(f"Scan completed. Found {len(results['open_ports'])} open ports")
            
        except Exception as e:
            logger.error(f"Error during scan: {e}")
            results["error"] = str(e)
        
        return results
    
    async def run_passive_recon(self, interface: str = "wlan0") -> Dict:
        """Run passive reconnaissance."""
        logger.info(f"Starting passive recon on interface {interface}")
        
        # Update interface if needed
        self.passive_recon.interface = interface
        
        # Run for 30 seconds
        results = self.passive_recon.start_monitoring(timeout=30)
        
        return results

def main():
    parser = argparse.ArgumentParser(description="Red Team Framework - Comprehensive Penetration Testing Tool")
    parser.add_argument("--target", "-t", help="Target IP address or network range")
    parser.add_argument("--interface", "-i", default="wlan0", help="Network interface to use")
    parser.add_argument("--mode", "-m", choices=["basic", "passive", "full"], default="basic", 
                       help="Scan mode: basic (port scan), passive (recon), full (comprehensive)")
    parser.add_argument("--config", "-c", help="Configuration file path")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--output", "-o", help="Output file for results")
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = "DEBUG" if args.verbose else "INFO"
    setup_logging(log_level)
    
    logger.info("🚀 Red Team Framework starting...")
    logger.info("⚠️  WARNING: For authorized penetration testing only!")
    
    # Load config if provided
    config = None
    if args.config and YAML_AVAILABLE:
        try:
            with open(args.config, 'r') as f:
                import yaml
                config = yaml.safe_load(f)
            logger.info(f"Loaded configuration from {args.config}")
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            return 1
    
    # Initialize framework
    framework = RedTeamFramework(config)
    
    try:
        if args.mode == "basic" and args.target:
            logger.info(f"Running basic scan on {args.target}")
            results = asyncio.run(framework.run_basic_scan(args.target))
            
        elif args.mode == "passive":
            logger.info(f"Running passive reconnaissance on {args.interface}")
            results = asyncio.run(framework.run_passive_recon(args.interface))
            
        elif args.mode == "full" and args.target:
            logger.info(f"Running full comprehensive scan on {args.target}")
            # This would run the full workflow
            logger.warning("Full mode not implemented in demo version")
            results = {"mode": "full", "status": "not_implemented"}
            
        else:
            logger.error("Target required for basic/full mode, or use passive mode")
            return 1
        
        # Print results
        import json
        print("\n" + "="*50)
        print("SCAN RESULTS:")
        print("="*50)
        print(json.dumps(results, indent=2, default=str))
        
        # Save to file if requested
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            logger.info(f"Results saved to {args.output}")
            
        logger.info("✅ Scan completed successfully!")
        return 0
        
    except KeyboardInterrupt:
        logger.info("\n🛑 Scan interrupted by user")
        return 130
    except Exception as e:
        logger.error(f"❌ Framework error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())