"""Contratos de dados. Tempos públicos são inteiros em milissegundos no relógio normalizado do vídeo."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

SCHEMA_VERSION = "1"


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class JobRequest(Strict):
    schema_version: str = SCHEMA_VERSION
    source: str
    output_dir: str
    source_language: str | None = None
    target_language: str = "pt-BR"
    config: dict = Field(default_factory=dict)


class StreamInfo(Strict):
    index: int
    codec_type: str
    codec_name: str | None
    time_base: str
    start_time_s: float | None
    duration_s: float | None


class MediaInfo(Strict):
    schema_version: str = SCHEMA_VERSION
    source_hash: str
    path: str
    duration_ms: int
    width: int
    height: int
    display_width: int
    display_height: int
    rotation: int
    sample_aspect_ratio: str | None
    avg_frame_rate: str | None
    video_codec: str | None
    audio_codec: str | None
    has_audio: bool
    stream_timebases: dict[str, str]
    timeline_origin: dict
    streams: list[StreamInfo]


class Word(Strict):
    id: int = Field(ge=1)
    surface: str
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)

    @model_validator(mode="after")
    def _ordem(self):
        if self.end_ms < self.start_ms:
            raise ValueError(f"palavra {self.id}: end_ms < start_ms")
        return self


class Transcript(Strict):
    schema_version: str = SCHEMA_VERSION
    transcript_id: str
    source_hash: str
    language: str | None
    language_probability: float | None
    text: str
    raw_text: str
    words: list[Word]
    model: str
    options: dict

    @model_validator(mode="after")
    def _invariantes(self):
        for i, w in enumerate(self.words, 1):
            if w.id != i:
                raise ValueError(f"IDs de palavra não consecutivos na posição {i}")
        if self.text != "".join(w.surface for w in self.words):
            raise ValueError("text difere da concatenação das superfícies")
        return self


class BeatProposal(Strict):
    end_word_id: int = Field(ge=1)
    translation_pt_br: str | None


class Beat(Strict):
    id: int = Field(ge=1)
    transcript_id: str
    start_word_id: int = Field(ge=1)
    end_word_id: int = Field(ge=1)
    source_text: str
    translation_pt_br: str | None
    speech_start_ms: int = Field(ge=0)
    speech_end_ms: int = Field(ge=0)
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)

    @model_validator(mode="after")
    def _invariantes(self):
        if self.end_word_id < self.start_word_id:
            raise ValueError(f"beat {self.id}: intervalo de palavras invertido")
        if self.end_ms <= self.start_ms:
            raise ValueError(f"beat {self.id}: janela visual vazia")
        return self


class Shot(Strict):
    id: int = Field(ge=1)
    source_hash: str
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)

    @model_validator(mode="after")
    def _invariantes(self):
        if self.end_ms <= self.start_ms:
            raise ValueError(f"cena {self.id}: intervalo vazio")
        return self


class VisualSpan(Strict):
    id: int = Field(ge=1)
    beat_id: int | None  # None no relatório sem fala
    shot_id: int
    start_ms: int
    end_ms: int
    frame_id: int | None = None


class Frame(Strict):
    id: int = Field(ge=1)
    span_id: int
    requested_ms: int
    captured_ms: int
    position: float
    path: str
    width: int
    height: int
    is_black: bool = False


class ReviewIssue(Strict):
    stage: str
    severity: Literal["info", "warning", "error"]
    code: str
    message: str
    affected_ids: list[int] = Field(default_factory=list)


StageStatus = Literal["pending", "running", "completed", "failed"]


class StageState(Strict):
    status: StageStatus = "pending"
    fingerprint: str | None = None
    started_at: str | None = None
    finished_at: str | None = None
    duration_ms: int | None = None
    error: str | None = None


class JobManifest(Strict):
    schema_version: str = SCHEMA_VERSION
    job_id: str
    status: Literal["pending", "running", "completed", "needs_review", "failed"]
    created_at: str
    updated_at: str
    request: JobRequest
    stage_states: dict[str, StageState]
    config: dict
    versions: dict
    hashes: dict
    metrics: dict
    artifacts: list[str]
