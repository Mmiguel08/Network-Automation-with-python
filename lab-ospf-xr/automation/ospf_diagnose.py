"""Diagnostica as adjacências OSPF dos enlaces definidos no inventário."""
import argparse
import time

from common import connect, get_credentials, load_inventory, run_on_all
from ospf_parsers import analyze_link, neighbor_state, parse_side


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parallel", action="store_true")
    args = parser.parse_args()
    get_credentials()
    inventory = load_inventory()
    devices, links = inventory["devices"], inventory["links"]

    def collect(name: str, device: dict) -> dict:
        interfaces = [end["interface"] for link in links
                      for end in link.values() if end["device"] == name]
        with connect(device) as conn:
            def run(command: str) -> str:
                response = conn.send_command(command)
                if response.failed:
                    raise RuntimeError(f"Comando falhou: {command}")
                return response.result

            return {
                "neighbors": run("show ospf neighbor"),
                "interfaces": {i: {"interface": run(f"show interfaces {i}"),
                                   "ospf": run(f"show ospf interface {i}")}
                               for i in interfaces},
            }

    print(f"Coletando dados OSPF de {len(devices)} dispositivo(s)...\n")
    start = time.perf_counter()
    results = run_on_all(devices, collect, args.parallel)
    healthy = True
    for link in links:
        a, b = link["a"], link["b"]
        print(f"--- Enlace {a['device']}:{a['interface']}  <->  {b['device']}:{b['interface']} ---")
        unavailable = [e["device"] for e in (a, b) if not results[e["device"]][0]]
        if unavailable:
            healthy = False
            for name in unavailable:
                print(f"  [SEM DADOS] {name}: {results[name][1]}")
            print()
            continue
        sides, states = [], []
        for end, peer in ((a, b), (b, a)):
            data = results[end["device"]][1]
            sides.append(parse_side(data["interfaces"][end["interface"]]))
            states.append(neighbor_state(data["neighbors"], end["interface"], peer["ip"]))
        ok, causes = analyze_link(a["device"], sides[0], states[0],
                                  b["device"], sides[1], states[1])
        summary = f"{a['device']}={states[0] or 'SEM VIZINHO'}, {b['device']}={states[1] or 'SEM VIZINHO'}"
        if ok:
            print(f"  [OK] Adjacência FULL confirmada nos dois lados ({summary}).\n")
        else:
            healthy = False
            print(f"  [ADJACÊNCIA NÃO ESTÁ FULL] {summary}\n  Causas prováveis identificadas:")
            print("".join(f"    - {cause}\n" for cause in causes))
    print(f"Diagnóstico automatizado concluído em {time.perf_counter() - start:.2f}s.")
    return 0 if healthy else 1


if __name__ == "__main__":
    raise SystemExit(main())
