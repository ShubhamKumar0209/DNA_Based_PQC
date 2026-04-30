from __future__ import annotations

from collections import Counter
from typing import Callable

import numpy as np

from .utils import hamming_distance_bytes, xor_bytes


def shannon_entropy_bytes(data: bytes) -> float:
    if not data:
        return 0.0
    counts = Counter(data)
    probs = np.array([c / len(data) for c in counts.values()], dtype=float)
    return float(-np.sum(probs * np.log2(probs)))


def autocorrelation_lag1(data: bytes) -> float:
    if len(data) < 3:
        return 0.0
    x = np.array(list(data), dtype=float)
    x = x - np.mean(x)
    numerator = np.sum(x[:-1] * x[1:])
    denominator = np.sum(x * x)
    if denominator == 0:
        return 0.0
    return float(numerator / denominator)


def differential_probability(
    encrypt_fn: Callable[[bytes], bytes],
    block_size: int,
    trials: int,
    seed: int,
) -> float:
    rng = np.random.default_rng(seed)
    delta = bytearray(block_size)
    delta[0] = 0x01

    freq: Counter[bytes] = Counter()
    for _ in range(trials):
        p = rng.integers(0, 256, size=block_size, dtype=np.uint8).tobytes()
        p2 = xor_bytes(p, bytes(delta))
        c1 = encrypt_fn(p)
        c2 = encrypt_fn(p2)
        d = xor_bytes(c1, c2)
        freq[d] += 1

    return float(max(freq.values()) / trials)


def avalanche_plaintext(
    encrypt_fn: Callable[[bytes], bytes],
    block_size: int,
    trials: int,
    seed: int,
) -> float:
    rng = np.random.default_rng(seed)
    total_ratio = 0.0
    bit_len = block_size * 8
    for _ in range(trials):
        p = bytearray(rng.integers(0, 256, size=block_size, dtype=np.uint8).tolist())
        idx = int(rng.integers(0, bit_len))
        byte_i = idx // 8
        bit_i = idx % 8
        p2 = bytearray(p)
        p2[byte_i] ^= 1 << bit_i

        c1 = encrypt_fn(bytes(p))
        c2 = encrypt_fn(bytes(p2))
        total_ratio += hamming_distance_bytes(c1, c2) / bit_len

    return float(total_ratio / trials)


def key_sensitivity(
    encrypt_with_key_fn: Callable[[bytes, bytes], bytes],
    block_size: int,
    trials: int,
    seed: int,
    base_key: bytes,
) -> float:
    rng = np.random.default_rng(seed)
    total_ratio = 0.0
    bit_len = block_size * 8

    for _ in range(trials):
        p = rng.integers(0, 256, size=block_size, dtype=np.uint8).tobytes()
        key2 = bytearray(base_key)
        idx = int(rng.integers(0, len(base_key) * 8))
        key2[idx // 8] ^= 1 << (idx % 8)

        c1 = encrypt_with_key_fn(p, base_key)
        c2 = encrypt_with_key_fn(p, bytes(key2))
        total_ratio += hamming_distance_bytes(c1, c2) / bit_len

    return float(total_ratio / trials)


def _bit_matrix(blocks: list[bytes]) -> np.ndarray:
    if not blocks:
        return np.empty((0, 0), dtype=np.uint8)
    size = len(blocks[0])
    arr = np.array([list(b[:size]) for b in blocks], dtype=np.uint8)
    return np.unpackbits(arr, axis=1)


def linear_probability_bias(plaintexts: list[bytes], ciphertexts: list[bytes], sample_bits: int = 32) -> float:
    if len(plaintexts) != len(ciphertexts):
        raise ValueError("plaintext/ciphertext sample size mismatch")
    if not plaintexts:
        return 0.0

    p_bits = _bit_matrix(plaintexts)
    c_bits = _bit_matrix(ciphertexts)

    p_cols = min(sample_bits, p_bits.shape[1])
    c_cols = min(sample_bits, c_bits.shape[1])

    max_bias = 0.0
    for i in range(p_cols):
        pi = p_bits[:, i]
        for j in range(c_cols):
            cj = c_bits[:, j]
            prob_equal = float(np.mean(pi == cj))
            bias = abs(prob_equal - 0.5)
            if bias > max_bias:
                max_bias = bias
    return max_bias


def plaintext_cipher_correlation(plaintexts: list[bytes], ciphertexts: list[bytes]) -> float:
    if len(plaintexts) != len(ciphertexts) or not plaintexts:
        return 0.0

    p_values = []
    c_values = []
    for p, c in zip(plaintexts, ciphertexts):
        n = min(len(p), len(c))
        p_values.extend(p[:n])
        c_values.extend(c[:n])

    if len(p_values) < 2:
        return 0.0
    arr_p = np.array(p_values, dtype=float)
    arr_c = np.array(c_values, dtype=float)
    corr = np.corrcoef(arr_p, arr_c)[0, 1]
    if np.isnan(corr):
        return 0.0
    return float(corr)


def bootstrap_ci(
    values: list[float],
    n_bootstrap: int,
    confidence: float,
    seed: int,
) -> tuple[float, float, float]:
    if not values:
        return float("nan"), float("nan"), float("nan")
    arr = np.array(values, dtype=float)
    rng = np.random.default_rng(seed)
    means = []
    for _ in range(n_bootstrap):
        sample = rng.choice(arr, size=arr.size, replace=True)
        means.append(float(np.mean(sample)))
    means_arr = np.array(means, dtype=float)
    alpha = 1.0 - confidence
    low = float(np.quantile(means_arr, alpha / 2.0))
    high = float(np.quantile(means_arr, 1.0 - alpha / 2.0))
    return float(np.mean(arr)), low, high
