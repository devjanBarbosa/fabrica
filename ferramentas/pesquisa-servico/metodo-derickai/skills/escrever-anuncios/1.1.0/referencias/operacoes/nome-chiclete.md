---
name: nome-chiclete
description: Criar, avaliar e batizar NOMES CHICLETES — do mecanismo da solução (MUS), do mecanismo do problema (MUP) e do mecanismo da função — para VSLs, anúncios e conceitos. Usar SEMPRE que a tarefa envolver criar/julgar nome de mecanismo, no Passo #3 (conceito) ou quando o usuário pedir nomes. Nome chiclete é frequente, e não obrigatório (Lei 54, alinhada à ontologia na 1.1.0).
modo: ambos
---

> **Nota de alinhamento (1.1.0 da escrever-anuncios).** Nesta skill, o nome chiclete vem da VSL; esta referência serve para
> reconhecer o nome certo, e não para criar um. Onde ela diverge da ontologia atual (peça `conceitos/027-sticky-name`), vale a
> ontologia: (1) o nome chiclete é frequente, e não obrigatório, na lead e no anúncio (017-lead e 001-ad: 0..n); (2) ele batiza
> o mecanismo do problema, o da solução ou o da oportunidade, e nunca a função nem o produto (R-STICKYNAME-01;
> R-FUNCTIONMECHANISM-03), então a classe "chiclete do Mecanismo da Função" abaixo é, na ontologia, o nome da função;
> (3) o número de palavras não decide se um nome é bom (a v0.6.0 do 027 tirou a regra das duas palavras): o que decide é cada
> palavra trabalhar (R-STICKYNAME-13). A criação de nomes é da skill nome-chiclete, na versão em vigor; os dois documentos de
> criação e de teoria citados abaixo ficam com ela, e não vêm nesta pasta.

## Definição canônica `[CANÔNICO — Derick, 07/08/2026]`

**Nome chiclete é um nome curto, fácil de visualizar e fascinante — uma maneira interessante, sexy e curiosa de se referir ao MECANISMO, do problema e/ou da solução.** Serve para: (1) apresentar o mecanismo SEM explicar muito (camufla e deixa sexy); (2) abrir LOOP ("o que É isso?"); (3) ser PONTE entre Conceito de Conteúdo e Mecanismo (Venda de Conteúdo/Esperança); (4) tornar o mecanismo visual e concreto. NÃO são chicletes (Teste Zero): descrição literal/técnica do mecanismo ("Renovação Celular", "conversor de açúcar em energia") · rótulo de curiosidade/numeração ("três segredinhos") · elogio mítico/batismo de valor ("fonte da juventude", "Gold Standard") · gíria/VOC do público ("Rosto de Caveira" — isso entra na copy pela Lei 55) · resultado nomeado ("Overdose de Orgasmos" — intensificação livre da escrita, com palavras do dia-a-dia dela) · **promessa/ação frasal ("Venda em Dólar" = *venda em dólar!* — promessa vive na headline, não batiza coisa; teste: "o/a ___" aponta pra uma COISA?)**.

**AMPLIFICADOR `[CANÔNICO]`:** complemento curto que "revela mais sem entregar" — "o Mounjaro Brasileiro **de 3 ingredientes**". Usar em anúncios, micro-leads e leads. Não faz parte do nome (não entra na ficha-mestra).

## Onde ficam os arquivos

- **Doc de ensino do Derick `[CANÔNICO]`:** `criacao-de-nomes-chicletes.md` NESTA pasta — as 3 Técnicas de Criação + Arquitetura de Slots + exemplos históricos. Ler nesta conversa antes de criar.
- **Teoria completa (validada):** `teoria-do-nome-chiclete.md` NESTA pasta — inventário de chicletes reais, taxonomia, §3b/§3c (técnicas+slots combinados com as contagens), anatomias, §4b cabeças por nicho. Ler nesta conversa antes de criar.
- Vocabulário e contextos do nicho: ferramenta `vocabulario_do_nicho(nicho, termos=[...])` — **ler SEMPRE os exemplos de contexto, nunca só a contagem** (regra do caso "caixinha", abaixo).
- Insumos: briefing (multidão/VOC/mass desire) + mecanismo real (Passo #4) + trends (Passo #1/#3) + acervo do nicho (`consultar_repertorio`).

## As 3 classes `[CANÔNICO — Derick, 07/08/2026]`

| Classe | O que nomeia | Exemplos | Emprego |
|---|---|---|---|
| **Chiclete do MUS** (Mecanismo Único da Solução) | o sistema, a IA, a função, a brecha, o ingrediente, a receita, o truque, o hack, a lista — ou o papel-profissão que ELA assume (renda extra) | Brazilian Mounjaro, Truque do Açaí, Iogurte Bariátrico, Criador Anônimo, Lista de Favoritos do Instagram | principal na maioria dos nichos |
| **Chiclete do MUP** (Mecanismo Único do Problema / causador) | a bactéria, a placa, a substância contaminada, o hábito, o erro | Placas Tóxicas, Bactéria Tóxica/Cupim do Corpo, Testosterona Tóxica | par nos nichos de corpo, quando a VSL batiza os mecanismos *(1.1.0: nenhum nome é obrigatório — 017-lead e 001-ad, 0..n)*; pode ser o principal quando a linha do nicho vence por problema |
| **Chiclete do Mecanismo da Função** | a função interna apelidada com o resultado embutido | Hormônio do Amor, Hormônio do Emagrecimento, Enzima Endurecedora | opcional — "não uso sempre, mas em alguns nichos sim" (Derick); nunca carrega a peça sozinho (0/28 como principal). *(Ontologia, 1.1.0: é o nome da função, e não nome chiclete — R-FUNCTIONMECHANISM-03, R-STICKYNAME-01. Pode aparecer na copy, mas na F1 não conta como o nome chiclete da VSL.)* |

## Regras que não podem ser violadas

1. **REGRA DO PAR POR GRUPO DE NICHO `[CANÔNICO]`:** corpo/saúde/beleza/sexualidade → nomear **AMBOS** (MUS e MUP) e **eleger UM principal** — o principal é da direção que VENCE MAIS no nicho (olhar a linha dos chicletes principais das VSLs do acervo). Renda extra/dinheiro/relacionamento → nomear **UM só** (99% das vezes a solução). *(1.1.0: vale quando se decide batizar; a VSL pode não ter nome chiclete — 017-lead, 0..n.)*
2. **IMUTABILIDADE `[CANÔNICO]`:** o chiclete NÃO pode ser mudado em nenhum momento — a menos que o próprio usuário indique. Batizou → entra na ficha-mestra → passagem de continuidade garante que nunca ganha sinônimo (Lei 9).
3. **Validação = passar nos testes T0-T8** (criação é LIVRE — não exige estrutura lida 3-5× como gancho).
4. **Chiclete do ENTREGÁVEL (Big Offer em info): OPCIONAL** — pode ter ou não.
5. **Termo em inglês: só quando JÁ circula no dia-a-dia do público BR** (job, influencer, IA ✓ · trick/loophole em VSL BR ✗).
6. **Lei 54 (alinhada na 1.1.0):** o nome chiclete é frequente, e não obrigatório; a VSL pode ter ou não (017-lead e 001-ad, 0..n). Quando a VSL tem, ele entra na lead do jeito que as VSLs principais do nicho fazem (geralmente tem, mas não precisa); com o recurso das skills alinhadas ligado, o `auditar_lead` nem avisa sobre os primeiros 30%.
7. **Nome sai PROVISÓRIO** — o usuário martela. Sem aprovação, não entra em peça final nem na ficha-mestra.

## Os testes T0-T9 (+T4c e Regra do Meio) — um candidato só sobrevive passando em todos, EXCETO o T8 (consultivo: flag ⚠, usuário decide)

- **T0 · BATISMO:** é um NOME batizado pro mecanismo — não descrição, não rótulo, não elogio, não gíria, não resultado, **não promessa/ação frasal** (as 6 exclusões da definição). Teste rápido: "o/a ___" aponta pra uma COISA (sistema/objeto/papel/vilão)? "a Venda em Dólar" = ação de vender → morto.
- **T1 · IMAGEM:** que imagem forma em 1 segundo? Tem que ser O MECANISMO (ou o vilão agindo) — não outra coisa ("Fábrica Invisível" forma a imagem errada → morto).
- **T2 · DIA-A-DIA COM CONTEXTO `[refinado pelos casos "caixinha" e "Venda em Dólar", 07/08]`:** cada palavra é ouvida/usada pela audiência no cotidiano — E o contexto se lê em DUAS dimensões: (a) o **sentido dominante** ("caixinha" 5× mas = caixinha de perguntas do IG → "Caixinha do Google" morto); (b) a **função dominante** — verbo/promessa ou substantivo-coisa ("vend-" 124× mas quase tudo VERBO na boca da promessa → "Venda em Dólar" é promessa, não coisa → morto no T0). Procedimento: `vocabulario_do_nicho` com o termo → contagem **+ LER os exemplos** perguntando sentido E função. Contar sem ler = erro de método (cometido 2×; nunca mais).
- **T3 · REFERENTE:** nomeia uma COISA — solução (sistema, IA, brecha, ingrediente, receita, truque, hack, lista) ou causador (bactéria, proteína, enzima, hábito, erro). NUNCA um indivíduo terceiro ("O Cliente Gringo" → morto). **Papel-profissão: só se for o papel que ELA assume, o nicho usar papel E o papel carregar DESEJO/status no imaginário `[CANÔNICO — Derick, 08/08/2026]`** — Influenciador ✓ (todo mundo quer), Sócia ✓; "Escritora" ✗ ("ninguém tem interesse em ser escritor" — evoca trabalho/estudo, não desejo). Papel sem desejo = morto mesmo com anonimato colado.
- **T4 · LINHA DO NICHO — DUAS CAMADAS `[CANÔNICO]`:** (a) DIREÇÃO: solução/problema segue os principais do nicho. (b) CABEÇA: o TIPO de nome também segue o nicho — contar as cabeças dos chicletes do nicho no acervo ANTES de montar (renda extra: papel/sistema-objeto-de-dinheiro; sexual: truque/hack 4/5; emagrecimento: ingrediente/âncora). "Truque do X" em renda extra reprova (truque = 1/8 no nicho, e do sub-nicho criadores). Tabela completa no §4b da teoria.
- **T5 · ASSOCIAÇÃO COM EVIDÊNCIA `[reforçado pelo doc]`:** carrega pelo menos UM de [trend topic] · [crença popular/preconceito] · [ideia paradoxal] colado ao mecanismo — e a associação é EVIDENCIADA (cadeia do Mecanismo Viral ou paradoxo real do nicho), nunca presumida. Nenhum → não gruda.
- **T6 · COMPLEMENTARES:** as palavras de ligação também são cotidianas e não desviam a imagem.
- **T7 · FORMA-CHICLETE:** 2-4 palavras · capitalizável como marca · repetível 15-20× na VSL sem sinônimo e sem cansar · fácil de FALAR (vai ser falado, não lido).
- **T8 · COLISÃO — recalibrado `[CANÔNICO — Derick, 07/08/2026]`:** a colisão se mede SÓ contra o NOME CHICLETE do concorrente (e inimigos nomeados de varredura) — nunca contra frases/vocabulário da copy dele (coincidir com a fala do nicho é normal; a Lei 55 até manda — o flag em "Licença Americana" por eco de FRASE foi sobre-aplicação).
  - **T8 é CONSULTIVO — o único teste que NÃO mata sozinho `[CANÔNICO — Derick, 07/08/2026]`:** colisão detectada (nome praticamente igual ao chiclete de concorrente ativo, ou eco de INIMIGO nomeado tipo "robô do Pix") vira **⚠ RECOMENDAÇÃO com o risco explicado**, nunca remoção: o candidato PERMANECE na lista e quem decide é o USUÁRIO no martelo. Reprovar só se o usuário quiser. **Temporal:** checar contra o acervo ATUAL; vencedor de timing vira inimigo.
  - **SINONÍMIA LIBERADA `[CANÔNICO — Derick, 14/08/2026]`:** só o nome IGUAL (ou praticamente igual — mesmas palavras com flexão/ordem trocada) fica de fora. Candidato SINÔNIMO de chiclete que está VENDENDO — "Influenciador Anônimo" sobre Influenciador Oculto, "Estoque Anônimo" sobre Estoque Oculto — é PERMITIDO e DEVE aparecer na mesa: é ressonância com o validado, não cópia. Entra sempre com a ⚠ nota de qual concorrente ecoa, pro usuário decidir no martelo. A rodada NUNCA se restringe aos sinônimos nem se prende a esse medo: a geração diversa de sempre continua exatamente igual — os sinônimos entram COMO MAIS candidatos, não no lugar dos outros. (Revoga a reprova por sinonímia de 07/08.)
  - **RESSONÂNCIA ESTRATÉGICA (desejável!):** se algo está validado/vendendo, NÃO fazer tudo diferente pra não ressoar — **aproveitar a âncora/estrutura validada e introduzir UM ponto diferente**: "Natural Mounjaro" rodando → "Brazilian Mounjaro" (mesma âncora, gentílico novo); "Estoque Oculto" rodando → "Estoque Direto"/"Estoque Chinês"/"Estoque Terceirizado" ✓ (mesma cabeça, sentido NOVO no complemento); e, desde 14/08, o sinônimo direto ("Influenciador Anônimo") também é jogada válida. "É muito mais inteligente."
- **T9 · EQUILÍBRIO DA CURIOSIDADE `[CANÔNICO — Derick, 07/08]`:** os dois extremos matam. Autoexplicativo (entende TUDO de cara, loop não abre: "Arquivos em Dólar" = "IA que cria artes" em vez de "Social Media IA") ✗ · desconectado (não entende NEM minimamente: "Arquivos PIX") ✗ · equilíbrio ✓: entende a CATEGORIA ("uma brecha dentro do Google") e pergunta "o que é? como funciona? por quê?". Corolário: cabeça banal 0× no corpus (máquina/fábrica) não morre no T2 — juízo = dia-a-dia + imagem + época.
- **T4c · ÉPOCA `[CANÔNICO]`:** a imagem conversa com o que o mercado quer HOJE (renda extra 2026: IA/sistema; "Máquina/Fábrica de Dólar" = era Códigos Lucrativos 2023). Estrutura boa + época errada = reprova. Ler a onda nas peças RECENTES do acervo.
- **REGRA DO MEIO `[CANÔNICO]`:** brecha/loophole/atalho/falha apontam pro MEIO de ganhar (lotérica, TikTok, Shopee, Google) — NUNCA pro prêmio ("Brecha do Dólar" morre: ela quer GANHAR o dólar, não explorar uma brecha nele).

## As 3 Técnicas de Criação `[CANÔNICO — doc do Derick]` (de onde vem a matéria-prima)

1. **MECANISMO VIRAL** — elemento popular JÁ associado pelo público a um mecanismo que promove o benefício → usa o elemento no nome E o MESMO mecanismo na VSL. **A associação precisa ser EVIDENCIADA** (virais/posts/artigos + anúncios do nicho com o elemento + mecanismo já validado no nicho) — trocar só o ingrediente numa arquitetura vencedora sem a associação NÃO funciona (lição dos copycats do Banana Trick). Elemento popular por nicho: saúde/corpo/beleza → ingrediente/receita/alimento; renda extra/biz-opp → ferramenta, empresa, plataforma, sistema, algoritmo, modelo de negócio, lei.
2. **PARADOXO** — [fato/senso comum] + [grupo com crença/preconceito de que não sofre] + [comportamento que viola o senso comum] → pergunta paradoxal "o que ele sabe que eu não sei?" cuja ÚNICA resposta é o chiclete (Rice Hack, Ice Hack, Truque das Lésbicas). Atemporal.
3. **TIMING** — evento real acontecendo AGORA rouba a atenção pro tema → endereçar ao mecanismo (Robô do PIX = P.Q. dos influenciadores + PIX + rifas). Tende a gerar chiclete de MUP (notícia é sobre problema). EXPIRA — e o vencedor de timing de ontem vira inimigo varrido de hoje (T8 temporal).

## Arquitetura de Slots `[CANÔNICO — doc do Derick]` (como montar)

- **MUS:** `[Elemento Popular OU Grupo/Pessoa da Pergunta Paradoxal]` + UM de: `[Termo de Formato do Conteúdo/Informação]` (Hack, Robô, Lista, Tônico, Loophole) / `[Associação à P.Q.]` (Brasileiro) / `[Intensificador de Benefício]` (Bariátrico) / `[Quebra de Objeção]` (Anônimo, Natural, de $1, Oculto).
- **MUP (geralmente só saúde):** `[Vilão do corpo]` + `[Intensificador Visual de Medo/Dor]` (Tóxica, Gordurosa) OU `[Qualificador de Período/Nacionalidade/Localidade]` (Noturna, Americano, Anal).
- O slot-2 segue a LINHA DO NICHO (§4b da teoria). As anatomias A1-A9 abaixo são o catálogo de instâncias.

## As 9 anatomias de montagem (da teoria; A10 morreu no T0)

A1 `[truque/hack/ritual] + [ingrediente/objeto banal]` · A2 `[truque/hack] + [portador do segredo]` · A3 `[âncora do dominante] + [gentílico/palavra clínica]` · A4 `[objeto de dinheiro/arquivo banal] + [atributo de função]` · A5 `[papel] + [anônimo/trend]` · A6 `[substância do corpo] + [tóxica]` (MUP) · A7 `[predador visual do cotidiano]` (MUP) · A8 `[função corporal] + [resultado]` (Mecanismo da Função) · A9 `[recurso REAL da plataforma] + [status]`. Cabeças POR NICHO (a contagem "do mercado inteiro" engana — usar a tabela do §4b da teoria): renda extra → papel (3) e sistema/objeto-de-dinheiro (**truque como cabeça principal: 0/8** — o chiclete canônico da FCC é a Lista de Favoritos, não "Truque dos Formatos Validados"); sexual → truque/hack (4/5); emagrecimento → ingrediente+trick/hack e âncora do dominante; beleza → mista. **fórmula/receita/sistema/protocolo: 0 como cabeça** (são as palavras GENÉRICAS do produto na fala — não batizam).

## Passo a passo

1. **Ler** `criacao-de-nomes-chicletes.md` (doc do Derick) + `teoria-do-nome-chiclete.md` + linha do nicho no acervo (direção dos principais) → decidir: um nome ou par MUS+MUP? qual é o principal?
2. **Matéria-prima = rodar as 3 TÉCNICAS sobre o briefing:** (a) Mecanismo Viral — que elemento popular do nicho já é associado ao mecanismo? montar a CADEIA DE EVIDÊNCIA; (b) Paradoxo — que fato × grupo × violação existe? (c) Timing — que evento real está roubando atenção agora? (lembrar: tende a MUP e expira).
3. **Verificar contexto** das palavras candidatas: `vocabulario_do_nicho(nicho, termos=[...])` — contagem + LEITURA dos exemplos. Sentido dominante ≠ sentido necessário → palavra fora.
4. **Montar 15-30 candidatos** pela Arquitetura de Slots (slot-2 na linha do nicho, §4b), usando as 9 anatomias como catálogo de instâncias. **COBERTURA DAS 3 TÉCNICAS obrigatória `[Derick, 07/08 — "senti falta de nomes baseados em paradoxos"]`:** a rodada tem que conter candidatos nascidos de CADA técnica (Mecanismo Viral · Paradoxo · Timing quando houver) — no paradoxo, o slot-1 vira o GRUPO portador da pergunta paradoxal (Truque das Francesas/dos Fuzileiros), que carrega a prova embutida.
5. **Portões T0-T8** em todos. T1, T2-contexto e T5 matam a maioria.
6. **Entregar 3-5 finalistas** com: a imagem que cada um forma (1 frase) · classe (MUS/MUP/Função) · técnica de origem + slots · associação com evidência · contagem+contexto das palavras · riscos declarados (T8 inclusive) · recomendação. **Todos PROVISÓRIOS.**
7. Usuário martelou → nome entra na ficha-mestra (imutável) e nas peças que usam nome chiclete (Lei 54, alinhada na 1.1.0).

## Checklist antes de entregar

- [ ] Doc do Derick + teoria lidos nesta conversa; linha do nicho olhada no acervo
- [ ] Cada finalista declara a TÉCNICA de origem (Mecanismo Viral/Paradoxo/Timing) e, se Mecanismo Viral, a cadeia de evidência da associação
- [ ] Par MUS+MUP quando o grupo de nicho exige (corpo/saúde/beleza/sexualidade); um só em dinheiro/relacionamento
- [ ] TODA palavra candidata passou por contagem + LEITURA DE CONTEXTO (nunca só o número)
- [ ] Cada finalista com os 9 testes na tabela e riscos declarados
- [ ] Colisões/ecos do T8 DECLARADOS como ⚠ recomendação (candidato fica na lista; usuário decide) — nunca removidos por conta própria
- [ ] Termo em inglês só se já circula no dia-a-dia BR
- [ ] Todos marcados PROVISÓRIOS; nenhum vai pra peça sem martelo do usuário

## Lacunas conhecidas

- Sem dados de performance por nome — os testes dizem o que os nomes de peças performando têm em comum; a régua final é o mercado.
- O sentido dominante de uma palavra pode variar por sub-nicho/época — o contexto vem do acervo ATUAL; acervo desatualizado = contexto desatualizado.

## PROCESSO EM 4 TABELAS `[CANÔNICO — Derick, 10/08/2026 — correção da rodada Perfis em Dólar]`
A geração de candidatos NÃO é livre — segue 4 tabelas obrigatórias, TODAS presentes no documento entregue:

**TABELA 1 — BANCOS DE TERMOS POR TÉCNICA (uma sub-tabela por técnica de criação).** Para cada técnica (1-Mecanismo Viral · 2-Paradoxo · 3-Timing), listar o MÁXIMO de termos utilizáveis, organizados por tipo de slot: objetos-meio · papéis (com desejo/status — T3) · atributos de dinheiro · associações · quebras de objeção/paradoxo · elementos de época. Cada termo entra com evidência/contagem quando houver (`vocabulario_do_nicho`; contagem pendente = declarada). Termos já mortos por regra conhecida entram RISCADOS com o motivo (ex.: robô = eco robô-do-PIX; automático = época 2023) — pra rodada não os redescobrir.

**TABELA 2 — COMBINAÇÃO CRUZADA.** Cruzar TODOS os termos dos bancos entre slots compatíveis (objeto+atributo · objeto+associação · objeto+quebra · papel+quebra · papel+associação …) formulando uma variedade ENORME de nomes possíveis (dezenas — nunca meia dúzia). Cada linha: nome · slots de origem · técnica-mãe.

**TABELA 3 — AVALIAÇÃO DE TODOS.** Cada combinação da Tabela 2 passa pela bateria em forma compacta: veredito (✓ finalista · ✗ morto) + o TESTE que matou e o motivo em uma linha (T0/T2/T3/T4/T7/T8/T9/Regra do Meio). Nenhuma linha sem veredito.

**TABELA 4 — TOP 10.** As 10 melhores aprovadas, ranqueadas, com os testes-chave abertos, riscos declarados e a recomendação ⭐. Nome final é decisão do usuário → IMUTÁVEL na ficha-mestra.

**LEI DO SINGULAR `[CANÔNICO — Derick, 10/08/2026]`: o nome chiclete NUNCA é plural.** Batiza-se O mecanismo — UMA coisa. Na Tabela 2, todo candidato nasce no SINGULAR; candidato que só funciona no plural morre; os que convertem são re-testados no singular (a conversão pode mudar a pontuação — caso da linha "Perfis→Perfil", que perdeu pontos na rodada de origem). Observação de inventário: o MERCADO tem batismos plurais (Arquivos Remunerados, Códigos Lucrativos) — isso descreve o mercado, não a nossa regra (mesmo padrão da Lei 54).

**REGRA DAS FAMÍLIAS DE RELACIONADAS `[CANÔNICO — Derick, 10/08/2026 — correção da rodada v2]`:** cada palavra-âncora do mecanismo ABRE a sua família inteira na Tabela 1 — sinônimos, vizinhas, gírias/VOC e variações (ex.: comissão → pagamento · salário · cachê · patrocínio · royalties · repasse · depósito · mensalidade · bônus; dólar → da gringa · importado · internacional · do exterior · dolarizado). Palavra do mecanismo com relacionadas não listadas = Tabela 1 INCOMPLETA, rodada reprovada. Cada termo de atributo/quebra é cruzado com TODOS os objetos compatíveis na Tabela 2 (termo que aparece em uma única combinação = cruzamento não exaurido). A avaliação pode viver como colunas da própria tabela de combinação — nenhuma linha sem veredito.

Regras que continuam valendo por cima: cobertura das 3 técnicas na geração · Regra do Meio · T8 consultivo (colisão flag, usuário decide) · contagens pendentes declaradas.
