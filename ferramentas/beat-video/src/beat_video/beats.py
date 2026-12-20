"""Beats: chamada ao Mercury, validação estrutural, reconstrução dos originais e janelas de tempo."""
from __future__ import annotations

import json
import re
from concurrent.futures import ThreadPoolExecutor

from pydantic import ValidationError

from .config import prompt_text
from .models import Beat, BeatProposal, ReviewIssue, Transcript, Word


class StructureError(ValueError):
    pass


class Truncated(RuntimeError):
    pass


class BeatsError(RuntimeError):
    """Falha recuperável da etapa: nada é publicado como se fosse segmentação por beats."""


def is_pt(lang: str | None) -> bool:
    return (lang or "").lower().startswith("pt")


def _lines(words: list[Word], lo: int, hi: int) -> str:
    return "\n".join(f"{w.id}\t{json.dumps(w.surface, ensure_ascii=False)}" for w in words[lo - 1:hi])


FORMAT_NOTE = "Formato: uma palavra por linha, com o ID, uma tabulação e o texto exato da palavra entre aspas (JSON)."


# ---------- chamada única ----------

def single_schema(n: int) -> dict:
    return {"type": "json_schema", "json_schema": {"name": "video_beats", "strict": True, "schema": {
        "type": "object",
        "properties": {"beats": {"type": "array", "minItems": 1, "maxItems": n, "items": {
            "type": "object",
            "properties": {"end_word_id": {"type": "integer", "minimum": 1, "maximum": n},
                           "translation_pt_br": {"type": ["string", "null"]}},
            "required": ["end_word_id", "translation_pt_br"], "additionalProperties": False}}},
        "required": ["beats"], "additionalProperties": False}}}


def _parse(content: str | None) -> dict:
    if not content:
        raise StructureError("resposta vazia")
    try:
        obj = json.loads(content)
    except json.JSONDecodeError as e:
        raise StructureError(f"JSON inválido ({e.msg} na posição {e.pos})")
    if not isinstance(obj, dict):
        raise StructureError("a resposta não é um objeto JSON")
    return obj


def validate_single(obj: dict, n: int, lang: str | None) -> list[BeatProposal]:
    if set(obj) != {"beats"} or not isinstance(obj["beats"], list) or not obj["beats"]:
        raise StructureError("o objeto deve ter somente o campo beats, com uma lista não vazia")
    try:
        props = [BeatProposal.model_validate(b) for b in obj["beats"]]
    except ValidationError as e:
        raise StructureError(f"item fora do contrato: {e.errors()[0]['msg']}")
    ends = [p.end_word_id for p in props]
    out_of_range = [x for x in ends if not 1 <= x <= n]
    if out_of_range:
        raise StructureError(f"end_word_id fora de 1..{n}: {out_of_range[:5]}")
    bad = [(a, b) for a, b in zip(ends, ends[1:]) if b <= a]
    if bad:
        raise StructureError(f"finais não estritamente crescentes (repetidos ou fora de ordem): {bad[:5]}")
    if ends[-1] != n:
        raise StructureError(f"o último end_word_id deve ser {n}, veio {ends[-1]}")
    for i, p in enumerate(props, 1):
        if is_pt(lang):
            if p.translation_pt_br is not None:
                raise StructureError(f"beat {i}: o original é português, translation_pt_br deve ser null")
        elif not (p.translation_pt_br or "").strip():
            raise StructureError(f"beat {i}: tradução obrigatória vazia")
    return props


def _repair_message(err: str, extra: str) -> dict:
    return {"role": "user", "content": f"A resposta anterior é inválida: {err}. Releia as instruções e devolva o objeto JSON completo e corrigido. {extra}"}


def _call_validated(client, messages, schema, label, validate, repairs: int, log: list, effort: str | None = None):
    chat = (lambda m, sc, lb: client.chat(m, sc, lb, reasoning_effort=effort)) if effort else client.chat
    res = chat(messages, schema, label)
    log.append({"label": label, "content": res["content"], "finish_reason": res["finish_reason"]})
    for attempt in range(repairs + 1):
        if res["finish_reason"] == "length":
            raise Truncated(f"{label}: resposta interrompida pelo limite de tokens")
        try:
            return validate(_parse(res["content"]))
        except StructureError as e:
            if attempt == repairs:
                raise BeatsError(f"{label}: resposta inválida após {repairs} reparo(s): {e}")
            messages = messages + [{"role": "assistant", "content": res["content"] or ""}, _repair_message(str(e), "")]
            res = chat(messages, schema, label + " (reparo)")
            log.append({"label": label + " (reparo)", "content": res["content"], "finish_reason": res["finish_reason"], "error_sent": str(e)})


def segment_single(client, t: Transcript, cfg: dict, log: list) -> list[BeatProposal]:
    n = len(t.words)
    messages = [
        {"role": "system", "content": prompt_text(cfg["llm"]["prompt"])},
        {"role": "user", "content": f"Idioma: {t.language or 'desconhecido'}\nN: {n}\n{FORMAT_NOTE}\n<transcricao>\n{_lines(t.words, 1, n)}\n</transcricao>"},
    ]
    return _call_validated(client, messages, single_schema(n), "Mercury beats",
                           lambda o: validate_single(o, n, t.language), cfg["llm"]["structure_repair_retries"], log)


# ---------- duas etapas: finais dos beats e tradução ----------

def _segment_schema(a: int, b: int) -> dict:
    return {"type": "json_schema", "json_schema": {"name": "beat_ends", "strict": True, "schema": {
        "type": "object",
        "properties": {"end_word_ids": {"type": "array", "items": {"type": "integer", "minimum": a, "maximum": b}}},
        "required": ["end_word_ids"], "additionalProperties": False}}}


def _validate_range(obj: dict, a: int, b: int) -> list[int]:
    ids = obj.get("end_word_ids")
    if set(obj) != {"end_word_ids"} or not isinstance(ids, list) or not all(isinstance(x, int) for x in ids):
        raise StructureError("o objeto deve ter somente end_word_ids, uma lista de inteiros")
    if [x for x in ids if not a <= x <= b]:
        raise StructureError(f"finais fora da parte principal {a}..{b}")
    if any(y <= x for x, y in zip(ids, ids[1:])):
        raise StructureError("finais não estritamente crescentes")
    return ids


def _translate_schema(k: int) -> dict:
    return {"type": "json_schema", "json_schema": {"name": "beat_translations", "strict": True, "schema": {
        "type": "object",
        "properties": {"translations": {"type": "array", "minItems": k, "maxItems": k, "items": {
            "type": "object",
            "properties": {"beat": {"type": "integer", "minimum": 1, "maximum": k},
                           "translation_pt_br": {"type": "string"}},
            "required": ["beat", "translation_pt_br"], "additionalProperties": False}}},
        "required": ["translations"], "additionalProperties": False}}}


def _validate_translations(obj: dict, k: int) -> list[str]:
    items = obj.get("translations")
    if not isinstance(items, list) or len(items) != k:
        raise StructureError(f"esperados {k} itens em translations")
    if [it.get("beat") for it in items] != list(range(1, k + 1)):
        raise StructureError(f"os itens devem vir numerados de 1 a {k}, na ordem")
    out = []
    for it in items:
        tr = it.get("translation_pt_br")
        if not isinstance(tr, str) or not tr.strip():
            raise StructureError(f"item {it.get('beat')}: tradução vazia")
        out.append(tr)
    return out


def _split_long(lo: int, hi: int, words: list[Word], limit: int) -> list[tuple[int, int]]:
    """Divide só o trabalho de tradução de um beat longo, de preferência em fim de frase."""
    parts, s = [], lo
    while hi - s + 1 > limit:
        cut = s + limit - 1
        for j in range(cut, s + limit // 2, -1):
            if re.search(r"[.!?…]\s*$", words[j - 1].surface):
                cut = j
                break
        parts.append((s, cut))
        s = cut + 1
    parts.append((s, hi))
    return parts


def _ranges(n: int, size: int) -> list[tuple[int, int]]:
    return [(a, min(a + size - 1, n)) for a in range(1, n + 1, size)]


def _segment_range(client, t: Transcript, cfg: dict, a: int, b: int, log: list, issues: list[ReviewIssue]) -> list[int]:
    L = cfg["llm"]
    n, words = len(t.words), t.words
    c0, c1 = max(1, a - L["long_context_words"]), min(n, b + L["long_context_words"])
    parts = [f"Idioma: {t.language or 'desconhecido'}\nN: {n}\nA: {a}\nB: {b}\n{FORMAT_NOTE}"]
    if c0 < a:
        parts.append(f"<contexto_anterior>\n{_lines(words, c0, a - 1)}\n</contexto_anterior>")
    parts.append(f"<principal>\n{_lines(words, a, b)}\n</principal>")
    if b < c1:
        parts.append(f"<contexto_posterior>\n{_lines(words, b + 1, c1)}\n</contexto_posterior>")
    messages = [{"role": "system", "content": prompt_text(L["long_segment_prompt"])}, {"role": "user", "content": "\n".join(parts)}]
    try:
        return _call_validated(client, messages, _segment_schema(a, b), f"Mercury beats {a}-{b}",
                               lambda o: _validate_range(o, a, b), L["structure_repair_retries"], log)
    except Truncated:
        if b - a + 1 < 2 * L["min_split_words"]:
            raise BeatsError(f"Mercury beats {a}-{b}: resposta cortada pelo limite de tokens mesmo numa faixa curta")
        m = (a + b) // 2
        issues.append(ReviewIssue(stage="beats", severity="info", code="segment_range_split",
                                  message=f"faixa {a}-{b} cortada pelo limite de tokens; refeita em {a}-{m} e {m + 1}-{b}"))
        return (_segment_range(client, t, cfg, a, m, log, issues) + _segment_range(client, t, cfg, m + 1, b, log, issues))


def _translate_batch(client, t: Transcript, cfg: dict, batch: list[tuple[int, int, int]], log: list,
                     issues: list[ReviewIssue]) -> list[str]:
    L = cfg["llm"]
    n, words = len(t.words), t.words
    lo, hi = batch[0][1], batch[-1][2]
    c0, c1 = max(1, lo - L["translate_context_words"]), min(n, hi + L["translate_context_words"])
    ctx = lambda x, y: "".join(w.surface for w in words[x - 1:y])
    body = [f"Idioma original: {t.language or 'desconhecido'}"]
    if c0 < lo:
        body.append(f"<contexto_anterior>{ctx(c0, lo - 1)}</contexto_anterior>")
    body.append("<beats>")
    body += [f"[{i}] {ctx(u[1], u[2]).strip()}" for i, u in enumerate(batch, 1)]
    body.append("</beats>")
    if hi < c1:
        body.append(f"<contexto_posterior>{ctx(hi + 1, c1)}</contexto_posterior>")
    messages = [{"role": "system", "content": prompt_text(L["translate_prompt"])}, {"role": "user", "content": "\n".join(body)}]
    k = len(batch)
    try:
        tw = L.get("translate_with") or {}
        effort = tw.get("reasoning_effort", L.get("translate_reasoning_effort")) if tw else L.get("translate_reasoning_effort")
        return _call_validated(client, messages, _translate_schema(k), f"Tradução {lo}-{hi}",
                               lambda o: _validate_translations(o, k), L["structure_repair_retries"], log, effort or None)
    except Truncated:
        if k < 2:
            raise BeatsError(f"Mercury tradução {lo}-{hi}: resposta cortada pelo limite de tokens num único beat")
        m = k // 2
        issues.append(ReviewIssue(stage="beats", severity="info", code="translation_batch_split",
                                  message=f"lote de tradução {lo}-{hi} cortado pelo limite de tokens; refeito em dois lotes"))
        return (_translate_batch(client, t, cfg, batch[:m], log, issues) + _translate_batch(client, t, cfg, batch[m:], log, issues))


def segment_two_step(client, t: Transcript, cfg: dict, log: list, issues: list[ReviewIssue],
                     ends: list[int] | None = None, tclient=None) -> list[BeatProposal]:
    """1ª chamada (ou faixas em paralelo): só os finais dos beats. 2ª: tradução do texto exato de cada beat.
    Com `ends`, a segmentação já aceita é reaproveitada e só a tradução é feita."""
    L = cfg["llm"]
    n, words = len(t.words), t.words
    if ends is None:
        ranges = _ranges(n, L["long_core_words"])
        with ThreadPoolExecutor(max_workers=max(1, L["max_parallel"])) as pool:
            results = list(pool.map(lambda r: _segment_range(client, t, cfg, r[0], r[1], log, issues), ranges))
        ends = [e for r in results for e in r]
    if not ends or ends[-1] != n:
        ends.append(n)
        issues.append(ReviewIssue(stage="beats", severity="info", code="last_end_added",
                                  message=f"a segmentação não marcou o final {n}; o último beat termina em N por definição"))
    if is_pt(t.language):
        return [BeatProposal(end_word_id=e, translation_pt_br=None) for e in ends]

    starts = [1] + [e + 1 for e in ends[:-1]]
    units: list[tuple[int, int, int]] = []  # (índice do beat, primeira palavra, última palavra)
    for bi, (lo, hi) in enumerate(zip(starts, ends)):
        for plo, phi in _split_long(lo, hi, words, L["translate_batch_words"]):
            units.append((bi, plo, phi))
    per_beat = {}
    for u in units:
        per_beat[u[0]] = per_beat.get(u[0], 0) + 1
    for bi in sorted(b for b, c in per_beat.items() if c > 1):
        issues.append(ReviewIssue(stage="beats", severity="info", code="translation_split",
                                  message=f"beat {bi + 1} traduzido em partes por exceder o orçamento", affected_ids=[bi + 1]))
    batches, cur, size = [], [], 0
    for u in units:
        w = u[2] - u[1] + 1
        if cur and size + w > L["translate_batch_words"]:
            batches.append(cur)
            cur, size = [], 0
        cur.append(u)
        size += w
    if cur:
        batches.append(cur)
    with ThreadPoolExecutor(max_workers=max(1, L["max_parallel"])) as pool:
        translated = list(pool.map(lambda bt: _translate_batch(tclient or client, t, cfg, bt, log, issues), batches))
    texts: dict[int, list[str]] = {}
    for batch, trs in zip(batches, translated):
        for u, tr in zip(batch, trs):
            texts.setdefault(u[0], []).append(tr.strip())
    return [BeatProposal(end_word_id=e, translation_pt_br=" ".join(texts[i])) for i, e in enumerate(ends)]


def segment(client, t: Transcript, cfg: dict, reuse_ends: list[int] | None = None,
            tclient=None) -> tuple[list[BeatProposal], dict, list[ReviewIssue]]:
    """flow "two_step" (padrão, decisão de Derick em 2026-10-30): finais e tradução em chamadas separadas.
    flow "single": a chamada única da especificação v0.2, com o modo em duas etapas como recuperação."""
    log: list[dict] = []
    issues: list[ReviewIssue] = []
    mode = cfg["llm"]["flow"]
    if reuse_ends is not None and mode == "two_step":
        props = segment_two_step(client, t, cfg, log, issues, ends=list(reuse_ends), tclient=tclient)
        return props, {"mode": "two_step", "segmentation_reused": True, "responses": log}, issues
    if mode == "single":
        if len(t.words) > cfg["llm"]["single_call_max_words"]:
            mode = "two_step"
        else:
            try:
                props = segment_single(client, t, cfg, log)
            except Truncated as e:
                issues.append(ReviewIssue(stage="beats", severity="info", code="single_call_truncated",
                                          message=f"{e}; refeito em duas etapas"))
                mode = "two_step"
    elif mode != "two_step":
        raise ValueError(f"llm.flow desconhecido: {mode}")
    if mode == "two_step":
        props = segment_two_step(client, t, cfg, log, issues, tclient=tclient)
    return props, {"mode": mode, "responses": log}, issues


# ---------- reconstrução e janelas ----------

def build_beats(t: Transcript, props: list[BeatProposal], duration_ms: int) -> list[Beat]:
    n, words = len(t.words), t.words
    ends = [p.end_word_id for p in props]
    if not ends or ends[-1] != n or any(b <= a for a, b in zip(ends, ends[1:])) or ends[0] < 1:
        raise BeatsError("finais de beat inconsistentes com a transcrição")
    starts = [1] + [e + 1 for e in ends[:-1]]
    win_starts = [0] + [words[s - 1].start_ms for s in starts[1:]]
    win_ends = win_starts[1:] + [duration_ms]
    beats = []
    for i, (s, e, p) in enumerate(zip(starts, ends, props), 1):
        ws, we = win_starts[i - 1], win_ends[i - 1]
        if we <= ws:
            raise BeatsError(f"beat {i}: janela visual vazia ({ws}–{we} ms); tempos do ASR fora de ordem, exige revisão")
        beats.append(Beat(id=i, transcript_id=t.transcript_id, start_word_id=s, end_word_id=e,
                          source_text="".join(w.surface for w in words[s - 1:e]), translation_pt_br=p.translation_pt_br,
                          speech_start_ms=words[s - 1].start_ms, speech_end_ms=words[e - 1].end_ms,
                          start_ms=ws, end_ms=we))
    if "".join(b.source_text for b in beats) != t.text:
        raise BeatsError("a concatenação dos beats difere do texto canônico")
    return beats


_NUM = re.compile(r"\d+(?:[.,]\d+)*")


def review_beats(beats: list[Beat], t: Transcript, duration_ms: int, cfg: dict) -> list[ReviewIssue]:
    issues: list[ReviewIssue] = []
    for b in beats:
        if b.translation_pt_br is None:
            continue
        src_nums = {re.sub(r"[.,]", "", x) for x in _NUM.findall(b.source_text)}
        tr_nums = {re.sub(r"[.,]", "", x) for x in _NUM.findall(b.translation_pt_br)}
        if missing := sorted(src_nums - tr_nums):
            issues.append(ReviewIssue(stage="beats", severity="warning", code="translation_number_missing",
                                      message=f"beat {b.id}: números do original ausentes na tradução: {missing}", affected_ids=[b.id]))
        ratio = len(b.translation_pt_br) / max(len(b.source_text.strip()), 1)
        if ratio < 0.45 or ratio > 2.5:
            issues.append(ReviewIssue(stage="beats", severity="warning", code="translation_length",
                                      message=f"beat {b.id}: tradução com {ratio:.2f}× o tamanho do original", affected_ids=[b.id]))
    w = t.words
    # Fronteira provavelmente deslocada: o beat termina sem pontuação e a frase acaba 1-2 palavras depois.
    end_punct = re.compile(r"[.!?…:;,\"')\]]\s*$")
    for b, nxt in zip(beats, beats[1:]):
        if end_punct.search(w[b.end_word_id - 1].surface):
            continue
        ahead = w[nxt.start_word_id - 1:nxt.start_word_id + 1]
        if any(re.search(r"[.!?…]\s*$", x.surface) for x in ahead):
            issues.append(ReviewIssue(stage="beats", severity="warning", code="boundary_near_sentence_end",
                                      message=f"beat {b.id} termina em {w[b.end_word_id - 1].surface.strip()!r} e a frase acaba no início do beat {nxt.id}; conferir a fronteira",
                                      affected_ids=[b.id, nxt.id]))
    limit = cfg["review"]["long_silence_ms"]
    gaps = [(0, w[0].start_ms, None)] + [(w[i].end_ms, w[i + 1].start_ms, w[i + 1].id) for i in range(len(w) - 1)] + [(w[-1].end_ms, duration_ms, None)]
    for a, b, wid in gaps:
        if b - a >= limit:
            issues.append(ReviewIssue(stage="beats", severity="info", code="long_silence",
                                      message=f"trecho sem fala de {a} a {b} ms ({(b - a) / 1000:.1f} s)",
                                      affected_ids=[wid] if wid else []))
    return issues
