"""Funções partilhadas: inventário, credenciais, ligação SSH e execução."""
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml
from scrapli.driver.core import IOSXRDriver

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"


def load_inventory() -> dict:
    with open(BASE_DIR / "inventory.yaml", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def get_credentials() -> tuple[str, str]:
    user, password = os.getenv("NET_USERNAME"), os.getenv("NET_PASSWORD")
    if not user or not password:
        sys.exit("Defina as variáveis de ambiente NET_USERNAME e NET_PASSWORD.")
    return user, password


def connect(device: dict) -> IOSXRDriver:
    """Devolve uma ligação para usar com 'with'."""
    user, password = get_credentials()
    return IOSXRDriver(
        host=device["host"],
        auth_username=user,
        auth_password=password,
        auth_strict_key=False,  # apenas para laboratório
        transport="paramiko",
        timeout_socket=10,
        timeout_transport=30,
        timeout_ops=60,
    )


def run_on_all(devices: dict, task, parallel: bool = False) -> dict:
    """Executa task(nome, dados) em todos os equipamentos.

    Uma falha num equipamento não interrompe os restantes.
    Devolve {nome: (sucesso, resultado_ou_erro, segundos)}.
    """
    def safe(item):
        name, device = item
        start = time.perf_counter()
        try:
            return name, (True, task(name, device), time.perf_counter() - start)
        except Exception as error:  # ligação, autenticação, timeout, etc.
            message = f"{type(error).__name__}: {error}"
            return name, (False, message, time.perf_counter() - start)

    if parallel:
        with ThreadPoolExecutor(max_workers=len(devices)) as pool:
            return dict(pool.map(safe, devices.items()))
    return dict(map(safe, devices.items()))
