"""Tradução fiel, linha a linha, da VSL organizada para o português do Brasil.

Fonte: `derick-ai-mcp/system/releases/derickai-1.0.50/medicao/traduzir_vsl.py`. Mesmo prompt (o idioma de origem entra no lugar
de "inglês"; para o inglês, o texto é o mesmo do original), pedaços de 90 linhas, 6 em paralelo, 3 tentativas por pedaço e a
conferência de que cada linha voltou. O modelo vem de `MOTOR_MODELO_TRADUCAO` (padrão `openai/gpt-6-luna`).
A forma (linhas vazias, marcas de quem fala) fica igual: o texto traduzido tem exatamente as mesmas linhas da organizada.
"""
import concurrent.futures as cf, json, os, re, threading
from . import chamadas
from .chamadas import FalhaDeChamada, Parar, estimar_chat

MODELO_PADRAO = 'openai/gpt-6-luna'
NOMES = {'en': 'inglês', 'es': 'espanhol', 'fr': 'francês', 'de': 'alemão', 'it': 'italiano', 'nl': 'holandês', 'pl': 'polonês',
         'ru': 'russo', 'ja': 'japonês', 'zh': 'chinês', 'ko': 'coreano', 'ar': 'árabe', 'tr': 'turco', 'hi': 'hindi'}
SISTEMA = """Você traduz uma VSL (vídeo de vendas) do {origem} para o português do Brasil, linha por linha, para um copywriter ler e analisar.
Regras:
- Tradução fiel: cada linha traduz só aquela linha. Não junte, não separe, não resuma, não acrescente e não suavize nada (promessas, números e afirmações de saúde ficam com a mesma força).
- Tom falado, natural, de VSL brasileira.
- Mantenha as reticências "…" exatamente onde estão (no começo da linha, "… ", e no fim), as aspas e o negrito (**assim**).
- Linhas de marcação de quem fala, como **\\[Speaker 4\\] 一 Dr. Ania Jastreboff:**, ficam iguais; traduza só o papel quando for um papel (Narrator → Narrador, Interviewer → Entrevistadora). As marcas que já estão em português ficam como estão.
- Nomes próprios, marcas, produtos, programas e substâncias não se traduzem (Soda Slim, Ozempic, Mounjaro, Today Show, Yale, berberine → berberina, baking soda → bicarbonato de sódio). Pounds → libras; o resto das medidas e do dinheiro fica como foi dito ($49, 60 days → 60 dias).
Responda só com JSON: {{"L1": "...", "L2": "...", ...}}, com exatamente as mesmas chaves que recebeu."""


def modelo():
    return os.getenv('MOTOR_MODELO_TRADUCAO', '').strip() or MODELO_PADRAO


def sistema(origem):
    return SISTEMA.format(origem=NOMES.get(origem, 'idioma original'))


def traduzir(ctx, texto, origem='en', progresso=lambda texto: None, por=90):
    """Devolve o texto traduzido, com as mesmas linhas (as vazias ficam no lugar)."""
    linhas = texto.split('\n')
    idx = [i for i, l in enumerate(linhas) if l.strip()]          # só as linhas com texto; as vazias ficam no lugar
    pedacos = [idx[i:i + por] for i in range(0, len(idx), por)]
    sis, mod = sistema(origem), modelo()
    feitos, lock = [0], threading.Lock()
    progresso(f'Traduzindo para o português: 0 de {len(pedacos)} pedaços prontos')

    def traduzir_pedaco(n_ped):
        n, ped = n_ped
        user = '\n'.join(f'L{j + 1}: {linhas[i]}' for j, i in enumerate(ped))
        erro = None
        for tent in range(3):
            corpo = {'model': mod, 'messages': [{'role': 'system', 'content': sis}, {'role': 'user', 'content': user}],
                     'response_format': {'type': 'json_object'}, 'reasoning': {'effort': 'low'}, 'provider': {'sort': 'throughput'},
                     'usage': {'include': True}}
            try:
                d = ctx.chamar('chat', corpo, f'traducao pedaco {n:02d} t{tent}', tentativas=1, estimativa=estimar_chat(corpo))
            except Parar:
                raise
            except FalhaDeChamada as e:
                erro = e
                chamadas.dormir(2 + tent)
                continue
            try:
                out = json.loads(re.search(r'\{.*\}', d['choices'][0]['message']['content'], re.S).group(0))
            except Exception as e:
                erro = e
                continue
            if isinstance(out, dict) and all(isinstance(out.get(f'L{j + 1}'), str) for j in range(len(ped))):
                with lock:
                    feitos[0] += 1
                    k = feitos[0]
                progresso(f'Traduzindo para o português: {k} de {len(pedacos)} pedaços prontos')
                # uma quebra de linha dentro da tradução mudaria a contagem de linhas: vira espaço
                return n, {i: ' '.join(out[f'L{j + 1}'].split('\n')) for j, i in enumerate(ped)}
        raise FalhaDeChamada(f'traducao pedaco {n}', erro or 'o pedaço não voltou completo depois de 3 tentativas')

    with cf.ThreadPoolExecutor(6) as ex:
        res = dict(ex.map(traduzir_pedaco, enumerate(pedacos)))
    saida = list(linhas)
    for _, mapa in res.items():
        for i, t in mapa.items():
            saida[i] = t
    final = '\n'.join(saida)
    if len(final.split('\n')) != len(linhas):  # confere o número de linhas
        raise FalhaDeChamada('traducao', 'a tradução não ficou com as mesmas linhas da organizada')
    return final
