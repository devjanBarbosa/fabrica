---
name: conteudo-organico
description: Protocolo de captura e dissecação de conteúdo orgânico viralizado (TikTok/YouTube/Instagram) para o repertório do nicho — critério de viral relativo, cortes por janela de tempo, filtro de congruência, os 6 elementos do orgânico e os top comentários. Use quando o usuário pedir para minerar/capturar/anexar conteúdo orgânico de um nicho.
modo: ambos
---

# Conteúdo orgânico — captura e dissecação

O orgânico é uma das duas origens do repertório (a outra é o pago). O que viraliza no
orgânico do nicho é formato, hook e trend topic validados pela audiência — replicáveis
em anúncios, micro-leads e leads (R2/R4/R5 da skill `repertorio`), porque ambos têm a
mesma função: vender conteúdo. `[CANÔNICO — Derick, 05/08/2026]`

## Critério de viral (CANÔNICO)

**Viral é RELATIVO: visualizações × relevância da conta × tempo.**
- 10 milhões de views numa conta de 1 milhão de seguidores **não** é necessariamente viral.
- 10 mil views numa conta de mil seguidores **é**.
- Vídeo recente (7/15/30 dias) ainda está viralizando — o número de hoje não é o final.

## Mineração do TikTok — `minerar_tiktok` (CANÔNICO)

Para o TikTok, use a ferramenta `minerar_tiktok` (Passo #1, item 8 do Documento Mestre).
Ela busca por keywords via Apify e **já aplica o critério de relevância** abaixo, devolvendo
só os vídeos que passam. O trabalho é derivar boas keywords do que a multidão procura.

1. **Derive keywords** dos termos que a multidão busca. Ex.: "pochete na barriga" →
   `como eliminar pochete`, `perder pochete`, `perder pochete na barriga`; "afinar cintura" →
   `como afinar a cintura`, `como eliminar gordura da cintura`. Passe uma lista em `keywords`.
2. **Rode `minerar_tiktok`** (keywords, país, `por_keyword`). Ela devolve @autor, curtidas,
   plays, seguidores, idade, legenda, hashtags e URL de cada vídeo relevante.

**Critério de relevância `[CANÔNICO — Derick]` (viral é RELATIVO — curtidas × idade × conta):**

| Idade do vídeo | Relevante se |
|---|---|
| 180–365 dias | > 50 mil curtidas |
| 90–180 dias | > 30 mil curtidas |
| 30–90 dias | > 15 mil curtidas |
| 7–30 dias | > 5 mil curtidas **E** conta < 50 mil seguidores |
| 1–2 anos | > 100 mil curtidas |
| < 7 dias | ainda viralizando — entra com > 5 mil e é marcado |

A ferramenta já filtra por isso e informa quantos ficaram de fora. Não afrouxe o corte por
conta própria — é melhor extrair vídeo RELEVANTE do que encher o acervo de vídeo meia-bomba.

## Protocolo de captura (YouTube e demais plataformas)

1. **Buscar por keywords do nicho** no YouTube e nas demais plataformas onde a
   audiência valida conteúdo em volume (para o TikTok, use `minerar_tiktok` acima).
2. **Por período**, capturar 15 a 30 vídeos relevantes: semana · mês · ano · tempo todo.
3. **Cortes mínimos:** ≥100 mil views nas janelas semana/mês · ≥1 milhão nas janelas
   ano/tempo todo — sempre relativizados pela conta (critério acima).
4. **Filtro de congruência:** o vídeo precisa ser congruente com o nicho e com a função
   de vender conteúdo. Novela, gameplay de Minecraft e afins viralizam sem servir de
   evidência — fora. O importante é extrair vídeo RELEVANTE, não encher o acervo de
   vídeo meia-bomba.
5. Para cada vídeo capturado: baixar/transcrever quando houver link direto
   (`transcrever_video`), descrever o visual e **dissecar** (abaixo).
6. **Top 5 comentários dos top 5 vídeos** do período: copiar literalmente — é leitura
   obrigatória da audiência (o que ela repete, pergunta e celebra vira evidência).

## Dissecação do orgânico — os 6 elementos

| Elemento | O que registrar |
|---|---|
| **Trend topic** | a ideia em alta que o vídeo surfa (notícia, ingrediente, receita, pergunta paradoxal, inimigo em comum, causa de problema, solução dominante…). **Regra da variável `[CANÔNICO — Derick, 07/08/2026]`:** é o tópico de interesse DITO no gancho, registrado com AS PALAVRAS DITAS (nunca o rótulo/mecanismo nosso: "influenciadora anônima" como dito, jamais "UGC"); ≠ promessa (benefício explícito é outra variável — pode estar implícito no tópico); segue o nível de consciência (sintoma→inconsciente · problema→consciente do problema · solução/inviabilização→consciente da solução); pode NÃO existir no gancho → registrar "sem trend topic" + o que ocupa o lugar (promessa, transformação mostrada, ou FORMATO viral herdado do orgânico). Definição completa na skill `analise-de-anuncios`. |
| **Copy hook** | a frase de abertura que segura — literal |
| **Visual hook** | o que aparece na tela nos primeiros segundos |
| **Formato** | o formato do vídeo (com repertório de mercado, não rótulo genérico) |
| **Speaker** | quem fala: perfil, idade aparente, papel (expert, UGC, avatar…) |
| **Estrutura** | como o vídeo se organiza do gancho ao fim |

### Campos do BANCO DE VENCEDORES `[CANÔNICO — Derick, 07/08/2026]`

O repertório É o banco de vencedores do processo de ganchos (skill
`fascinations-ganchos-headlines`, asset `processo-ganchos.md`). Além dos 6 elementos,
registrar por peça — quando a fala literal existir:

| Campo | O que registrar |
|---|---|
| **Estrutura extraída** | o ESQUELETO do gancho falado, com slots — ex.: `"Veja como [tarefa grande] em apenas [tempo curto]"` (só de fala LIDA; sem fala → declarar lacuna, nunca inferir da legenda) |
| **Palavras de força** | expressões curtas que intensificam dor/desejo/consequência, literais |
| **Texto na tela** | o gancho textual exato e sua disposição |
| **Pergunta despertada** | a curiosidade única que o gancho cria |
| **Zona de retenção** | o que acontece nos 5–10s seguintes (como confirma o contrato do gancho) |
| **Vencedor próprio** | flag: peça NOSSA acima da média (entra por conversa, com a performance relatada pelo usuário) — vencedor próprio valida estrutura SOZINHO; alheio segue a régua 3–5x |

## Gravação

`anexar_organico` com: título, plataforma, url, conta, seguidores, views, data de
publicação, nicho, país — mais transcrição (só de fonte literal), visual, a dissecação
dos 6 elementos e os top comentários. O item cai em
País → Nicho → **Conteúdo Orgânico** → Ano → Mês, e passa a alimentar
`consultar_repertorio` na janela de tempo correspondente.

Reanexar preserva transcrição e dissecação já gravadas — nunca refaça por refazer.

## Regras que não podem ser violadas

- Transcrição NUNCA reconstruída de memória — só `transcrever_video` ou texto colado
  pelo usuário.
- Views e seguidores são os observados na captura — não estimar.
- Vídeo fora do corte ou incongruente não entra, mesmo que "pareça bom".
- Um viral é uma observação, não uma regra: a validação continua exigindo repetição
  (escada de validação do método).

## Checklist antes de entregar

- [ ] Capturei pelos 4 períodos (semana · mês · ano · tempo todo)?
- [ ] Todos os capturados passam no corte relativizado pela conta?
- [ ] Filtro de congruência aplicado (nada de viral irrelevante)?
- [ ] Cada item tem os 6 elementos dissecados (ou a lacuna declarada)?
- [ ] Campos do banco de vencedores preenchidos quando há fala literal (estrutura extraída com slots, palavras de força, texto na tela, pergunta despertada, zona de retenção)?
- [ ] Top 5 comentários dos top 5 vídeos copiados literalmente?
- [ ] Itens gravados com `anexar_organico` e visíveis no ramo Conteúdo Orgânico?
