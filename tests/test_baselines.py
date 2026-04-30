from __future__ import annotations

import pytest

from dnapqc.baselines import AsconBaseline, PqcXorHybridBaseline, SpeckBaseline


@pytest.mark.parametrize("hex_pt", [
    "00112233445566778899aabbccddeeff",
    "ffeeddccbbaa99887766554433221100",
])
def test_speck_baseline_roundtrip(hex_pt: str) -> None:
    b = SpeckBaseline(seed=42)
    pt = bytes.fromhex(hex_pt)
    packet = b.encrypt_block(pt)
    recovered = b.decrypt_block(packet)
    assert recovered == pt


def test_pqc_xor_baseline_roundtrip() -> None:
    b = PqcXorHybridBaseline(seed=42, prefer_oqs=False)
    pt = bytes.fromhex("00112233445566778899aabbccddeeff")
    packet = b.encrypt_block(pt)
    recovered = b.decrypt_block(packet)
    assert recovered == pt


def test_ascon_baseline_optional() -> None:
    pt = bytes.fromhex("00112233445566778899aabbccddeeff")
    try:
        b = AsconBaseline(seed=42)
    except RuntimeError:
        pytest.skip("ascon package unavailable")
    packet = b.encrypt_block(pt, counter=1)
    recovered = b.decrypt_block(packet)
    assert recovered == pt
