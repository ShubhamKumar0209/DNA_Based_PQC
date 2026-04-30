from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .dna import (
    apply_crossover,
    apply_mutation,
    apply_shift,
    apply_substitution,
    bytes_to_dna,
    dna_to_bytes,
    inverse_crossover,
    inverse_mutation,
    inverse_shift,
    inverse_substitution,
)
from .mlwe import BaseKEM, KEMEncapsulation, KEMKeyPair, build_kem
from .utils import split_session_key, stable_hash, xor_bytes


@dataclass
class CipherPacket:
    variant: str
    ciphertext: bytes
    kem_ciphertext: Optional[bytes]
    scheme: str


class DnaPqcLightCipher:
    """Implements full and ablation variants for DNA-PQC-Light."""

    def __init__(self, seed: int = 42, prefer_oqs: bool = True, variant: str = "full") -> None:
        if variant not in {"full", "dna_only", "mlwe_only"}:
            raise ValueError("variant must be one of: full, dna_only, mlwe_only")
        self.variant = variant
        self.kem: BaseKEM = build_kem(prefer_oqs=prefer_oqs, seed=seed)
        self.keypair: KEMKeyPair = self.kem.generate_keypair()
        self._dna_only_key = stable_hash(f"dna-only-{seed}".encode("utf-8"), digest_size=16)

    @staticmethod
    def _validate_block(plaintext: bytes) -> None:
        if len(plaintext) != 16:
            raise ValueError("Plaintext block must be 16 bytes (128 bits).")

    def _encrypt_dna_core(self, plaintext: bytes, session_key: bytes) -> bytes:
        self._validate_block(plaintext)
        k1, k2, k3, k4 = split_session_key(session_key)

        strand = bytes_to_dna(plaintext)
        s1, _ = apply_substitution(strand, k1)
        s2 = apply_mutation(s1, k2)
        s3, _ = apply_crossover(s2, k3)
        s4, _ = apply_shift(s3, k4)
        return dna_to_bytes(s4)

    def _decrypt_dna_core(self, ciphertext: bytes, session_key: bytes) -> bytes:
        self._validate_block(ciphertext)
        k1, k2, k3, k4 = split_session_key(session_key)

        strand = bytes_to_dna(ciphertext)
        s3 = inverse_shift(strand, k4)
        s2 = inverse_crossover(s3, k3)
        s1 = inverse_mutation(s2, k2)
        s0 = inverse_substitution(s1, k1)
        return dna_to_bytes(s0)

    @staticmethod
    def _stream_xor(block: bytes, session_key: bytes, tag: bytes) -> bytes:
        stream = stable_hash(session_key + tag, digest_size=len(block))
        return xor_bytes(block, stream)

    def encrypt_block(self, plaintext: bytes, fixed_session_key: Optional[bytes] = None) -> CipherPacket:
        self._validate_block(plaintext)

        if self.variant == "dna_only":
            session_key = fixed_session_key if fixed_session_key is not None else self._dna_only_key
            ciphertext = self._encrypt_dna_core(plaintext, session_key)
            return CipherPacket(variant=self.variant, ciphertext=ciphertext, kem_ciphertext=None, scheme="DNA-Only")

        if self.variant == "mlwe_only":
            if fixed_session_key is not None:
                session_key = fixed_session_key
                kem_ct = None
                scheme = "MLWE-Fixed"
            else:
                encap = self.kem.encapsulate(self.keypair.public_key)
                session_key = encap.shared_key[:16]
                kem_ct = encap.ciphertext
                scheme = self.keypair.scheme
            ciphertext = self._stream_xor(plaintext, session_key, b"mlwe-only")
            return CipherPacket(variant=self.variant, ciphertext=ciphertext, kem_ciphertext=kem_ct, scheme=scheme)

        if fixed_session_key is not None:
            session_key = fixed_session_key
            kem_ct = None
        else:
            encap = self.kem.encapsulate(self.keypair.public_key)
            session_key = encap.shared_key[:16]
            kem_ct = encap.ciphertext
        ciphertext = self._encrypt_dna_core(plaintext, session_key)
        return CipherPacket(variant=self.variant, ciphertext=ciphertext, kem_ciphertext=kem_ct, scheme=self.keypair.scheme)

    def decrypt_block(self, packet: CipherPacket, fixed_session_key: Optional[bytes] = None) -> bytes:
        if self.variant != packet.variant:
            raise ValueError("Cipher variant mismatch.")

        if self.variant == "dna_only":
            session_key = fixed_session_key if fixed_session_key is not None else self._dna_only_key
            return self._decrypt_dna_core(packet.ciphertext, session_key)

        if self.variant == "mlwe_only":
            if fixed_session_key is not None:
                session_key = fixed_session_key
            else:
                if packet.kem_ciphertext is None:
                    raise ValueError("Missing KEM ciphertext for MLWE-only variant decryption.")
                session_key = self.kem.decapsulate(packet.kem_ciphertext, self.keypair.private_key)[:16]
            return self._stream_xor(packet.ciphertext, session_key, b"mlwe-only")

        if fixed_session_key is not None:
            session_key = fixed_session_key
        else:
            if packet.kem_ciphertext is None:
                raise ValueError("Missing KEM ciphertext for full variant decryption.")
            session_key = self.kem.decapsulate(packet.kem_ciphertext, self.keypair.private_key)[:16]

        return self._decrypt_dna_core(packet.ciphertext, session_key)

    def round_trip(self, plaintext: bytes, fixed_session_key: Optional[bytes] = None) -> bool:
        packet = self.encrypt_block(plaintext, fixed_session_key=fixed_session_key)
        recovered = self.decrypt_block(packet, fixed_session_key=fixed_session_key)
        return recovered == plaintext
