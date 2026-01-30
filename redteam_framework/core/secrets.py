#!/usr/bin/env python3
import os
import json
import base64
import secrets
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from redteam_framework.core.logger import logger

class SecretsHandler:
    """
    Handles generation, storage, and retrieval of security secrets.
    """
    
    def __init__(self, secrets_file: str = "secrets.json"):
        self.secrets_file = Path(secrets_file)
        self.secrets = {}
        self.load_secrets()

    def generate_key(self) -> str:
        """Generate a random 32-byte key (base64 encoded)."""
        return base64.urlsafe_b64encode(secrets.token_bytes(32)).decode()

    def load_secrets(self):
        """Load secrets from file if it exists."""
        if self.secrets_file.exists():
            try:
                with open(self.secrets_file, 'r') as f:
                    self.secrets = json.load(f)
            except Exception as e:
                logger.error(f"Failed to load secrets: {e}")

    def save_secrets(self):
        """Save secrets to file with restricted permissions."""
        try:
            with open(self.secrets_file, 'w') as f:
                json.dump(self.secrets, f, indent=4)
            # Restrict permissions
            os.chmod(self.secrets_file, 0o600)
        except Exception as e:
            logger.error(f"Failed to save secrets: {e}")

    def get_or_create_secret(self, key_name: str) -> str:
        """Retrieve a secret or generate a new one if it doesn't exist."""
        if key_name not in self.secrets:
            logger.info(f"Generating new secret: {key_name}")
            self.secrets[key_name] = self.generate_key()
            self.save_secrets()
        return self.secrets[key_name]

    def reset_secrets(self):
        """Delete secrets file and clear in-memory secrets."""
        if self.secrets_file.exists():
            self.secrets_file.unlink()
        self.secrets = {}
        logger.warning("Secrets have been reset.")
