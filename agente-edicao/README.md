# Agente de edição de anúncios · v1 (anúncios gerados por IA)

Transforma um roteiro de anúncio em vídeo vertical pronto: voz off de IA, cenas geradas e animadas por IA, legenda palavra por palavra, textos de cena, trilha e efeitos. Para rodar, peça ao Claude neste projeto, por exemplo: *"roda o agente de anúncio IA no roteiro X"*. A skill fica em [.claude/skills/anuncio-ia/SKILL.md](../../.claude/skills/anuncio-ia/SKILL.md).

**Anúncios gravados por um expert usam outro workflow, que ainda não foi construído.**

## O que tem aqui

| Arquivo | Para que serve |
|---|---|
| [regras-aprendidas.md](regras-aprendidas.md) | Ferramentas, custos e armadilhas já conhecidas. O agente lê antes de começar |
| [padroes/miniatura-de-brinquedo.md](padroes/miniatura-de-brinquedo.md) | Padrão de edição do formato LEGO/diorama (ritmo, legenda, áudio) |
| `scripts/medir_referencia.py` | Mede o ritmo de um anúncio de referência |
| `scripts/transcrever.py` | Tempo de cada palavra da narração (Whisper v3 Turbo, OpenRouter) |
| `scripts/conferir_narracao.py` | Compara a narração com o roteiro |
| `scripts/encurtar_pausas.py` | Encurta as pausas da voz e recalcula os tempos |
| `scripts/lista_de_planos.py` | Calcula os tempos dos planos e confere o ritmo |
| `scripts/baixar.py` | Baixa os resultados do Higgsfield com nova tentativa (internet instável) |
| `scripts/prancha.py` | Monta a prancha HTML de aprovação dos planos |
| `scripts/quadros.py` | Tira quadros de cada vídeo para revisão |
| `scripts/sons_basicos.py` | Cria o pop e o clique e nivela os efeitos |
| `scripts/editar.py` | Monta o vídeo final (planos, legenda, textos, áudio) |
| `fontes/`, `.venv/` | Montserrat e o Python com Pillow usados na edição |
| `scripts/legado/` | Cliente do KieAI, que não foi usado (a voz deu erro no serviço deles) |

## Primeiro anúncio feito

[ed-diabetico-video-lego-01](../batch-1/criativos/ed-diabetico-video-lego-01/), com versão final em `final/ed-diabetico-video-lego-01-v4.mp4`. Use-o como exemplo de `planos.json` e `edicao.json`.
