from __future__ import annotations

import random
from typing import Dict, Tuple

from .utils import bits_to_bytes, bytes_to_bits, stable_hash

DNA_ALPHABET = "ACGT"
COMPLEMENT = {"A": "T", "T": "A", "C": "G", "G": "C"}
BIT_TO_DNA = {"00": "A", "01": "C", "10": "G", "11": "T"}
DNA_TO_BIT = {v: k for k, v in BIT_TO_DNA.items()}


def bytes_to_dna(data: bytes) -> str:
    bits = bytes_to_bits(data)
    return "".join(BIT_TO_DNA[bits[i : i + 2]] for i in range(0, len(bits), 2))


def dna_to_bytes(strand: str) -> bytes:
    bits = "".join(DNA_TO_BIT[ch] for ch in strand)
    return bits_to_bytes(bits)


def _rng_from_key(key: bytes) -> random.Random:
    seed = int.from_bytes(stable_hash(key, digest_size=8), "big")
    return random.Random(seed)


def _derive_substitution_map(k1: bytes) -> Dict[str, str]:
    rng = _rng_from_key(b"sub" + k1)
    perm = list(DNA_ALPHABET)
    rng.shuffle(perm)
    return {src: dst for src, dst in zip(DNA_ALPHABET, perm)}


def apply_substitution(strand: str, k1: bytes) -> Tuple[str, Dict[str, str]]:
    mapping = _derive_substitution_map(k1)
    return "".join(mapping[ch] for ch in strand), mapping


def inverse_substitution(strand: str, k1: bytes) -> str:
    mapping = _derive_substitution_map(k1)
    inverse = {v: k for k, v in mapping.items()}
    return "".join(inverse[ch] for ch in strand)


def _keystream_bits(key: bytes, n_bits: int) -> str:
    out = bytearray()
    counter = 0
    while len(out) * 8 < n_bits:
        out.extend(stable_hash(key + counter.to_bytes(4, "big")))
        counter += 1
    return "".join(f"{b:08b}" for b in out)[:n_bits]


def apply_mutation(strand: str, k2: bytes) -> str:
    bits = _keystream_bits(b"mut" + k2, len(strand))
    return "".join(COMPLEMENT[ch] if bits[i] == "1" else ch for i, ch in enumerate(strand))


def inverse_mutation(strand: str, k2: bytes) -> str:
    return apply_mutation(strand, k2)


def _swap_segments(text: str, i: int, j: int, seg_len: int) -> str:
    if i == j:
        return text
    if i > j:
        i, j = j, i
    a = text[:i]
    b = text[i : i + seg_len]
    c = text[i + seg_len : j]
    d = text[j : j + seg_len]
    e = text[j + seg_len :]
    return a + d + c + b + e


def _derive_crossover_params(k3: bytes, n: int) -> tuple[int, int, int]:
    if n < 4:
        return 0, 0, 0
    rng = _rng_from_key(b"xover" + k3)
    seg_len = rng.randint(1, max(1, n // 4))
    i = rng.randint(0, n - seg_len)
    valid_j = [
        cand
        for cand in range(0, n - seg_len + 1)
        if (cand + seg_len <= i) or (i + seg_len <= cand)
    ]
    if not valid_j:
        return i, i, seg_len
    j = valid_j[rng.randint(0, len(valid_j) - 1)]
    return i, j, seg_len


def apply_crossover(strand: str, k3: bytes) -> tuple[str, tuple[int, int, int]]:
    i, j, seg_len = _derive_crossover_params(k3, len(strand))
    if seg_len == 0:
        return strand, (i, j, seg_len)
    return _swap_segments(strand, i, j, seg_len), (i, j, seg_len)


def inverse_crossover(strand: str, k3: bytes) -> str:
    i, j, seg_len = _derive_crossover_params(k3, len(strand))
    if seg_len == 0:
        return strand
    return _swap_segments(strand, i, j, seg_len)


def apply_shift(strand: str, k4: bytes) -> tuple[str, int]:
    if not strand:
        return strand, 0
    shift = int.from_bytes(k4, "big") % len(strand)
    if shift == 0:
        return strand, shift
    return strand[-shift:] + strand[:-shift], shift


def inverse_shift(strand: str, k4: bytes) -> str:
    if not strand:
        return strand
    shift = int.from_bytes(k4, "big") % len(strand)
    if shift == 0:
        return strand
    return strand[shift:] + strand[:shift]
