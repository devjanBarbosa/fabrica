"""Leitura de chaves: variável de ambiente ou Keychain do macOS. Nunca grava nem exibe o valor."""
from __future__ import annotations

import os
import shutil
import subprocess


class MissingCredential(RuntimeError):
    pass


def get_key(env_name: str, keychain_service: str | None) -> str | None:
    value = os.environ.get(env_name, "").strip()
    if value:
        return value
    if keychain_service and shutil.which("security"):
        r = subprocess.run(
            ["security", "find-generic-password", "-a", os.environ.get("USER", ""), "-s", keychain_service, "-w"],
            capture_output=True, text=True,
        )
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    return None


def key_source(env_name: str, keychain_service: str | None) -> str | None:
    """Diz de onde a chave viria, sem lê-la para fora do processo."""
    if os.environ.get(env_name, "").strip():
        return f"variável {env_name}"
    if keychain_service and shutil.which("security"):
        r = subprocess.run(
            ["security", "find-generic-password", "-a", os.environ.get("USER", ""), "-s", keychain_service],
            capture_output=True, text=True,
        )
        if r.returncode == 0:
            return f"Keychain ({keychain_service})"
    return None


def require_key(section: dict) -> str:
    key = get_key(section["api_key_env"], section.get("keychain_service"))
    if not key:
        raise MissingCredential(
            f"credencial ausente: defina {section['api_key_env']} ou o item '{section.get('keychain_service')}' no Keychain"
        )
    return key
