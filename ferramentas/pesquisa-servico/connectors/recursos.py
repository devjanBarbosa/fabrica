"""Os recursos liga-desliga do DerickAI (connectors/recursos.py, 1.0.50 a 2.0.0), no serviço de pesquisa.

No DerickAI, cada recurso vinha ligado ou desligado por membro, do servidor de acesso. No ScaleBrain, a cópia do método nas máquinas
estava com todos ligados (runtime/recursos-cache.json, conferido em 30/11/2026), e a análise da migração pede ligar de vez os que as
skills usam e tirar o liga-desliga. Aqui todos ficam ligados; a lista é a mesma da origem, para o código copiado continuar igual.
"""

NOMES = ('dissecacao_nova', 'briefing_novo', 'transcricao_paralela', 'salvamento_por_partes',
         'ferramentas_por_skill', 'sessao_compacta', 'subagentes', 'skills_alinhadas', 'mineracao_lote',
         'compactacao_no_fim', 'quiz_em_lote', 'salvamento_enxuto', 'leitura_em_lote',
         'sinais_em_lote',
         'raciocinio_por_etapa', 'motor_aberto', 'respostas_curtas',
         'ficha_sem_apendice', 'conferencias_da_dissecacao', 'recibos_agregados',
         'pesquisa_nova')


def ligado(nome):
    return nome in NOMES


def algum(*nomes):
    return any(ligado(n) for n in nomes)
