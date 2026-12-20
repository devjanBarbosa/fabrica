"""CLI: doctor, process, batch, resume e render."""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from importlib import metadata
from pathlib import Path

import httpx

from .config import load_config
from .credentials import get_key, key_source
from .media import tool_version
from .pipeline import JobResult, Runner

EXIT = {"completed": 0, "needs_review": 3, "failed": 1}


def _progress(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


def _print_result(r: JobResult) -> None:
    print()
    if r.status == "failed":
        print(f"FALHOU: {r.error}")
        print(f"Diretório do job: {r.job_dir}")
        print("Etapas concluídas ficam em cache; use `beat-video resume` depois de corrigir a causa.")
        return
    s = r.summary
    print(f"Situação: {s['status']}")
    print(f"Beats: {s['beats']} · Cenas: {s['shots']} · Screenshots: {s['frames']}")
    print(f"Alertas de revisão: {s['warnings']} (e {s['infos']} informativos) — ver review.json")
    print(f"Tempo total: {(s['total_ms'] or 0) / 1000:.2f} s")
    if s.get("stages_ms"):
        print("Por etapa: " + ", ".join(f"{k} {v / 1000:.2f} s" for k, v in s["stages_ms"].items()))
    if s.get("cache_hits"):
        print("Reaproveitadas do cache: " + ", ".join(s["cache_hits"]))
    print(f"Relatório: {s['report']}")
    print(f"Pacote: {s['zip']}")


def cmd_doctor(args) -> int:
    cfg = load_config(args.config)
    ok = True
    print(f"Python {sys.version.split()[0]}")
    for tool in ("ffmpeg", "ffprobe"):
        v = tool_version(tool)
        print(f"{tool}: {v or 'AUSENTE'}")
        ok &= v is not None
    for pkg in ("av", "scenedetect", "opencv-python-headless", "pillow", "pydantic", "yt-dlp", "httpx"):
        try:
            print(f"{pkg}: {metadata.version(pkg)}")
        except metadata.PackageNotFoundError:
            print(f"{pkg}: AUSENTE")
            ok = False
    print("ASR: remoto (OpenRouter, " + cfg["asr"]["model"] + "); não usa GPU local")
    print("Texto: " + f"{cfg['llm']['model']} (Inception), reasoning_effort={cfg['llm']['reasoning_effort']}")
    checks = [("OpenRouter", cfg["asr"], f"{cfg['asr']['base_url']}/key"),
              ("Inception", cfg["llm"], f"{cfg['llm']['base_url']}/models")]
    for name, sec, url in checks:
        src = key_source(sec["api_key_env"], sec.get("keychain_service"))
        if not src:
            print(f"Credencial {name}: AUSENTE ({sec['api_key_env']} ou Keychain '{sec.get('keychain_service')}')")
            ok = False
            continue
        if not args.online:
            print(f"Credencial {name}: presente em {src}; não validada (use --online para uma requisição autenticada)")
            continue
        try:
            r = httpx.get(url, headers={"Authorization": f"Bearer {get_key(sec['api_key_env'], sec.get('keychain_service'))}"}, timeout=20)
            status = "válida (requisição autenticada respondeu 200)" if r.status_code == 200 else f"RECUSADA (HTTP {r.status_code})"
            ok &= r.status_code == 200
        except httpx.HTTPError as e:
            status = f"não verificada: {type(e).__name__}"
            ok = False
        print(f"Credencial {name}: {src}; {status}")
    return 0 if ok else 1


def _overrides(args) -> dict:
    o: dict = {}
    if getattr(args, "include_video", False):
        o["export"] = {"include_video": True}
    return o


def cmd_process(args) -> int:
    runner = Runner(args.config, progress=_progress)
    r = runner.process(args.source, args.output, language=args.language, overrides=_overrides(args))
    _print_result(r)
    return EXIT[r.status]


def _slug(source: str, i: int) -> str:
    base = Path(source.split("?")[0].rstrip("/")).stem or "video"
    base = re.sub(r"[^A-Za-z0-9._-]+", "-", base).strip("-")[:40] or "video"
    return f"{i:03d}-{base}-{hashlib.sha1(source.encode()).hexdigest()[:6]}"


def cmd_batch(args) -> int:
    runner = Runner(args.config, progress=_progress)  # uma instância de clientes para todo o lote
    lines = [l.strip() for l in Path(args.inputs).read_text(encoding="utf-8").splitlines()]
    entries = []
    for l in lines:
        if not l or l.startswith("#"):
            continue
        if l in entries:
            _progress(f"origem repetida ignorada: {l.split('?')[0]}")
            continue
        entries.append(l)
    root = Path(args.output_root)
    results = []
    for i, src in enumerate(entries, 1):
        _progress(f"\n=== {i}/{len(entries)}: {src}")
        job = root / _slug(src, i)
        r = runner.resume(str(job)) if (job / "job_request.json").exists() else runner.process(src, str(job), language=args.language, overrides=_overrides(args))
        _print_result(r)
        results.append((src, r))
    print("\nResumo do lote:")
    for src, r in results:
        print(f"- {r.status}: {src} → {r.job_dir}" + (f" ({r.error})" if r.error else ""))
    return max((EXIT[r.status] for _, r in results), default=0)


def cmd_resume(args) -> int:
    r = Runner(args.config, progress=_progress).resume(args.job_dir, overrides=_overrides(args))
    _print_result(r)
    return EXIT[r.status]


def cmd_render(args) -> int:
    r = Runner(args.config, progress=_progress).render(args.job_dir, overrides=_overrides(args))
    _print_result(r)
    return EXIT[r.status]


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="beat-video", description="Copy por beats narrativos, com tradução e cenas.")
    p.add_argument("--config", help="arquivo TOML com ajustes sobre a configuração padrão")
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("doctor", help="verifica ferramentas, dependências e credenciais")
    d.add_argument("--online", action="store_true", help="faz uma requisição autenticada a cada provedor")
    d.set_defaults(fn=cmd_doctor)
    pr = sub.add_parser("process", help="processa um vídeo (arquivo ou URL)")
    pr.add_argument("source")
    pr.add_argument("--output", required=True)
    pr.add_argument("--language", help="idioma do áudio (ISO-639-1); sem ele, detecção automática")
    pr.add_argument("--include-video", action="store_true", help="inclui o vídeo original no ZIP")
    pr.set_defaults(fn=cmd_process)
    b = sub.add_parser("batch", help="processa uma origem por linha")
    b.add_argument("inputs")
    b.add_argument("--output-root", required=True)
    b.add_argument("--language")
    b.add_argument("--include-video", action="store_true")
    b.set_defaults(fn=cmd_batch)
    rs = sub.add_parser("resume", help="continua etapas pendentes ou com falha")
    rs.add_argument("job_dir")
    rs.set_defaults(fn=cmd_resume)
    rn = sub.add_parser("render", help="regenera a apresentação sem chamar ASR nem Mercury")
    rn.add_argument("job_dir")
    rn.set_defaults(fn=cmd_render)
    args = p.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
