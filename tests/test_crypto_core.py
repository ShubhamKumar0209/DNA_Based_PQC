from __future__ import annotations

from dnapqc.dna import (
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
from dnapqc.pipeline import DnaPqcLightCipher
from dnapqc.utils import stable_hash


def test_dna_encode_decode_roundtrip() -> None:
    data = bytes.fromhex("00112233445566778899aabbccddeeff")
    strand = bytes_to_dna(data)
    recovered = dna_to_bytes(strand)
    assert recovered == data


def test_dna_operations_are_reversible() -> None:
    data = bytes.fromhex("00112233445566778899aabbccddeeff")
    strand = bytes_to_dna(data)
    k1, k2, k3, k4 = [stable_hash(tag, digest_size=4) for tag in [b"k1", b"k2", b"k3", b"k4"]]

    s1, _ = apply_substitution(strand, k1)
    s2 = apply_mutation(s1, k2)
    s3, _ = apply_crossover(s2, k3)
    s4, _ = apply_shift(s3, k4)

    r3 = inverse_shift(s4, k4)
    r2 = inverse_crossover(r3, k3)
    r1 = inverse_mutation(r2, k2)
    r0 = inverse_substitution(r1, k1)

    assert r0 == strand


def test_pipeline_roundtrip_full_fixed_key() -> None:
    cipher = DnaPqcLightCipher(seed=42, variant="full")
    key = stable_hash(b"fixed", digest_size=16)
    pt = bytes.fromhex("00112233445566778899aabbccddeeff")
    packet = cipher.encrypt_block(pt, fixed_session_key=key)
    recovered = cipher.decrypt_block(packet, fixed_session_key=key)
    assert recovered == pt


def test_pipeline_roundtrip_dna_only() -> None:
    cipher = DnaPqcLightCipher(seed=42, variant="dna_only")
    pt = bytes.fromhex("ffeeddccbbaa99887766554433221100")
    packet = cipher.encrypt_block(pt)
    recovered = cipher.decrypt_block(packet)
    assert recovered == pt


def test_pipeline_roundtrip_mlwe_only_fixed_key() -> None:
    cipher = DnaPqcLightCipher(seed=42, variant="mlwe_only")
    key = stable_hash(b"fixed2", digest_size=16)
    pt = bytes.fromhex("0123456789abcdeffedcba9876543210")
    packet = cipher.encrypt_block(pt, fixed_session_key=key)
    recovered = cipher.decrypt_block(packet, fixed_session_key=key)
    assert recovered == pt


def test_randomized_dna_pipeline_invariants() -> None:
    data = bytes.fromhex("00112233445566778899aabbccddeeff")
    strand = bytes_to_dna(data)

    for i in range(200):
        k1 = stable_hash(b"k1" + i.to_bytes(2, "big"), digest_size=4)
        k2 = stable_hash(b"k2" + i.to_bytes(2, "big"), digest_size=4)
        k3 = stable_hash(b"k3" + i.to_bytes(2, "big"), digest_size=4)
        k4 = stable_hash(b"k4" + i.to_bytes(2, "big"), digest_size=4)

        s1, _ = apply_substitution(strand, k1)
        s2 = apply_mutation(s1, k2)
        s3, _ = apply_crossover(s2, k3)
        s4, _ = apply_shift(s3, k4)

        assert len(s4) == len(strand)

        r3 = inverse_shift(s4, k4)
        r2 = inverse_crossover(r3, k3)
        r1 = inverse_mutation(r2, k2)
        r0 = inverse_substitution(r1, k1)
        assert r0 == strand
