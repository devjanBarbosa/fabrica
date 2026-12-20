"""Cortes (PySceneDetect AdaptiveDetector sobre frames do PyAV), interseções e capturas."""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import av
from PIL import Image, ImageStat
from scenedetect import FrameTimecode
from scenedetect.common import Timecode
from scenedetect.detectors import AdaptiveDetector

from .media import avg_fps
from .models import Beat, Frame, MediaInfo, ReviewIssue, Shot, VisualSpan


def _ms(pts: int, time_base: Fraction, origin_s: float) -> int:
    return int(round((float(pts * time_base) - origin_s) * 1000))


def _frame_pts(frame) -> int | None:
    return frame.pts if frame.pts is not None else frame.dts


def detect_shots(media: MediaInfo, cfg: dict) -> tuple[list[Shot], dict]:
    sc = cfg["scenes"]
    if sc["detector"] != "adaptive":
        raise ValueError(f"detector não suportado: {sc['detector']}")
    fps = avg_fps(media)
    det = AdaptiveDetector(adaptive_threshold=sc["adaptive_threshold"], min_content_val=sc["min_content_val"],
                           min_scene_len=float(sc["min_scene_len_seconds"]))
    origin = media.timeline_origin["origin_s"]
    cuts_ms: list[int] = []
    decoded = 0
    last_pts = None
    non_monotonic = 0
    with av.open(media.path) as container:
        stream = container.streams.video[0]
        stream.thread_type = "AUTO"
        tb = stream.time_base
        w = min(media.width, sc["analysis_max_width"])
        w -= w % 2
        h = max(2, int(round(media.height * w / media.width)))
        h -= h % 2
        for i, frame in enumerate(container.decode(stream)):
            pts = _frame_pts(frame)
            if pts is None:
                continue
            decoded += 1
            if last_pts is not None and pts <= last_pts:
                non_monotonic += 1
                continue
            last_pts = pts
            if sc["frame_skip"] and i % (sc["frame_skip"] + 1):
                continue
            img = frame.reformat(width=w, height=h, format="bgr24").to_ndarray()
            tc = FrameTimecode(Timecode(pts=pts, time_base=tb), fps=fps)
            for cut in det.process_frame(tc, img):
                cuts_ms.append(_ms(cut.pts, cut.time_base, origin))
    dur = media.duration_ms
    bounds = [0] + sorted({c for c in cuts_ms if 0 < c < dur}) + [dur]
    shots = [Shot(id=i, source_hash=media.source_hash, start_ms=a, end_ms=b)
             for i, (a, b) in enumerate(zip(bounds, bounds[1:]), 1) if b > a]
    for i, s in enumerate(shots, 1):
        s.id = i
    meta = {"frames_decoded": decoded, "analysis_size": [w, h], "cuts_ms": bounds[1:-1],
            "non_monotonic_frames_skipped": non_monotonic, "avg_fps": str(fps)}
    return shots, meta


def intersect(beats: list[Beat] | None, shots: list[Shot], duration_ms: int) -> list[VisualSpan]:
    spans: list[VisualSpan] = []
    if not beats:
        for s in shots:
            spans.append(VisualSpan(id=len(spans) + 1, beat_id=None, shot_id=s.id, start_ms=s.start_ms, end_ms=s.end_ms))
        return spans
    for b in beats:
        for s in shots:
            start, end = max(b.start_ms, s.start_ms), min(b.end_ms, s.end_ms)
            if end > start:
                spans.append(VisualSpan(id=len(spans) + 1, beat_id=b.id, shot_id=s.id, start_ms=start, end_ms=end))
    return spans


class FrameReader:
    """Decodificação em ordem com seek só quando o próximo instante está atrás ou longe."""

    def __init__(self, media: MediaInfo, max_gap_ms: int):
        self.container = av.open(media.path)
        self.stream = self.container.streams.video[0]
        self.stream.thread_type = "AUTO"
        self.tb = self.stream.time_base
        self.origin = media.timeline_origin["origin_s"]
        self.max_gap = max_gap_ms
        self._reset_state()

    def _reset_state(self):
        self.it = None
        self.prev = None   # (t, frame) último com t <= último pedido
        self.ahead = None  # (t, frame) primeiro com t > último pedido
        self.last_req = None

    def _seek(self, ms: int):
        target = int((ms / 1000 + self.origin) / self.tb)
        self.container.seek(max(target, 0), stream=self.stream, backward=True, any_frame=False)
        self._reset_state()
        self.it = self.container.decode(self.stream)

    def _next(self):
        for frame in self.it:
            pts = _frame_pts(frame)
            if pts is not None:
                return _ms(pts, self.tb, self.origin), frame
        return None

    def get(self, requested: int, start: int, end: int):
        """Frame exibido em `requested`, ou o primeiro do intervalo; sempre start <= t < end, ou None."""
        need_seek = (self.it is None or self.last_req is None or requested < self.last_req
                     or (self.prev is not None and requested - self.prev[0] > self.max_gap))
        if need_seek:
            self._seek(max(start - 1000, 0))
        self.last_req = requested
        if self.ahead is not None and self.ahead[0] <= requested:
            self.prev, self.ahead = self.ahead, None
        while self.ahead is None:
            nxt = self._next()
            if nxt is None:
                break
            if nxt[0] <= requested:
                self.prev = nxt
            else:
                self.ahead = nxt
        if self.prev is not None and start <= self.prev[0] < end:
            return self.prev
        if self.ahead is not None and start <= self.ahead[0] < end:
            return self.ahead
        return None

    def close(self):
        self.container.close()


def _to_image(frame, media: MediaInfo) -> Image.Image:
    img = frame.to_image()
    # Pixel não quadrado: corrige a largura antes de girar.
    pre_rotation_w = media.display_height if abs(media.rotation) == 90 else media.display_width
    if pre_rotation_w != img.width:
        img = img.resize((pre_rotation_w, img.height), Image.Resampling.LANCZOS)
    if media.rotation:
        img = img.rotate(media.rotation, expand=True)
    return img


def _is_black(img: Image.Image, cfg: dict) -> bool:
    st = ImageStat.Stat(img.convert("L").resize((64, 64)))
    return st.mean[0] <= cfg["screenshots"]["black_luma_max"] and st.stddev[0] <= cfg["screenshots"]["black_luma_std_max"]


def capture(media: MediaInfo, spans: list[VisualSpan], cfg: dict, frames_dir: Path, rel) -> tuple[list[Frame], list[ReviewIssue]]:
    sc = cfg["screenshots"]
    frames_dir.mkdir(parents=True, exist_ok=True)
    for old in frames_dir.glob("frame_*"):
        old.unlink()
    positions = [sc["preferred_position"], *sc["fallback_positions"]]
    issues: list[ReviewIssue] = []
    chosen: dict[int, tuple] = {}   # span_id -> (t, img, pos, black)
    pending = list(spans)
    reader = FrameReader(media, sc["max_seek_gap_ms"])
    try:
        for pos in positions:
            if not pending:
                break
            order = sorted(pending, key=lambda s: s.start_ms + (s.end_ms - s.start_ms) * pos)
            still = []
            for s in order:
                req = s.start_ms + int((s.end_ms - s.start_ms) * pos)
                try:
                    got = reader.get(req, s.start_ms, s.end_ms)
                    img = _to_image(got[1], media) if got else None
                except (av.error.FFmpegError, ValueError, OSError):
                    got, img = None, None
                if got is None:
                    still.append(s)
                    continue
                black = _is_black(img, cfg)
                if s.id not in chosen or (chosen[s.id][3] and not black):
                    chosen[s.id] = (got[0], img, pos, black, req)
                if black:
                    still.append(s)
            pending = still
    finally:
        reader.close()
    frames: list[Frame] = []
    # Intervalo mais curto que um frame e meio: normal quando o fim do beat cai colado num corte.
    short_ms = 1.5 * 1000 / float(avg_fps(media))
    for s in spans:
        if s.id not in chosen:
            short = (s.end_ms - s.start_ms) < short_ms
            issues.append(ReviewIssue(stage="frames", severity="info" if short else "warning",
                                      code="span_shorter_than_frame" if short else "no_frame_in_span",
                                      message=f"sem frame no intervalo {s.start_ms}–{s.end_ms} ms ({s.end_ms - s.start_ms} ms)",
                                      affected_ids=[s.id]))
            continue
        t, img, pos, black, req = chosen[s.id]
        fid = len(frames) + 1
        path = frames_dir / f"frame_{fid:04d}.{sc['format']}"
        img.convert("RGB").save(path, quality=sc["quality"])
        frames.append(Frame(id=fid, span_id=s.id, requested_ms=req, captured_ms=t, position=pos, path=rel(path),
                            width=img.width, height=img.height, is_black=black))
        s.frame_id = fid
        if black:
            issues.append(ReviewIssue(stage="frames", severity="info", code="black_frame",
                                      message=f"quadro preto em todas as posições testadas ({s.start_ms}–{s.end_ms} ms)",
                                      affected_ids=[s.id]))
    return frames, issues
