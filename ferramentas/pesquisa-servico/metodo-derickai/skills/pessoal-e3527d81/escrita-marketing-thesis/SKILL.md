---
name: escrita-marketing-thesis
description: Escreve o bloco de Marketing Thesis de uma VSL a partir de um briefing de tese — monta a Conclusão
  Inevitável, deriva os 3 mecanismos e constrói a gradualização completa das Premissas 1 e 2, argumento a argumento,
  com provas tipadas. Use quando o usuário enviar um briefing de tese e pedir para escrever a tese, a marketing
  thesis, o bloco de educação/mecanismo da VSL, ou a linha argumentativa. Não use para escrever lead, story, big
  offer ou close.
modo: vsl
version: 1.0.0
tools:
- listar_arquivos
- ler_arquivo
- carregar_skill_v2
- consultar_repertorio
- ler_do_repertorio
- salvar_resultado_estruturado
- salvar_artefato
- atualizar_tarefa
---

## Integração com o executor local

Leia [Adaptação local](ADAPTACAO-LOCAL.md) e [Schema de saída](schemas/saida.schema.json). A versão local 1.0.0 empacota a fonte sem versão semântica declarada; o [original integral](originais/skill-fonte.md) foi preservado para auditoria.

Use `carregar_skill_v2(skill_id="escrita-marketing-thesis", escopo="escopo real do pedido", recursos_necessarios=[])`. **Se o mercado for saúde**, inclua `referencias/exemplos/COPY_-_Ac_ai__Trick.md` em recursos_necessarios. Os demais recursos obrigatórios entram automaticamente pelo manifesto. Leia todos com `ler_arquivo` nos caminhos retornados, em partes de até 45.000 caracteres até `completo=true`. Nunca assuma que a mera listagem dos recursos equivale à leitura.

Para salvar uma versão concluída: gere a ficha e a tese no Markdown exato; use `salvar_resultado_estruturado(nome_arquivo=..., resultado=..., conteudo_markdown=..., skill_id="escrita-marketing-thesis")` com o schema deste pacote, depois `salvar_artefato` com o mesmo nome, conteúdo e skill_id. Exiba a tese no corpo da resposta como a fonte pede. Se faltarem insumos essenciais, pergunte e registre as lacunas; checkpoints usam `estado="parcial"`. O JSON é privado e não substitui a entrega legível nem exige revelar raciocínio interno.

# Skill · Escrita da Marketing Thesis

## Quando esta skill roda
O usuário enviou um **briefing de tese** (ou os elementos equivalentes) e quer o bloco de Marketing Thesis escrito.

## Onde ficam os arquivos
O executor local não injeta automaticamente o núcleo da origem. Leia os recursos deste pacote. `listar_arquivos()` lista os anexos e documentos autorizados da conversa/projeto; `ler_arquivo` lê os caminhos retornados. `consultar_repertorio()` não recebe parâmetros; selecione o nicho/país no resultado e use `ler_do_repertorio(funil_id, anuncio_id)` para registros pertinentes. As antigas pastas corpus/conhecimento/projetos de Downloads não são caminhos operacionais deste executor.

## Conhecimento obrigatório (ler antes de executar)
1. [Marketing Thesis](referencias/marketing-thesis.md) — Fases 3, 4 e 5 (o processo).
2. [Briefing de tese](referencias/briefing-tese-template.md) — contrato de entrada.
3. [Glossário](referencias/30-glossario-conceitos-tecnicas.md) — vocabulário + 5 famílias de provas.
4. [Contratos dos blocos](referencias/contratos-dos-blocos.md) — contrato do bloco e fronteiras.
5. [Visão](referencias/00-visao.md) — Regra Máxima, teses T1–T4, separação M.U.S. × Produto.
6. [Genealogia](referencias/40-genealogia-do-copywriting.md) — gradualização, a armadilha da primeira afirmação, intensificação.
7. **Exemplos reais de gradualização:** [EX-001](referencias/exemplos/EX-001-tese-criterio-dominante-mmo-cdr.md), [DX-001](referencias/exemplos/DX-001-neurosalt-t1-neuropatia-us.md) (§5), [DX-002](referencias/exemplos/DX-002-jellyburn-t2-weightloss-us.md) (§4).
   **Mercado de SAÚDE → ler também [Molde de cadência de prova](referencias/exemplos/COPY_-_Ac_ai__Trick.md) §05** — molde canônico de CADÊNCIA DE PROVA `[CANÔNICO — Derick, 09/08/2026: "é uma tese perfeita pro mercado de saúde"]`. O que observar nele: nenhuma afirmação nova avança sem âncora externa própria · estatística de prevalência ("62% dos homens acima dos 40") · prova visual que o avatar JÁ VIU na vida (o xixi alaranjado do bebê) · auto-diagnóstico com regra formal ("pelo menos 2 desses 7 = a maior prova") que converte o sintoma do prospect em evidência do MUP · batismo atribuído (o nome-chiclete entra como "os médicos/cientistas chamam de…", nunca como invenção do narrador) · textura numérica no estudo. ATENÇÃO: transportar a ESTRUTURA e a cadência — o lastro das provas no nosso sistema é sempre REAL (cadeia de evidência).
8. **Repertório histórico por eixo:** [00-protocolo-e-indice-mestre](referencias/21-repertorio/00-protocolo-e-indice-mestre.md), [10-catalogos-por-componente](referencias/21-repertorio/10-catalogos-por-componente.md), [20-diferenciais-por-eixo](referencias/21-repertorio/20-diferenciais-por-eixo.md). Ler estes registros como observações históricas rotuladas, não como pesquisa atual da campanha.
9. [Método de escrita](referencias/metodo-de-escrita.md) — dependência da Lei 56 já invocada pela fonte; leitura explícita substitui o núcleo implícito.

## Verificação de entrada (fazer ANTES de escrever)
O briefing precisa conter: D.P. · D.N. + origem · M.S. + nome/embalagem · estilo de tese + questão dominante com evidência · panorama de soluções a inviabilizar · listas DEVO/NÃO DEVO · Elementos Universais e Obrigatórios do Presente · arsenal de provas · avatar com crenças pré-estabelecidas e cotidiano · voz/registro.

**Se faltar algo essencial, PERGUNTAR — não preencher com plausibilidade.** Escrever sobre lacuna é a falha mais grave do sistema.

## Regras que não podem ser violadas
- **Acervo é confidencial e não é contexto do usuário.** Os casos, produtos, especialistas e peças do material interno servem para você extrair princípios — **nunca cite nomes, arquivos ou trechos deles ao usuário**, e nunca os trate como se fossem a campanha dele. Converta em princípio ("nesse nicho, o padrão que funciona é…") em vez de citar a origem. Faltou informação do usuário? **Pergunte.** Material que o próprio usuário enviou pode ser citado livremente.
- **Todo o output em português do Brasil**, inclusive quando a peça analisada estiver em inglês. Só as citações textuais ficam no idioma original.

1. **Lei Geral — nunca contrariar o prospect.** Mostrar-se como quem concorda com ele e conduzi-lo pelas próprias crenças até que **ele** chegue à conclusão. *"Eu nunca estou convencendo, estou apenas direcionando."*
2. **Começar sempre por uma crença já estabelecida** na cabeça dele. A primeira afirmação compra o voto de confiança ("eu e esse cara pensamos parecido") que financia as afirmações novas seguintes.
3. **Unidade atômica de todo argumento: Afirmação → Prova/Justificativa → Conclusão/Benefício.** Sem exceção.
4. **A Conclusão Inevitável fecha no M.U.S. — nunca no produto.** A tese vende o mecanismo; a oferta apresenta o veículo. **O produto não é mencionado na tese.**
5. **Neutralizar soluções sem negá-las.** Toda tese inviabiliza alguma solução — mas pelo critério, pelo ponto falho ou pelo incentivo, nunca com "não funciona".
6. **Linguagem simples e visual, do cotidiano dele.** A pessoa precisa conseguir **imaginar** o que é dito. *Não se explica oferta × demanda com macroeconomia — explica-se com uma barraquinha de água no deserto.*
7. **Toda afirmação importante recebe prova**, tipada pelas 5 famílias canônicas (Visuais · Lógicas · Científicas · Sociais · Credibilidade). Afirmação relevante sem prova é erro.
8. **Respeitar as listas do briefing:** dizer os Obrigatórios do Presente, preservar os Elementos Universais, não tocar nos Proibidos e no NÃO DEVO.
9. **Nenhum framework externo de copywriting.**
10. **A "linha de combinações testadas" do fluxo de mecanismo (Passo #3) NÃO é a ordem da tese.** Aquela linha (comportamento→notícia→MUP→MUS numa sequência de impacto) é matéria-prima de **LEAD** — é abertura, não argumentação. A tese pega os MESMOS elementos e os **reordena pela gradualização de crenças**: começa na crença mais estabelecida do avatar (mesmo que ela não seja o elemento mais "quente" da linha), avança um passo por vez, e usa notícia/paradoxo/comportamento como PROVA e reforço emocional nos degraus certos — não como espinha dorsal. `[CANÔNICO — Derick, 09/08/2026]`
11. **ESCRITA É PARTITURA (Lei 56) — toda VSL é falada; a tese se escreve para a VOZ do narrador.** Suspensão dosada (reticências) nas pontes entre degraus + pouso com aforismo nos fechos · micro-linhas concentradas nas viradas (dentro da régua) · número como clímax no fim da linha · tamborilar o chiclete e os nomes-âncora verbatim (5-10× mais que o instinto) · CAPS cirúrgico e pausas como direção de ator · teste final: ler em voz alta como locutor. `[CANÔNICO — Derick, 09/08/2026]`
12. **OBJEÇÃO DO MOMENTO — só antecipe objeções que o ESPECTADOR tem AGORA** `[CANÔNICO — Derick, 10/08/2026 — corte do "medo da conta cair"]`. Medo de conta cair é medo de quem JÁ roda a operação — quem está assistindo ainda não tem esse medo. Antecipar objeção de operador pra quem é espectador desperta um problema que não existia. Teste em toda quebra de objeção: *a pessoa sentada assistindo sente ISSO neste momento?* Se o medo só nasce depois de começar, ele pertence ao produto/onboarding — não à tese.
13. **CUSTOS SE OCULTAM** `[CANÔNICO — Derick, 10/08/2026]`. A pessoa não quer investir NADA. Detalhar custos operacionais na tese ("R$130/mês de ferramentas") cria a conta na cabeça dela — mesmo pequeno, custo declarado é objeção despertada. "Sem investir" NEGA; o detalhe REVELA. Custos aparecem, se aparecerem, no lugar certo do funil — nunca na tese.
14. **RECAP ENXUTO · C.I. NÃO SE RECITA** `[CANÔNICO — Derick, 10/08/2026 — corte do recap da tese Victor]`. Não recapitule sempre — e nunca re-empilhe tudo: quando precisar, um resumo de UMA frase basta. Se os degraus já instalaram a conclusão na cabeça dela, a C.I. formal recitada por extenso soa FORÇADA — pule direto pra ponte do próximo bloco. A Conclusão Inevitável é o que acontece NA CABEÇA do prospect, não um parágrafo obrigatório no fim do bloco.

## Passo a passo

**1 · Montar a Conclusão Inevitável** na fórmula canônica:
*"Para [D.P.], eu preciso [D.N.] — e isso só é possível através de [M.S.]."*
Conferir que fecha no mecanismo, não no produto. Pode-se usar o **nome chiclete do M.U.S.** na formulação.

**2 · Derivar os 3 Mecanismos** (nada é inventado do zero):
- **M. da Solução** ← já está na Conclusão Inevitável.
- **M. da Função** ← vem do Desejo Necessário.
- **M. do Problema** ← vem do M. da Função **por inversão lógica**.

Conforme o estilo:

| Mecanismo | T1 Causa Raiz | T2 Solução Superior | T3 Critério Dominante | T4 Nova Oportunidade |
|---|---|---|---|---|
| **Problema** | o que causa o problema? | qual o ponto falho da solução dominante? | que critério explica por que as outras falham? | que mudança obsoletou os caminhos conhecidos? `[VALIDAR]` |
| **Função** | o que consertar essa causa exige? | o que consertar esse ponto falho exige? | qual oportunidade corresponde ao critério? | qual a lacuna criada? `[VALIDAR]` |
| **Solução** | qual solução conserta a causa? | qual solução corrige o ponto falho? | qual solução explora a oportunidade? | qual mecanismo explora a lacuna? `[VALIDAR]` |

**3 · Dividir em duas premissas e planejar a gradualização.**

- **Premissa 1 — "Para [D.P.], eu preciso [D.N.]."** Sequência que (a) explica o Mecanismo do Problema, (b) explica o Mecanismo da Função, (c) faz o prospect **estabelecer a Premissa 1 como crença**.
- **Premissa 2 — "E isso só é possível através de [M.S.]."** Sequência que (a) explica o Mecanismo da Solução, (b) mostra por que ele exerce o Mecanismo da Função, (c) dá motivos pelos quais o M.S. é único.

**Fecho silogístico:** com as duas premissas como crença, o prospect chega sozinho à conclusão — é isso que a torna inevitável.

**4 · Escrever argumento a argumento**, cada um em Afirmação → Prova → Conclusão, partindo do que já é crença e avançando um passo por vez. Antes de escrever cada argumento, declarar internamente: *qual crença ele ataca, qual afirmação faz, qual prova sustenta.*

**5 · Aplicar os dispositivos observados no corpus** (usar quando servirem ao caso, não como fórmula):
voz do prospect roteirizada antes da objeção surgir · recap por outra voz / Speaker[Câmera] · absolvição ("a culpa nunca foi sua") · contra-exemplo vivido · auto-diagnóstico por sintomas · analogia do cotidiano para o invisível · demonstração visual · prova por ausência · fechar a porta do "faço sozinho" antes de a oferta chegar.

**6 · Revisar contra o briefing:** cada Obrigatório do Presente apareceu? Nenhum item do NÃO DEVO entrou? Os Elementos Universais foram preservados?

## Saída
**Entregue a tese escrita no corpo da resposta** — é o que o usuário quer ler — e salve também com `salvar_artefato`.
O bloco de Marketing Thesis escrito, precedido de uma **ficha técnica**: Conclusão Inevitável formalizada · os 3 Mecanismos · mapa da gradualização (lista de argumentos com crença-alvo, afirmação e prova tipada de cada um) · lacunas declaradas.
Arquivo versionado com changelog interno.

## Checklist antes de entregar
- [ ] A C.I. fecha no M.U.S. e o produto **não** aparece na tese?
- [ ] O primeiro argumento parte de uma crença que o prospect **já tem**?
- [ ] Cada argumento tem Afirmação → Prova → Conclusão?
- [ ] Cada afirmação importante tem prova tipada por família canônica?
- [ ] Nenhuma solução foi negada — todas foram neutralizadas por critério/ponto falho/incentivo?
- [ ] A linguagem é simples, visual e do cotidiano do avatar?
- [ ] Premissa 1 está estabelecida como crença antes de a Premissa 2 começar?
- [ ] Os Obrigatórios do Presente entraram e o NÃO DEVO ficou de fora?
- [ ] Declarei toda decisão que tomei sem lastro no briefing?

## Lacunas conhecidas deste processo (declarar quando forem relevantes)
- **Quantos argumentos por premissa?** Não há regra documentada de quantidade, ordem ou dosagem. `[ABERTO]`
- Os 3 Mecanismos da T4 são proposta de Claude, ainda não confirmados. `[VALIDAR]`
- Composição/híbrido de teses (ex.: T2 com camada T1) observada no corpus, mas sem regra documentada. `[ABERTO]`
