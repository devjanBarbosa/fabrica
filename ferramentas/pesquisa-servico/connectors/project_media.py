"""Resolve registered project/conversation uploads without crossing their scope."""
from pathlib import Path
from urllib.parse import urlsplit, unquote


def resolve_media(root, data, reference, cid, pid, uploads):
    root, data = Path(root).resolve(), Path(data).resolve()
    ref = str(reference or '').strip().replace('\\', '/')
    if not ref:
        raise ValueError('Informe o ID, caminho ou URL do arquivo anexado.')
    if ref.startswith(('http://', 'https://')):
        parsed = urlsplit(ref)
        if parsed.hostname not in ('localhost', '127.0.0.1', '::1'):
            raise ValueError('URL remota deve ser consultada pela ferramenta de hospedagem.')
        ref = unquote(parsed.path)
    target = (root / ref).resolve()
    if ref.startswith('/media/'):
        target = (data / 'media' / Path(ref).name).resolve()
    if target.is_relative_to(data / 'media') and target.is_file():
        return target
    for upload in uploads:
        permitted = (cid and upload.get('conversa_id') == cid) or (pid and upload.get('project_id') == pid)
        if not permitted:
            continue
        path = (root / str(upload.get('caminho', '')).replace('\\', '/')).resolve()
        aliases = {upload.get('id'), upload.get('upload_id'), upload.get('url'), str(upload.get('caminho', '')).replace('\\', '/')}
        if ref not in aliases and target != path:
            continue
        if not path.is_relative_to(data / 'uploads'):
            raise ValueError('Caminho de anexo inválido.')
        if not path.is_file():
            raise ValueError('O anexo está registrado, mas seu arquivo não está disponível. Reanexe o arquivo ao projeto ou à conversa.')
        return path
    raise ValueError(nao_encontrada(ref))


# Serviço de pesquisa (correções de 04/12, auditoria dos Founders): 90 falhas do transcrever_video de 27/11 a 04/12 vinham com um caminho
# do computador da conversa (/home/node/garybot/data/..., anexos/..., coletas/..., file://...). O serviço é outro servidor e não
# enxerga esse disco; a mensagem antiga mandava usar listar_arquivos, que também não acha o arquivo. Agora ela diz o que fazer.
_DO_COMPUTADOR = ('/home/', '/users/', '/tmp/', '/root/', 'file:', 'anexos/', 'coletas/', 'data/bots/', 'data/trilhas/', '~/', './', '../')


def nao_encontrada(ref):
    base = 'Mídia não encontrada nesta conversa ou projeto.'
    baixo = str(ref or '').strip().lower()
    if baixo.startswith('/media/') or not (baixo.startswith(_DO_COMPUTADOR) or any(x in baixo for x in _DO_COMPUTADOR[5:])):
        return base + ' Use listar_arquivos para obter o ID ou caminho do anexo.'
    return (base + f' "{ref}" é um caminho do computador da conversa, e o serviço de pesquisa (outro servidor) não enxerga esse disco. '
            'Use a URL pública do vídeo (o link do anúncio, do post, do YouTube ou o .m3u8 da VSL) ou um arquivo que uma ferramenta do '
            'serviço já devolveu (media_url /media/…, como o do baixar_video). Se o vídeo só existe nesse computador, avise o usuário que '
            'o envio de arquivo do computador para o serviço ainda não está disponível e peça o link público. Não tente de novo com '
            'outro caminho do mesmo computador.')


def local_reference(reference):
    """Only app-owned loopback media URLs are local; never rewrite remote URLs."""
    ref = str(reference or '')
    parsed = urlsplit(ref)
    if parsed.scheme in ('http', 'https') and parsed.hostname in ('localhost', '127.0.0.1', '::1') and parsed.path.startswith(('/api/anexos/', '/media/')):
        return unquote(parsed.path)
    return ref
