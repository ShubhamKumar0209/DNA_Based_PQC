from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path
from typing import Iterable

import numpy as np


def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)


def ensure_dir(path: str | Path) -> Path:
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def bytes_to_bits(data: bytes) -> str:
    return "".join(f"{b:08b}" for b in data)


def bits_to_bytes(bits: str) -> bytes:
    if len(bits) % 8 != 0:
        raise ValueError("Bitstring length must be divisible by 8.")
    return bytes(int(bits[i : i + 8], 2) for i in range(0, len(bits), 8))


def hamming_distance_bytes(a: bytes, b: bytes) -> int:
    if len(a) != len(b):
        raise ValueError("Inputs must have equal length.")
    return sum((x ^ y).bit_count() for x, y in zip(a, b))


def stable_hash(data: bytes, digest_size: int = 32) -> bytes:
    return hashlib.blake2s(data, digest_size=digest_size).digest()


def xor_bytes(a: bytes, b: bytes) -> bytes:
    if len(a) != len(b):
        raise ValueError("Inputs must have equal length.")
    return bytes(x ^ y for x, y in zip(a, b))


def split_session_key(session_key: bytes) -> tuple[bytes, bytes, bytes, bytes]:
    if len(session_key) != 16:
        raise ValueError("Session key must be 16 bytes (128 bits).")
    return session_key[0:4], session_key[4:8], session_key[8:12], session_key[12:16]


def save_json(path: str | Path, payload: dict) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)


def ci_from_bootstrap(values: Iterable[float], confidence: float = 0.95) -> tuple[float, float, float]:
    arr = np.array(list(values), dtype=float)
    if arr.size == 0:
        return (float("nan"), float("nan"), float("nan"))
    mean = float(np.mean(arr))
    alpha = 1.0 - confidence
    low = float(np.quantile(arr, alpha / 2.0))
    high = float(np.quantile(arr, 1.0 - alpha / 2.0))
    return mean, low, high
