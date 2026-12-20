"""Orquestração: etapas com cache por fingerprint, ramos de áudio e imagem em paralelo, retomada."""
from __future__ import annotations

import hashlib
import platform
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from importlib import metadata
from pathlib import Path

from . import beats as beats_mod
from . import media as media_mod
from . import render as render_mod
from . import sources, visuals
from .config import DEFAULTS, PROMPTS_DIR, deep_merge, fingerprint, load_config
from .credentials import require_key
from .llm import MercuryClient
from .models import Beat, Frame, JobRequest, MediaInfo, ReviewIssue, Shot, Transcript, VisualSpan
from .storage import JobStore, atomic_write_json, now_iso, read_json
from .transcription import (BUILDER_VERSION, OpenRouterASR, build_transcript, collapsed_timestamps, find_gaps, gaps_with_audio,
                            recover_gaps)

__version__ = "0.1.0"


def _read_toml(path: str | None) -> dict:
    if not path:
        return {}
    import tomllib
    with open(path, "rb") as f:
        return tomllib.load(f)


class StageFailed(RuntimeError):
    def __init__(self, stage: str, message: str):
        super().__init__(f"etapa {stage}: {message}")
        self.stage = stage


@dataclass
class JobResult:
    status: str
    job_dir: str
    summary: dict = field(default_factory=dict)
    error: str | None = None


def _pkg(name: str) -> str | None:
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


def _prompt_hashes(cfg: dict) -> dict:
    L = cfg["llm"]
    return {n: hashlib.sha256((PROMPTS_DIR / n).read_bytes()).hexdigest()[:16]
            for n in (L["prompt"], L["long_segment_prompt"], L["translate_prompt"])}


def collect_versions(cfg: dict) -> dict:
    return {
        "beat_video": __version__, "python": platform.python_version(),
        "platform": f"{platform.system()} {platform.release()} {platform.machine()}", "processor": platform.processor(),
        "ffmpeg": media_mod.tool_version("ffmpeg"), "ffprobe": media_mod.tool_version("ffprobe"),
        **{p: _pkg(p) for p in ("av", "scenedetect", "opencv-python-headless", "pillow", "pydantic", "yt-dlp", "httpx")},
        "asr_model": f"{cfg['asr']['provider']}:{cfg['asr']['model']}",
        "llm_model": f"{cfg['llm']['provider']}:{cfg['llm']['model']}:{cfg['llm']['reasoning_effort']}",
        "prompts_sha256_16": _prompt_hashes(cfg),
    }


def public_config(cfg: dict) -> dict:
    """Configuração serializável e sem credenciais (só nomes de variáveis e serviços)."""
    return cfg


class Runner:
    """Núcleo reutilizável. Clientes caros são criados sob demanda e reaproveitados enquanto o processo vive."""

    def __init__(self, config_path: str | None = None, overrides: dict | None = None,
                 asr_factory=None, llm_factory=None, progress=None):
        self.base_cfg = load_config(config_path, overrides)
        # Em resume/render, só o que o arquivo muda é aplicado sobre a configuração gravada no job.
        self.file_overrides = deep_merge(_read_toml(config_path), overrides or {})
        self._asr_factory = asr_factory or OpenRouterASR
        self._llm_factory = llm_factory or MercuryClient
        self._asr = None
        self._llm = None
        self._clients_lock = threading.Lock()
        self.progress = progress or (lambda msg: None)

    def asr(self, cfg):
        with self._clients_lock:
            if self._asr is None:
                self._asr = self._asr_factory(cfg)
            return self._asr

    def llm(self, cfg):
        with self._clients_lock:
            if self._llm is None:
                self._llm = self._llm_factory(cfg)
            self._llm.calls = []
            return self._llm

    def translator(self, cfg):
        """Cliente da tradução: o mesmo do Mercury, salvo `llm.translate_with` com outro modelo."""
        tw = cfg["llm"].get("translate_with")
        if not tw:
            return None
        key = fingerprint(tw)
        with self._clients_lock:
            if getattr(self, "_tr_key", None) != key:
                self._tr = MercuryClient(cfg, section=tw) if self._llm_factory is MercuryClient else self._llm_factory(cfg)
                self._tr_key = key
            self._tr.calls = []
            return self._tr

    # ---------------- API pública ----------------

    def process(self, source: str, output_dir: str, language: str | None = None, overrides: dict | None = None) -> JobResult:
        cfg = deep_merge(self.base_cfg, overrides or {})
        req = JobRequest(source=source, output_dir=str(Path(output_dir).resolve()), source_language=language, config=cfg)
        return self._run(req, render_only=False)

    def resume(self, job_dir: str, overrides: dict | None = None) -> JobResult:
        req = JobRequest.model_validate(read_json(Path(job_dir) / "job_request.json"))
        req.output_dir = str(Path(job_dir).resolve())  # o job pode ter sido copiado ou movido
        req.config = deep_merge(req.config, deep_merge(self.file_overrides, overrides or {}))
        return self._run(req, render_only=False)

    def render(self, job_dir: str, overrides: dict | None = None) -> JobResult:
        req = JobRequest.model_validate(read_json(Path(job_dir) / "job_request.json"))
        req.output_dir = str(Path(job_dir).resolve())  # o job pode ter sido copiado ou movido
        req.config = deep_merge(req.config, deep_merge(self.file_overrides, overrides or {}))
        return self._run(req, render_only=True)

    # ---------------- execução ----------------

    def _run(self, req: JobRequest, render_only: bool) -> JobResult:
        store = JobStore(req.output_dir)
        store.lock()
        t_total = time.perf_counter()
        cfg = deep_merge(DEFAULTS, req.config)
        try:
            if store.exists():
                m = store.load_manifest()
                if m.request.source != req.source:
                    raise RuntimeError(f"o diretório já pertence a outro job ({m.request.source})")
                m.request, m.config = req, public_config(cfg)
                m.versions = collect_versions(cfg)
            else:
                m = store.create_manifest(req, public_config(cfg), collect_versions(cfg))
            atomic_write_json(store.p("job_request.json"), req)
            m.status = "running"
            m.metrics.setdefault("stages_ms", {})
            m.metrics["cache_hits"] = []
            ctx = _Ctx(self, store, m, cfg, req)
            ctx.save()
            if render_only:
                missing = [s for s in ("inspect", "beats", "shots", "spans", "frames") if m.stage_states[s].status != "completed"]
                if missing:
                    raise RuntimeError(f"render precisa dos dados aceitos; etapas pendentes: {missing}")
                ctx.fp = {s: m.stage_states[s].fingerprint for s in m.stage_states}
                ctx.stage_render()
                ctx.stage_export()
            else:
                require_key(cfg["asr"])
                require_key(cfg["llm"])
                ctx.stage_source()
                ctx.stage_inspect()
                with ThreadPoolExecutor(max_workers=2) as pool:
                    fa = pool.submit(ctx.audio_branch)
                    fv = pool.submit(ctx.stage_shots)
                    errors = []
                    for f in (fa, fv):
                        try:
                            f.result()
                        except Exception as e:  # o outro ramo termina e fica em cache
                            errors.append(e)
                    if errors:
                        raise errors[0]
                ctx.stage_spans()
                ctx.stage_frames()
                ctx.stage_render()
                ctx.stage_export()
            m.metrics["total_ms"] = int((time.perf_counter() - t_total) * 1000)
            # total_ms é da última execução; o histórico preserva as anteriores (ex.: a primeira, sem cache).
            m.metrics.setdefault("runs", []).append({"finished_at": now_iso(), "total_ms": m.metrics["total_ms"],
                                                     "cache_hits": list(m.metrics["cache_hits"]),
                                                     "render_only": render_only, "status": m.status})
            ctx.save()
            return JobResult(status=m.status, job_dir=str(store.dir), summary=ctx.summary())
        except Exception as e:
            try:
                m.status = "failed"
                m.metrics["total_ms"] = int((time.perf_counter() - t_total) * 1000)
                store.save_manifest(m)
            except Exception:
                pass
            return JobResult(status="failed", job_dir=str(store.dir), error=str(e))
        finally:
            store.unlock()


class _Ctx:
    def __init__(self, runner: Runner, store: JobStore, m, cfg: dict, req: JobRequest):
        self.r, self.store, self.m, self.cfg, self.req = runner, store, m, cfg, req
        self.fp: dict[str, str] = {}
        self._lock = threading.Lock()

    def save(self):
        with self._lock:
            self.store.save_manifest(self.m)

    def summary(self) -> dict:
        d = self.store.p
        beats = read_json(d("data/beats.json")) if d("data/beats.json").exists() else []
        shots = read_json(d("data/shots.json")) if d("data/shots.json").exists() else []
        frames = read_json(d("data/frames.json")) if d("data/frames.json").exists() else []
        review = read_json(d("review.json")) if d("review.json").exists() else []
        return {"status": self.m.status, "beats": len(beats), "shots": len(shots), "frames": len(frames),
                "warnings": sum(1 for i in review if i["severity"] != "info"),
                "infos": sum(1 for i in review if i["severity"] == "info"),
                "total_ms": self.m.metrics.get("total_ms"), "stages_ms": self.m.metrics.get("stages_ms"),
                "cache_hits": self.m.metrics.get("cache_hits"), "report": str(d("report.md")),
                "zip": str(d("report_bundle.zip"))}

    # framework de etapa
    def _stage(self, name: str, fp: str, outputs: list[str], fn) -> None:
        st = self.m.stage_states[name]
        self.fp[name] = fp
        if st.status == "completed" and st.fingerprint == fp and all(self.store.p(o).exists() for o in outputs):
            with self._lock:
                self.m.metrics["cache_hits"].append(name)
            self.r.progress(f"[{name}] reaproveitada")
            return
        self.r.progress(f"[{name}] executando…")
        with self._lock:
            st.status, st.started_at, st.error, st.finished_at, st.duration_ms = "running", now_iso(), None, None, None
            # Dados de etapa refeita não podem ser lidos como aceitos por etapas dependentes.
            st.fingerprint = None
        self.save()
        t0 = time.perf_counter()
        try:
            fn()
            missing = [o for o in outputs if not self.store.p(o).exists()]
            if missing:
                raise RuntimeError(f"saídas ausentes: {missing}")
        except Exception as e:
            with self._lock:
                st.status, st.error, st.finished_at = "failed", f"{type(e).__name__}: {e}", now_iso()
                st.duration_ms = int((time.perf_counter() - t0) * 1000)
            self.save()
            raise StageFailed(name, str(e)) from e
        with self._lock:
            st.status, st.fingerprint, st.finished_at = "completed", fp, now_iso()
            st.duration_ms = int((time.perf_counter() - t0) * 1000)
            self.m.metrics["stages_ms"][name] = st.duration_ms
        self.save()
        self.r.progress(f"[{name}] ok em {st.duration_ms / 1000:.2f} s")

    def _json(self, rel: str, obj) -> None:
        atomic_write_json(self.store.p(rel), obj)

    def _load(self, rel: str):
        return read_json(self.store.p(rel))

    def media(self) -> MediaInfo:
        return MediaInfo.model_validate(self._load("data/media.json"))

    # ------------- etapas -------------

    def stage_source(self):
        src = self.req.source
        if sources.is_url(src):
            fp = fingerprint("url", src, self.cfg["download"])
        else:
            p = Path(src).expanduser().resolve()
            stt = p.stat() if p.exists() else None
            fp = fingerprint("file", str(p), stt.st_size if stt else None, stt.st_mtime_ns if stt else None)

        def run():
            t0 = time.perf_counter()
            info = sources.resolve(src, self.store.p("media"), self.cfg)
            info["download_ms"] = int((time.perf_counter() - t0) * 1000) if info["origin"] == "url" else 0
            self._json("data/source.json", info)
            with self._lock:
                self.m.hashes["source_sha256"] = info["source_hash"]
                self.m.metrics["download_ms"] = info["download_ms"]
        self._stage("source", fp, ["data/source.json"], run)

    def stage_inspect(self):
        info = self._load("data/source.json")
        fp = fingerprint(self.fp["source"], info["source_hash"])

        def run():
            mi = media_mod.probe(Path(info["path"]), info["source_hash"])
            self._json("data/media.json", mi)
        self._stage("inspect", fp, ["data/media.json"], run)

    def audio_branch(self):
        self.stage_audio()
        self.stage_asr()
        self.stage_beats()

    def stage_audio(self):
        fp = fingerprint(self.fp["inspect"], self.cfg["audio"], self.cfg["asr"]["max_upload_mb"])

        def run():
            mi = self.media()
            out: dict = {"has_audio": mi.has_audio, "audio_offset_ms": mi.timeline_origin.get("audio_offset_ms") or 0}
            if mi.has_audio:
                ad = self.store.p("tmp/audio")
                for old in ad.glob("*"):
                    old.unlink()
                a = media_mod.extract_audio(Path(mi.path), ad / f"audio.{self.cfg['audio']['format']}", self.cfg)
                sil = media_mod.detect_silences(Path(a["path"]), self.cfg["audio"]["silence_noise_db"], self.cfg["audio"]["silence_min_s"])
                plan = media_mod.plan_chunks(a["duration_s"], a["size_bytes"], sil, self.cfg)
                if len(plan) > 1:
                    for i, c in enumerate(plan, 1):
                        cp = ad / f"chunk_{i:03d}.{self.cfg['audio']['format']}"
                        media_mod.cut_chunk(Path(a["path"]), cp, c["start_s"], c["end_s"], self.cfg)
                        c["path"] = self.store.rel(cp)
                else:
                    plan[0]["path"] = self.store.rel(Path(a["path"]))
                out.update({"audio": {**a, "path": self.store.rel(Path(a["path"]))}, "chunks": plan,
                            "silences_detected": len(sil)})
            self._json("data/audio.json", out)
        self._stage("audio", fp, ["data/audio.json"], run)

    def stage_asr(self):
        asr_cfg = {k: v for k, v in self.cfg["asr"].items() if k not in ("transport_retries", "timeout_s")}
        fp = fingerprint(self.fp["audio"], asr_cfg, self.req.source_language, BUILDER_VERSION)
        # Respostas já pagas são reaproveitadas quando o pedido ao provedor é o mesmo.
        request_fp = fingerprint(self.fp["audio"], self.cfg["asr"]["provider"], self.cfg["asr"]["base_url"],
                                 self.cfg["asr"]["model"], self.req.source_language)

        def run():
            mi = self.media()
            au = self._load("data/audio.json")
            issues: list[ReviewIssue] = []
            chunks = []
            saved = self._load("data/asr_raw.json") if self.store.p("data/asr_raw.json").exists() else {}
            legacy = (saved.get("request_fp") is None and "audio" in self.m.metrics["cache_hits"]
                      and saved.get("model") == self.cfg["asr"]["model"] and self.req.source_language is None)
            reuse = bool(saved.get("chunks")) and (saved.get("request_fp") == request_fp or legacy)
            gap_cache = {tuple(g["cut_ms"]): g["response"] for g in saved.get("gap_retries", [])} if reuse else {}
            reused = {"chunks": 0, "gaps": 0}
            options = {"model": self.cfg["asr"]["model"], "provider": self.cfg["asr"]["provider"],
                       "response_format": "verbose_json", "timestamp_granularities": ["word", "segment"],
                       "language": self.req.source_language, "audio": self.cfg["audio"]}
            cost = 0.0
            if au["has_audio"]:
                missing = [c["path"] for c in au["chunks"] if not self.store.p(c["path"]).exists()]
                if missing:
                    raise RuntimeError(f"áudio temporário ausente ({missing[0]}); refaça a etapa de áudio")
                saved_chunks = {(c["start_s"], c["end_s"]): c for c in saved.get("chunks", [])} if reuse else {}
                for c in au["chunks"]:
                    t0 = time.perf_counter()
                    if (c["start_s"], c["end_s"]) in saved_chunks:
                        chunks.append(saved_chunks[(c["start_s"], c["end_s"])])
                        reused["chunks"] += 1
                    else:
                        resp = self.r.asr(self.cfg).transcribe(self.store.p(c["path"]), self.req.source_language)
                        chunks.append({"start_s": c["start_s"], "end_s": c["end_s"],
                                       "request_ms": int((time.perf_counter() - t0) * 1000), "response": resp})
                        cost += float((resp.get("usage") or {}).get("cost") or 0)
                    if not c.get("cut_in_silence", True):
                        issues.append(ReviewIssue(stage="asr", severity="warning", code="chunk_cut_outside_silence",
                                                  message=f"pedaço de áudio cortado fora de silêncio em {c['end_s']:.2f} s; palavras na fronteira exigem conferência"))
            self._json("data/asr_raw.json", {"provider": self.cfg["asr"]["provider"], "model": self.cfg["asr"]["model"],
                                             "request_fp": request_fp, "audio_offset_ms": au.get("audio_offset_ms", 0),
                                             "chunks": chunks})
            t, more = build_transcript(chunks, mi.source_hash, mi.duration_ms, au.get("audio_offset_ms", 0),
                                       f"{self.cfg['asr']['provider']}:{self.cfg['asr']['model']}", options)
            issues += more
            gap_stats = None
            if t.words and au["has_audio"]:
                a = self.cfg["audio"]
                sil = media_mod.detect_silences(self.store.p(au["audio"]["path"]), a["silence_noise_db"], a["silence_min_s"])
                off = au.get("audio_offset_ms", 0)
                sil_ms = [(int(s * 1000) + off, int(e * 1000) + off) for s, e in sil]
                r = self.cfg["review"]
                gaps = find_gaps(t.words, sil_ms, r["asr_gap_min_ms"], r["asr_gap_max_silence_share"])
                if gaps and self.cfg["asr"]["gap_retry"]:
                    gdir = self.store.p("tmp/audio/gaps")
                    gdir.mkdir(parents=True, exist_ok=True)
                    t0 = time.perf_counter()

                    def retranscribe(start_ms: int, end_ms: int) -> dict:
                        nonlocal cost
                        if (start_ms, end_ms) in gap_cache:
                            reused["gaps"] += 1
                            return gap_cache[(start_ms, end_ms)]
                        gp = gdir / f"gap_{start_ms:09d}.{a['format']}"
                        media_mod.cut_chunk(self.store.p(au["audio"]["path"]), gp, (start_ms - off) / 1000, (end_ms - off) / 1000, self.cfg)
                        resp = self.r.asr(self.cfg).transcribe(gp, self.req.source_language or t.language)
                        cost += float((resp.get("usage") or {}).get("cost") or 0)
                        return resp
                    t, rec_issues, gap_raw, id_map = recover_gaps(t, [i for i, _ in gaps], retranscribe,
                                                                 self.cfg["asr"]["gap_margin_ms"], mi.duration_ms)
                    for iss in issues:
                        iss.affected_ids = [id_map.get(x, x) for x in iss.affected_ids]
                    issues += rec_issues
                    raw_doc = self._load("data/asr_raw.json")
                    raw_doc["gap_retries"] = gap_raw
                    self._json("data/asr_raw.json", raw_doc)
                    gap_ms = int((time.perf_counter() - t0) * 1000)
                    gaps_after = find_gaps(t.words, sil_ms, r["asr_gap_min_ms"], r["asr_gap_max_silence_share"])
                    gap_stats = {"gaps_found": len(gaps), "retry_ms": gap_ms, "gaps_remaining": len(gaps_after),
                                 "words_inserted": t.options.get("gap_retry", {}).get("words_inserted", 0),
                                 "words_replaced": t.options.get("gap_retry", {}).get("words_replaced", 0)}
                issues += gaps_with_audio(t.words, sil_ms, r["asr_gap_min_ms"], r["asr_gap_max_silence_share"])
                issues += collapsed_timestamps(t.words)
            if not t.words:
                issues.append(ReviewIssue(stage="asr", severity="warning", code="no_speech",
                                          message="nenhuma fala reconhecida; o relatório apresenta só as cenas"))
            self._json("data/transcript.json", t)
            self._json("data/issues_asr.json", issues)
            with self._lock:
                self.m.hashes["transcript_id"] = t.transcript_id
                self.m.metrics["asr"] = {"chunks": len(chunks), "requests_ms": [c["request_ms"] for c in chunks],
                                         "cost_usd": round(cost, 6), "audio_seconds": sum((c["response"].get("usage") or {}).get("seconds") or 0 for c in chunks),
                                         "providers": [c["response"].get("_provider") for c in chunks],
                                         "gap_retry": gap_stats, "reused_responses": reused}
        self._stage("asr", fp, ["data/asr_raw.json", "data/transcript.json", "data/issues_asr.json"], run)

    def stage_beats(self):
        llm_cfg = {k: v for k, v in self.cfg["llm"].items() if k not in ("transport_retries", "timeout_s")}
        t = Transcript.model_validate(self._load("data/transcript.json"))
        fp = fingerprint(t.transcript_id, llm_cfg, _prompt_hashes(self.cfg))

        def run():
            mi = self.media()
            issues: list[ReviewIssue] = []
            if not t.words:
                self._json("data/beats.json", [])
                self._json("data/llm_raw.json", {"mode": "none", "responses": []})
                self._json("data/issues_beats.json", [])
                return
            # A segmentação aceita é reaproveitada quando só a tradução mudou (prompt, esforço, lotes).
            L = self.cfg["llm"]
            seg_keys = ("flow", "model", "reasoning_effort", "max_completion_tokens", "long_core_words",
                        "long_context_words", "min_split_words", "structure_repair_retries", "prompt", "single_call_max_words")
            seg_fp = fingerprint(t.transcript_id, {k: L.get(k) for k in seg_keys},
                                 _prompt_hashes(self.cfg)[L["long_segment_prompt"]], _prompt_hashes(self.cfg)[L["prompt"]])
            reuse_ends, old_raw = None, {}
            if self.store.p("data/beat_ends.json").exists():
                saved = self._load("data/beat_ends.json")
                if saved.get("seg_fp") == seg_fp:
                    reuse_ends = saved["ends"]
            elif self.store.p("data/beats.json").exists() and self.store.p("data/llm_raw.json").exists():
                # Jobs anteriores a beat_ends.json: usa os finais dos beats já aceitos, se forem da mesma transcrição.
                prev = self._load("data/beats.json")
                if prev and all(b["transcript_id"] == t.transcript_id for b in prev) and self._load("data/llm_raw.json").get("mode") == "two_step":
                    reuse_ends = [b["end_word_id"] for b in prev]
            if reuse_ends is not None and self.store.p("data/llm_raw.json").exists():
                old_raw = self._load("data/llm_raw.json")
            client = self.r.llm(self.cfg)
            tclient = self.r.translator(self.cfg)
            try:
                props, raw, issues = beats_mod.segment(client, t, self.cfg, reuse_ends=reuse_ends if L["flow"] == "two_step" else None,
                                                       tclient=tclient)
                if raw.get("segmentation_reused"):
                    raw["previous_segmentation_responses"] = (
                        old_raw.get("previous_segmentation_responses")
                        or [r for r in old_raw.get("responses", []) if r["label"].startswith("Mercury beats")])
                    issues.append(ReviewIssue(stage="beats", severity="info", code="segmentation_reused",
                                              message="divisão em beats reaproveitada; só a tradução foi refeita"))
            finally:
                with self._lock:
                    tcalls = tclient.calls if tclient is not None else []
                    self.m.metrics["mercury"] = {"calls": client.calls + tcalls, "schema_relaxed": client.schema_relaxed,
                                                 "total_ms": sum(c["duration_ms"] for c in client.calls + tcalls)}
            if client.schema_relaxed:
                issues.append(ReviewIssue(stage="beats", severity="info", code="schema_relaxed",
                                          message="o provedor recusou limites do schema; os limites foram aplicados só na validação local"))
            beats = beats_mod.build_beats(t, props, mi.duration_ms)
            issues += beats_mod.review_beats(beats, t, mi.duration_ms, self.cfg)
            self._json("data/llm_raw.json", raw)
            self._json("data/beat_ends.json", {"seg_fp": seg_fp, "transcript_id": t.transcript_id,
                                               "ends": [b.end_word_id for b in beats]})
            self._json("data/beats.json", beats)
            self._json("data/issues_beats.json", issues)
        self._stage("beats", fp, ["data/beats.json", "data/llm_raw.json", "data/issues_beats.json"], run)

    def stage_shots(self):
        fp = fingerprint(self.fp["inspect"], self.cfg["scenes"])

        def run():
            shots, meta = visuals.detect_shots(self.media(), self.cfg)
            self._json("data/shots.json", shots)
            self._json("data/shots_meta.json", meta)
        self._stage("shots", fp, ["data/shots.json", "data/shots_meta.json"], run)

    def stage_spans(self):
        fp = fingerprint(self.fp["beats"], self.fp["shots"])

        def run():
            beats = [Beat.model_validate(b) for b in self._load("data/beats.json")]
            shots = [Shot.model_validate(s) for s in self._load("data/shots.json")]
            spans = visuals.intersect(beats, shots, self.media().duration_ms)
            self._json("data/visual_spans.json", spans)
        self._stage("spans", fp, ["data/visual_spans.json"], run)

    def stage_frames(self):
        fp = fingerprint(self.fp["spans"], self.cfg["screenshots"])

        def run():
            spans = [VisualSpan.model_validate(s) for s in self._load("data/visual_spans.json")]
            for s in spans:
                s.frame_id = None
            frames, issues = visuals.capture(self.media(), spans, self.cfg, self.store.p("assets/frames"), self.store.rel)
            spans_by_id = {s.id: s for s in spans}
            for f in frames:
                s = spans_by_id[f.span_id]
                if not (s.start_ms <= f.captured_ms < s.end_ms):
                    raise RuntimeError(f"frame {f.id} fora da interseção {s.start_ms}–{s.end_ms}")
            self._json("data/visual_spans.json", spans)
            self._json("data/frames.json", frames)
            self._json("data/issues_frames.json", issues)
        self._stage("frames", fp, ["data/frames.json", "data/issues_frames.json"], run)

    def _issues(self) -> list[ReviewIssue]:
        out = []
        for name in ("asr", "beats", "frames"):
            p = self.store.p(f"data/issues_{name}.json")
            if p.exists():
                out += [ReviewIssue.model_validate(i) for i in read_json(p)]
        return out

    def stage_render(self):
        fp = fingerprint(self.fp["frames"], self.fp["beats"], self.cfg["layout"], render_mod.__name__, __version__)

        def run():
            mi = self.media()
            t = Transcript.model_validate(self._load("data/transcript.json"))
            beats = [Beat.model_validate(b) for b in self._load("data/beats.json")]
            shots = [Shot.model_validate(s) for s in self._load("data/shots.json")]
            spans = [VisualSpan.model_validate(s) for s in self._load("data/visual_spans.json")]
            frames = [Frame.model_validate(f) for f in self._load("data/frames.json")]
            issues = self._issues()
            self._json("review.json", issues)
            counts: dict[str, int] = {}
            for i in issues:
                counts[i.severity] = counts.get(i.severity, 0) + 1
            arts = render_mod.render_report(self.store, mi, self._load("data/source.json"), t.language, beats,
                                            shots, spans, frames, counts, self.cfg["layout"])
            with self._lock:
                self.m.artifacts = sorted(set(arts + ["review.json", "manifest.json"] +
                                              [self.store.rel(p) for p in self.store.p("data").glob("*.json")] +
                                              [self.store.rel(p) for p in self.store.p("assets/frames").glob("*")]))
        self._stage("render", fp, ["report.md", "review.json"], run)

    def stage_export(self):
        fp = fingerprint(self.fp["render"], self.cfg["export"])
        issues = [ReviewIssue.model_validate(i) for i in self._load("review.json")]
        self.m.status = "needs_review" if any(i.severity != "info" for i in issues) else "completed"

        def run():
            self.m.stage_states["export"].status = "completed"  # o manifesto do pacote já mostra o estado final
            self.m.metrics["export_note"] = "duração da exportação registrada só no manifesto fora do ZIP"
            self.save()
            src = self._load("data/source.json")
            render_mod.build_zip(self.store, self.cfg["export"]["include_video"], src["path"])
            with self._lock:
                if "report_bundle.zip" not in self.m.artifacts:
                    self.m.artifacts.append("report_bundle.zip")
        self._stage("export", fp, ["report_bundle.zip"], run)
