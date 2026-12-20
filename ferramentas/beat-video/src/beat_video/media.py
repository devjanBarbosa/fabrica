"""Inspeção com FFprobe, relógio normalizado e preparação do áudio."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path

from .models import MediaInfo, StreamInfo


class MediaError(RuntimeError):
    pass


def _run(cmd: list[str], timeout: int = 3600) -> subprocess.CompletedProcess:
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        raise MediaError(f"{Path(cmd[0]).name} falhou: {r.stderr.strip()[-600:]}")
    return r


def tool_version(name: str) -> str | None:
    if not shutil.which(name):
        return None
    r = subprocess.run([name, "-version"], capture_output=True, text=True)
    return r.stdout.splitlines()[0] if r.returncode == 0 and r.stdout else None


def _f(v) -> float | None:
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _rotation(stream: dict) -> int:
    for sd in stream.get("side_data_list") or []:
        if "rotation" in sd:
            return int(round(float(sd["rotation"])))
    rot = (stream.get("tags") or {}).get("rotate")
    # A tag antiga "rotate" é horária; a matriz de exibição é anti-horária.
    return -int(rot) if rot else 0


def probe(path: Path, source_hash: str) -> MediaInfo:
    r = _run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", "--", str(path)])
    data = json.loads(r.stdout)
    streams = data.get("streams", [])
    fmt = data.get("format", {})
    videos = [s for s in streams if s.get("codec_type") == "video" and not (s.get("disposition") or {}).get("attached_pic")]
    if not videos:
        raise MediaError("o arquivo não tem faixa de vídeo")
    v = videos[0]
    audios = [s for s in streams if s.get("codec_type") == "audio"]
    a = audios[0] if audios else None

    fmt_start = _f(fmt.get("start_time")) or 0.0
    v_start = _f(v.get("start_time"))
    origin = v_start if v_start is not None else fmt_start
    v_dur = _f(v.get("duration"))
    if v_dur is None:
        f_dur = _f(fmt.get("duration"))
        if f_dur is None:
            raise MediaError("duração do vídeo indisponível")
        v_end = fmt_start + f_dur
    else:
        v_end = origin + v_dur
    duration_ms = int(round((v_end - origin) * 1000))
    if duration_ms <= 0:
        raise MediaError("duração do vídeo inválida")

    rotation = _rotation(v) % 360
    rotation = rotation - 360 if rotation > 180 else rotation
    w, h = int(v["width"]), int(v["height"])
    sar = v.get("sample_aspect_ratio")
    dw = w
    if sar and sar not in ("0:1", "1:1", "N/A"):
        n, d = (int(x) for x in sar.split(":"))
        if n and d:
            dw = int(round(w * n / d))
    dh = h
    if abs(rotation) == 90:
        dw, dh = dh, dw

    a_start = _f(a.get("start_time")) if a else None
    timeline = {
        "origin_s": origin,
        "description": "t_normalizado_ms = round((pts * time_base - origin_s) * 1000), pela faixa de vídeo",
        "video_start_s": v_start,
        "audio_start_s": a_start,
        "audio_offset_ms": int(round(((a_start if a_start is not None else origin) - origin) * 1000)) if a else None,
        "format_start_s": fmt_start,
    }
    return MediaInfo(
        source_hash=source_hash, path=str(path), duration_ms=duration_ms, width=w, height=h,
        display_width=dw, display_height=dh, rotation=rotation, sample_aspect_ratio=sar,
        avg_frame_rate=v.get("avg_frame_rate"), video_codec=v.get("codec_name"),
        audio_codec=a.get("codec_name") if a else None, has_audio=a is not None,
        stream_timebases={str(s["index"]): s.get("time_base", "") for s in streams},
        timeline_origin=timeline,
        streams=[StreamInfo(index=s["index"], codec_type=s.get("codec_type", ""), codec_name=s.get("codec_name"),
                            time_base=s.get("time_base", ""), start_time_s=_f(s.get("start_time")),
                            duration_s=_f(s.get("duration"))) for s in streams],
    )


def avg_fps(media: MediaInfo) -> Fraction:
    try:
        fr = Fraction(media.avg_frame_rate)
        if fr > 0:
            return fr
    except (TypeError, ValueError, ZeroDivisionError):
        pass
    return Fraction(30)


def extract_audio(src: Path, out: Path, cfg: dict) -> dict:
    """Áudio mono contínuo, sem retirar pausas: o tempo 0 do arquivo é o início da faixa de áudio."""
    out.parent.mkdir(parents=True, exist_ok=True)
    a = cfg["audio"]
    _run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(src), "-map", "0:a:0", "-vn",
          "-ac", "1", "-ar", str(a["sample_rate"]), "-c:a", a["format"], str(out)])
    r = _run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "--", str(out)])
    dur = float(json.loads(r.stdout)["format"]["duration"])
    return {"path": str(out), "duration_s": dur, "size_bytes": out.stat().st_size}


def detect_silences(audio: Path, noise_db: float, min_s: float) -> list[tuple[float, float]]:
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "info", "-i", str(audio), "-af",
                        f"silencedetect=n={noise_db}dB:d={min_s}", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", r.stderr)]
    return list(zip(starts, ends))


def plan_chunks(duration_s: float, size_bytes: int, silences: list[tuple[float, float]], cfg: dict) -> list[dict]:
    """Corta perto de silêncios; cada pedaço fica abaixo do limite de duração."""
    a = cfg["audio"]
    max_s, window = float(a["chunk_max_s"]), float(a["chunk_search_window_s"])
    if duration_s <= max_s and size_bytes <= cfg["asr"]["max_upload_mb"] * 1024 * 1024:
        return [{"start_s": 0.0, "end_s": duration_s, "cut_in_silence": True}]
    chunks, start = [], 0.0
    while duration_s - start > max_s:
        target = start + max_s
        mids = [(s + e) / 2 for s, e in silences if target - window <= (s + e) / 2 <= target]
        cut = max(mids) if mids else target
        chunks.append({"start_s": start, "end_s": cut, "cut_in_silence": bool(mids)})
        start = cut
    chunks.append({"start_s": start, "end_s": duration_s, "cut_in_silence": True})
    return chunks


def cut_chunk(audio: Path, out: Path, start_s: float, end_s: float, cfg: dict) -> None:
    _run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(audio), "-ss", f"{start_s:.3f}", "-to", f"{end_s:.3f}",
          "-c:a", cfg["audio"]["format"], str(out)])
