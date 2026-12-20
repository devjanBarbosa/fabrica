"""ASR pelo endpoint de transcrição do OpenRouter e construção da lista canônica de palavras."""
from __future__ import annotations

import difflib
import re
from collections import Counter
from pathlib import Path

import httpx

from .config import fingerprint
from .credentials import require_key
from .http import ProviderError, post_with_retries
from .models import ReviewIssue, Transcript, Word

LANG_NAMES = {
    "english": "en", "portuguese": "pt", "spanish": "es", "french": "fr", "german": "de", "italian": "it",
    "dutch": "nl", "russian": "ru", "japanese": "ja", "chinese": "zh", "korean": "ko", "arabic": "ar",
    "hindi": "hi", "turkish": "tr", "polish": "pl", "swedish": "sv", "indonesian": "id", "vietnamese": "vi",
    "thai": "th", "hebrew": "he", "greek": "el", "czech": "cs", "romanian": "ro", "ukrainian": "uk",
    "danish": "da", "finnish": "fi", "norwegian": "no", "hungarian": "hu", "tagalog": "tl", "malay": "ms",
}


def norm_lang(value: str | None) -> str | None:
    if not value:
        return None
    v = value.strip().lower()
    v = LANG_NAMES.get(v, v)
    return v.split("-")[0].split("_")[0] or None


class OpenRouterASR:
    def __init__(self, cfg: dict, client: httpx.Client | None = None):
        self.cfg = cfg["asr"]
        self._key = require_key(self.cfg)
        self.client = client or httpx.Client(timeout=self.cfg["timeout_s"])

    def options(self, language: str | None) -> dict:
        return {"model": self.cfg["model"], "response_format": "verbose_json",
                "timestamp_granularities": ["word", "segment"], "language": language}

    def transcribe(self, audio: Path, language: str | None) -> dict:
        data = {"model": self.cfg["model"], "response_format": "verbose_json",
                "timestamp_granularities[]": ["word", "segment"]}
        if language:
            data["language"] = language
        with open(audio, "rb") as f:
            content = f.read()
        resp = post_with_retries(
            self.client, f"{self.cfg['base_url']}/audio/transcriptions", retries=self.cfg["transport_retries"],
            label="OpenRouter ASR", headers={"Authorization": f"Bearer {self._key}"},
            data=data, files={"file": (audio.name, content, "audio/flac")},
        )
        try:
            body = resp.json()
        except ValueError:
            raise ProviderError("params", "OpenRouter ASR: resposta não é JSON")
        if "error" in body:
            raise ProviderError("params", f"OpenRouter ASR: {body['error']}")
        if "words" not in body:
            # Sem fala, o provedor devolve texto vazio e omite "words".
            if (body.get("text") or "").strip():
                raise ProviderError("params", "OpenRouter ASR: resposta com texto, mas sem tempos por palavra (words)")
            body["words"] = []
            body["_words_absent_empty_text"] = True
        body["_provider"] = resp.headers.get("x-provider-name")
        body["_generation_id"] = resp.headers.get("x-generation-id")
        return body


# Versão da montagem das palavras a partir das respostas; entra no fingerprint da etapa de ASR.
BUILDER_VERSION = 2


def surfaces(resp: dict) -> tuple[list[str], bool]:
    """Superfícies das palavras. Um dos provedores devolve as palavras sem o espaço anterior;
    nesse caso, os espaços vêm do texto completo da mesma resposta."""
    toks = [w.get("word", "") for w in resp.get("words") or []]
    body = toks[1:]
    if not toks or sum(1 for x in body if x and not x[0].isspace()) <= len(body) / 2:
        return toks, False
    raw = resp.get("text") or ""
    out, pos = [], 0
    for tok in toks:
        core = tok.strip()
        idx = raw.find(core, pos) if core else -1
        if idx != -1 and raw[pos:idx].strip() == "":
            out.append(raw[pos:idx] + core)
            pos = idx + len(core)
        else:
            out.append(" " + core)
            if idx != -1 and idx - pos <= 200:
                pos = idx + len(core)
    return out, True


def build_transcript(chunks: list[dict], source_hash: str, duration_ms: int, audio_offset_ms: int,
                     model: str, options: dict) -> tuple[Transcript, list[ReviewIssue]]:
    """chunks: [{"start_s": float, "response": dict}] na ordem do áudio."""
    issues: list[ReviewIssue] = []
    words: list[Word] = []
    raw_parts: list[str] = []
    langs: list[str] = []
    prev_start = -1
    clamped = 0
    for ci, ch in enumerate(chunks):
        resp = ch["response"]
        raw_parts.append(resp.get("text") or "")
        if lang := norm_lang(resp.get("language")):
            langs.append(lang)
        base_ms = ch["start_s"] * 1000 + audio_offset_ms
        surfs, rebuilt = surfaces(resp)
        if rebuilt:
            issues.append(ReviewIssue(stage="asr", severity="info", code="surface_from_raw_text",
                                      message=f"pedaço {ci + 1}: palavras vieram sem espaços; espaços tirados do texto completo da resposta"))
        for wi, w in enumerate(resp.get("words") or []):
            surface = surfs[wi]
            if ci > 0 and wi == 0 and words and surface and not surface[0].isspace() and not words[-1].surface[-1:].isspace():
                surface = " " + surface
                issues.append(ReviewIssue(stage="asr", severity="info", code="space_at_chunk_boundary",
                                          message=f"espaço inserido antes da primeira palavra do pedaço {ci + 1}",
                                          affected_ids=[len(words) + 1]))
            s = int(round(base_ms + float(w["start"]) * 1000))
            e = int(round(base_ms + float(w["end"]) * 1000))
            s2, e2 = min(max(s, 0), duration_ms), min(max(e, 0), duration_ms)
            if (s2, e2) != (s, e):
                clamped += 1
            e2 = max(e2, s2)
            if s2 < prev_start:
                issues.append(ReviewIssue(stage="asr", severity="warning", code="word_time_order",
                                          message="palavra começa antes da anterior", affected_ids=[len(words) + 1]))
            prev_start = s2
            words.append(Word(id=len(words) + 1, surface=surface, start_ms=s2, end_ms=e2))
    if clamped:
        issues.append(ReviewIssue(stage="asr", severity="info", code="word_time_clamped",
                                  message=f"{clamped} palavra(s) com tempo fora da mídia ajustadas ao limite do vídeo"))
    text = "".join(w.surface for w in words)
    raw_text = "".join(raw_parts)
    _compare_texts(text, raw_text, issues)
    language = Counter(langs).most_common(1)[0][0] if langs else None
    if len(set(langs)) > 1:
        issues.append(ReviewIssue(stage="asr", severity="warning", code="mixed_language",
                                  message=f"pedaços com idiomas diferentes: {sorted(set(langs))}; usado {language}"))
    tid = fingerprint(source_hash, model, options, [c["response"].get("words") for c in chunks], text)[:12]
    t = Transcript(transcript_id=tid, source_hash=source_hash, language=language, language_probability=None,
                   text=text, raw_text=raw_text, words=words, model=model, options=options)
    return t, issues


def find_gaps(words: list[Word], silences_ms: list[tuple[int, int]], min_gap_ms: int,
              max_silence_share: float) -> list[tuple[int, float]]:
    """Índices i em que o intervalo entre words[i] e words[i+1] é longo e quase não tem silêncio."""
    out = []
    for i, (a, b) in enumerate(zip(words, words[1:])):
        gap = b.start_ms - a.end_ms
        if gap < min_gap_ms:
            continue
        covered = sum(max(0, min(e, b.start_ms) - max(s, a.end_ms)) for s, e in silences_ms)
        share = covered / gap
        if share <= max_silence_share:
            out.append((i, share))
    return out


def gaps_with_audio(words: list[Word], silences_ms: list[tuple[int, int]], min_gap_ms: int,
                    max_silence_share: float) -> list[ReviewIssue]:
    """Sinal de fala que o ASR pode ter pulado."""
    issues = []
    for i, share in find_gaps(words, silences_ms, min_gap_ms, max_silence_share):
        a, b = words[i], words[i + 1]
        issues.append(ReviewIssue(
            stage="asr", severity="warning", code="asr_gap_with_audio",
            message=(f"nenhuma palavra entre {a.end_ms} e {b.start_ms} ms ({(b.start_ms - a.end_ms) / 1000:.1f} s), "
                     f"mas só {share:.0%} desse trecho é silêncio; o ASR pode ter pulado fala"),
            affected_ids=[a.id, b.id]))
    return issues


def _norm(s: str) -> str:
    return re.sub(r"[^\w']", "", s.lower())


def _collapsed_run(words: list[Word], start: int, step: int) -> list[int]:
    """Índices consecutivos, a partir de start, de palavras com duração zero no mesmo instante."""
    if not 0 <= start < len(words):
        return []
    w0 = words[start]
    run, j = [], start
    while 0 <= j < len(words) and words[j].end_ms == words[j].start_ms == w0.start_ms:
        run.append(j)
        j += step
    return sorted(run)


def _contains(seq: list[str], sub: list[str]) -> bool:
    return any(seq[k:k + len(sub)] == sub for k in range(len(seq) - len(sub) + 1))


def collapsed_timestamps(words: list[Word], min_run: int = 3) -> list[ReviewIssue]:
    """Sequências de palavras com duração zero no mesmo instante: tempos sem valor para janelas e prints."""
    issues, i = [], 0
    while i < len(words):
        run = _collapsed_run(words, i, +1)
        if len(run) >= min_run:
            issues.append(ReviewIssue(stage="asr", severity="warning", code="asr_collapsed_timestamps",
                                      message=f"{len(run)} palavras com tempo colado em {words[i].start_ms} ms: "
                                              f"{''.join(words[j].surface for j in run).strip()!r}; o início dos beats nesse trecho pode estar errado",
                                      affected_ids=[words[j].id for j in run]))
        i += max(len(run), 1)
    return issues


def recover_gaps(t: Transcript, gap_indices: list[int], retranscribe, margin_ms: int,
                 duration_ms: int) -> tuple[Transcript, list[ReviewIssue], list[dict], dict[int, int]]:
    """Nova tentativa só nos buracos: transcreve o trecho com margem de contexto e encaixa
    as palavras cujo centro cai dentro do buraco. O restante da transcrição não muda."""
    words = t.words
    issues: list[ReviewIssue] = []
    raw: list[dict] = []
    inserts: dict[int, list[list]] = {}
    removed: set[int] = set()
    for i in gap_indices:
        a, b = words[i], words[i + 1]
        cs, ce = max(0, a.end_ms - margin_ms), min(duration_ms, b.start_ms + margin_ms)
        resp = retranscribe(cs, ce)
        got = []
        surfs, _ = surfaces(resp)
        for w, surface in zip(resp.get("words") or [], surfs):
            s, e = cs + int(round(float(w["start"]) * 1000)), cs + int(round(float(w["end"]) * 1000))
            if a.end_ms <= (s + e) / 2 < b.start_ms:
                got.append([surface, max(s, a.end_ms), max(min(e, b.start_ms), max(s, a.end_ms))])
        # A margem pode repetir a palavra de cada lado do buraco.
        if got and _norm(got[0][0]) == _norm(a.surface) and got[0][1] < a.end_ms + 400:
            got.pop(0)
        if got and _norm(got[-1][0]) == _norm(b.surface) and got[-1][2] > b.start_ms - 400:
            got.pop()
        for j in range(1, len(got)):
            got[j][1] = max(got[j][1], got[j - 1][1])
            got[j][2] = max(got[j][2], got[j][1])
        if got and not got[0][0][:1].isspace():
            got[0][0] = " " + got[0][0]
        inserts[i] = got
        # Palavras coladas num mesmo instante, com duração zero, ao lado do buraco: o alinhamento da
        # primeira passagem falhou. Se a nova transcrição traz exatamente essas palavras, ela as substitui.
        got_norm = [_norm(g[0]) for g in got]
        for run in (_collapsed_run(words, i + 1, +1), _collapsed_run(words, i, -1)):
            if len(run) >= 2 and _contains(got_norm, [_norm(words[j].surface) for j in run]):
                removed.update(run)
                issues.append(ReviewIssue(stage="asr", severity="info", code="asr_collapsed_words_replaced",
                                          message=f"{len(run)} palavra(s) da primeira passagem com tempo colado em {words[run[0]].start_ms} ms "
                                                  f"substituídas pelas mesmas palavras da nova transcrição: {''.join(words[j].surface for j in run).strip()!r}",
                                          affected_ids=[words[j].id for j in run]))
        text = "".join(g[0] for g in got).strip()
        raw.append({"gap_ms": [a.end_ms, b.start_ms], "cut_ms": [cs, ce], "inserted": [g[0] for g in got], "response": resp})
        if got:
            issues.append(ReviewIssue(stage="asr", severity="info", code="asr_gap_recovered",
                                      message=f"{len(got)} palavra(s) recuperadas por nova transcrição entre {a.end_ms} e {b.start_ms} ms: {text!r}",
                                      affected_ids=[a.id, b.id]))
        else:
            issues.append(ReviewIssue(stage="asr", severity="info", code="asr_gap_retry_empty",
                                      message=f"nova transcrição entre {a.end_ms} e {b.start_ms} ms não trouxe palavras",
                                      affected_ids=[a.id, b.id]))
    if not any(inserts.values()):
        return t, issues, raw, {w.id: w.id for w in words}
    merged: list[Word] = []
    id_map: dict[int, int | None] = {}
    for i, w in enumerate(words):
        if i in removed:
            id_map[w.id] = None
        else:
            merged.append(Word(id=len(merged) + 1, surface=w.surface, start_ms=w.start_ms, end_ms=w.end_ms))
            id_map[w.id] = len(merged)
        for surface, s, e in inserts.get(i, []):
            merged.append(Word(id=len(merged) + 1, surface=surface, start_ms=s, end_ms=e))
    # IDs removidos apontam para a palavra seguinte que ficou.
    nxt = len(merged)
    for w in reversed(words):
        if id_map[w.id] is None:
            id_map[w.id] = nxt
        else:
            nxt = id_map[w.id]
    for iss in issues:
        iss.affected_ids = sorted({id_map[x] for x in iss.affected_ids})
    tid = fingerprint(t.transcript_id, [r["inserted"] for r in raw], "".join(w.surface for w in merged))[:12]
    options = {**t.options, "gap_retry": {"margin_ms": margin_ms, "gaps": len(gap_indices),
                                          "words_inserted": sum(len(v) for v in inserts.values()),
                                          "words_replaced": len(removed),
                                          "first_pass_transcript_id": t.transcript_id}}
    new = t.model_copy(update={"transcript_id": tid, "words": merged, "text": "".join(w.surface for w in merged),
                               "options": options})
    return Transcript.model_validate(new.model_dump()), issues, raw, id_map


def _compare_texts(text: str, raw: str, issues: list[ReviewIssue]) -> None:
    if text == raw:
        return
    squash = lambda s: re.sub(r"\s+", " ", s).strip()
    if squash(text) == squash(raw):
        issues.append(ReviewIssue(stage="asr", severity="info", code="raw_text_whitespace",
                                  message="o texto bruto do ASR difere da concatenação das palavras só em espaços"))
        return
    sm = difflib.SequenceMatcher(a=squash(raw), b=squash(text), autojunk=False)
    diffs = [f"{op}: {sm.a[i1:i2]!r} → {sm.b[j1:j2]!r}" for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
    issues.append(ReviewIssue(stage="asr", severity="warning", code="raw_text_mismatch",
                              message=f"texto bruto difere das palavras em {len(diffs)} ponto(s): " + "; ".join(diffs[:5])))
