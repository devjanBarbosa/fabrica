"""Entrada: arquivo local, URL direta ou página resolvida pelo yt-dlp."""
from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from pathlib import Path


class SourceError(RuntimeError):
    pass


def is_url(source: str) -> bool:
    return bool(re.match(r"^https?://", source.strip(), re.I))


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(chunk):
            h.update(b)
    return h.hexdigest()


def download(url: str, dest_dir: Path, cfg: dict) -> tuple[Path, dict]:
    """Baixa só o vídeo pedido (sem playlist), sem recodificar."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    for old in dest_dir.glob("source.*"):
        old.unlink()
    cmd = [
        sys.executable, "-m", "yt_dlp",
        "--no-playlist", "--no-progress", "--no-warnings",
        "-S", cfg["download"]["format_sort"],
        "--merge-output-format", "mp4/mkv",
        "-o", str(dest_dir / "source.%(ext)s"),
        "--print", "after_move:filepath",
        "--write-info-json", "--no-write-comments",
        "--", url,
    ]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=cfg["download"]["timeout_s"])
    except subprocess.TimeoutExpired:
        raise SourceError(f"download excedeu {cfg['download']['timeout_s']} s; tente informar o arquivo local")
    if r.returncode != 0:
        tail = "\n".join(line for line in r.stderr.strip().splitlines()[-4:])
        raise SourceError(
            "não foi possível baixar a URL (origem não suportada, privada ou exige sessão). "
            f"Informe o arquivo local do vídeo. Detalhe do yt-dlp: {tail}"
        )
    lines = [line for line in r.stdout.strip().splitlines() if line.strip()]
    if not lines or not Path(lines[-1]).exists():
        raise SourceError("o yt-dlp terminou sem gerar arquivo de vídeo")
    path = Path(lines[-1])
    info = {}
    info_path = dest_dir / "source.info.json"
    if info_path.exists():
        import json
        raw = json.loads(info_path.read_text())
        info = {k: raw.get(k) for k in ("id", "title", "uploader", "webpage_url", "extractor", "format_id",
                                        "width", "height", "fps", "duration", "upload_date")}
        info_path.unlink()
    return path, info


def resolve(source: str, media_dir: Path, cfg: dict) -> dict:
    if is_url(source):
        path, info = download(source, media_dir, cfg)
        origin = "url"
    else:
        path = Path(source).expanduser().resolve()
        if not path.is_file():
            raise SourceError(f"arquivo não encontrado: {path}")
        info, origin = {}, "file"
    return {"origin": origin, "source": source, "path": str(path), "size_bytes": path.stat().st_size,
            "source_hash": sha256_file(path), "download_info": info}
