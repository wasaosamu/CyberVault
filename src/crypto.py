from __future__ import annotations

import os
import struct

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

MAGIC = b"CVLT"
VERSION = 1
KDF_ITERATIONS = 480_000
SALT_LEN = 16
NONCE_LEN = 12
KEY_LEN = 32


class DecryptError(Exception):
    pass


def _derive_key(password: str, salt: bytes, iterations: int) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_LEN,
        salt=salt,
        iterations=iterations,
    )
    return kdf.derive(password.encode("utf-8"))


def encrypt(plaintext: bytes, password: str) -> bytes:
    salt = os.urandom(SALT_LEN)
    nonce = os.urandom(NONCE_LEN)
    key = _derive_key(password, salt, KDF_ITERATIONS)
    ciphertext = AESGCM(key).encrypt(nonce, plaintext, None)
    header = MAGIC + struct.pack(">BI", VERSION, KDF_ITERATIONS)
    return header + salt + nonce + ciphertext


def decrypt(blob: bytes, password: str) -> bytes:
    if not blob.startswith(MAGIC):
        raise DecryptError("not a CyberVault file")
    cursor = len(MAGIC)
    version, iterations = struct.unpack(">BI", blob[cursor : cursor + 5])
    cursor += 5
    if version != VERSION:
        raise DecryptError(f"unsupported version: {version}")
    salt = blob[cursor : cursor + SALT_LEN]
    cursor += SALT_LEN
    nonce = blob[cursor : cursor + NONCE_LEN]
    cursor += NONCE_LEN
    ciphertext = blob[cursor:]
    key = _derive_key(password, salt, iterations)
    try:
        return AESGCM(key).decrypt(nonce, ciphertext, None)
    except Exception as exc:
        raise DecryptError("wrong password or corrupted file") from exc
