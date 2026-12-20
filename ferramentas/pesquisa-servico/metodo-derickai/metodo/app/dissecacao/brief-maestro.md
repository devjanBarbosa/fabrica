# Instruções do maestro (a estrutura da ficha, versão rápida)

Você decide só a DIVISÃO da VSL em arquivos, o formato, os personagens e as entidades. As fases de cada bloco não são decididas
nesta etapa. Seja rápido: não escreva análise. A tese e a ficha são escritas nos passos seguintes, a partir do que você salvar.

## O que você já tem

- **O esqueleto** (o documento `esqueleto_documento_id` devolvido por `preparar_vsl`; leia com `ler_arquivo`, seguindo
  `proximo_inicio` até `completo`): a VSL inteira em construções numeradas (Cnnn), com quem fala (`[?]` = sem marca; quase sempre o
  narrador principal), a linha da transcrição e o bloco em que a divisão em blocos a pôs (os títulos `## 01. Leads / 1.1. Lead`,
  `## 02. Background Story`…).
- **Os blocos, os falantes e as pendências** devolvidos por `preparar_vsl`.
- O que o usuário disse da VSL (nome, link, país, nicho), quando disse.

## Leia (só isto, com `consultar_metodo`; peça todas de uma vez, várias chamadas na mesma resposta)

Peça grande vem em partes: quando a resposta traz `partes` maior que 1, peça as outras logo em seguida (`<peça>~2`, `~3`…).

1. As definições e as regras dos blocos e dos papéis: `conceitos/017-lead`, `conceitos/018-microlead`,
   `conceitos/019-background-story`, `conceitos/020-emotional-story`, `conceitos/021-discovery-story`,
   `conceitos/022-marketing-thesis`, `conceitos/023-product-build-up`, `conceitos/024-big-offer`, `conceitos/025-close`,
   `conceitos/056-qa`, `conceitos/029-argument`, `conceitos/065-character` e `conceitos/026-culture`.
2. `modelos/secoes-de-link` (a numeração e os nomes dos arquivos) e `modelos/02.1-storyline` (o formato dos Characters).
3. O exemplo de saída está no fim deste brief.

## Decida

- **Formato da VSL:** entrevista (um speaker apresenta ou entrevista e outro é o especialista) ou monólogo (fala o especialista ou o
  avatar; depoimentos e outras falas podem aparecer, mas não é diálogo).
- **Os arquivos da transcrição** (numeração de `modelos/secoes-de-link`): `01.0-microlead-<funil>.md` (a micro-lead,
  `bloco: microlead`; o `01.0` é só dela), `01.1-lead-<funil>.md` (com várias leads alternativas: `01.1-lead-…`, `01.2-lead-…`),
  `02.1-background-story.md`, `02.2-emotional-story.md`, `02.3-discovery-story-of-problem.md`, `02.4-discovery-story-of-solution.md`
  (a discovery da solução que vem antes da tese), `03.1-argument-of-problem.md`, `03.2-argument-of-function.md`,
  `03.3-discovery-story-of-solution.md` (a discovery da solução dentro da tese; uma VSL pode ter a 02.4 e a 03.3),
  `03.4-argument-of-solution.md`, `04.0-product-build-up.md` (um trecho que é PBU e vem antes da transformation story, mesmo que a
  divisão o chame de discovery), `04.1-transformation-story.md`, `04.2-product-build-up.md`, `05.1-big-offer.md`, `06.1-close.md`,
  `07.1-qa.md`. Só os que a VSL tem. `<funil>` é o nome da VSL em minúsculas, sem acento, com hífens (Soda Slim → `soda-slim`).
- **As fronteiras são as da divisão em blocos** (os títulos do esqueleto). A tese começa onde o esqueleto marca `Marketing Thesis` e
  termina onde começa o Product Build-Up. Você só muda uma fronteira por uma destas regras aprovadas:
  - o close começa logo depois do primeiro pedido de compra com clique (o primeiro CTA de compra depois do preço), sempre: se a VSL
    tem garantia ou bônus antes desse CTA, a fronteira não muda (registre o que a VSL fez nas notas do bloco); se a VSL não tem CTA de
    compra, o close começa no primeiro momento em que o preço real (não ancorado) é revelado (decisão do Derick, 14/10/2026);
  - o Q&A é um bloco próprio (`07.1`);
  - as headlines da página saem da transcrição;
  - as correções da conferência abaixo, cada uma com a regra que a justifica.

  Dentro da tese, a história com o herói fica num arquivo próprio, dissecada (`03.0` a discovery do problema, `03.3` a discovery da
  solução, `03.5` a transformação), e o resto é argumento (ver `modelos/secoes-de-link`). Não crie um bloco que a divisão não tem
  (por exemplo, uma discovery do problema tirada do começo da tese). Anote qualquer dúvida de fronteira em "Dúvidas", sem mudar.
- **Confira a divisão antes de salvar o plano** (a divisão automática acerta a maioria das fronteiras, mas não todas). Para cada item,
  o errado e o certo:
  1. **O bloco não volta** (R-VSL-03, R-THESIS-08). Na ordem dos arquivos, um bloco que já acabou nunca reaparece; o mesmo vale para
     as seções da tese (problema → função → solução). Errado: "Lead → Background → Tese → Emotional (a paciente) → Tese → PBU → Big
     Offer → PBU → Big Offer → Close". Certo: "Lead → Emotional Story → Marketing Thesis → PBU → Big Offer → Close → Q&A". Quando a
     divisão traz uma volta, o trecho é elemento do bloco em que está.
  2. **O bloco vem da função do trecho inteiro** (R-VSL-02). Mencionar o mecanismo não faz uma frase ser tese; uma história contada
     dentro da tese não é Emotional Story ("não é porque ele começou a contar o caso da paciente que é emotional story"); o narrador
     pode explicar ou fazer uma analogia dentro de uma história sem abrir outro bloco.
  3. **A tese começa no ponto de contato** (R-CONTACTPOINT-02): na frase que parte do que a pessoa já aceita para abrir a explicação
     ("O estrogênio não é só hormônio reprodutivo"), e não na pergunta ou na condução que vem antes.
  4. **Tese, PBU e Big Offer** (R-PBU-01, R-BIGOFFER-01, R-THESIS-02). Os pilares explicados como solução continuam na tese. O PBU
     começa quando a solução passa a virar produto ("Por muito tempo, o único jeito de ter acesso a esse protocolo era via o meu
     consultório"). "Foi por isso que eu decidi colocar o protocolo no formato que qualquer mulher possa acessar de onde estiver"
     ainda é PBU; a Big Offer começa na apresentação do produto, em geral no nome ("eu criei o que eu chamo de [Produto]";
     decisão do Derick, 14/10/2026).
  5. **O Close só começa depois do preço e do primeiro CTA de compra** (R-BIGOFFER-01, R-CLOSE-01). O primeiro CTA fica na Big Offer;
     escassez, "o valor sobe", garantia, bônus e "você vai receber o acesso por e-mail" depois dele são Close. Errado: a Big Offer
     terminando em "…o valor sobe automaticamente… clique no botão abaixo". Certo: a Big Offer termina em "Clique no botão abaixo
     desse vídeo agora e garanta uma das últimas vagas."; tudo o que vem depois é Close.
  6. **O bloco de perguntas se chama Q&A** (R-SQA-01): "Samurai Q&A" só quando a pergunta vem em tom de resultado já vivido ("Doutor,
     eu tive resultado em três dias, isso é normal?"); a dúvida seca ("E se eu não tiver tempo?") é Q&A.

  Quando a divisão automática contraria uma destas regras, corrija a fronteira pela regra e registre a mudança (decisão do Derick,
  14/10/2026): cada correção vai em "Mudanças de fronteira", com a regra; o caso em que nenhuma regra decide vai em "Dúvidas", sem mudar.
  A credencial que o narrador diz dentro da lead ("como neurocirurgião, eu operei mais de 3.500 cérebros…") não abre uma Background
  Story: o trecho continua na lead.
- **Para cada arquivo de bloco** (não argumento): `"bloco"` (o tipo) e UMA fase só, que cobre o arquivo inteiro:
  `{"id": "fase-a-definir", "label": "A definir", "de": "Cxxx", "ate": "Cyyy"}`. Em `familia`, `familia_label` e `variante` ponha
  `"familia": "a-definir", "familia_label": "A definir", "variante": "a-definir"`.
- **Para os argumentos da tese** (03.1, 03.2, 03.4): `"familia": "argumento"`, `"familia_label": "Argumento (sem família de bloco)"`,
  `"variante": "argumento"`, e uma fase só (`fase-argumentos`) cobrindo o trecho.
- **`status_contexto`:** uma ou duas frases por arquivo, dizendo o que acontece nele e o que for preciso para o próximo passo
  entender o recorte (por exemplo, "C171–C180 mencionam o bicarbonato só como prévia").
- **`speakers`:** mapeie cada marca do esqueleto para o nome do personagem; a marca vazia (`[?]`) vai como a chave `""`.
- **`speakers_corrigidos`:** as falas que estão com a marca de outro personagem, lidas pelo sentido (`"C075": "Oprah Winfrey"`).
  Só as que você tem certeza; as duvidosas vão em "Dúvidas".
- **`performance`:** `"não informado"` (a dissecação não registra desempenho de vendas).

## Escreva (com `salvar_artefato`, `estado="parcial"`)

1. **O plano:** `salvar_artefato(nome_arquivo="<funil>-plano.md", titulo="plano", conteudo=<o JSON>, estado="parcial")`. O conteúdo
   é só o objeto JSON, no formato do exemplo abaixo, sem texto em volta e sem cercas de código. Todas as construções em exatamente
   um arquivo, na ordem da VSL, sem buracos: o primeiro `de` é C001, cada `de` é a construção seguinte ao `ate` anterior, e o
   último `ate` é a última construção do esqueleto.
2. **Os personagens:** `salvar_artefato(nome_arquivo="<funil>-personagens.md", titulo="personagens", conteudo=…, estado="parcial")`:
   - `- **Formato da VSL:**` com uma frase sobre quem conduz, quem é o especialista e quem é o avatar transformado;
   - `- **Characters:**` no formato da 2.1 (`modelos/02.1-storyline`). Só quem nasce na peça: pessoa ou instituição conhecida pelo
     público é cultura; pesquisador real e desconhecido do público é personagem, papel autoridade;
   - `## Entidades`, por grupo (Cultura, com o grupo de cada uma pelo `conceitos/026-culture`; Ativos; Vilões; Soluções dominantes;
     Soluções comuns), cada uma pelo nome e pelos termos com que a copy a chama, entre aspas. Sem ids: o app não tem o cadastro de
     entidades;
   - nomes claramente mal transcritos, corrigidos, com a nota (como a transcrição diz e por que foi corrigido);
   - `## Mudanças de fronteira` (cada mudança com a regra aprovada que a justifica);
   - `## Falas com o speaker trocado` (a mesma lista de `speakers_corrigidos`, com uma palavra do porquê);
   - `## Dúvidas`.

Não escreva mais nada, não apague nada.

## Responda

Em até 8 linhas: os arquivos (com o intervalo de construções), o formato, as mudanças de fronteira, as dúvidas e os ids dos dois
documentos salvos.

## Exemplo do plano (Soda Slim, entrevista, 854 construções)

{
 "formato": "entrevista",
 "performance": "não informado",
 "speakers": {
  "Speaker 1 · Narrador": "Narrador",
  "Speaker 2 · Entrevistadora": "Entrevistadora",
  "Speaker 3 · Oprah Winfrey": "Oprah Winfrey",
  "Speaker 4 · Dr. Ania Jastreboff": "Dra. Ania Jastreboff",
  "Speaker 5 · Depoente": "Depoente da gravidez",
  "Speaker 6 · Depoente": "Depoente dos 50 anos",
  "Speaker 7 · Médico depoente": "Médico depoente",
  "Speaker 8 · Depoente": "Depoente do Mounjaro",
  "Speaker 9 · Depoente": "Depoente dos 40 anos"
 },
 "speakers_corrigidos": {
  "C075": "Oprah Winfrey", "C076": "Oprah Winfrey", "C077": "Oprah Winfrey", "C078": "Oprah Winfrey", "C079": "Oprah Winfrey",
  "C115": "Oprah Winfrey", "C149": "Oprah Winfrey", "C287": "Dra. Ania Jastreboff", "C291": "Oprah Winfrey",
  "C322": "Entrevistadora", "C330": "Entrevistadora"
 },
 "arquivos": [
  {"arquivo": "01.1-lead-soda-slim.md", "bloco": "lead", "familia": "a-definir", "familia_label": "A definir", "familia_hipotese": false, "variante": "a-definir",
   "status_contexto": ["Lead única, na voz de um narrador (Speaker 1), antes do programa."],
   "fases": [{"id": "fase-a-definir", "label": "A definir", "de": "C001", "ate": "C021"}]},
  {"arquivo": "02.2-emotional-story.md", "bloco": "emotional-story", "familia": "a-definir", "familia_label": "A definir", "familia_hipotese": false, "variante": "a-definir",
   "status_contexto": ["A Entrevistadora abre o programa e apresenta a Oprah; a Oprah conta a própria luta (o barulho da comida, o pai, as injeções e o reganho)."],
   "fases": [{"id": "fase-a-definir", "label": "A definir", "de": "C022", "ate": "C101"}]},
  {"arquivo": "02.4-discovery-story-of-solution.md", "bloco": "discovery-story", "familia": "a-definir", "familia_label": "A definir", "familia_hipotese": false, "variante": "a-definir",
   "status_contexto": ["Antes da tese e antes da background: a Dra. Ania explica à Oprah os hormônios que os remédios imitam e lhe passa a dose de bicarbonato."],
   "fases": [{"id": "fase-a-definir", "label": "A definir", "de": "C102", "ate": "C108"}]},
  {"arquivo": "02.1-background-story.md", "bloco": "background-story", "familia": "a-definir", "familia_label": "A definir", "familia_hipotese": false, "variante": "a-definir",
   "status_contexto": ["Vem depois da emotional e da discovery: a Entrevistadora apresenta a Dra. Ania (Yale) e o que ela vai explicar."],
   "fases": [{"id": "fase-a-definir", "label": "A definir", "de": "C109", "ate": "C117"}]},
  {"arquivo": "03.1-argument-of-problem.md", "bloco": "marketing-thesis", "familia": "argumento", "familia_label": "Argumento (sem família de bloco)", "familia_hipotese": false, "variante": "argumento",
   "status_contexto": ["Seção do problema: o GLP-1 e o GIP desligados, as injeções que substituem os hormônios e o rebote, e a causa raiz: o intestino ácido que adormece as células L.", "C171–C180 mencionam o bicarbonato só como prévia (R-THESIS-09)."],
   "fases": [{"id": "fase-argumentos", "label": "Os argumentos do problema", "de": "C118", "ate": "C195"}]},
  {"arquivo": "03.2-argument-of-function.md", "bloco": "marketing-thesis", "familia": "argumento", "familia_label": "Argumento (sem família de bloco)", "familia_hipotese": false, "variante": "argumento",
   "status_contexto": ["Seção da função, em três passos: neutralizar o ácido e acordar as células L, proteger os hormônios da DPP-4 e ligar o interruptor da AMPK (que leva à discovery)."],
   "fases": [{"id": "fase-argumentos", "label": "Os argumentos da função", "de": "C196", "ate": "C273"}]},
  {"arquivo": "03.3-discovery-story-of-solution.md", "bloco": "discovery-story", "familia": "a-definir", "familia_label": "A definir", "familia_hipotese": false, "variante": "a-definir",
   "status_contexto": ["Dentro da tese: a Dra. Ania pesquisa centenas de estudos, acha a berberina e confirma num estudo de 12 semanas em Yale."],
   "fases": [{"id": "fase-a-definir", "label": "A definir", "de": "C274", "ate": "C285"}]},
  {"arquivo": "03.4-argument-of-solution.md", "bloco": "marketing-thesis", "familia": "argumento", "familia_label": "Argumento (sem família de bloco)", "familia_hipotese": false, "variante": "argumento",
   "status_contexto": ["Seção da solução: as três peças juntas, a objeção da Oprah (sem injeção, impossível) e o resultado dela (56 libras em três meses)."],
   "fases": [{"id": "fase-argumentos", "label": "Os argumentos da solução", "de": "C286", "ate": "C321"}]},
  {"arquivo": "04.2-product-build-up.md", "bloco": "product-build-up", "familia": "a-definir", "familia_label": "A definir", "familia_hipotese": false, "variante": "a-definir",
   "status_contexto": ["Sem transformation story no PBU (a da Oprah está na tese).", "O problema da pureza e da proporção; a Dra. Ania leva a fórmula ao laboratório; a cápsula de liberação direcionada."],
   "fases": [{"id": "fase-a-definir", "label": "A definir", "de": "C322", "ate": "C360"}]},
  {"arquivo": "05.1-big-offer.md", "bloco": "big-offer", "familia": "a-definir", "familia_label": "A definir", "familia_hipotese": false, "variante": "a-definir",
   "status_contexto": ["A fórmula ajustada ao perfil de saúde de cada uma, com o aplicativo; kits de 2, 3 e 6 frascos.", "Vai até o primeiro \"clique no botão\" (C679): C656–C679 saem do close da divisão."],
   "fases": [{"id": "fase-a-definir", "label": "A definir", "de": "C361", "ate": "C679"}]},
  {"arquivo": "06.1-close.md", "bloco": "close", "familia": "a-definir", "familia_label": "A definir", "familia_hipotese": false, "variante": "a-definir",
   "status_contexto": ["Os três presentes do kit de 6, a soma, a garantia de 60 dias, os depoimentos, a fala final da Oprah e as duas escolhas."],
   "fases": [{"id": "fase-a-definir", "label": "A definir", "de": "C680", "ate": "C854"}]}
 ]
}

Repare: a ordem dos arquivos é a ordem da VSL (lead → emotional → discovery da solução → background → tese), e não a da numeração.
