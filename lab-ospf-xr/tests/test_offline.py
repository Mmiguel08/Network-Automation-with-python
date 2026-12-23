"""Testes sem routers, com saídas de exemplo (sintéticas, formato IOS XR)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "automation"))
from ospf_parsers import analyze_link, neighbor_state, parse_side  # noqa: E402
from write_config import validate  # noqa: E402

NEIGHBORS = """
Neighbor ID     Pri   State           Dead Time   Address         Interface
10.10.0.3       1     FULL/DR         00:00:34    10.10.0.14      GigabitEthernet0/0/0/0
    Neighbor is up for 01:53:06
10.10.0.2       1     EXSTART/DR      00:00:35    10.10.0.6       GigabitEthernet0/0/0/1
10.10.0.2       1     FULL/DROTHER    00:00:38    192.168.1.102   GigabitEthernet0/0/0/2
"""


def side(mtu):
    return parse_side({
        "interface": f"GigabitEthernet0/0/0/1 is up, line protocol is up\n  MTU {mtu} bytes, BW 1000000 Kbit",
        "ospf": "  Internet Address 10.10.0.5/30, Area 0\n  Timer intervals configured, Hello 10, Dead 40",
    })


def test_neighbor_state():
    assert neighbor_state(NEIGHBORS, "GigabitEthernet0/0/0/1", "10.10.0.6") == "EXSTART/DR"
    assert neighbor_state(NEIGHBORS, "GigabitEthernet0/0/0/1", "10.10.0.99") is None


def test_mtu_mismatch():
    ok, causes = analyze_link("Router-1", side(1000), "EXSTART/DR",
                              "Router-2", side(1514), "EXSTART/BDR")
    assert not ok
    assert "MTU divergente: Router-1=1000 vs Router-2=1514" in causes


def test_healthy():
    assert analyze_link("R1", side(1514), "FULL/DR", "R2", side(1514), "FULL/BDR") == (True, [])


def test_reject_injection():
    with pytest.raises(ValueError):
        validate("x\nshutdown", "Loopback0")
    validate("Loopback0-managed-by-automation", "Loopback0")
