"""Diretório do job: escrita atômica, lock e manifesto com estados por etapa."""
from __future__ import annotations

import fcntl
import json
import os
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

from pydantic import BaseModel

from .models import JobManifest, JobRequest, StageState

STAGES = ["source", "inspect", "audio", "asr", "beats", "shots", "spans", "frames", "render", "export"]


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def atomic_write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def atomic_write_json(path: Path, obj) -> None:
    if isinstance(obj, BaseModel):
        obj = obj.model_dump(mode="json")
    elif isinstance(obj, list):
        obj = [o.model_dump(mode="json") if isinstance(o, BaseModel) else o for o in obj]
    atomic_write_bytes(path, (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def read_json(path: Path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


class JobLocked(RuntimeError):
    pass


class JobStore:
    def __init__(self, job_dir: str | Path):
        self.dir = Path(job_dir).resolve()
        self._lock_fd: int | None = None

    # caminhos
    def p(self, rel: str) -> Path:
        return self.dir / rel

    @property
    def manifest_path(self) -> Path:
        return self.p("manifest.json")

    def rel(self, path: Path) -> str:
        return str(Path(path).resolve().relative_to(self.dir))

    # lock
    def lock(self) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        fd = os.open(self.p(".lock"), os.O_CREAT | os.O_RDWR, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            os.close(fd)
            raise JobLocked(f"outro processo está usando o job em {self.dir}")
        self._lock_fd = fd

    def unlock(self) -> None:
        if self._lock_fd is not None:
            fcntl.flock(self._lock_fd, fcntl.LOCK_UN)
            os.close(self._lock_fd)
            self._lock_fd = None

    # manifesto
    def exists(self) -> bool:
        return self.manifest_path.exists()

    def create_manifest(self, request: JobRequest, config: dict, versions: dict) -> JobManifest:
        t = now_iso()
        m = JobManifest(
            job_id=uuid.uuid4().hex[:12], status="pending", created_at=t, updated_at=t, request=request,
            stage_states={s: StageState() for s in STAGES}, config=config, versions=versions,
            hashes={}, metrics={"stages_ms": {}}, artifacts=[],
        )
        self.save_manifest(m)
        atomic_write_json(self.p("job_request.json"), request)
        return m

    def load_manifest(self) -> JobManifest:
        return JobManifest.model_validate(read_json(self.manifest_path))

    def save_manifest(self, m: JobManifest) -> None:
        m.updated_at = now_iso()
        atomic_write_json(self.manifest_path, m)
