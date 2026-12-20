"""O nome, a descrição e os parâmetros das ferramentas do navegador (Etapa C) como eram no DerickAI 2.0.1.

Mesmo método do esquemas.py (lê a origem sem rodá-la, inclusive a troca de descrição do fim do arquivo: a do avancar_quiz_pesquisa,
com o quiz_em_lote ligado). O resultado fica em esquemas-origem-navegador.json.

Gerar de novo (só quando a origem mudar):
  python testes/esquemas_navegador.py ~/Documents/DerickAI-Founders-Distribution-2.0.1-internacional/client/local_tools.py
"""
import json
import sys
from pathlib import Path

from esquemas import AQUI, ORIGEM_PADRAO, esquemas_da_origem

INSTANTANEO_NAVEGADOR = AQUI / 'esquemas-origem-navegador.json'
ETAPA_C = ('abrir_pagina_pesquisa', 'percorrer_quiz_pesquisa', 'avancar_quiz_pesquisa', 'atualizar_captura_pesquisa', 'ver_captura_pesquisa',
           'fechar_pagina_pesquisa', 'verificar_visibilidade_vsl')

if __name__ == '__main__':
    origem = Path(sys.argv[1]) if len(sys.argv) > 1 else ORIGEM_PADRAO
    INSTANTANEO_NAVEGADOR.write_text(json.dumps(esquemas_da_origem(origem, ETAPA_C), ensure_ascii=False, indent=1, sort_keys=True) + '\n', encoding='utf-8')
    print(f'{INSTANTANEO_NAVEGADOR.name}: {len(ETAPA_C)} ferramentas, de {origem}')
