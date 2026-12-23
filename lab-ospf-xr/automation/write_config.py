"""Aplica uma descrição padronizada numa interface de todos os equipamentos."""
import argparse
import re
import time
from datetime import datetime

from common import OUTPUT_DIR, connect, get_credentials, load_inventory, run_on_all

DESCRIPTION_RE = re.compile(r"[A-Za-z0-9 _./:-]{1,200}")
INTERFACE_RE = re.compile(r"(Loopback\d+|GigabitEthernet\d+/\d+/\d+/\d+)")
ERRORS = ["% Invalid", "% Incomplete", "% Ambiguous", "% Failed"]


def validate(description: str, interface: str) -> None:
    if not DESCRIPTION_RE.fullmatch(description):
        raise ValueError("Descrição inválida (1-200 caracteres: letras, números, espaço _ . / : -).")
    if not INTERFACE_RE.fullmatch(interface):
        raise ValueError(f"Interface inválida: {interface}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("description")
    parser.add_argument("--interface", default="Loopback0")
    parser.add_argument("--parallel", action="store_true")
    args = parser.parse_args()
    try:
        validate(args.description, args.interface)
    except ValueError as error:
        parser.error(str(error))
    get_credentials()
    devices = load_inventory()["devices"]
    folder = OUTPUT_DIR / "snapshots"
    folder.mkdir(parents=True, exist_ok=True)
    stamp = f"{datetime.now():%Y%m%d-%H%M%S}"

    def apply(name: str, device: dict):
        show = f"show running-config interface {args.interface}"
        with connect(device) as conn:
            before = conn.send_command(show).result
            (folder / f"{name}_{stamp}_antes.txt").write_text(before, encoding="utf-8")
            # Em caso de erro, o Scrapli envia "abort" e descarta a alteração
            response = conn.send_configs(
                [f"interface {args.interface}", f"description {args.description}", "commit"],
                failed_when_contains=ERRORS,
                stop_on_failed=True,
            )
            if response.failed:
                raise RuntimeError(response.result)
            after = conn.send_command(show).result
            (folder / f"{name}_{stamp}_depois.txt").write_text(after, encoding="utf-8")
        if f"description {args.description.strip()}" not in after:
            raise RuntimeError("A descrição não aparece na configuração após o commit.")

    print(f"Aplicando description '{args.description}' na interface {args.interface} "
          f"de {len(devices)} dispositivo(s)...\n")
    start = time.perf_counter()
    results = run_on_all(devices, apply, args.parallel)
    for name, (ok, data, seconds) in results.items():
        print(f"{'[OK]  ' if ok else '[ERRO]'} {name:<10} ({seconds:.2f}s)" + ("" if ok else f" {data}"))
    success = sum(ok for ok, _, _ in results.values())
    print(f"\nResumo: {success}/{len(devices)} dispositivos alterados com sucesso "
          f"({100 * success / len(devices):.1f}%) em {time.perf_counter() - start:.2f}s.")
    print(f"Snapshots antes/depois salvos em: {folder}")
    return 0 if success == len(devices) else 1


if __name__ == "__main__":
    raise SystemExit(main())
