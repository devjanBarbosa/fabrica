# Modelos das fichas

A ficha da VSL em Markdown é a fonte (decisão do Derick, 08/10/2026). Cada seção segue um modelo desta pasta, e o leitor (`system/tools/ficha_para_objetos.py`) transforma a ficha e os arquivos da transcrição em objetos YAML, ligados à ontologia, às frases e às entidades.

## Os modelos

| Seção da ficha | Modelo | O que vira |
| --- | --- | --- |
| 1.1 Big Idea | [01.1-big-idea.md](01.1-big-idea.md) | big idea, entidades (cultura), crenças, loop principal, headline |
| 1.2 Leads; 2.2 a 2.6; 3.3; 4.1 | [secoes-de-link.md](secoes-de-link.md) | os blocos da transcrição |
| 2.1 Storyline | [02.1-storyline.md](02.1-storyline.md) | personagens e pontos da história |
| 3.1 Mecanismo | [03.1-mecanismo.md](03.1-mecanismo.md) | pontos de contato, os três mecanismos, nome chiclete, lógica causal |
| 3.2 Conclusão Inevitável | [conclusao-inevitavel.md](conclusao-inevitavel.md) | desejo primário, premissas, conclusão |
| 3.3 Tese (arquivos 03.1 a 03.4) | [03.3-tese-de-marketing.md](03.3-tese-de-marketing.md) | argumentos, afirmações, provas |
| 4.2 Big Offer | [04.2-big-offer.md](04.2-big-offer.md) | produto, componentes, ativos, USP, oferta, opções de compra |
| 5.1 Close | [05.1-close.md](05.1-close.md) | bônus, presente surpresa, garantia, escassez, urgência, future pacing, CTAs |
| 06 Pontos em Aberto | [06-pontos-em-aberto.md](06-pontos-em-aberto.md) | inconsistências e lacunas |
| Arquivos da transcrição | [transcricao-blocos.md](transcricao-blocos.md) | blocos, fases e construções (as frases) |

O mapa completo, campo a campo, está em [00-mapa-da-ficha.md](00-mapa-da-ficha.md).

## Regras que valem para todas as seções

1. **O rótulo é o campo.** O texto antes dos dois-pontos (em negrito ou não) é o que o leitor procura. Trocar o rótulo faz o campo sumir do objeto.
2. **O valor vem no mesmo item ou nos itens de baixo.** `- **Tipo:** incondicional.` e `- **Tipo:**` com `- incondicional.` embaixo dão o mesmo resultado.
3. **Citação da copy entre aspas.** O que está entre aspas é tratado como texto da copy (o leitor usa para achar a frase na transcrição).
4. **"A copy não diz", "não tem" ou "não existe" num campo obrigatório** vira um ponto em aberto do tipo lacuna, e não um valor.
5. **"Fase interpretada"** é a interpretação de quem analisou, e vai junto da lacuna.
6. **"Na fórmula (montada a partir da copy)"** marca o objeto como interpretação (`provenance: interpretacao`).
7. **Nome chiclete** só no campo Nome da 3.1. Em nenhum outro campo ele substitui o mecanismo.

## Como gerar os objetos

```bash
~/.derick-ai/venv/bin/python3 system/tools/ficha_para_objetos.py markets/weight-loss/niches/weight-loss-for-women/lipogummies
```

A saída fica em `<pasta da VSL>/objetos/`: um YAML por parte da ficha, um por arquivo da transcrição (em `construcoes/`) e o `00-relatorio.md`, com o que os conceitos pedem e a ficha não tem.

## A gramática fechada (etapa 5, 10/10/2026)

`gramatica.yaml` lista os rótulos que cada seção da `02-ficha-da-vsl.md` pode usar: os do modelo da seção e os usados em 3 ou mais das 19 fichas aprovadas como gabarito. É gerada por `system/tools/precisao/gramatica.py --gravar` (rode de novo quando um modelo mudar).
- Rótulo **em negrito** fora da gramática: o leitor das fichas avisa no `objetos/00-relatorio.md` (ou o modelo não cobre o caso, e o Derick decide se ele entra, ou a ficha saiu da forma).
- Rótulo **sem negrito** fora da gramática: é lido como texto comum (uma frase com dois-pontos).
- Nada da ficha se perde: cada objeto guarda as linhas exatas do item de onde nasceu (`texto_da_ficha`); o que não virou campo fica pelo rótulo da ficha (`rotulos_da_ficha`); e a linha que não está debaixo de nenhum objeto fica com o objeto dono da seção (`notas_da_ficha`). A prova: `system/tools/precisao/linhas_sem_destino.py --literal` (cada linha da ficha está guardada, igual, em algum objeto).
