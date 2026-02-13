"""
企业微信回调消息加解密工具

Implements WeCom callback message encryption/decryption
following the official WeCom API specification.
"""

import base64
import hashlib
import socket
import struct
import time
import xml.etree.ElementTree as ET

from Crypto.Cipher import AES


class WeworkCrypto:
    """WeCom message encryption/decryption handler."""

    def __init__(self, token: str, encoding_aes_key: str, corp_id: str):
        self.token = token
        self.corp_id = corp_id
        self.aes_key = base64.b64decode(encoding_aes_key + "=")

    def verify_signature(
        self, signature: str, timestamp: str, nonce: str, echostr: str = ""
    ) -> bool:
        """Verify the callback signature from WeCom."""
        sort_list = sorted([self.token, timestamp, nonce, echostr])
        sha1 = hashlib.sha1("".join(sort_list).encode("utf-8")).hexdigest()
        return sha1 == signature

    def decrypt(self, encrypted_text: str) -> str:
        """Decrypt a WeCom encrypted message."""
        cipher = AES.new(self.aes_key, AES.MODE_CBC, self.aes_key[:16])
        decrypted = cipher.decrypt(base64.b64decode(encrypted_text))

        # Remove PKCS#7 padding
        pad_len = decrypted[-1]
        content = decrypted[:-pad_len]

        # Parse: 16 bytes random + 4 bytes msg_len + msg + corp_id
        msg_len = struct.unpack("!I", content[16:20])[0]
        msg = content[20 : 20 + msg_len].decode("utf-8")
        from_corp_id = content[20 + msg_len :].decode("utf-8")

        if from_corp_id != self.corp_id:
            raise ValueError("Corp ID mismatch in decrypted message")

        return msg

    def encrypt(self, reply_msg: str) -> str:
        """Encrypt a reply message for WeCom."""
        # 16 bytes random string
        random_str = self._get_random_str()
        msg_bytes = reply_msg.encode("utf-8")
        corp_id_bytes = self.corp_id.encode("utf-8")

        # random(16) + msg_len(4) + msg + corp_id
        msg_len = struct.pack("!I", len(msg_bytes))
        plaintext = random_str + msg_len + msg_bytes + corp_id_bytes

        # PKCS#7 padding
        block_size = 32
        pad_len = block_size - (len(plaintext) % block_size)
        plaintext += bytes([pad_len]) * pad_len

        cipher = AES.new(self.aes_key, AES.MODE_CBC, self.aes_key[:16])
        encrypted = base64.b64encode(cipher.encrypt(plaintext)).decode("utf-8")

        return encrypted

    def generate_signed_reply(self, encrypted_msg: str) -> tuple[str, str, str]:
        """Generate a signed encrypted reply with timestamp and nonce."""
        timestamp = str(int(time.time()))
        nonce = self._get_random_str()[:10].hex()

        sort_list = sorted([self.token, timestamp, nonce, encrypted_msg])
        signature = hashlib.sha1("".join(sort_list).encode("utf-8")).hexdigest()

        return signature, timestamp, nonce

    @staticmethod
    def parse_xml(xml_content: str) -> dict:
        """Parse XML content from WeCom callback."""
        root = ET.fromstring(xml_content)
        result = {}
        for child in root:
            result[child.tag] = child.text
        return result

    @staticmethod
    def _get_random_str() -> bytes:
        """Generate 16 random bytes."""
        import os

        return os.urandom(16)
