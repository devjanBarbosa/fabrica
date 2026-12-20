"""1.0.51 (quiz_em_lote): percorre um quiz de funil numa chamada só, passo a passo, na mesma sessão do navegador de pesquisa.

Na 1.0.50, cada passo do quiz era uma volta do modelo (avancar_quiz_pesquisa): 128 passos numa pesquisa real, cada um com a captura
inteira da página voltando para o contexto (o que também forçava compactações no meio do pedido). Aqui o código faz os passos, com as
mesmas travas do passo a passo (nunca clica em pagamento, documento, autenticação ou CAPTCHA; contato só com a identidade de pesquisa
configurada), e devolve só o percurso e o estado final.

As escolhas seguem `respostas` (o perfil do avatar que o modelo passa). Numa tela em que nenhuma resposta casa, o código escolhe a
primeira opção e marca o passo como automático (`auto`, o padrão; nada de compliance: quem decide o que vale é o usuário). Com
`auto` desligado, o percurso para nessa tela e devolve a pergunta e as opções, para o modelo escolher e chamar de novo. Roda dentro da thread do navegador (os localizadores do Playwright só
valem nela).
"""
import hashlib
import json
import re
import time
import unicodedata
from urllib.parse import urlsplit

AVANCAR = re.compile(r'\b(continuar|continue|proximo|proxima|avancar|seguir|comecar|iniciar|quero|ver (o |meu |minha |seu |sua )?'
                     r'resultado|descobrir|next|start|get started|lets go|ok|confirmar|enviar|responder|vamos|prosseguir)\b')
EVITAR = re.compile(r'\b(voltar|back|anterior|politica|privacidade|privacy|termos|terms|cookies?|contato|contact|suporte|ajuda|help|'
                    r'login|entrar|sair|instagram|facebook|whatsapp|youtube|tiktok|twitter|compartilhar|share|fechar|close|pular|'
                    r'skip|rejeitar|recusar|aceitar cookies)\b')
PLAYER = re.compile(r'vturb|converteai|smartplayer|wistia|vimeo|youtube\.com/embed|youtu\.be|pandavideo|vidalytics|jwplayer|'
                    r'mediadelivery|cloudflarestream|videodelivery', re.I)
CONTATO = (('email', re.compile(r'e-?mail')), ('telefone', re.compile(r'telefone|celular|whats|phone|\btel\b')),
           ('nome', re.compile(r'\bnome\b|\bname\b')))
SELETOR_OPCOES = (',label,[onclick],[class*="option"],[class*="Option"],[class*="answer"],[class*="Answer"],[class*="choice"],'
                  '[class*="alternativa"],[data-option],[data-answer]')


def norm(texto):
    texto = unicodedata.normalize('NFKD', str(texto or '')).encode('ascii', 'ignore').decode()
    return re.sub(r'\s+', ' ', re.sub(r"[^\w\s]", ' ', texto.lower())).strip()


def vsl_presente(estado):
    """A primeira evidência de player ou vídeo no estado (tag, iframe ou frame de player conhecido), ou None."""
    for i, frame in enumerate(estado.get('frames') or []):
        if i and PLAYER.search(frame.get('url') or ''):
            return 'frame ' + frame['url'][:200]
        for p in frame.get('players') or []:
            if str(p.get('tag', '')).upper() in ('VTURB-SMARTPLAYER', 'SMARTPLAYER', 'WISTIA-PLAYER') or p.get('mediaId'):
                return (p.get('tag') or 'player').lower() + (' ' + p['mediaId'] if p.get('mediaId') else '')
            if PLAYER.search(p.get('src') or ''):
                return 'iframe ' + p['src'][:200]
        for v in frame.get('videos') or []:
            if v.get('src') or v.get('duration'):
                return 'video ' + str(v.get('src') or '')[:200]
    return None


def impressao(estado):
    """A tela: URL e texto. Um botão que aparece depois de marcar uma opção não conta como tela nova."""
    texto = norm(' '.join((f.get('texto') or '')[:4000] for f in estado.get('frames') or []))
    for botao in sorted({norm(a.get('texto')) for a in estado.get('acoes') or [] if a.get('tag') == 'button'}, key=len, reverse=True):
        if len(botao) >= 3 and AVANCAR.search(botao):
            texto = texto.replace(botao, ' ')
    return hashlib.sha256((str(estado.get('url_atual')) + '\n' + re.sub(r'\s+', ' ', texto).strip()).encode()).hexdigest()


def _mesmo_site(href, url):
    if not href or href.startswith(('javascript:', '#')):
        return True
    try:
        return urlsplit(href).hostname == urlsplit(url).hostname
    except ValueError:
        return False


def _contato(info):
    texto = norm(info.get('texto'))
    if info.get('tipo') == 'email':
        return 'email'
    if info.get('tipo') == 'tel':
        return 'telefone'
    return next((tipo for tipo, padrao in CONTATO if padrao.search(texto)), None)


def candidatos(acoes, respostas, url, auto=True):
    """As ações do passo, na ordem em que vale tentar: resposta do ramo aprovado, primeira opção, botão de avançar, outras opções.
    Cada item: (id, tipo, valor) com tipo resposta, automatica ou avancar."""
    livres = [a for a in acoes if not a.get('restrita') and a.get('tag') not in ('input', 'select')
              and not EVITAR.search(norm(a.get('texto'))) and len(norm(a.get('texto'))) <= 140 and norm(a.get('texto'))]
    livres += [a for a in acoes if not a.get('restrita') and a.get('tag') == 'input' and a.get('tipo') in ('radio', 'checkbox')]
    avancar = [a for a in livres if AVANCAR.search(norm(a.get('texto'))) and len(norm(a.get('texto'))) <= 40]
    opcoes = [a for a in livres if a not in avancar and (a.get('tag') != 'a' or _mesmo_site(a.get('href'), url))]
    saida, vistos = [], set()

    def por(a, tipo):
        if a['id'] not in vistos:
            vistos.add(a['id'])
            saida.append((a['id'], tipo, ''))
    for resposta in respostas or []:
        alvo = norm(resposta.split('=', 1)[0] if '=' in resposta else resposta)
        if not alvo:
            continue
        for a in sorted(opcoes + avancar, key=lambda a: norm(a.get('texto')) != alvo):
            if alvo == norm(a.get('texto')) or alvo in norm(a.get('texto')):
                por(a, 'resposta')
                break
    if not saida and opcoes and not auto:
        return []
    if not saida and opcoes:
        por(opcoes[0], 'automatica')
    for a in avancar:
        por(a, 'avancar')
    for a in opcoes[1:3] if auto else []:
        por(a, 'automatica')
    return saida


def opcoes_da_tela(acoes, url):
    """Os textos das opções de uma tela (sem avançar, voltar, política ou compra), para o modelo escolher."""
    return [a.get('texto', '').strip()[:120] for a in acoes if not a.get('restrita') and a.get('tag') not in ('input', 'select')
            and norm(a.get('texto')) and not EVITAR.search(norm(a.get('texto'))) and not AVANCAR.search(norm(a.get('texto')))
            and (a.get('tag') != 'a' or _mesmo_site(a.get('href'), url))][:30]


def campos(acoes, respostas, identidade):
    """Os campos a preencher antes de avançar: contato só com a identidade de pesquisa; número só com 'rótulo=valor' de respostas.
    Devolve (preencher, faltando): preencher = [(id, valor, rotulo)], faltando = rótulos sem valor permitido."""
    preencher, faltando = [], []
    pares = {norm(r.split('=', 1)[0]): r.split('=', 1)[1].strip() for r in respostas or [] if '=' in r}
    for a in acoes:
        if a.get('tag') != 'input' or a.get('restrita') or a.get('tipo') not in ('text', 'email', 'tel', 'number', ''):
            continue
        rotulo = (a.get('texto') or a.get('tipo') or 'campo')[:80]
        tipo = _contato(a) if a.get('tipo') != 'number' else None
        if tipo:
            valor = (identidade or {}).get(tipo, '')
        else:
            valor = next((v for k, v in pares.items() if k and k in norm(a.get('texto'))), '')
        (preencher.append((a['id'], valor, rotulo)) if valor else faltando.append(rotulo))
    return preencher, faltando


def _esperar(page):
    try:
        page.wait_for_load_state('domcontentloaded', timeout=5000)
    except Exception:
        pass
    page.wait_for_timeout(1500)


def resumo_final(estado, limite=18000):
    """O estado final compacto: URL, histórico, captura, players, as primeiras ações e o texto dos frames, abaixo do limite de resposta."""
    players = [p for f in estado.get('frames') or [] for p in (f.get('players') or [])][:20]
    videos = [v for f in estado.get('frames') or [] for v in (f.get('videos') or [])][:10]
    acoes = [{k: a.get(k) for k in ('id', 'tag', 'tipo', 'texto', 'href', 'restrita') if a.get(k) not in (None, '')}
             for a in estado.get('acoes') or []]
    for texto_max, acoes_max in ((3000, 40), (1500, 25), (600, 12), (200, 6)):
        saida = {k: estado.get(k) for k in ('sessao_id', 'url_atual', 'http_inicial', 'captura', 'captura_parcial', 'aviso_navegacao')}
        saida.update(historico=(estado.get('historico') or [])[-30:], players=players, videos=videos, acoes=acoes[:acoes_max],
                     acoes_total=len(acoes),
                     frames=[{'url': f.get('url'), 'texto': (f.get('texto') or '')[:texto_max],
                              'texto_truncado': len(f.get('texto') or '') > texto_max or bool(f.get('texto_truncado'))}
                             for f in (estado.get('frames') or [])[:6]])
        if len(json.dumps(saida, ensure_ascii=False)) <= limite:
            return saida
    return saida


def walk(browser, sid, s, args, cancelled, deadline):
    page = s['page']
    respostas = [str(r) for r in (args.get('answers') or []) if str(r).strip()][:40]
    identidade = args.get('identity') or {}
    max_passos = max(1, min(int(args.get('max_steps') or 25), 40))
    auto = args.get('auto', True) is not False
    passos, motivo, detalhe, pergunta = [], 'limite_de_passos', None, None
    ja_marcadas = {}  # tela → opções já clicadas nela (clicar de novo desmarcaria)
    estado = browser._snapshot(sid, s, light=True, extra=SELETOR_OPCOES)
    for n in range(1, max_passos + 1):
        if cancelled.is_set() or time.monotonic() > deadline - 20:
            motivo = 'prazo'
            break
        achado = vsl_presente(estado)
        if achado:
            motivo, detalhe = 'vsl_encontrada', achado
            break
        acoes = estado.get('acoes') or []
        preencher, faltando = campos(acoes, respostas, identidade)
        if faltando and not preencher:
            motivo, detalhe = 'dado_necessario', ', '.join(faltando[:5])
            break
        for aid, valor, rotulo in preencher:
            locator, _ = s['actions'][aid]
            locator.fill(valor, timeout=5000)
            passos.append({'n': n, 'url': page.url, 'escolha': rotulo, 'tipo': 'contato' if valor in identidade.values() else 'resposta'})
        opcoes = candidatos(acoes, respostas, page.url, auto)
        # Tela de carregamento ("analisando suas respostas…"): sem botão por alguns segundos; espera antes de desistir.
        espera = 0
        while not opcoes and not any(a.get('restrita') for a in acoes) and not opcoes_da_tela(acoes, page.url) and espera < 4:
            page.wait_for_timeout(2500)
            espera += 1
            estado = browser._snapshot(sid, s, light=True, extra=SELETOR_OPCOES)
            acoes = estado.get('acoes') or []
            if vsl_presente(estado):
                break
            opcoes = candidatos(acoes, respostas, page.url, auto)
        if vsl_presente(estado):
            motivo, detalhe = 'vsl_encontrada', vsl_presente(estado)
            break
        antes = impressao(estado)
        tela = norm(' '.join((f.get('texto') or '') for f in (estado.get('frames') or [])[:1]))[:200]
        marcadas = ja_marcadas.setdefault(antes, set())
        if not opcoes and not auto and opcoes_da_tela(acoes, page.url):
            motivo, detalhe = 'pergunta_sem_resposta', tela[:200]
            pergunta = {'tela': tela, 'opcoes': opcoes_da_tela(acoes, page.url)}
            break
        if not opcoes:
            restritas = [a for a in acoes if a.get('restrita')]
            motivo = 'pagamento_ou_bloqueio' if restritas else 'sem_acoes'
            detalhe = ', '.join(norm(a.get('texto'))[:60] for a in restritas[:3]) or None
            break
        # Os candidatos vão pelo texto: depois de um clique que não muda a tela (escolha múltipla), a captura nova troca os ids.
        textos = {a['id']: norm(a.get('texto')) for a in acoes}
        alvos, vistos = [], set()
        for aid, tipo, _ in opcoes:
            if textos[aid] not in vistos and (tipo == 'avancar' or textos[aid] not in marcadas):
                vistos.add(textos[aid])
                alvos.append((textos[aid], tipo))
        mudou, tentados = False, 0
        while alvos and tentados < 6:
            alvo, tipo = alvos.pop(0)
            tentados += 1
            aid = next((a['id'] for a in estado.get('acoes') or [] if norm(a.get('texto')) == alvo and not a.get('restrita')), None)
            if not aid:
                continue
            locator, info = s['actions'][aid]
            try:
                locator.click(timeout=8000)
            except Exception:
                continue
            s['history'].append(page.url)
            _esperar(page)
            novo = browser._snapshot(sid, s, light=True, extra=SELETOR_OPCOES)
            if impressao(novo) == antes:
                page.wait_for_timeout(1500)
                novo = browser._snapshot(sid, s, light=True, extra=SELETOR_OPCOES)
            passos.append({'n': n, 'url': page.url, 'tela': tela, 'escolha': (info.get('texto') or '')[:120], 'tipo': tipo})
            if tipo != 'avancar':
                marcadas.add(alvo)
            s['time'] = time.monotonic()
            mudou = impressao(novo) != antes
            estado = novo
            if mudou:
                break
            # Escolha múltipla: o botão de avançar costuma aparecer (ou se habilitar) só depois de marcar a opção.
            for a in novo.get('acoes') or []:
                t = norm(a.get('texto'))
                if not a.get('restrita') and AVANCAR.search(t) and len(t) <= 40 and t not in vistos:
                    vistos.add(t)
                    alvos.insert(0, (t, 'avancar'))
        if not mudou:
            motivo, detalhe = 'travado', tela[:120]
            break
    else:
        achado = vsl_presente(estado)
        if achado:
            motivo, detalhe = 'vsl_encontrada', achado
    final = browser._snapshot(sid, s)
    return {'sessao_id': sid, 'motivo_parada': motivo, 'detalhe': detalhe, 'vsl': vsl_presente(final) or (detalhe if motivo == 'vsl_encontrada' else None),
            'total_passos': len({p['n'] for p in passos}), 'passos': passos[-60:], 'automaticas': sum(p['tipo'] == 'automatica' for p in passos),
            **({'pergunta': pergunta, 'continuar': 'Escolha pelo ramo aprovado e chame de novo com respostas (inclua as próximas que já souber).'} if pergunta else {}),
            'estado_final': resumo_final(final),
            'observacao': 'Percurso feito em código, um passo por vez, na mesma sessão, reinspecionando cada estado. Passos com tipo=automatica '
                          'não vieram de respostas: registre-os como escolha automática do percurso. Confira os pixels da captura final com '
                          'ver_captura_pesquisa antes de afirmar headline, CTA ou player. Para seguir à mão, use os ids de acoes com '
                          'avancar_quiz_pesquisa. Não clique CTA de compra; CAPTCHA, pagamento ou dado ausente ficam como pendência.'}

