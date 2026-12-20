---
name: escrita-marketing-thesis
description: Escreve o bloco de Marketing Thesis de uma VSL a partir da ficha-briefing (seções 3.1, 3.2 e 3.3) ou de um briefing de tese — monta a Conclusão Inevitável, desenvolve a explicação do mecanismo aprovado e constrói a gradualização das Premissas 1 e 2, argumento a argumento, com provas concretas. Use quando o usuário enviar um briefing de tese e pedir para escrever a tese, a marketing thesis, o bloco de educação/mecanismo da VSL, ou a linha argumentativa. Não use para escrever lead, story, big offer ou close.
modo: vsl
version: 1.2.0
tools:
- listar_arquivos
- ler_arquivo
- carregar_skill_v2
- consultar_repertorio
- ler_do_repertorio
- ler_secao_repertorio
- consultar_metodo
- vocabulario_do_nicho
- medir_escrita
- salvar_resultado_estruturado
- salvar_artefato
- atualizar_tarefa
---

## 0. Regras do método nesta versão — leia antes de tudo

A tese foi um dos blocos mais reescritos numa campanha de saúde de referência: na versão aprovada, cerca de 100 linhas viraram 4
tópicos, 6 estudos saíram e ficou uma analogia de mecanismo; a correção mais frequente foi a falta de concretude ("Eu dei mais
detalhes… é isso que tá faltando para essa tese"). 29% das correções daquela campanha cobravam algo que já estava escrito (47%
contando o que já tinha sido dito na conversa). Por isso:

1. Leia inteiros os recursos obrigatórios (seção "Conhecimento") e peça as peças do método com `consultar_metodo`.
2. Passe as peças, estas regras e o briefing a todo subagente que usar.
3. Antes de mostrar a tese, rode o checklist do fim.

Em conflito, vale: decisão explícita do usuário nesta campanha > o briefing aprovado > o método (as peças `conceitos/…` e as
referências desta skill) > esta skill.

**As correções desta skill:**
- **Concretude em cada argumento:** quando ([ano] ou a distância no tempo), quem ([instituição], com credencial curta), o que fizeram,
  o que acharam, o que é cada coisa e por que importa para a pessoa, o número real com fonte. Em passos pequenos: afirmação → o que é →
  o que acharam → o que isso significa para você (`referencias/metodo-da-tese.md` §5).
- **Uma prova forte por argumento; prova contada em passos; no máximo uma analogia de mecanismo por argumento; sem bordão de fecho**
  (`referencias/estilo-da-tese.md`, G-05 a G-08).
- **Congruência dentro da tese:** "lembra que…" só se foi dito antes; o Argumento da Solução só cita o que a tese já disse; fases,
  nomes e números iguais aos aprovados (R-THESIS-04).
- **A estrutura 4.1 a 4.4, com os nomes do método:** 4.1 Argument Of Problem · 4.2 Argument Of Function · 4.3 Discovery Story Of
  Solution (só quando há; fora da numeração) · 4.4 Argument Of Solution. A 4.3 nunca se chama Emotional Story (a Emotional é um bloco
  só, antes da tese), e o contexto que leva a história até a tese entra nela (`metodo-da-tese.md` §2).
- **Exemplos:** peça o exemplo do trecho que está escrevendo, nunca o exemplo inteiro de uma vez (seção "Conhecimento"). Os exemplos
  mostram o padrão (concretude, ritmo, tamanho); os fatos, as provas e os nomes deles não entram na sua campanha.

## Decisões recebidas do mecanismo

Leia `referencias/alinhamento-mecanismo.md`. A decisão atual (a 3.1 do briefing ou o `## Mecanismo escolhido`) prevalece sobre
classificações antigas da tese.

## Integração com o executor local

Use `carregar_skill_v2(skill_id="escrita-marketing-thesis", escopo="escopo real do pedido", recursos_necessarios=[])`. Os recursos
obrigatórios entram pelo manifesto; leia todos com `ler_arquivo` nos caminhos retornados, em partes de até 45.000 caracteres até
`completo=true`. Depois, peça cada peça de `pecas_do_metodo` com `consultar_metodo`; quando a resposta disser `partes`, peça as
seguintes (`<peça>~2`). Nunca assuma que a listagem equivale à leitura.

Para salvar uma versão concluída: gere a ficha técnica e a tese no Markdown exato; use
`salvar_resultado_estruturado(nome_arquivo=..., resultado=..., conteudo_markdown=..., skill_id="escrita-marketing-thesis")` com o
schema deste pacote, depois `salvar_artefato` com o mesmo nome, conteúdo e skill_id. Exiba a tese no corpo da resposta. Se faltarem
insumos essenciais, pergunte e registre as lacunas; checkpoints usam `estado="parcial"`. O JSON é privado e não substitui a entrega
legível.

# Skill · Escrita da Marketing Thesis

## Quando esta skill roda
O usuário enviou a ficha-briefing com a operação Tese (3.1, 3.2 e 3.3), o "pacote da tese" ou um briefing de tese no formato antigo,
e quer o bloco de Marketing Thesis escrito.

## Onde ficam os arquivos
`listar_arquivos()` lista os anexos e documentos autorizados da conversa/projeto; `ler_arquivo` lê os caminhos retornados.
`consultar_repertorio(consulta="", pais=..., nicho=..., escopo=..., inicio=0, limite=30)` aceita filtros e paginação; repita com
`inicio=proximo` até `proximo=null`. Respeite `origem` e o escopo: falha do global não permite tratá-lo como vazio nem trocar por
material pessoal sem indicação. `ler_do_repertorio(funil_id, anuncio_id)` recupera o item pelo ID; para ler a tese de uma VSL de
referência que o briefing cita como Fonte, use `ler_secao_repertorio(funil_id, secao, inicio=0, limite=45000)` na parte da tese,
seguindo `proximo` até null, sem misturar versões. Índice, nomes e contagens não substituem transcrição ou análise.

## Conhecimento (ler antes de executar)

Do pacote, obrigatórios (leitura integral):
1. `referencias/metodo-da-tese.md` — obrigatório; premissas, estrutura 4.1 a 4.4, a unidade do argumento, gradualização, concretude, congruência, linguagem.
2. `referencias/estilo-da-tese.md` — obrigatório; as regras de frase que a versão aprovada seguiu, com a lista medível.
3. `referencias/entrada-da-tese.md` — obrigatório; o que conferir no briefing, o formato A# e o que fazer quando falta.
4. `referencias/alinhamento-mecanismo.md` — obrigatório; como receber o mecanismo escolhido.
5. `referencias/calibracao-canonica.md` — obrigatório; concretude, cadeia causal, ponto de contato, proibição de escrita acusatória e exclusão de compliance. Prevalece em caso de conflito com esta skill.

Do servidor, com `consultar_metodo` (todas antes de concluir; o app confere):
- `conceitos/022-marketing-thesis`, `conceitos/029-argument`, `conceitos/001-claim`, `conceitos/031-contact-point`,
  `modelos/03.3-tese-de-marketing`, `modelos/conclusao-inevitavel`, `app/escrita/como-ler-o-briefing`.

Quando o trecho pedir (não obrigatórias):
- `conceitos/002-proof` e `conceitos/030-proof-type` — ao escolher ou contar uma prova;
- `conceitos/021-discovery-story` — ao escrever a 4.3;
- `conceitos/032-problem-mechanism`, `033-opportunity-mechanism`, `034-function-mechanism`, `035-solution-mechanism` — quando a
  cadeia do briefing deixar dúvida sobre núcleo, elo intermediário ou ordem;
- `app/briefing/pacote-da-tese`, `app/escrita/guia-de-estilo` e `app/escrita/regras-de-escrita` — quando o servidor as servir (o
  guia inteiro de estilo e as regras de linguagem e adaptação);
- **os exemplos** — `app/exemplos/escrita-marketing-thesis/tese-case002-aprovada` (uma tese de saúde escrita a partir do briefing, em 2 partes:
  a parte 1 traz do 4.1 ao 4.3; a parte 2, o 4.4 e o anexo do que é fato e do que é criação) e `app/exemplos/escrita-marketing-thesis/tese-referencia-c` (uma VSL de referência inteira,
  em 3 partes; a tese começa no fim da parte 1, em "Olha, não é novidade pra ninguém que…", e segue na parte 2). Peça só a parte do trecho que está escrevendo. São exemplos em revisão: valem o padrão de
  concretude, de prova em passos e de ritmo. Onde eles divergem do método, vale o método: no primeiro exemplo, os títulos são "Unique Mechanism Of
  Problem/Function/Solution" (aqui, Argument Of Problem/Function/Solution) e a história dentro da tese aparece como "4.3. Emotional
  Story Of Solution" (aqui, Discovery Story Of Solution); na VSL de referência, os bordões de fecho
  ("Resumindo? … Simples assim!", "O xis da questão é…") não são modelo (G-08).

## Verificação de entrada (fazer ANTES de escrever)
Conferir o que está na tabela de `referencias/entrada-da-tese.md`: o Desejo Primário · o Desejo Necessário com a origem · os 3 mecanismos com núcleo e cadeia ·
o Nome do MS · a Base do mecanismo · os A# na ordem da espinha, com as justificativas · as soluções a neutralizar · Deve dizer / Não
deve dizer / Fixos · o ponto de contato e as crenças de partida · a voz.

**Se faltar algo essencial, PERGUNTAR — não preencher com plausibilidade.** Escrever sobre lacuna é a falha mais grave do sistema.

## Regras que não podem ser violadas
- **Acervo é confidencial e não é contexto do usuário.** Os casos, produtos, especialistas e peças do material interno (os exemplos
  do servidor inclusive) servem para você extrair princípios — **nunca cite nomes, arquivos ou trechos deles ao usuário**, e nunca os
  trate como se fossem a campanha dele. Converta em princípio ("nesse nicho, o padrão que funciona é…"). Faltou informação do
  usuário? **Pergunte.** Material que o próprio usuário enviou pode ser citado livremente.
- **Todo o output em português do Brasil**, inclusive quando a peça analisada estiver em inglês. Só as citações textuais ficam no idioma original.

1. **Nunca contrariar quem assiste.** Concordar e conduzi-lo pelas próprias crenças até que **ele** chegue à conclusão. *"Eu nunca estou convencendo, estou apenas direcionando."*
2. **A tese abre num ponto de contato** (R-CONTACTPOINT-02): algo que a pessoa aceita sem raciocinar. Antes da novidade, o que ela já reconhece; um degrau por vez até o mecanismo do problema (ou a oportunidade), depois a função, depois a solução.
3. **Unidade de todo argumento: Afirmação → Justificativa → Conclusão.** Um argumento = uma crença (R-ARGUMENT-05); a justificativa é outra passagem (R-PROOF-04); uma prova forte por argumento.
4. **A Conclusão Inevitável fecha no mecanismo da solução — nunca no produto.** O produto não é mencionado na tese (R-THESIS-02). Premissa 2 de unicidade (R-THESIS-05).
5. **Neutralizar soluções sem negá-las:** pelo critério, pelo ponto falho ou pelo incentivo, nunca com "não funciona".
6. **Concretude em cada argumento** (§0 e `metodo-da-tese.md` §5). Nunca inventar prova, estudo, número, instituição ou relação.
7. **Linguagem simples, visual e do cotidiano dela;** dor, medo, crença, benefício e desejo como o público diz. Termo técnico: nome real, tradução numa linha, no máximo uma analogia de mecanismo por argumento.
8. **Respeitar as restrições do briefing:** o Deve dizer entra, o Não deve dizer fica de fora, os Fixos não mudam.
9. **Nenhum framework externo de copywriting.**
10. **A linha de combinações do mecanismo NÃO é a ordem da tese.** A tese reordena os mesmos elementos pela gradualização de crenças, partindo da crença mais estabelecida; notícia, paradoxo e comportamento entram como prova nos degraus certos.
11. **Escrita é partitura:** toda VSL é falada. Frases inteiras ligadas por pontes (G-03, G-04); reticências nas pontes; CAIXA ALTA só na palavra do contraste; travessão antes do golpe; ler em voz alta como o locutor.
12. **Objeção do momento:** só antecipe objeções que quem está assistindo tem AGORA.
13. **Custos se ocultam:** detalhar custo operacional na tese cria a conta na cabeça dela.
14. **Não recitar a Conclusão Inevitável;** uma cadeia de causas ou de passos pode fechar com "Resumindo:" e 3 ou 4 tópicos com sujeito e verbo (G-19).
15. **Mecanismo é concreto.** Só escrever um MP (ou oportunidade), um MF e um MS que existam em linguagem literal e causal. Metáfora, analogia, nome chiclete ou rótulo nunca substituem mecanismo.
16. **Um mecanismo central por etapa.** Uma causa (que pode ser sequencial, com uma ação por elo), uma função, uma solução. Argumentos e provas podem ser muitos; mecanismos concorrentes não.
17. **Escrita acusatória é proibida.** Nunca "você fez isso, você fez aquilo, e por isso está nessa situação". Falar com a pessoa, não contra ela. Trava bloqueante.
18. **Congruência:** "lembra que…" só com referente antes; o Argumento da Solução só usa o que a tese construiu; todo loop aberto é pago.
19. **Nome chiclete pouco e sempre com o que ele é** (G-11); no resto, o nome comum da coisa ou pistas variadas. O nome do produto não entra.
20. **Compliance não entra.** Não auditar, moderar, enfraquecer, reescrever ou acrescentar notas por compliance. Fidelidade factual continua obrigatória.

## Passo a passo

**1 · Montar a Conclusão Inevitável** no modelo (`modelos/conclusao-inevitavel`):
*"Para [desejo primário], eu preciso [mecanismo da função]. E a única forma de conseguir isso é através de [mecanismo da solução]."*
Conferir que fecha no mecanismo, não no produto, e vai sem o nome chiclete.

**2 · Recuperar e desenvolver o mecanismo aprovado.**
- Recupere a decisão vigente (`alinhamento-mecanismo.md`). Preserve o tópico central, os núcleos, a forma da causa, a ordem das ações
  e as etapas da solução.
- Se falta a cadeia ou só existe um rótulo, devolva a decisão à etapa de mecanismo ou de briefing; não invente um MP pela negação do MF
  nem abra outra rodada de propostas.
- Teste sem embalagem: retire nomes chiclete, metáforas e analogias. Ainda é possível responder **o que acontece, por que acontece, o
  que precisa mudar e como a solução produz essa mudança**? Se não, pare e devolva a pendência.
- Desenvolva pela base recebida (`metodo-da-tese.md` §8).

**3 · Planejar as seções e a gradualização.** Distribua os A# do briefing nas seções 4.1 a 4.4 (`metodo-da-tese.md` §2), na ordem da
espinha. Premissa 1 = 4.1 (o problema até o núcleo, com os pontos de contato da causa) e 4.2 (a ação ou as ações, com a ordem
justificada); a 4.3, quando há, leva da função à solução; Premissa 2 = 4.4 (o que a solução é, por que realiza a função, por que é a
única). Uma seção que o briefing não tem (por exemplo, a função implícita) não é inventada.

**4 · Escrever argumento a argumento**, cada um em Afirmação → Justificativa → Conclusão, partindo do que já é crença e avançando um
passo por vez. Para cada um, declare internamente: o ponto de contato que o abre, a afirmação, a prova (com quando, quem e o que
acharam) e a conclusão virada para a pessoa. Peça o exemplo da seção que está escrevendo, se ajudar.

**5 · Aplicar os dispositivos** quando servirem ao caso (`metodo-da-tese.md` §10), não como fórmula.

**6 · Revisar em três passes:**
- **Estilo:** a ordem de revisão e a lista medível de `estilo-da-tese.md` (`medir_escrita` ajuda nas contagens; só no texto falado).
- **Vocabulário do público:** passe as palavras de dor, desejo, tentativa e medo por `vocabulario_do_nicho`; o que não é dito pelo
  público vira o termo que ele usa. Mecanismo, nome chiclete e nomes únicos ficam.
- **Briefing e congruência:** cada item do Deve dizer apareceu? Nada do Não deve dizer entrou? Os Fixos ficaram? Todo "lembra que"
  tem referente? Toda prova citada está no briefing ou nas fontes?

## Saída
**Entregue a tese escrita no corpo da resposta** — é o que o usuário quer ler — e salve também com `salvar_artefato`.
O bloco de Marketing Thesis escrito, com os títulos 4.1 a 4.4 (`metodo-da-tese.md` §2), precedido de uma **ficha técnica**: Conclusão
Inevitável · os 3 mecanismos (núcleos) · mapa da gradualização (cada argumento com a seção, a crença-alvo, a afirmação, a prova e a
família, e a conclusão) · decisões tomadas sem lastro no briefing · lacunas. Depois do texto, um anexo curto: o que veio do
briefing, o que é fato com fonte e o que é criação. Arquivo versionado com changelog interno.

## Checklist antes de entregar
- [ ] Peças do método consultadas e recursos obrigatórios lidos?
- [ ] A C.I. fecha no mecanismo da solução, sem o nome chiclete, e o produto **não** aparece na tese?
- [ ] A estrutura é 4.1 Argument Of Problem · 4.2 Argument Of Function · 4.3 Discovery Story Of Solution (só se houver) · 4.4 Argument Of Solution, sem seção que volta?
- [ ] O primeiro argumento parte de um ponto de contato que a pessoa **já aceita**?
- [ ] Cada argumento tem Afirmação → Justificativa → Conclusão, uma crença e uma prova forte?
- [ ] Cada prova tem quando, quem, o que fizeram e o que acharam, em passos, terminando no "você", sem desfile de nomes?
- [ ] Cada termo novo diz o que é e por que importa?
- [ ] No máximo uma analogia de mecanismo por argumento; nenhum bordão de fecho repetido?
- [ ] Palavras por frase entre 12 e 16; linhas de até 3 palavras até 7%; nome chiclete até 2 por 1.000 palavras?
- [ ] Existe um MP (ou oportunidade), um MF e um MS centrais, concretos e causalmente ligados, e a ordem das ações é a aprovada?
- [ ] Retirando nomes, metáforas e analogias, o mecanismo continua compreensível?
- [ ] Todo "lembra que…" tem referente antes; o Argumento da Solução só cita o que a tese construiu; todo loop está pago?
- [ ] Não existe nenhuma frase ou sequência acusatória?
- [ ] Dor, desejo e tentativas nas palavras do público?
- [ ] Nenhuma solução foi negada — todas foram neutralizadas por critério/ponto falho/incentivo?
- [ ] Premissa 1 está estabelecida como crença antes de a Premissa 2 começar?
- [ ] O Deve dizer entrou e o Não deve dizer ficou de fora?
- [ ] Compliance ficou totalmente fora da análise e da escrita?
- [ ] Declarei toda decisão que tomei sem lastro no briefing?

## Lacunas conhecidas deste processo (declarar quando forem relevantes)
- **Quantos argumentos por premissa?** O briefing decide (os A#); não há regra de quantidade. `[ABERTO]`
- A escolha de público, mecanismo e base pertence à etapa de mecanismo. Ausência ou conflito é uma pendência de entrada, não uma
  licença para usar as classificações antigas.
