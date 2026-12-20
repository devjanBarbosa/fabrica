"""Configuração padrão e mesclagem com um arquivo TOML opcional."""
from __future__ import annotations

import copy
import hashlib
import json
import tomllib
from pathlib import Path

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts"

DEFAULTS: dict = {
    "download": {
        # res = menor lado do vídeo no yt-dlp; prefere o mais próximo de 720 sem passar.
        "format_sort": "res:720",
        "timeout_s": 600,
    },
    "audio": {
        "sample_rate": 16000,
        "format": "flac",
        # Pedaços longos estouram o limite de 60 s de processamento do provedor.
        "chunk_max_s": 480,
        "chunk_search_window_s": 60,
        "silence_noise_db": -35,
        "silence_min_s": 0.3,
    },
    "asr": {
        "provider": "openrouter",
        "base_url": "https://openrouter.ai/api/v1",
        "model": "openai/whisper-large-v3-turbo",
        "api_key_env": "OPENROUTER_API_KEY",
        "keychain_service": "openrouter-api",
        "timeout_s": 120,
        "transport_retries": 2,
        "max_upload_mb": 24,
        # Nova tentativa nos buracos sem palavras que não são silêncio (ver review.asr_gap_*).
        "gap_retry": True,
        "gap_margin_ms": 1500,
    },
    "llm": {
        "provider": "inception",
        "base_url": "https://api.inceptionlabs.ai/v1",
        "model": "mercury-3",
        "api_key_env": "INCEPTION_API_KEY",
        "keychain_service": "inception-api",
        "reasoning_effort": "low",
        "max_completion_tokens": 32768,
        "stream": False,
        "timeout_s": 180,
        "transport_retries": 2,
        "structure_repair_retries": 1,
        # "two_step": finais dos beats numa chamada e tradução em outra (decisão de Derick, 2026-10-30).
        # "single": beats e tradução juntos, como na especificação v0.2.
        "flow": "two_step",
        "prompt": "beats_v1.md",
        # Só no flow "single": acima disso, passa direto às duas etapas.
        "single_call_max_words": 6000,
        # Faixas de segmentação; com 796-808 palavras, uma faixa usou de 9.100 a 19.700 tokens de saída.
        "long_core_words": 800,
        "long_context_words": 150,
        "long_segment_prompt": "beats_long_segment_v1.md",
        # v2 (2026-10-30): tradução adaptada ao português falado no Brasil, depois de Derick achar a v1 estranha.
        "translate_prompt": "translate_v2.md",
        "translate_reasoning_effort": "low",
        # Modelo da tradução (qualquer API chat/completions). Claude Sonnet 5.5 pelo OpenRouter, escolhido por
        # Derick em 2026-10-30 depois da comparação em VID-E002. None volta a traduzir com o Mercury.
        "translate_with": {
            "base_url": "https://openrouter.ai/api/v1",
            "model": "anthropic/claude-sonnet-5.5",
            "api_key_env": "OPENROUTER_API_KEY",
            "keychain_service": "openrouter-api",
            "reasoning_effort": "",
            "max_completion_tokens": 16000,
        },
        # Lotes menores em paralelo: 796 palavras em 4 lotes levaram ~11 s, contra 29 s num lote só.
        "translate_batch_words": 300,
        "max_parallel": 4,
        "min_split_words": 100,
        "translate_context_words": 120,
    },
    "scenes": {
        "detector": "adaptive",
        "adaptive_threshold": 3.0,
        "min_content_val": 15.0,
        "min_scene_len_seconds": 0.15,
        "analysis_max_width": 640,
        "frame_skip": 0,
    },
    "screenshots": {
        "format": "jpg",
        "quality": 90,
        "preferred_position": 0.50,
        "fallback_positions": [0.25, 0.75],
        "black_luma_max": 12.0,
        "black_luma_std_max": 6.0,
        "max_seek_gap_ms": 4000,
    },
    "layout": {
        "thumb_width": 180,
        "per_row": 4,
        "padding": 8,
        "label_height": 22,
        "font_size": 13,
        "background": [236, 236, 236],
        "label_color": [40, 40, 40],
    },
    "review": {
        "long_silence_ms": 10000,
        # Buraco entre palavras com som: possível fala pulada pelo ASR.
        "asr_gap_min_ms": 2500,
        "asr_gap_max_silence_share": 0.5,
    },
    "export": {
        "include_video": False,
    },
}


def deep_merge(base: dict, extra: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in extra.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def load_config(path: str | None = None, overrides: dict | None = None) -> dict:
    cfg = copy.deepcopy(DEFAULTS)
    if path:
        with open(path, "rb") as f:
            cfg = deep_merge(cfg, tomllib.load(f))
    if overrides:
        cfg = deep_merge(cfg, overrides)
    return cfg


def fingerprint(*parts) -> str:
    """Hash estável de partes serializáveis; usado para cache e invalidação."""
    h = hashlib.sha256()
    for p in parts:
        h.update(json.dumps(p, sort_keys=True, ensure_ascii=False, default=str).encode())
        h.update(b"\x00")
    return h.hexdigest()[:16]


def prompt_text(name: str) -> str:
    return (PROMPTS_DIR / name).read_text(encoding="utf-8").strip()
