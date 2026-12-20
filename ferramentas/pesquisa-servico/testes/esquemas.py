"""O nome, a descrição e os parâmetros de cada ferramenta do serviço (Etapas A e B) como eram no DerickAI 2.0.1.

Lê o client/local_tools.py da origem sem rodá-lo (ele pede a licença ao abrir): tira de lá só a assinatura e a descrição de cada
ferramenta e registra num FastMCP vazio, o mesmo que gera o que o Claude Code recebe. O resultado fica em esquemas-origem.json,
para o teste comparar mesmo onde a pasta da origem não existe.

Gerar de novo (só quando a origem mudar):
  python testes/esquemas.py ~/Documents/DerickAI-Founders-Distribution-2.0.1-internacional/client/local_tools.py
"""
import ast
import copy
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
INSTANTANEO = AQUI / 'esquemas-origem.json'
ORIGEM_PADRAO = Path.home() / 'Documents' / 'DerickAI-Founders-Distribution-2.0.1-internacional' / 'client' / 'local_tools.py'

# As ferramentas que estão no serviço: as da Etapa A e as da Etapa B. As do navegador entram na Etapa C.
ETAPA_A = ('ler_resultado_ferramenta', 'agregar_recibos_pesquisa', 'buscar_web', 'consultar_google_trends', 'listar_tendencias_google',
           'buscar_anuncios_meta', 'inspecionar_funil', 'consultar_video_youtube', 'transcrever_youtube', 'buscar_noticias', 'medir_trafego',
           'coletar_anuncios_meta', 'planejar_buscas_vsl', 'consolidar_anuncios_pesquisa', 'inventariar_variantes_vsl', 'medir_duracao_playlist',
           'planejar_identificacao_trends', 'detectar_picos_trends', 'pesquisar_reclamacoes', 'classificar_campanha_pesquisa',
           'contar_reclamacoes_pesquisa')


ETAPA_B = (
    # de base (antes, do programa do DerickAI na máquina)
    'listar_skills', 'carregar_skill_v2', 'consultar_metodo', 'ler_arquivo', 'listar_arquivos', 'salvar_artefato',
    'salvar_resultado_estruturado', 'editar_artefato', 'atualizar_tarefa', 'salvar_memoria', 'buscar_artefatos', 'visualizar_imagem',
    'visualizar_paginas_pdf',
    # a VSL e o vídeo
    'preparar_vsl', 'transcrever_video', 'consultar_base_transcricao', 'revisar_transcricao', 'corrigir_transcricao',
    'finalizar_ficha_transcricao_vsl', 'finalizar_dissecacao_vsl', 'ver_quadros_video', 'baixar_video', 'consultar_hospedagem_video',
    'iniciar_analise_audiovisual', 'consultar_analise_audiovisual', 'conferir_congruencia_vsl',
    # lote, escala e orgânico
    'coletar_anuncios_lote', 'medir_sinais_campanhas', 'ler_reclamacao_pesquisa', 'priorizar_consultas_pesquisa',
    'selecionar_videos_organicos', 'selecionar_comentarios_organicos', 'pesquisar_organico_youtube', 'coletar_comentarios_organicos',
    'coletar_comentarios_youtube', 'minerar_youtube', 'minerar_tiktok', 'minerar_instagram',
    # repertório
    'consultar_repertorio', 'ler_do_repertorio', 'ler_secao_repertorio', 'exportar_secao_repertorio', 'anexar_funil',
    'indexar_anuncios', 'publicar_funil_global', 'consultar_publicacao_global', 'consultar_sincronizacao_pessoal',
    'buscar_catalogo_anuncios', 'detalhar_item_catalogo', 'analisar_anuncio_repertorio',
    # outras
    'gerar_imagem', 'medir_escrita', 'vocabulario_do_nicho',
)
# A Etapa C (o navegador): verificar_visibilidade_vsl e as 6 do quiz.
ETAPA_C = ('verificar_visibilidade_vsl', 'abrir_pagina_pesquisa', 'percorrer_quiz_pesquisa', 'avancar_quiz_pesquisa',
           'atualizar_captura_pesquisa', 'ver_captura_pesquisa', 'fechar_pagina_pesquisa')
TODAS = ETAPA_A + ETAPA_B
# Do ScaleBrain (não do DerickAI; não estão no instantâneo da origem): o orgânico do nicho no Instagram (ferramentas_organico.py), os
# vídeos dos anúncios (ferramentas_anuncios.py) e, desde 04/12, a conferência "é VSL?" (ferramentas_conferencia.py).
SCALEBRAIN = ('buscar_perfis_instagram', 'ranquear_organico_instagram', 'inicio_do_video', 'videos_dos_anuncios', 'conferir_paginas_vsl')


def _sem_corpo(n):
    n = copy.deepcopy(n)
    doc = n.body[0] if n.body and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], 'value', None), ast.Constant) else None
    n.body = ([doc] if doc else []) + [ast.Pass()]
    n.decorator_list = []
    return n


def _e_ferramenta(n):
    """@mcp.tool() ou @recurso.tool('<recurso>', …) (todos os recursos ligados, como nas máquinas do ScaleBrain)."""
    return any(isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute) and d.func.attr == 'tool'
               and getattr(d.func.value, 'id', '') in ('mcp', 'recurso') for d in n.decorator_list)


_USADAS_NAS_TROCAS = ('salvar_resultado_estruturado_por_partes', 'finalizar_ficha_transcricao_vsl_por_partes', 'consultar_metodo_em_lote',
                      'salvar_artefato_enxuto')


def esquemas_da_origem(caminho, nomes=TODAS):
    from mcp.server.fastmcp import FastMCP
    arvore = ast.parse(Path(caminho).read_text(encoding='utf-8'))
    defs = {n.name: n for n in arvore.body if isinstance(n, ast.FunctionDef)}
    faltam = [n for n in nomes if n not in defs or not _e_ferramenta(defs[n])]
    if faltam:
        raise ValueError(f'Ferramentas que não estão na origem: {faltam}')
    mcp = FastMCP('origem')
    import time
    ns = {'time': time}
    # Todas as funções do arquivo, sem o corpo (só a assinatura e a descrição): as trocas do fim usam algumas que não são ferramenta.
    for n in defs.values():
        if not _e_ferramenta(n) and n.name not in _USADAS_NAS_TROCAS:
            continue
        exec(compile(ast.fix_missing_locations(ast.Module(body=[_sem_corpo(n)], type_ignores=[])), str(caminho), 'exec'), ns)
    for nome in nomes:
        mcp.tool()(ns[nome])
    # Descrições montadas no código (finalizar_ficha_transcricao_vsl_por_partes.__doc__ = …).
    for no in arvore.body:
        if isinstance(no, ast.Assign) and len(no.targets) == 1 and isinstance(no.targets[0], ast.Attribute) and no.targets[0].attr == '__doc__':
            exec(compile(ast.fix_missing_locations(ast.Module(body=[no], type_ignores=[])), str(caminho), 'exec'), ns)
    # No fim da origem, _trocar_ferramenta(nome, fn[, descricao]) troca a função ou a descrição quando um recurso está ligado. Nas
    # máquinas do ScaleBrain estavam todos ligados: o que o Claude Code recebe é a versão trocada. Roda o trecho das trocas como está,
    # com os recursos ligados e só para as ferramentas desta lista.
    inicio = next(i for i, n in enumerate(arvore.body) if isinstance(n, ast.FunctionDef) and n.name == '_trocar_ferramenta')
    fim = next(i for i, n in enumerate(arvore.body) if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'BASICAS')

    def _trocar_ferramenta(nome, fn, descricao=None):
        if nome in nomes:
            mcp.remove_tool(nome); mcp.tool(name=nome, description=descricao)(fn)
    trecho = arvore.body[inicio + 1:fim]
    ambiente = {**ns, 'mcp': mcp, '_trocar_ferramenta': _trocar_ferramenta, 'recurso_ligado': lambda *a: True, 'algum_recurso': lambda *a: True}
    for n in trecho:
        if isinstance(n, ast.FunctionDef):
            n = _sem_corpo(n)
        exec(compile(ast.fix_missing_locations(ast.Module(body=[n], type_ignores=[])), str(caminho), 'exec'), ambiente)
    return {t.name: {'descricao': t.description, 'parametros': t.parameters} for t in mcp._tool_manager.list_tools()}


if __name__ == '__main__':
    origem = Path(sys.argv[1]) if len(sys.argv) > 1 else ORIGEM_PADRAO
    INSTANTANEO.write_text(json.dumps(esquemas_da_origem(origem), ensure_ascii=False, indent=1, sort_keys=True) + '\n', encoding='utf-8')
    print(f'{INSTANTANEO.name}: {len(TODAS)} ferramentas, de {origem}')
