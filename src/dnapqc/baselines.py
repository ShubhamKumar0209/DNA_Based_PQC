from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .pipeline import CipherPacket
from .utils import stable_hash, xor_bytes


class Speck64128:
    """Reference Speck64/128 implementation for baseline benchmarking."""

    rounds = 27
    word_mask = 0xFFFFFFFF

    def __init__(self, key: bytes) -> None:
        if len(key) != 16:
            raise ValueError("SPECK-64/128 key must be 16 bytes.")
        words = [int.from_bytes(key[i : i + 4], "little") for i in range(0, 16, 4)]
        self.round_keys = self._expand_key(words)

    @staticmethod
    def _rol(x: int, r: int) -> int:
        return ((x << r) | (x >> (32 - r))) & 0xFFFFFFFF

    @staticmethod
    def _ror(x: int, r: int) -> int:
        return ((x >> r) | (x << (32 - r))) & 0xFFFFFFFF

    def _expand_key(self, words: list[int]) -> list[int]:
        l = [words[1], words[2], words[3]]
        k = [words[0]]
        for i in range(self.rounds - 1):
            new_l = (self._ror(l[i], 8) + k[i]) & self.word_mask
            new_l ^= i
            new_k = self._rol(k[i], 3) ^ new_l
            l.append(new_l)
            k.append(new_k)
        return k

    def encrypt_block8(self, block: bytes) -> bytes:
        if len(block) != 8:
            raise ValueError("SPECK block must be 8 bytes.")
        x = int.from_bytes(block[0:4], "little")
        y = int.from_bytes(block[4:8], "little")
        for rk in self.round_keys:
            x = self._ror(x, 8)
            x = (x + y) & self.word_mask
            x ^= rk
            y = self._rol(y, 3)
            y ^= x
        return x.to_bytes(4, "little") + y.to_bytes(4, "little")

    def decrypt_block8(self, block: bytes) -> bytes:
        if len(block) != 8:
            raise ValueError("SPECK block must be 8 bytes.")
        x = int.from_bytes(block[0:4], "little")
        y = int.from_bytes(block[4:8], "little")
        for rk in reversed(self.round_keys):
            y ^= x
            y = self._ror(y, 3)
            x ^= rk
            x = (x - y) & self.word_mask
            x = self._rol(x, 8)
        return x.to_bytes(4, "little") + y.to_bytes(4, "little")


@dataclass
class BaselinePacket:
    ciphertext: bytes
    metadata: dict


class SpeckBaseline:
    name = "speck64_128"

    def __init__(self, seed: int) -> None:
        self.key = stable_hash(f"speck-{seed}".encode("utf-8"), digest_size=16)
        self.impl = Speck64128(self.key)

    def encrypt_block(self, plaintext: bytes) -> BaselinePacket:
        if len(plaintext) != 16:
            raise ValueError("Expected 16-byte block.")
        c0 = self.impl.encrypt_block8(plaintext[:8])
        c1 = self.impl.encrypt_block8(plaintext[8:])
        return BaselinePacket(ciphertext=c0 + c1, metadata={"name": self.name})

    def decrypt_block(self, packet: BaselinePacket) -> bytes:
        c = packet.ciphertext
        if len(c) != 16:
            raise ValueError("Expected 16-byte block.")
        p0 = self.impl.decrypt_block8(c[:8])
        p1 = self.impl.decrypt_block8(c[8:])
        return p0 + p1


class AsconBaseline:
    name = "ascon128"

    def __init__(self, seed: int) -> None:
        self.key = stable_hash(f"ascon-key-{seed}".encode("utf-8"), digest_size=16)
        self.nonce_seed = stable_hash(f"ascon-nonce-{seed}".encode("utf-8"), digest_size=16)
        try:
            from ascon import decrypt as ascon_decrypt  # type: ignore
            from ascon import encrypt as ascon_encrypt  # type: ignore
        except Exception as exc:
            raise RuntimeError("ascon package is unavailable.") from exc
        self._encrypt = ascon_encrypt
        self._decrypt = ascon_decrypt

    def _nonce(self, counter: int) -> bytes:
        ctr = counter.to_bytes(16, "little")
        return xor_bytes(self.nonce_seed, ctr)

    def encrypt_block(self, plaintext: bytes, counter: int = 0) -> BaselinePacket:
        nonce = self._nonce(counter)
        ciphertext = self._encrypt(self.key, nonce, b"", plaintext, variant="Ascon-128")
        return BaselinePacket(ciphertext=ciphertext, metadata={"name": self.name, "counter": counter})

    def decrypt_block(self, packet: BaselinePacket) -> bytes:
        counter = int(packet.metadata.get("counter", 0))
        nonce = self._nonce(counter)
        plaintext = self._decrypt(self.key, nonce, b"", packet.ciphertext, variant="Ascon-128")
        if plaintext is None:
            raise ValueError("ASCON authentication failed.")
        return plaintext


class PqcXorHybridBaseline:
    name = "pqc_xor_hybrid"

    def __init__(self, seed: int, prefer_oqs: bool = True) -> None:
        from .mlwe import build_kem

        self.kem = build_kem(prefer_oqs=prefer_oqs, seed=seed)
        self.keypair = self.kem.generate_keypair()

    def encrypt_block(self, plaintext: bytes) -> BaselinePacket:
        enc = self.kem.encapsulate(self.keypair.public_key)
        stream = stable_hash(enc.shared_key[:16] + b"pqc-xor", digest_size=len(plaintext))
        ct = xor_bytes(plaintext, stream)
        return BaselinePacket(ciphertext=ct, metadata={"name": self.name, "kem_ct": enc.ciphertext.hex()})

    def decrypt_block(self, packet: BaselinePacket) -> bytes:
        kem_ct = bytes.fromhex(packet.metadata["kem_ct"])
        session_key = self.kem.decapsulate(kem_ct, self.keypair.private_key)[:16]
        stream = stable_hash(session_key + b"pqc-xor", digest_size=len(packet.ciphertext))
        return xor_bytes(packet.ciphertext, stream)
