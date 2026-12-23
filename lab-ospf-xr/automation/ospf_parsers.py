"""Interpretação das saídas do IOS XR e análise de um enlace OSPF (sem rede)."""
import re

NEIGHBOR_RE = re.compile(
    r"^\s*(?P<id>\d+\.\d+\.\d+\.\d+)\s+\d+\s+(?P<state>[A-Z0-9]+/\s*[A-Z-]+)"
    r"\s+[\d:]+\s+(?P<address>\d+\.\d+\.\d+\.\d+)\s+(?P<interface>\S+)",
    re.MULTILINE,
)


def neighbor_state(output: str, interface: str, peer_ip: str):
    for match in NEIGHBOR_RE.finditer(output):
        if match["interface"] == interface and match["address"] == peer_ip:
            return match["state"].replace(" ", "")
    return None


def _search(pattern: str, text: str):
    match = re.search(pattern, text)
    return match.group(1) if match else None


def parse_side(data: dict) -> dict:
    """data: saídas 'interface' (show interfaces) e 'ospf' (show ospf interface)."""
    interface, ospf = data["interface"], data["ospf"]
    return {
        "admin_down": "administratively down" in interface,
        "line_down": "line protocol is down" in interface,
        "mtu": _search(r"MTU (\d+) bytes", interface),
        "area": _search(r"\bArea ([\d.]+)", ospf),
        "hello": _search(r"Hello (\d+)", ospf),
        "dead": _search(r"Dead (\d+)", ospf),
    }


def analyze_link(name_a, a: dict, state_a, name_b, b: dict, state_b):
    """Devolve (saudável, lista_de_causas_prováveis)."""
    if all(s and s.startswith("FULL/") for s in (state_a, state_b)):
        return True, []
    causes = []
    for name, side in ((name_a, a), (name_b, b)):
        if side["admin_down"]:
            causes.append(f"Interface administrativamente desativada em {name}")
        elif side["line_down"]:
            causes.append(f"Line protocol down em {name}")
        if side["area"] is None:
            causes.append(f"OSPF não aparece ativo na interface de {name}")
    for key, label in (("mtu", "MTU"), ("area", "Área OSPF"),
                       ("hello", "Hello timer"), ("dead", "Dead timer")):
        if a[key] and b[key] and a[key] != b[key]:
            causes.append(f"{label} divergente: {name_a}={a[key]} vs {name_b}={b[key]}")
    if any(s and s.startswith(("EXSTART", "EXCHANGE")) for s in (state_a, state_b)):
        causes.append("Adjacência em EXSTART/EXCHANGE: verifique MTU e router-id duplicado")
    return False, causes or ["Causa não identificada: verifique ACLs, autenticação e tipo de rede"]
