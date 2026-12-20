---
name: escrever-anuncios
description: Escreve LOTES de anúncios de vídeo para funis de VSL combinando elementos reais dos anúncios do nicho — disseca os anúncios pagos (a partir dos links da biblioteca de anúncios), extrai as variáveis fixas (100% das operações) e de controle (≥60% das operações), cruza com o orgânico do Instagram e compõe 50% do lote só com recombinação do pago + 50% com UMA variável do orgânico por peça. Cada anúncio é uma combinação diferente. Use SEMPRE que o usuário pedir para escrever anúncios, ads, criativos ou um lote/batch de anúncios para uma VSL. Não use para dissecar anúncios isolados (skill extrair-informacoes-anuncios) nem para orgânico puro.
modo: vsl
version: 1.1.0
tools:
- listar_arquivos
- ler_arquivo
- carregar_skill_v2
- consultar_repertorio
- ler_do_repertorio
- ler_secao_repertorio
- salvar_artefato
- salvar_resultado_estruturado
- atualizar_tarefa
- medir_escrita
- vocabulario_do_nicho
- consultar_metodo
- coletar_anuncios_lote
- coletar_anuncios_meta
- buscar_anuncios_meta
- inspecionar_funil
- baixar_video
- consultar_hospedagem_video
- transcrever_video
- anexar_funil
- indexar_anuncios
- analisar_anuncio_repertorio
- iniciar_analise_audiovisual
- consultar_analise_audiovisual
- preparar_vsl
- ler_resultado_ferramenta
---

# Escrever anúncios combinando elementos (1.1.0)

Anúncio novo não nasce da imaginação: nasce da RECOMBINAÇÃO dos elementos que o nicho já validou com dinheiro, e, na metade do lote,
de UM elemento do orgânico que o pago ainda não usa.

## Como usar esta skill no app

- Carregue com `carregar_skill_v2(skill_id="escrever-anuncios", escopo="o pedido real", recursos_necessarios=[...])`. A leitura
  obrigatória é só este arquivo e o [contrato de saída](schemas/saida.schema.json). Antes da F1, peça ao servidor a definição atual
  da big idea: `consultar_metodo('conceitos/026-big-idea')`.
- As referências da pasta são consultadas no passo em que servem, e nunca inteiras de uma vez:
  - na F2, [dissecar anúncios](referencias/operacoes/analise-de-anuncios.md) e o [documento de origem](referencias/metodo-analise-anuncios.md);
  - na F4, [orgânico](referencias/operacoes/conteudo-organico.md);
  - na F2 sem links, [mineração de funis](referencias/operacoes/spy-funis.md);
  - na F1, quando há dúvida sobre o nome chiclete, [nome chiclete](referencias/operacoes/nome-chiclete.md) ou `consultar_metodo('conceitos/027-sticky-name')`;
  - na F6, quando uma regra de escrita pede detalhe, a Lei citada em [método de escrita](referencias/metodo-de-escrita.md) (leia a seção, não o arquivo).
- O que vem do servidor (`consultar_metodo`) vale mais que as referências antigas da pasta. Os ajustes já feitos estão em `ALINHAMENTO.md`.
- Para concluir: monte o JSON do [contrato de saída](schemas/saida.schema.json) sem inventar campos, chame `salvar_resultado_estruturado`
  com o nome do arquivo e o `conteudo_markdown` exato, e depois `salvar_artefato` com o mesmo nome e texto. Trabalho incompleto sai
  com `estado="parcial"` e a pendência escrita.
- Antes de transcrever, analisar ou dissecar qualquer coisa, procure no repertório e nos documentos da conversa se já foi feito
  (`consultar_repertorio`, `listar_arquivos`). O que existe é reaproveitado, e não pago de novo.

## LEI MÁXIMA — todo anúncio de funil de VSL, sem exceção

- **ZERO menção a produto, preço ou compra.**
- **CTA sempre para a aula/vídeo gratuito.**
- **Formato vertical nativo (estilo Reels/TikTok).**

Peça que viola qualquer um dos três é reescrita ANTES de chegar ao usuário.

Como ler (001-ad, R-AD-01: o anúncio vende a visualização da VSL, e não o produto): "produto" inclui o nome dele e a forma em que é
vendido (fórmula, goma, cápsula, gotas, sérum, creme, curso, aplicativo, kit). O que a pessoa faz em casa (uma receita, um chá, um
truque) não é produto. O "vídeo gratuito" é o conteúdo da VSL, seja aula, apresentação ou entrevista.

## As fases (com os portões do usuário)

### F0 · Insumos (pedir o que faltar)

1. **A VSL de destino:** a copy (anexada, em link ou já no repertório) ou, no mínimo, o nicho, o nome chiclete (ou "sem nome
   chiclete") e a promessa central. Sem nenhum dos dois, pare e peça.
2. **O nicho e o país.**
3. **Os links da biblioteca de anúncios** dos anunciantes do nicho que apontam para VSL (página, page ID ou busca já filtrada), de
   preferência de 3 ou mais operações, **quando o usuário tiver**. Vieram links: eles são a fonte. Não vieram: a skill minera no
   nicho por conta própria (F2, passo 2), sem parar para pedir.
4. **O orgânico aprovado** (vídeos do Instagram com fala). Sem ele, só a metade A do lote é possível (veja a F4).
5. **A quantidade de anúncios** do lote (se não vier agora, pergunte na F6).

As fontes seguem o tipo de nicho: em saúde, beleza e relacionamento, a base são anúncios e VSLs desses nichos; em renda extra e
outros nichos de ganhar dinheiro, minerar anúncios e VSLs de renda extra é obrigatório. Ferramenta de anúncio de loja (DTC) não é
fonte de nome chiclete.

### F1 · A VSL

- **VSL em vídeo ou link** (e o recurso de dissecação nova disponível): `preparar_vsl(fonte=..., nome=...)` e leia o esqueleto e os
  blocos que ele devolve. **VSL em texto ou já dissecada:** use a ficha existente (`ler_secao_repertorio(funil_id, secao="dissecacao")`).
  Se não houver dissecação, use a skill `extrair-informacoes-vsl` (blocos, Conclusão Inevitável, mecanismos, provas e
  promessas). É dela que saem as âncoras que os anúncios podem usar.
- **O nome chiclete, quando a VSL tem um.** Nome chiclete é o que batiza o mecanismo do problema, o da solução ou o da oportunidade
  (027); o nome da função e o nome do produto não são nome chiclete (R-FUNCTIONMECHANISM-03, R-STICKYNAME-01). Mais de um candidato →
  **PORTÃO: o usuário escolhe.** A VSL sem nome chiclete segue igual: o nome é frequente, e não obrigatório (017-lead e 001-ad: 0..n),
  e as peças fazem a prévia do mecanismo sem ele. Não invente um nome para cumprir regra.
- **A big idea**, se a dissecação traz: cada peça pode executá-la ou não (001-ad: 0..1; R-BIGIDEA-03), e a matriz declara.
- **Para a congruência:** anote as promessas de conteúdo que a VSL entrega, o que a tese guarda como mistério (o órgão, a causa, as
  fases) e os benefícios do fechamento. O anúncio só promete o que a VSL entrega e nunca revela o que a tese guarda.

### F2 · Os anúncios pagos do nicho

1. **Coletar pelos links do usuário:** `coletar_anuncios_lote(consultas=[{url, pais, rotulo}, ...])` (até 30 links de uma vez); sem
   essa ferramenta, `coletar_anuncios_meta(url, pais)` por link, seguindo `proximo_inicio` até `completo=true`. A coleta traz só os
   metadados. Confira o destino com `inspecionar_funil`: só entram funis com **mais de 10 anúncios ativos que levam a uma VSL**
   (contagem datada no documento).
2. **Sem links e sem anúncios do nicho no repertório:** minere no nicho por conta própria, como na 1.0.0:
   [mineração de funis](referencias/operacoes/spy-funis.md) com `buscar_anuncios_meta` (variações de busca: a solução dominante, o
   mecanismo, o sintoma, a promessa) e, para coletar as páginas e buscas achadas de uma vez, `coletar_anuncios_lote`, com a mesma
   régua de mais de 10 anúncios ativos que levam a uma VSL. O que achar vai para o portão do passo 3.
3. **PORTÃO DO USUÁRIO:** a tabela do que existe (anunciante · nº de anúncios ativos · destino · peça · duração · variações · tem
   vídeo?). **O usuário escolhe quais avançam.** Anúncios do nicho já dissecados no repertório entram sem nova coleta.
4. **Processar em levas de até 5 anúncios.** Para cada anúncio: `baixar_video(url do vídeo, tipo="anuncio")` na hora (o link da
   mídia expira), `transcrever_video` (a fala literal), e a análise visual: `analisar_anuncio_repertorio(funil_id, anuncio_id)` quando o
   anúncio já está indexado (`anexar_funil` / `indexar_anuncios`), ou `iniciar_analise_audiovisual(video, foco=<o pedido visual abaixo>)`
   e `consultar_analise_audiovisual` até o fim. Entregue a dissecação completa da leva e **pergunte: "Quer que eu processe mais 5?"**.
   Parou → o consolidado declara a base ("contado sobre 15 de 50 peças").
5. **A dissecação de cada peça** é a ficha da `extrair-informacoes-anuncios` (os 8 trabalhos: formato, visual hook, copy hook, corpo em
   introdução, explicação e conclusão, CTA e motivo de agora), reaproveitada quando já existe.

**O pedido visual** (no `foco` da análise; a fala vem da transcrição, e nunca da análise visual):

```
Descreva o VÍDEO; não transcreva a fala. Devolva só esta estrutura, em português:
ABERTURA: os 3 primeiros segundos (imagem, movimento de câmera, texto sobreposto se houver), em até 3 frases. Não invente.
ESTRUTURA VISUAL: fatos observáveis do formato, um por linha com "- " (selfie ou câmera fixa, ambiente, caixinha de pergunta, cortes, tela de celular, legenda dinâmica, fala para a câmera ou em off). Não classifique.
SPOKESPERSON: quem aparece (idade aparente, gênero, roupa, postura, contexto). Só o visível.
TEXTO NA TELA: texto fixo sobreposto, um por linha com "- " (sem a legenda da fala). Sem texto: nenhum
LEGENDA: sim (e o estilo) ou não
VISUAL: linha do tempo, um evento por linha: "- [MM:SS–MM:SS] descrição".
```

**Regras da fala e das peças:**
- Fala com confiança baixa (música alta, fala rápida, outro idioma) é **fala suspeita**: não é evidência; disseque pelo visual e pelo
  texto na tela e declare a limitação na peça.
- Números, anos, preços e nomes próprios do nicho são os erros previsíveis da transcrição: liste os suspeitos para o usuário
  confirmar. **Nunca corrija por conta própria e nunca invente transcrição.** Falhou, declare.
- **Arquivo de vídeo diferente = peça distinta.** Duplicata = transcrição quase igual (≥93%). Variação de gancho = corpo quase igual
  (≥82%) com a abertura diferente.
- O texto do feed (título, descrição, texto principal) é metadado: nunca é evidência e nunca agrupa peças.
- O rótulo do formato é seu, comparando com o mercado; a descrição visual é matéria-prima. No visual hook, separe o reconhecimento do
  formato do scroll stopper; a ausência de scroll stopper é dado válido (R-HOOK-04).

### F3 · Variáveis fixas e de controle do pago

**Operação = o anunciante** (a página). Conte cada variável por operação:

- **FIXA = aparece em 100% das operações.**
- **CONTROLE = aparece em ≥60% das operações.**

Tabela fixas × controles, cada variável com a **contagem real (n/N)** de anúncios e em quantas operações. Repetição entre operações vale
mais que dentro de uma: dentro de uma, mede a aposta daquela operação; entre operações, mede a audiência. **Advertência obrigatória no
topo da tabela: repetição mede a aposta do anunciante, nunca o resultado.** Com menos de 3 operações, declare que a medida é fraca e
mostre o n/N real. Contagem declarada, nunca estimada.

As variáveis vêm da ficha do anúncio com estes rótulos:

| Variável | Na ficha do anúncio (rótulo · chave) |
| --- | --- |
| Formato | "Formato e gancho visual" · `formato.{categoria,ramificacao,execucao}` |
| Visual hook | `formato.gancho_visual.{descricao_literal, caracteristica_formato, scroll_stopper, relacao_fala_texto}` |
| Copy hook (e esqueleto do gancho) | "Gancho" · `blocos[nome=gancho]` (verbatim e microesqueleto) |
| Texto na tela (screen hook) | "Roteiro e fontes visuais" · `roteiro[].texto_na_tela` |
| Tópico do gancho (trend topic) | "Tópico principal do gancho" · `comunicacao.topico_principal_gancho` |
| Benefício principal | "Benefício principal do gancho" · `comunicacao.beneficio_principal_gancho` |
| Ângulo | "Ângulo" · `comunicacao.angulo` |
| Spokesperson | "Avatar e participantes" · `participantes[]` |
| Corpo (introdução, explicação, conclusão) | "Corpo" · `blocos[nome=corpo]` |
| CTA e motivo de agora | "CTA" · `blocos[nome=CTA]`, `argumentos_CTA[]` |
| Diz o nome chiclete da própria VSL | "Termos, nomes e relações" · `comunicacao.nomes_chiclete_mp`, `nomes_chiclete_ms` |
| Tipo de prova, negações de abertura | no corpo e no gancho |

Campo vazio numa ficha = a variável conta como ausente naquele anúncio; não se completa pela imagem.

### F4 · Orgânico do nicho (só Instagram)

1. O app não minera o Instagram sozinho: peça ao usuário os links ou os vídeos dos perfis do nicho. O critério de relevância é o
   viral relativo (curtidas por período, visualizações relativas ao tamanho do perfil); veja [orgânico](referencias/operacoes/conteudo-organico.md).
   TikTok fica fora deste processo.
2. **PORTÃO DO USUÁRIO:** a tabela dos vídeos (@conta · curtidas/views · idade · link). **O usuário aprova os que avançam.**
3. Aprovados → `transcrever_video` e a análise visual da F2. A tabela por vídeo: copy hook · visual hook · formato · benefício principal ·
   tópico do gancho · spokesperson · corpo · CTA.
4. **Sem orgânico:** declare e pergunte "Sigo só com a metade do pago?". Se o usuário aceitar, o lote inteiro é recombinação do pago
   (`origem_composicao: "pago"` em todas, `estado: "parcial"`, a pendência escrita). **Nunca invente a metade do orgânico.**

### F5 · Cruzamento orgânico × pago

Compare em **7 elementos: copy hook · visual hook · formato · benefício principal · tópico do gancho · spokesperson · corpo.**
**O CTA não cruza: é sempre do pago** (o orgânico não vende aula gratuita). Saída: a lista do que o orgânico usa **e o pago do nicho
NÃO está usando**, o arsenal da metade B.

### F6 · Composição do lote

Pergunte a **quantidade** se ainda não veio. Lote ímpar: pergunte como dividir; não invente arredondamento.

**PROIBIDO corpo congelado.** Operações do nicho congelam o corpo e giram só o gancho: isso descreve como o mercado escala produção, e
não é regra de escrita. Aqui **cada anúncio é uma peça diferente**, e duas peças nunca repetem a mesma combinação.

**METADE A — recombinação do pago (nada do orgânico).** Cada peça é montada elemento a elemento, e cada elemento pode vir de um
anúncio-fonte diferente. A declaração por peça é obrigatória, neste modelo:

> Formato: anúncio 2 da Operação X · Copy hook: anúncio 5 da Operação X · Visual hook: anúncio 5 da Operação Y · Spokesperson: estilo
> do anúncio 2 da Operação X · Benefício: anúncio 3 da Operação Z · Tópico do gancho: anúncio 8 da Operação Z · Corpo: anúncio 2 da
> Operação X · CTA: anúncio 3 da Operação W

Regras: (a) **tudo funciona JUNTO**: a costura é escrita (transições reescritas, um só registro de voz, o mesmo speaker), nunca
colagem; (b) **100% das variáveis FIXAS em TODAS as peças**, mais algumas controles por peça; (c) a matriz por peça (elemento →
anúncio-fonte → operação → fixa, controle ou orgânica, com a contagem).

**METADE B — uma variável do orgânico.** A mesma base combinada peça a peça, com **UM ÚNICO elemento trocado** por um que funcionou no
orgânico e não está no pago (copy hook OU visual hook OU formato OU corpo OU benefício OU tópico do gancho OU estilo de spokesperson).
**Só ele**; o resto continua do pago. A peça declara qual é a variável e de qual vídeo veio. Uma variável por peça torna o teste
legível: a peça ganhou, sabe-se o porquê.

**O nome chiclete em cada peça.** No anúncio ele é frequente, e não obrigatório (001-ad: 0..n). Se dizer o nome chiclete é variável
FIXA do pago, ele vai em todas as peças; se é CONTROLE, nas peças que levam essa controle; fora disso, a peça escolhe e a matriz
declara. Sempre com a mesma grafia (R-STICKYNAME-09). Peça sem nome chiclete grava `nome_chiclete: ""` e faz a prévia do mecanismo.
Os outros nomes que a VSL dá ao mecanismo (os outros rótulos, como "receita brasileira" ao lado do nome chiclete) são prévia
do mecanismo da solução (o loop do tipo solução: `consultar_metodo('conceitos/017-lead')` e `('conceitos/003-loop')`) e seguem esse
conceito: dizem o que a coisa é ou faz sem explicar como, e não contam como o nome chiclete na matriz.
Mesmo quando o nome aparece, o mecanismo também é chamado por pistas ("um pequeno vazamento acontecendo agora no seu corpo", "uma
receita de 3 ingredientes"), e não só pelo nome repetido; o nome, quando entra, vem colado ao que ele é ou faz, uma ou duas vezes
por peça.

## Regras de escrita (em toda linha)

1. **A linha é uma fala natural completa, de 10 a 15 palavras típicas.** Quebra de linha só na mudança de ideia. Linhas de até 3
   palavras: no máximo ~12% do texto, e só como placa ("Por isso…"), congelamento ("Simples assim."), confirmação ("Não vai.") ou
   pergunta curta. **Nenhuma linha acima de 28 palavras.** Duas ou mais linhas seguidas de até 3 palavras e sem verbo se juntam.
2. **Proibido fragmento-eco** ("Um perfil. Um perfil que…": a informação entra inteira) e **proibido trailer vazio** ("e é aqui que
   fica interessante…": a ponte é causal). Cada linha diz como se liga à de cima (porque, então, depois, mas).
3. **Partitura de locução:** o texto é FALADO. Reticências nas pontes, o número como clímax no FIM da linha, CAIXA ALTA em UMA palavra
   de carga (a do contraste), marcas orais com propósito ("tá?", "né?", "Pera…"). Teste final: ler em voz alta; a linha que faz
   tropeçar é reescrita.
4. **Vocabulário do espectador:** dor, medo, crença, benefício e desejo são ditos como o público diz. As palavras de carga vêm da fala
   dos anúncios do nicho: confira com `vocabulario_do_nicho(nicho, termos=[...])`; o termo que o nicho não fala é trocado pelo que
   ele fala ("renda extra" é palavra de marketeiro; o espectador ouve "ganhar dinheiro"). O nome chiclete e o mecanismo são isentos.
5. **Ignorância presumida:** o espectador não sabe do que você vai falar. O gancho promete sem explicar o mecanismo; o nome chiclete,
   quando entra, é dito sem ser definido no gancho; a explicação vive no corpo. O anúncio nunca entrega o que a tese da VSL guarda: o
   órgão ou a causa viram pista ("um órgão ignorado em praticamente todos os exames"), o método vira loop (R-LEAD-03, como prévia).
6. **O beneficiário é sempre a PESSOA:** "o perfil recebe das marcas" ✗ → "VOCÊ recebe — através do seu perfil" ✓.
7. **Tópico do gancho (trend topic) é o que é DITO no gancho**, registrado com as palavras ditas.
8. **Clonagem:** o DISPOSITIVO do concorrente vale (leilão, duelo, série, desafio); a FORMULAÇÃO verbatim de abertura de concorrente
   ativo, nunca.
9. **Números:** quando a promessa é dinheiro, sempre com unidade de tempo ("por dia", "por mês"); número quebrado > redondo com cara de
   preço; toda conta feita na frente do espectador fecha na calculadora; números em algarismos ("8 vezes", "3 dias").
10. **Mini-cena no lugar do sintoma:** a dor ou o benefício mostra a pessoa num momento comum do dia ("era só deitar a cabeça no
    travesseiro que o pé começava a arder"), a cena que a maior parte do público já viveu. As dores são as que o público vive.
11. **Promessa concreta, com as soluções comuns negadas:** o resultado no vocabulário do problema e pelo menos duas soluções que o
    público deste nicho já tentou ("sem dieta, sem academia e sem caneta"). As soluções negadas são as do nicho, e não as do mecanismo.
12. **Entrar direto:** saem as muletas antes do fato ("Poucas pessoas sabem disso, mas", "Pra você ter uma ideia") e os bordões de
    fecho ("Simples assim." no máximo uma vez, onde faz trabalho). Um adjetivo por coisa; nunca atenuar ("pode", "talvez") o que a copy
    afirma, e nunca copiar a atenuação do anúncio-fonte: ir para o mais forte.
13. **Sem anáfora cansativa:** no máximo duas linhas seguidas abrindo com a mesma expressão ("Se você…", "Até que…").
14. **Contraste = o paradoxo da própria VSL:** se a peça abre com um contraste, use o paradoxo que a VSL construiu, e não um exemplo
    inventado de fora.
15. **Entidades:** depois da primeira menção, o nome da categoria ("Mounjaro" → "a caneta"); o nome chiclete fica fora dessa regra.
    Ao trazer um elemento de outra operação ou do orgânico, coisa real se troca por coisa real, sem sigla inventada. Para o público
    americano, mesmo em português, "América".

## Medição em código (obrigatória, peça a peça)

Rode `medir_escrita(texto)` na fala de CADA peça (sem tabelas nem rubricas). **A régua da skill: mediana de 10 a 15 palavras · micro-
linhas (≤3 palavras) até ~12%, cada uma num dos 4 usos · zero linhas acima de 28 palavras.** O veredito da ferramenta só reprova
mediana abaixo de 9 ou micro acima de 12%: confira você a mediana acima de 15 e a lista `longas_28mais`. Reprovou → reescrever
fundindo ou quebrando e medir de novo. Nunca estime no olho.

## Entrega

Documento único, nesta ordem:

1. **Relatório do portão:** os portões que aconteceram (escolha dos anúncios, aprovação do orgânico, nome chiclete) e a autoauditoria:
   releia o lote inteiro contra TODAS as regras desta skill; cada violação achada e corrigida entra numa tabela (violação → regra →
   correção). Documento sem relatório não terminou.
2. **Fixas × controles**, com n/N e o número de operações, e a advertência no topo.
3. **Orgânico aprovado** e a **lista do cruzamento** (se houver orgânico).
4. **As peças**, cada uma com: título/formato · **Visual** (reconhecimento do formato e scroll stopper) · **Texto na tela** · **Script**
   linha a linha (uma fala por linha: copy hook, corpo, CTA) · **matriz de composição** · **Nome chiclete** (o usado, ou "sem nome
   chiclete") · **Big idea** (executa | ideia própria | nenhuma) · na metade B, a variável orgânica destacada.
5. **Medições** (peça × linhas × mediana × micro% × longas), com o que reprovou e foi corrigido.
6. **Nota única no fim** `[validar/recast]`: tudo que foi inventado ou não confirmado (números, casos, prints a produzir, direitos de
   uso). Nunca espalhe avisos pelas peças.

No JSON: `portoes`, `fixas_controles` (com operações), `organico_aprovado`, `cruzamento`, `pecas[]` (`origem_composicao` pago |
uma_variavel_organica; `variavel_organica`; `nome_chiclete`; `medicoes`), `nota_unica_validar_recast`, `quantidade_solicitada`.

## Checklist antes de entregar

- [ ] LEI MÁXIMA nas N peças: zero produto (nome e formato), preço ou compra · CTA para o vídeo gratuito · vertical.
- [ ] Os portões aconteceram: escolha dos anúncios, aprovação do orgânico, nome chiclete (quando havia mais de um).
- [ ] Funis com mais de 10 anúncios ativos que levam a uma VSL; contagem datada.
- [ ] Fixas em 100% das operações e controles em ≥60%, com n/N e operações; fixas presentes em 100% das peças, conferido peça a peça.
- [ ] Metade A só do pago; metade B com UMA variável orgânica declarada por peça (ou o lote todo do pago, aceito pelo usuário e
      declarado como parcial).
- [ ] Nenhuma peça igual a outra, nenhuma matriz repetida, nenhum corpo congelado; CTA nunca do orgânico.
- [ ] Nome chiclete: o da VSL, com a mesma grafia, nas peças que o levam; quando a VSL não tem, nenhuma peça inventa um.
- [ ] Congruência com a VSL: toda promessa de conteúdo tem entrega na VSL (R-AD-02), o benefício prometido aparece no fechamento dela
      (R-CLOSE-04) e nenhuma peça revela o que a tese guarda; o que faltar vai na nota única, sem mexer na VSL.
- [ ] `medir_escrita` em CADA peça, dentro da régua · vocabulário do nicho conferido · nota única no fim.

## Lacunas conhecidas

- "Mais de 10 anúncios ativos" usa a contagem da biblioteca no momento da coleta; anúncios podem cair até a escrita.
- A mineração do Instagram depende dos links e vídeos que o usuário traz.
