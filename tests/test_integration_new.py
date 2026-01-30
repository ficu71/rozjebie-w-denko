#!/usr/bin/env python3
import unittest
import asyncio
import os
from redteam_framework.modules.attacks import AdvancedNetworkAttacks, AttackType
from redteam_framework.modules.stealth import StealthTechniques
from redteam_framework.modules.exploitation import CloudSQLInjectionExploit, APIExploit, ExploitConfig
from redteam_framework.modules.post_exploitation import CredentialDumper
from redteam_framework.modules.mobile_iot import MobileIoTSupport

class TestIntegrationNew(unittest.TestCase):
    def setUp(self):
        self.config = {'stealth_level': 'high', 'use_proxy': False}
        self.exploit_config = ExploitConfig()

    def test_llmnr_poisoning_initialization(self):
        attacks = AdvancedNetworkAttacks(interface='lo0')
        self.assertIn('llmnr_poisoner', dir(attacks))
        # Basic check without actual binding to port 137 which might fail due to permissions
        self.assertEqual(attacks.llmnr_poisoner.packets_sent, 0)

    def test_stealth_anti_forensics(self):
        stealth = StealthTechniques(self.config)
        # Create a dummy file for timestomping
        test_file = '/tmp/test_stomp.tmp'
        with open(test_file, 'w') as f:
            f.write('test')
        
        success = stealth.manipulate_time_stamps(test_file)
        self.assertTrue(success)
        os.remove(test_file)

        # Test wipe free space (on a small scale)
        success = stealth.wipe_free_space('/tmp')
        self.assertTrue(success)

    def test_cloud_sqli_module(self):
        exploit = CloudSQLInjectionExploit(self.exploit_config)
        self.assertEqual(exploit.name, "Cloud SQL Injection")
        self.assertTrue(len(exploit.PAYLOADS) > 10)

    def test_api_exploit_module(self):
        exploit = APIExploit(self.exploit_config)
        self.assertEqual(exploit.name, "API Exploitation")
        self.assertIn("graphql", exploit.PAYLOADS)

    def test_post_exploitation_dumper(self):
        dumper = CredentialDumper()
        # Mocking linux passwords call
        creds = dumper.dump_linux_passwords()
        self.assertIsInstance(creds, list)

    def test_mobile_iot_discovery(self):
        mobile = MobileIoTSupport()
        # ADB might be available or not, we just check if the logic works
        self.assertIsInstance(mobile.adb_available, bool)

if __name__ == '__main__':
    unittest.main()
