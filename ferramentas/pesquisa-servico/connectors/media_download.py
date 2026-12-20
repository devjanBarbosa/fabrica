"""Download into isolated staging; expose only a complete, probed video."""
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile
import time
import uuid
from urllib.parse import urlparse

import httpx
import portable_lock
from connectors.media_process import downloader, run_bounded


def valid_video(path):
    if not path.is_file() or path.stat().st_size < 1000:
        return False
    result = subprocess.run(
        ['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', str(path)],
        capture_output=True, text=True, timeout=20,
    )
    if result.returncode:
        return False
    try:
        info = json.loads(result.stdout)
        duration = float(info.get('format', {}).get('duration') or 0)
        return math.isfinite(duration) and duration > 0 and any(
            stream.get('codec_type') == 'video' for stream in info.get('streams', [])
        )
    except (ValueError, TypeError, AttributeError):
        return False


# Serviço de pesquisa (correções de 04/12, auditoria dos Founders): 34 falhas do transcrever_video e 8 do preparar_vsl de 27/11 a 04/12
# eram o yt-dlp no Instagram, quase todas "HTTP Error 429: Too Many Requests" (o Instagram limita o IP do servidor; atualizar o yt-dlp
# não resolve). Quando o yt-dlp falha num post, reel ou tv do Instagram, o link direto do vídeo vem do mesmo ator da Apify do
# minerar_instagram (instagram-scraper, um post), e o vídeo é baixado como qualquer .mp4. Sem APIFY_TOKEN, fica o erro do yt-dlp.
_INSTAGRAM_ATOR = 'shu8hvrXbJbY3Eb9W'
_INSTAGRAM_POST = __import__('re').compile(r'^/(?:[A-Za-z0-9._]+/)?(?:p|reel|reels|tv)/[A-Za-z0-9_-]+/?$')


def instagram_post(url):
    p = urlparse(url)
    host = (p.hostname or '').lower()
    return p.scheme == 'https' and (host == 'instagram.com' or host.endswith('.instagram.com')) and bool(_INSTAGRAM_POST.match(p.path))


def video_do_instagram(url):
    """O link direto do vídeo de um post do Instagram, pela Apify; None sem token ou sem vídeo."""
    token = os.environ.get('APIFY_TOKEN', '').strip()
    if not token or not instagram_post(url):
        return None
    import enderecos
    try:
        r = httpx.post(enderecos.base('apify') + f'/v2/acts/{_INSTAGRAM_ATOR}/run-sync-get-dataset-items',
                       headers={'Authorization': 'Bearer ' + token}, timeout=180,
                       json={'directUrls': [url.split('?')[0]], 'resultsType': 'posts', 'resultsLimit': 1, 'addParentData': False})
        itens = r.json() if r.status_code < 400 else []
    except (httpx.HTTPError, ValueError):
        return None
    for item in itens if isinstance(itens, list) else []:
        v = item.get('videoUrl') if isinstance(item, dict) else None
        if isinstance(v, str) and v.startswith('https://'):
            return v
    return None


def _erros_do_ytdlp(stderr):
    """As linhas ERROR: do yt-dlp (o motivo); sem elas, o fim da saída."""
    linhas = [l.strip() for l in stderr.splitlines() if l.strip().startswith('ERROR:')]
    return ' | '.join(linhas)[-1000:] if linhas else stderr[-1000:]


def download_local(url, target, progress=lambda text: None):
    try:
        return _download_local(url, target, progress)
    except ValueError as e:
        if not instagram_post(url) or 'vídeo válido' in str(e):
            raise
        progress('O Instagram recusou o download direto; buscando o vídeo pela Apify')
        direto = video_do_instagram(url)
        if not direto:
            raise ValueError(str(e) + ' O caminho pela Apify também não trouxe o vídeo deste post (post privado, apagado ou sem vídeo); '
                             'confira o link ou use outro post.') from None
        return _download_local(direto, target, progress)


def _download_local(url, target, progress=lambda text: None):
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.with_suffix('.download.lock').open('a') as lock:
        portable_lock.flock(lock, portable_lock.LOCK_EX)
        try:
            if valid_video(target):
                return target
            if target.exists():
                os.replace(target, target.with_name(target.stem + '.invalid-' + uuid.uuid4().hex + '.mp4'))
            # Same filesystem: publishing the validated output is one atomic rename.
            with tempfile.TemporaryDirectory(prefix='download-', dir=target.parent) as folder:
                folder = Path(folder)
                candidate = folder / 'complete.mp4'
                extension = Path(urlparse(url).path).suffix.lower()
                if extension == '.m3u8':
                    command = ['ffmpeg', '-nostdin', '-y', '-i', url, '-c', 'copy', '-movflags', '+faststart', str(candidate)]
                elif extension in ('.mp4', '.mov', '.webm'):
                    incoming = folder / ('source' + extension)
                    started = time.monotonic()
                    with httpx.stream('GET', url, follow_redirects=True, timeout=30) as response:
                        response.raise_for_status()
                        with incoming.open('wb') as output:
                            for chunk in response.iter_bytes():
                                if time.monotonic() - started > 180:
                                    raise TimeoutError('Download excedeu 3 minutos; nenhum vídeo incompleto foi confirmado.')
                                output.write(chunk)
                    command = ['ffmpeg', '-nostdin', '-y', '-i', str(incoming), '-c', 'copy', '-movflags', '+faststart', str(candidate)]
                else:
                    command = downloader() + ['--ignore-config', '--socket-timeout', '20', '--retries', '2',
                        '--extractor-retries', '2', '--fragment-retries', '2', '--no-playlist',
                        '--merge-output-format', 'mp4', '-f', 'bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b',
                        '-o', str(candidate), url]
                progress('Baixando vídeo; prazo máximo de 10 minutos nesta etapa')
                result = run_bounded(command, timeout=600)
                if result.returncode:
                    raise ValueError('Não foi possível baixar o vídeo: ' + _erros_do_ytdlp(result.stderr))
                if not valid_video(candidate):
                    raise ValueError('Mídia recebida não contém vídeo válido; não foi confirmada como download.')
                os.replace(candidate, target)
            return target
        finally:
            portable_lock.flock(lock, portable_lock.LOCK_UN)


# --- 1.0.50: HLS em paralelo e áudio em partes para o preparo da VSL (preparar_vsl) ------------------------------------
# Novas funções; as de cima (caminho da 1.0.49) não mudam.

UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0 Safari/537.36'


def _hls_variant(playlist, base):
    """Da playlist mestra, a variante com altura de 480p ou mais com a menor banda (basta para áudio e quadros);
    sem resolução declarada, a de maior banda."""
    from urllib.parse import urljoin
    import re
    linhas = [l.strip() for l in playlist.splitlines()]
    variantes = []
    for i, l in enumerate(linhas):
        if l.startswith('#EXT-X-STREAM-INF'):
            uri = next((x for x in linhas[i + 1:] if x and not x.startswith('#')), None)
            if not uri:
                continue
            banda = re.search(r'BANDWIDTH=(\d+)', l)
            res = re.search(r'RESOLUTION=\d+x(\d+)', l)
            variantes.append((int(banda.group(1)) if banda else 0, int(res.group(1)) if res else 0, urljoin(base, uri)))
    if not variantes:
        return None
    boas = sorted(v for v in variantes if v[1] >= 480)
    return boas[0][2] if boas else max(variantes)[2]


def download_hls_parallel(url, target, progress=lambda text: None, referer=None, workers=24, deadline=600, client=None):
    """HLS sem criptografia: baixa os pedaços em paralelo e junta sem recodificar. Com chave (EXT-X-KEY) ou fMP4
    (EXT-X-MAP), segue o caminho da 1.0.49 (`download_local`). Publica só um vídeo completo e conferido."""
    import concurrent.futures as cf
    from urllib.parse import urljoin
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    headers = {'User-Agent': UA, **({'Referer': referer} if referer else {})}
    own = client is None
    client = client or httpx.Client(timeout=30, follow_redirects=True, headers=headers)
    started = time.monotonic()

    def get(u, attempts=4):
        for n in range(attempts):
            try:
                r = client.get(u, headers=headers)
                r.raise_for_status()
                return r.content
            except Exception:
                if n == attempts - 1 or time.monotonic() - started > deadline:
                    raise
                time.sleep(1 + n)

    try:
        with target.with_suffix('.download.lock').open('a') as lock:
            portable_lock.flock(lock, portable_lock.LOCK_EX)
            try:
                if valid_video(target):
                    return target
                playlist = get(url).decode('utf-8', errors='replace')
                variant = _hls_variant(playlist, url) if '#EXT-X-STREAM-INF' in playlist else None
                if variant:
                    url = variant
                    playlist = get(url).decode('utf-8', errors='replace')
                encrypted = any(l.startswith('#EXT-X-KEY') and 'METHOD=NONE' not in l for l in playlist.splitlines())
                segments = [urljoin(url, l.strip()) for l in playlist.splitlines() if l.strip() and not l.startswith('#')]
                if encrypted or '#EXT-X-MAP' in playlist or not segments:
                    portable_lock.flock(lock, portable_lock.LOCK_UN)
                    return download_local(url, target, progress)
                if target.exists():
                    os.replace(target, target.with_name(target.stem + '.invalid-' + uuid.uuid4().hex + '.mp4'))
                progress(f'Baixando o vídeo em {len(segments)} pedaços')
                with tempfile.TemporaryDirectory(prefix='download-', dir=target.parent) as folder:
                    folder = Path(folder)

                    def save(item):
                        i, u = item
                        (folder / f'{i:05d}.ts').write_bytes(get(u))

                    with cf.ThreadPoolExecutor(max(1, min(workers, 32))) as pool:
                        list(pool.map(save, enumerate(segments)))
                    listing = folder / 'pedacos.txt'
                    listing.write_text(''.join(f"file '{p.as_posix()}'\n" for p in sorted(folder.glob('*.ts'))), encoding='utf-8')
                    candidate = folder / 'complete.mp4'
                    result = run_bounded(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(listing),
                                          '-c', 'copy', '-movflags', '+faststart', str(candidate)], timeout=300)
                    if result.returncode or not valid_video(candidate):
                        raise ValueError('Mídia recebida não contém vídeo válido; não foi confirmada como download.')
                    os.replace(candidate, target)
                return target
            finally:
                try:
                    portable_lock.flock(lock, portable_lock.LOCK_UN)
                except OSError:
                    pass
    finally:
        if own:
            client.close()


def audio_parts(video, folder, seconds=300):
    """Áudio mono 16 kHz MP3 32 kbps em partes de até `seconds`, com o início exato de cada parte (lista do ffmpeg).
    Reaproveita partes já cortadas e conferidas."""
    import csv
    folder = Path(folder)
    done = folder / 'partes.json'
    if done.is_file():
        try:
            parts = json.loads(done.read_text(encoding='utf-8'))
            if parts and all((folder / p['arquivo']).is_file() for p in parts):
                return [{**p, 'caminho': folder / p['arquivo']} for p in parts]
        except (OSError, ValueError, KeyError, TypeError):
            pass
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='partes-', dir=folder) as work:
        work = Path(work)
        result = run_bounded(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', str(video), '-vn', '-ac', '1', '-ar', '16000',
                              '-b:a', '32k', '-f', 'segment', '-segment_time', str(seconds), '-reset_timestamps', '1',
                              '-segment_list', str(work / 'timeline.csv'), '-segment_list_type', 'csv',
                              str(work / 'parte-%03d.mp3')], timeout=300)
        if result.returncode:
            raise ValueError('Não foi possível extrair o áudio do vídeo.')
        parts = []
        with (work / 'timeline.csv').open(encoding='utf-8') as f:
            for i, row in enumerate(csv.reader(f)):
                if len(row) < 3:
                    continue
                name = Path(row[0]).name
                if not (work / name).is_file() or (work / name).stat().st_size == 0:
                    continue
                os.replace(work / name, folder / name)
                parts.append({'indice': i, 'inicio_s': round(float(row[1]), 3), 'fim_s': round(float(row[2]), 3), 'arquivo': name})
        if not parts:
            raise ValueError('O vídeo não tem áudio para transcrever.')
    done.write_text(json.dumps(parts), encoding='utf-8')
    return [{**p, 'caminho': folder / p['arquivo']} for p in parts]
