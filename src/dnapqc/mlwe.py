from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Optional

import numpy as np

from .utils import stable_hash


@dataclass
class KEMKeyPair:
    public_key: bytes
    private_key: bytes
    scheme: str
    mode: str


@dataclass
class KEMEncapsulation:
    ciphertext: bytes
    shared_key: bytes


class BaseKEM:
    scheme_name = "base"

    def generate_keypair(self) -> KEMKeyPair:
        raise NotImplementedError

    def encapsulate(self, public_key: bytes) -> KEMEncapsulation:
        raise NotImplementedError

    def decapsulate(self, ciphertext: bytes, private_key: bytes) -> bytes:
        raise NotImplementedError


class EducationalMLWEKEM(BaseKEM):
    """
    Educational MLWE-style KEM.

    This is not production cryptography. It preserves an MLWE-like algebraic
    structure for reproducible research experimentation in pure Python.
    """

    scheme_name = "MLWE-Educational"

    def __init__(self, q: int = 3329, k: int = 2, seed: int = 42) -> None:
        self.q = q
        self.k = k
        self.rng = np.random.default_rng(seed)

    def _pack(self, payload: dict) -> bytes:
        return json.dumps(payload, separators=(",", ":")).encode("utf-8")

    def _unpack(self, blob: bytes) -> dict:
        return json.loads(blob.decode("utf-8"))

    def _vec_to_bytes(self, vec: np.ndarray) -> bytes:
        return np.asarray(vec, dtype=np.uint16).tobytes()

    def generate_keypair(self) -> KEMKeyPair:
        A = self.rng.integers(0, self.q, size=(self.k, self.k), dtype=np.int64)
        s = self.rng.integers(0, self.q, size=(self.k,), dtype=np.int64)
        t = (A @ s) % self.q
        public_key = self._pack({"A": A.tolist(), "t": t.tolist(), "q": self.q, "k": self.k})
        private_key = self._pack({"s": s.tolist(), "q": self.q, "k": self.k})
        return KEMKeyPair(public_key=public_key, private_key=private_key, scheme=self.scheme_name, mode="educational")

    def encapsulate(self, public_key: bytes) -> KEMEncapsulation:
        pk = self._unpack(public_key)
        A = np.array(pk["A"], dtype=np.int64)
        t = np.array(pk["t"], dtype=np.int64)
        q = int(pk["q"])
        k = int(pk["k"])

        r = self.rng.integers(0, q, size=(k,), dtype=np.int64)
        u = (A.T @ r) % q
        v = int(np.dot(t, r) % q)

        u_bytes = self._vec_to_bytes(u)
        v_bytes = int(v).to_bytes(2, "little", signed=False)
        shared_key = stable_hash(u_bytes + v_bytes + b"mlwe-edu", digest_size=16)

        ciphertext = self._pack({"u": u.tolist(), "q": q, "k": k})
        return KEMEncapsulation(ciphertext=ciphertext, shared_key=shared_key)

    def decapsulate(self, ciphertext: bytes, private_key: bytes) -> bytes:
        ct = self._unpack(ciphertext)
        sk = self._unpack(private_key)
        u = np.array(ct["u"], dtype=np.int64)
        q = int(ct["q"])
        s = np.array(sk["s"], dtype=np.int64)

        v = int(np.dot(s, u) % q)
        u_bytes = self._vec_to_bytes(u)
        v_bytes = int(v).to_bytes(2, "little", signed=False)
        return stable_hash(u_bytes + v_bytes + b"mlwe-edu", digest_size=16)


class OQSKEM(BaseKEM):
    scheme_name = "Kyber512"

    def __init__(self, algorithm: str = "Kyber512") -> None:
        self.algorithm = algorithm
        try:
            import oqs  # type: ignore
        except Exception as exc:
            raise RuntimeError("oqs-python is not available.") from exc
        self.oqs = oqs

    def generate_keypair(self) -> KEMKeyPair:
        with self.oqs.KeyEncapsulation(self.algorithm) as kem:
            public_key = kem.generate_keypair()
            private_key = kem.export_secret_key()
        return KEMKeyPair(public_key=public_key, private_key=private_key, scheme=self.algorithm, mode="oqs")

    def encapsulate(self, public_key: bytes) -> KEMEncapsulation:
        with self.oqs.KeyEncapsulation(self.algorithm) as kem:
            ciphertext, shared_key = kem.encap_secret(public_key)
        return KEMEncapsulation(ciphertext=ciphertext, shared_key=shared_key[:16])

    def decapsulate(self, ciphertext: bytes, private_key: bytes) -> bytes:
        try:
            with self.oqs.KeyEncapsulation(self.algorithm, secret_key=private_key) as kem:
                shared_key = kem.decap_secret(ciphertext)
                return shared_key[:16]
        except TypeError:
            with self.oqs.KeyEncapsulation(self.algorithm) as kem:
                if hasattr(kem, "import_secret_key"):
                    kem.import_secret_key(private_key)
                    shared_key = kem.decap_secret(ciphertext)
                    return shared_key[:16]
            raise RuntimeError("Could not decapsulate with oqs API.")


def build_kem(prefer_oqs: bool, seed: int) -> BaseKEM:
    if prefer_oqs:
        try:
            return OQSKEM("Kyber512")
        except Exception:
            pass
    return EducationalMLWEKEM(seed=seed)
