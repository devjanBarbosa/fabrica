"""Imagens compostas por beat, report.md e pacote ZIP."""
from __future__ import annotations

import html
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .models import Beat, Frame, MediaInfo, Shot, VisualSpan

LANG_HEADERS = {
    "en": "English", "es": "Español", "fr": "Français", "de": "Deutsch", "it": "Italiano", "pt": "Português",
    "nl": "Nederlands", "ru": "Русский", "ja": "日本語", "zh": "中文", "ko": "한국어", "ar": "العربية",
    "hi": "हिन्दी", "tr": "Türkçe", "pl": "Polski", "sv": "Svenska", "id": "Bahasa Indonesia",
}


def fmt_ms(ms: int) -> str:
    m, s = divmod(ms, 60000)
    h, m = divmod(m, 60)
    base = f"{m:02d}:{s // 1000:02d}.{s % 1000:03d}"
    return f"{h}:{base}" if h else base


def md_cell(text: str) -> str:
    """Escapes só da apresentação: o texto dos dados não muda."""
    t = html.escape(text.strip(), quote=False)
    t = t.replace("\\", "\\\\").replace("|", "\\|")
    t = t.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "<br>")
    return t


def _font(size: int):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def composite(items: list[tuple[Path, str]], out: Path, layout: dict) -> None:
    """items: (caminho do frame, rótulo do intervalo), em ordem temporal."""
    tw, per_row, pad, lh = layout["thumb_width"], layout["per_row"], layout["padding"], layout["label_height"]
    bg, fg = tuple(layout["background"]), tuple(layout["label_color"])
    thumbs = []
    for path, label in items:
        with Image.open(path) as im:
            im = im.convert("RGB")
            th = max(1, round(im.height * tw / im.width))
            thumbs.append((im.resize((tw, th), Image.Resampling.LANCZOS), label))
    cell_h = max(t.height for t, _ in thumbs)
    cols = min(per_row, len(thumbs))
    rows = (len(thumbs) + per_row - 1) // per_row
    W = pad + cols * (tw + pad)
    H = pad + rows * (cell_h + lh + pad)
    canvas = Image.new("RGB", (W, H), bg)
    draw = ImageDraw.Draw(canvas)
    font = _font(layout["font_size"])
    for i, (t, label) in enumerate(thumbs):
        r, c = divmod(i, per_row)
        x = pad + c * (tw + pad)
        y = pad + r * (cell_h + lh + pad)
        canvas.paste(t, (x, y + (cell_h - t.height) // 2))
        bbox = draw.textbbox((0, 0), label, font=font)
        draw.text((x + (tw - (bbox[2] - bbox[0])) // 2, y + cell_h + 4), label, fill=fg, font=font)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, quality=88)


def render_report(store, media: MediaInfo, source_info: dict, language: str | None, beats: list[Beat] | None,
                  shots: list[Shot], spans: list[VisualSpan], frames: list[Frame], issues_count: dict,
                  layout: dict) -> list[str]:
    beats_dir = store.p("assets/beats")
    beats_dir.mkdir(parents=True, exist_ok=True)
    for old in beats_dir.glob("*.jpg"):
        old.unlink()
    frame_by_id = {f.id: f for f in frames}
    groups: dict[int | None, list[VisualSpan]] = {}
    for s in spans:
        groups.setdefault(s.beat_id, []).append(s)

    def cell(key, name: str, alt: str) -> str:
        items = [(store.p(frame_by_id[s.frame_id].path), f"{fmt_ms(s.start_ms)} - {fmt_ms(s.end_ms)}")
                 for s in groups.get(key, []) if s.frame_id in frame_by_id]
        if not items:
            return "_sem captura_"
        out = beats_dir / f"{name}.jpg"
        composite(items, out, layout)
        links = " ".join(f"[{i}]({frame_by_id[s.frame_id].path})" for i, s in enumerate(groups[key], 1) if s.frame_id in frame_by_id)
        return f"![{alt}]({store.rel(out)})<br>{links}"

    src = source_info.get("download_info") or {}
    title = src.get("title") or Path(source_info["path"]).name
    lines = [f"# {md_cell(title)}", ""]
    meta = [
        # Sem a query string: URLs assinadas trazem parâmetros de acesso temporário.
        ("Origem", source_info["source"].split("?")[0] if source_info["origin"] == "url" else Path(source_info["path"]).name),
        ("Duração", fmt_ms(media.duration_ms)),
        ("Resolução", f"{media.display_width}×{media.display_height}"),
        ("Idioma identificado", language or "não identificado"),
        ("Beats", str(len(beats)) if beats else "0"),
        ("Cenas", str(len(shots))),
        ("Screenshots", str(len(frames))),
        ("Alertas de revisão", ", ".join(f"{k}: {v}" for k, v in issues_count.items()) or "nenhum"),
    ]
    lines += [f"- **{k}:** {md_cell(v)}" for k, v in meta]
    lines += ["", "Os intervalos abaixo de cada miniatura mostram o trecho da cena dentro do beat. "
              "Os números levam aos screenshots em resolução maior. O tempo exato de cada captura está em data/frames.json.", ""]

    if not beats:
        lines += ["> Nenhuma fala reconhecida. As linhas abaixo são as cenas do vídeo, não beats narrativos.", "",
                  "| Cena | Intervalo | Captura |", "|---|---|---|"]
        for s in spans:
            lines.append(f"| {s.shot_id} | {fmt_ms(s.start_ms)}–{fmt_ms(s.end_ms)} | {_single(store, s, frame_by_id)} |")
    else:
        pt = (language or "").startswith("pt")
        if pt:
            lines += ["| Português | Cenas |", "|---|---|"]
        else:
            orig = LANG_HEADERS.get((language or "").split("-")[0], language or "Original")
            lines += [f"| {orig} | Português | Cenas |", "|---|---|---|"]
        for b in beats:
            c = cell(b.id, f"beat_{b.id:03d}", f"Cenas do beat {b.id:03d}")
            if pt:
                lines.append(f"| {md_cell(b.source_text)} | {c} |")
            else:
                lines.append(f"| {md_cell(b.source_text)} | {md_cell(b.translation_pt_br or '')} | {c} |")
    lines.append("")
    store.p("report.md").write_text("\n".join(lines), encoding="utf-8")
    return ["report.md"] + sorted(store.rel(p) for p in beats_dir.glob("*.jpg"))


def _single(store, s: VisualSpan, frame_by_id) -> str:
    if s.frame_id not in frame_by_id:
        return "_sem captura_"
    f = frame_by_id[s.frame_id]
    return f"![Cena {s.shot_id}]({f.path})"


def build_zip(store, include_video: bool, video_path: str | None) -> str:
    out = store.p("report_bundle.zip")
    tmp = store.p(".report_bundle.zip.tmp")
    names = ["report.md", "manifest.json", "review.json"]
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for n in names:
            if store.p(n).exists():
                z.write(store.p(n), n)
        for folder in ("assets", "data"):
            for p in sorted(store.p(folder).rglob("*")):
                if p.is_file() and not p.name.startswith("."):
                    z.write(p, store.rel(p))
        if include_video and video_path:
            z.write(video_path, f"media/{Path(video_path).name}")
    tmp.replace(out)
    return store.rel(out)
