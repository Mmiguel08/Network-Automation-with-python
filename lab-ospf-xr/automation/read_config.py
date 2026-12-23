"""Lê e guarda a running-config de todos os equipamentos."""
import argparse
import time
from datetime import datetime

from common import OUTPUT_DIR, connect, get_credentials, load_inventory, run_on_all


def backup(name: str, device: dict):
    with connect(device) as conn:
        response = conn.send_command("show running-config")
    if response.failed:
        raise RuntimeError(response.result)
    folder = OUTPUT_DIR / "running-configs"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}_{datetime.now():%Y%m%d-%H%M%S}.txt"
    path.write_text(response.result, encoding="utf-8")
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parallel", action="store_true")
    args = parser.parse_args()
    get_credentials()
    devices = load_inventory()["devices"]

    print(f"Iniciando leitura de configuração em {len(devices)} dispositivo(s)...\n")
    start = time.perf_counter()
    results = run_on_all(devices, backup, args.parallel)
    for name, (ok, data, seconds) in results.items():
        status = "[OK]  " if ok else "[ERRO]"
        print(f"{status} {name:<10} -> {data}  ({seconds:.2f}s)")
    success = sum(ok for ok, _, _ in results.values())
    print(f"\nResumo: {success}/{len(devices)} dispositivos lidos com sucesso "
          f"em {time.perf_counter() - start:.2f}s.")
    return 0 if success == len(devices) else 1


if __name__ == "__main__":
    raise SystemExit(main())
