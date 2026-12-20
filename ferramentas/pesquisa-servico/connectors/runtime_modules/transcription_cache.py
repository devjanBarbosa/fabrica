"""Serialize audio preparation and preserve paid answers before validation."""
from contextlib import contextmanager
import json
import math
from pathlib import Path
import portable_lock
from core import atomic


def load_or_submit(path, submit):
    """Caller holds audio_lock. A lost paid response requires reconciliation."""
    if path.exists():
        return json.loads(path.read_text(encoding='utf-8'))
    pending = path.with_suffix('.pending.json')
    if pending.exists():
        raise ValueError('O envio anterior desta parte ficou sem confirmação. Conferir antes de reenviar; não foi criada outra cobrança automática.')
    atomic(pending, {'estado': 'envio_sem_confirmacao'})
    try:
        response = submit()
        response.raise_for_status()
    except Exception as exc:
        code = getattr(exc, 'status_code', None) or getattr(getattr(exc, 'response', None), 'status_code', None)
        # Explicit request rejection is distinct from a lost/failed response.
        if code in (400, 401, 403, 404, 413, 415, 422, 429):
            pending.unlink(missing_ok=True)
        raise
    try:
        result = response.json()
    except ValueError:
        result = {'resposta_invalida': response.text}
    atomic(path, result)
    pending.unlink(missing_ok=True)
    return result


@contextmanager
def audio_lock(parts):
    with (parts / 'transcription.lock').open('a', encoding='utf-8') as handle:
        portable_lock.flock(handle, portable_lock.LOCK_EX)
        try:
            yield
        finally:
            portable_lock.flock(handle, portable_lock.LOCK_UN)


def confirmed_silence(path, result):
    """Accept an empty ASR answer only for fully decoded, exactly zero PCM.

    Low volume is not silence. Decode errors, empty streams, ASR text without
    segments and uncertain provider answers must still remain pending.
    """
    if (not isinstance(result, dict) or result.get('segments') != []
            or result.get('text') not in (None, '')):
        return False
    import subprocess
    import tempfile
    try:
        with tempfile.TemporaryDirectory(prefix='derick-silence-') as folder:
            pcm = Path(folder) / 'decoded.pcm'
            proc = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-xerror',
                '-i', str(path), '-map', '0:a:0', '-vn', '-ac', '1', '-ar', '16000',
                '-c:a', 'pcm_f32le', '-f', 'f32le', str(pcm)],
                capture_output=True, timeout=45)
            if proc.returncode or not pcm.is_file() or not pcm.stat().st_size:
                return False
            with pcm.open('rb') as audio:
                while chunk := audio.read(1024 * 1024):
                    # Float PCM avoids rounding a quiet signal to int16 zero.
                    # A negative zero may be rejected conservatively as well.
                    if any(chunk):
                        return False
            return True
    except (OSError, subprocess.SubprocessError):
        return False


def validate_result(result, speakers, *, silence_confirmed=False):
    if not isinstance(result, dict) or not isinstance(result.get('segments'), list):
        raise ValueError('Resposta de transcrição inválida; resposta preservada, sem repetir a chamada paga.')
    if not result['segments'] and not silence_confirmed:
        raise ValueError('Transcrição sem segmentos de fala; resposta preservada para conferência, sem novo envio automático.')
    for segment in result['segments']:
        if not isinstance(segment, dict):
            raise ValueError('Segmento inválido na resposta preservada da transcrição.')
        start, end = segment.get('start'), segment.get('end')
        if (type(start) not in (int, float) or type(end) not in (int, float)
                or not math.isfinite(start) or not math.isfinite(end)
                or start < 0 or end < start or not isinstance(segment.get('text'), str)):
            raise ValueError('Minutagem ou texto inválido na transcrição; resposta preservada, sem novo envio automático.')
        if speakers and (not isinstance(segment.get('speaker'), str) or not segment['speaker'].strip()):
            raise ValueError('Transcrição recebida sem identificação de voz; resposta preservada, sem novo envio automático.')


def _audio_inventory(folder):
    import hashlib
    import re
    paths = list(folder.glob('parte-*.mp3')) + list(folder.glob('parte-*.wav'))
    if (not paths or len({p.suffix for p in paths}) != 1
            or any(not re.fullmatch(r'parte-\d+\.(?:mp3|wav)', p.name) for p in paths)):
        raise ValueError('Partes de áudio ausentes ou inválidas.')
    paths.sort(key=lambda p: int(p.stem.split('-')[1]))
    if [int(p.stem.split('-')[1]) for p in paths] != list(range(len(paths))):
        raise ValueError('Sequência de áudio incompleta; nenhuma parte será enviada ou deslocada.')
    rows = []
    for path in paths:
        if not path.stat().st_size:
            raise ValueError('Parte de áudio vazia.')
        digest = hashlib.sha256()
        with path.open('rb') as source:
            for chunk in iter(lambda: source.read(1024 * 1024), b''):
                digest.update(chunk)
        rows.append({'name': path.name, 'bytes': path.stat().st_size, 'sha256': digest.hexdigest()})
    return paths, rows


def audio_timeline(paths):
    """Read FFmpeg's actual packet boundaries, never assume nominal cut times."""
    import csv
    if not paths:
        raise ValueError('Partes de áudio ausentes.')
    try:
        with (paths[0].parent / 'timeline.csv').open(newline='', encoding='utf-8') as source:
            records = list(csv.reader(source))
        if len(records) != len(paths):
            raise ValueError('Quantidade de cortes divergente')
        result = []
        previous_end = 0.0
        for path, row in zip(paths, records):
            if len(row) != 3 or row[0] != path.name:
                raise ValueError('Identidade do corte divergente')
            start, end = float(row[1]), float(row[2])
            if not math.isfinite(start) or not math.isfinite(end) or end <= start or abs(start - previous_end) > 0.00001:
                raise ValueError('Cortes não contíguos ou inválidos')
            result.append({'name': path.name, 'start': start, 'end': end})
            previous_end = end
        return result
    except (OSError, ValueError, csv.Error) as exc:
        raise ValueError('Minutagem dos cortes de áudio ausente ou inválida; nenhuma parte será enviada.') from exc


def prepare_audio(parts, extract, *, require_timeline=False, audio_format='mp3'):
    """Commit only a successful extraction; never reuse payment for changed bytes.

    Legacy receipts lack a part count/hash, so their audio is rebuilt locally.
    Paid JSON answers remain untouched and are reused only for identical audio.
    Caller holds audio_lock throughout preparation and payment.
    """
    import tempfile
    import shutil
    import re
    if audio_format not in ('mp3', 'wav'):
        raise ValueError('Formato de áudio inválido')
    receipt = parts / 'audio-completo.json'
    manifest = json.loads(receipt.read_text(encoding='utf-8')) if receipt.exists() else {}
    if not isinstance(manifest, dict):
        raise ValueError('Manifesto de áudio inválido; respostas pagas preservadas.')
    old = {}
    if manifest.get('schema') in (2, 3):
        directory = manifest.get('directory', '')
        if not isinstance(directory, str) or not directory.startswith('audio-') or '/' in directory or '\\' in directory:
            raise ValueError('Manifesto de áudio inválido.')
        paths, rows = _audio_inventory(parts / directory)
        if manifest.get('complete') is not True or rows != manifest.get('parts'):
            raise ValueError('Partes de áudio alteradas ou ausentes; resultados pagos preservados para conferência.')
        if manifest.get('schema') == 3:
            if audio_timeline(paths) != manifest.get('timeline'):
                raise ValueError('Minutagem dos cortes foi alterada; respostas pagas preservadas.')
            return paths
        if not require_timeline:
            return paths
        # Upgrade locally, retaining paid answers only when audio bytes match.
        old = {row['name']: row for row in rows}
    # Fail early on a known gap, rather than silently renumbering old cached parts.
    if not old and (manifest or list(parts.glob('parte-*.mp3')) or list(parts.glob('parte-*.wav'))):
        _, rows = _audio_inventory(parts)
        old = {row['name']: row for row in rows}
    for cached in parts.glob('parte-*.json'):
        match = re.fullmatch(r'(parte-\d+)\..+\.json', cached.name)
        if match and not any(Path(name).stem == match[1] for name in old):
            raise ValueError('Áudio de uma parte já enviada está ausente; respostas pagas preservadas para conferência.')
    folder = Path(tempfile.mkdtemp(prefix='audio-', dir=parts))
    committed = False
    try:
        # Historical receipts remain tied to their exact MP3 bytes. New work
        # uses PCM WAV to avoid per-file MP3 priming/padding dropping samples.
        extension = Path(next(iter(old))).suffix if old else '.' + audio_format
        extract(folder / ('parte-%03d' + extension))
        paths, rows = _audio_inventory(folder)
        new = {row['name']: row for row in rows}
        for name, row in old.items():
            # Both completed and uncertain paid receipts are tied to these bytes.
            if list(parts.glob(name[:-4] + '.*.json')) and new.get(name) != row:
                raise ValueError('O áudio reconstruído difere da parte já enviada. Respostas pagas preservadas; conferir antes de reenviar.')
        timing = audio_timeline(paths) if require_timeline else None
        atomic(receipt, {'schema': 3 if require_timeline else 2, 'complete': True, 'directory': folder.name, 'parts': rows, **({'timeline': timing} if require_timeline else {})})
        committed = True
        return paths
    finally:
        if not committed:
            shutil.rmtree(folder)
