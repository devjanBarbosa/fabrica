# Molde: a ficha-briefing (a ficha da VSL que ainda vai ser escrita)

Peça do método (DerickAI 1.0.50, 14/10/2026). A skill `briefing-vsl` 2.0.0 entrega o briefing nesta forma; a `escrita-vsl` 2.0.0
lê o briefing nesta forma. Esta peça traz as regras gerais; a forma de cada seção está numa peça própria (`app/briefing/secao-…`),
pedida só na operação que a preenche.

## Para que serve

O briefing é a **ficha da VSL que ainda vai ser escrita**. Ele tem as mesmas seções e os mesmos rótulos da ficha de extração das VSLs
do repertório (as peças `modelos/…`), preenchidos como **decisões**: o que a copy nova vai ter. Cada decisão diz de onde veio
(**Fonte**), e cada seção de bloco termina numa **Diretriz de escrita** (peça `app/briefing/diretriz-de-escrita`), que diz à escrita
como o bloco funciona.

Por ter a forma da ficha de extração, a escrita lê, para cada bloco, a seção certa; e a VSL escrita pode ser dissecada e comparada,
seção por seção, com o briefing que a pediu.

**O caminho até o briefing não muda:** as mesmas perguntas e a mesma ordem de decisão (tese primeiro; lead, anúncios e micro-lead por
último). A ficha segue a ordem em que a pessoa assiste; o briefing é preenchido na ordem da decisão.

## As regras que valem para todas as seções

1. **O rótulo é o campo.** Onde a seção tem modelo (`modelos/…`), use os rótulos dele, sem trocar nem traduzir. Os rótulos que só
   existem no briefing estão nas peças de seção, marcados *(só no briefing)*.
2. **Cada campo é uma decisão.** Escreva o que a copy nova vai ter, e não o que uma VSL tem. A decisão é direção, e não copy final:
   entre aspas, só o trecho de uma fonte (o `Modelo:`) ou uma frase que o usuário aprovou.
3. **Toda decisão tem Fonte.** Embaixo de cada decisão (ou do grupo, quando todas vêm do mesmo lugar), `- Fonte: tipo · nome (id) ·
   onde`. Uma linha por fonte: combinar fontes é o normal, porque é assim que uma VSL nova nasce (o formato de uma, o mecanismo de
   outra, a pergunta paradoxal de uma terceira).

   | Tipo | Quando | Exemplo |
   | --- | --- | --- |
   | `repertório` | uma VSL ou um anúncio do repertório do DerickAI | `Fonte: repertório · [nome da VSL] (g-…) · 1.2 Lead 1, fases 1 a 3` |
   | `pesquisa` | uma VSL, um anúncio ou um post que o usuário pesquisou | `Fonte: pesquisa · [nome da VSL] (p-…) · 3.3, A4` |
   | `etapa` | uma decisão aprovada numa etapa anterior (avatar, mecanismo, conceito, nome chiclete) | `Fonte: etapa · mecanismo, proposta P3 ([documento])` |
   | `usuário` | decisão explícita do usuário nesta campanha | `Fonte: usuário · [a conversa ou o documento]` |
   | `criação` | decisão nova, sem fonte | `Fonte: criação · [por quê]`; se muda a estratégia, vira Pendência até o usuário aprovar |

   Fatos, estudos e números levam também a marca `[F#]`, com a referência no `Anexo — fontes`.
4. **O trecho modelado:** `- Modelo: "[o trecho da fonte, literal]"`, antes da Fonte. É o que a escrita vai abrir e adaptar.
5. **O que não entra e o que falta:** `Não se aplica: [motivo]` (decidido que não vai existir) e `Pendência: [o que falta decidir]`
   (falta dado ou a escolha do usuário); toda pendência vai também para a `06`. Nenhum campo some em silêncio.
6. **O nome chiclete** só aparece no Nome da 3.1 e no Loop Principal da 1.1. Nas outras decisões, o mecanismo vai pelo núcleo; na
   Conclusão Inevitável, nunca.
7. **Briefing por bloco:** cada operação preenche só as seções dela (tabela abaixo) e diz no cabeçalho quais preencheu. O
   consolidado é a ficha inteira, montada das seções aprovadas, sem decisão nova.
8. **Linguagem humana**, como na ficha: frases simples, crenças e promessas como a copy vai afirmar, sem suavizar e sem compliance.

## Do "observado" (a ficha de extração) ao "decidido" (a ficha-briefing)

| Na ficha de extração | Na ficha-briefing |
| --- | --- |
| `Transcrição: "…"` (a frase que está na copy) | `Direção:` o que a copy nova vai dizer; `Modelo: "…"` (o trecho da fonte, quando há); `Fonte:` |
| `Afirmação #N: "a frase literal"` | `Afirmação #N:` a direção do que a copy vai afirmar (sem aspas, quando não é frase aprovada) |
| `Justificativa:` o tipo e o trecho da copy | `Justificativa:` o tipo e o material que existe (`[F#]`), ou `Pendência: buscar …` |
| "a copy não diz", lacuna, `Fase interpretada` | `Não se aplica: …` ou `Pendência: …` |
| `Na fórmula (montada a partir da copy)` | `Na fórmula:` (é decisão, e não interpretação) |
| `Estrutura` → o link para o arquivo da transcrição | `Estrutura:` a família e as fases do bloco-fonte (quando o repertório tem), e a `##### Diretriz de escrita` |
| Story Points: o que a VSL conta | Story Points: o que a VSL nova vai contar |
| `Percepção da Oferta`, `Efeito na Oferta` (a avaliação) | os mesmos rótulos, como meta |
| `# 06 - Pontos em Aberto`: as inconsistências da copy | `# 06 - Pontos em Aberto`: as pendências de decisão e o que a conferência de congruência achou |
| `# 07 - Linhagem`: de onde veio cada elemento | `# 07 - Linhagem`: a recombinação planejada (de onde vem cada elemento) |

## Que operação preenche cada seção (e onde está a forma)

| Operação (na ordem de decisão) | Seções | A forma (peça) | Os rótulos do modelo |
| --- | --- | --- | --- |
| 1. Tese | 3.1, 3.2 e 3.3 | `app/briefing/secao-03` | `modelos/03.1-mecanismo`, `modelos/conclusao-inevitavel`, `modelos/03.3-tese-de-marketing` |
| 2. Storyline | 2.1 a 2.6 | `app/briefing/secao-02` | `modelos/02.1-storyline` (2.1) |
| 3. Product Snapshot (só quando o produto não está definido) | 4.2, `##### Produto` | `app/briefing/secao-04` | `modelos/04.2-big-offer` |
| 4. Product Build-up | 4.1 | `app/briefing/secao-04` | — |
| 5. Big Offer | 4.2 | `app/briefing/secao-04` | `modelos/04.2-big-offer` |
| 6. Close | 5.1, e a 5.2 quando a VSL vai ter Q&A | `app/briefing/secao-05` | `modelos/05.1-close`, `modelos/05.2-qa` |
| 7. Lead | 1.1 e 1.2 (Lead N) | `app/briefing/secao-01` | `modelos/01.1-big-idea` (1.1) |
| 8. Anúncios | 1.2 (Anúncio N) | `app/briefing/secao-01` | — |
| 9. Micro-lead | 1.2 (Micro-lead) | `app/briefing/secao-01` | — |
| 10. Consolidado | a ficha inteira, a 06 e a 07 | `app/briefing/secao-06-07` | `modelos/06-pontos-em-aberto`, `modelos/07-linhagem` |

Cada peça de seção traz o que a operação decide, a forma e as checagens antes de entregar. O exemplo da operação Tese inteira está em
`app/briefing/exemplo-tese`.

## O cabeçalho

```
---
campanha: [nome]
operacao: [tese | storyline | product-snapshot | pbu | big-offer | close | lead | anuncios | microlead | consolidado]
secoes_preenchidas: [3.1, 3.2, 3.3]
entradas: [os documentos usados: pesquisa, avatar, mecanismo (a proposta escolhida), conceito, nome chiclete, fichas do repertório]
status: [rascunho | aguardando o usuário | aprovado]
versao: [v1]
data: [AAAA-MM-DD]
---
```
