# Nome chiclete 1.3.0: o alinhamento à ontologia

**Base:** a 1.1.0 que os membros receberam (`client/skills/pessoal-58deff70/DerickAI-Skills06-11-v1.1.0/08-nome-chiclete/`).
**Pedido:** otimizar, e não alterar (rodada de alinhamento, A1 a A11); depois, a fusão com o padrão ouro e as correções do caso de saúde (F1 a F6, no fim). O fluxo (Etapas 0 a 7), as perguntas ao usuário, os portões e a saída continuam os mesmos; só
mudou o que contrariava a ontologia do método e entraram pequenos acréscimos. Cada item diz o que era, o que ficou, a regra da
ontologia que o justifica (o arquivo do conceito, em `system/ontology/concepts/03-copywriting/`, e o id da regra) e o efeito
esperado no nome que a skill entrega, com um exemplo.

**Os conflitos levantados antes, conferidos na 1.1.0:**

| Conflito | Existe na 1.1.0? | Onde ficou |
| --- | --- | --- |
| Os estilos Trick / Sexy Opportunity / Authority / System contra núcleo + modificador | Os estilos não existem na 1.1.0 (eram de um pacote que não foi para os membros). O conflito equivalente existe: a "arquitetura de slots, cabeça + complemento" (`referencias/metodo-completo.md:128-166` da 1.1.0) | A1 |
| A regra das "duas palavras" | Não existe na 1.1.0 | A11 (só um aviso na lista do que foi revogado) |
| A Sexy Opportunity batiza a função | Não existe na 1.1.0, que já dizia que a função isolada não é alvo (`SKILL.md:30` da 1.1.0) | A3 (acréscimos para manter isso firme) |
| O mecanismo da oportunidade omitido | Existe (`SKILL.md:25-30` da 1.1.0; o esquema só aceita `mp` e `ms`) | A2 |
| Os vetos do 027 que a skill não aplica | Existe: a 1.1.0 não tinha os vetos do produto e da compra, do dinheiro, da piada, de fora da ideia e do "só o que a pessoa já sente", nem a saturação, nem o item comum, e julgava cada nome sozinho pelos testes de qualidade | A4 a A9 |

---

## A1. A arquitetura: da antiga "cabeça + complemento" para núcleo + modificador

- **O que era:** `referencias/metodo-completo.md` §5 (1.1.0) ensinava a arquitetura antiga, "cabeça + complemento", com Truque, Ritual, Método, Sistema e Protocolo como "cabeças" e o ingrediente como "complemento". O candidato não era registrado em peças com tipo.
- **O que ficou:** §5 da `referencias/metodo-completo.md` ensina núcleo + modificador, com os tipos da ontologia e a regra para achar o núcleo (tire a palavra de ação, o preço e os números; em português, o primeiro substantivo; em inglês, o último); os moldes por alvo e as palavras do método estão em `referencias/mesa-moldes-e-filtros.md`, seção 2. A Etapa 3 do `SKILL.md` manda registrar núcleo e modificador, com o tipo, em cada candidato; peça sem tipo vira "tipo novo (candidato)". O modelo da entrega e o esquema ganharam esses campos.
- **Regra:** `027-sticky-name.md` (propriedades `core_word` e `modifier_word`; relações `core_type` e `modifier_type`; "Como reconhecer e classificar", passos 3 e 4); `038-sticky-name-core-type.md`; `039-sticky-name-modifier-type.md`.
- **Efeito esperado:** a "cabeça" da 1.1.0 aparecia invertida. Antes: "Truque da Cadeira" = cabeça "Truque" + complemento "da Cadeira". Depois: núcleo "Cadeira" (elemento popular) + modificador "Truque" (formato da informação). A mesa passa a variar o núcleo (a coisa que dá o poder ao nome), e não só a palavra de formato, e o nome sai no mesmo formato da ficha nova da dissecação ("Núcleo do nome: [tipo] ([palavra]). Modificador: [tipo] ([palavra])").

## A2. O mecanismo da oportunidade como alvo do nome

- **O que era:** só MP e MS (`SKILL.md:25-30` da 1.1.0); a âncora e o esquema só aceitavam `mp` ou `ms`; em renda extra, só o MS.
- **O que ficou:** o nome pode batizar o MP, o MS ou o mecanismo da oportunidade, inteiro ou uma parte, e nunca o acontecimento que abriu a oportunidade (`SKILL.md`, seção 1, Etapas 1 e 5; `referencias/metodo-completo.md` §2; o esquema aceita `oportunidade` em `candidatos`, `aprovados` e na âncora; o modelo da entrega tem a tabela "Candidatos — Oportunidade").
- **Regra:** `027-sticky-name.md` (definição; R-STICKYNAME-01; relação `names` → `opportunity-mechanism`); `033-opportunity-mechanism.md` (propriedade `sticky_name`: "nunca nomeia o acontecimento").
- **Efeito esperado:** numa VSL de renda extra em que as marcas passaram a pagar pessoas comuns por vídeos, antes o nome só podia ir para o método (o MS); agora "Influenciador Anônimo" pode batizar a própria oportunidade, e um nome do acontecimento ("A Queda dos Influenciadores") cai no referente.

## A3. A função nunca recebe nome; o protocolo é batizado inteiro

- **O que era:** a 1.1.0 já dizia que a função isolada não é alvo (correto). Faltava dizer como nomear um protocolo pelo que ele faz sem cair na função, e o teste "Referente" listava "função" entre os referentes possíveis (`SKILL.md:175` da 1.1.0).
- **O que ficou:** o teste 4 da Etapa 4 tira a função dos referentes; a Etapa 1 traz a regra do protocolo inteiro; a lista "O que não é automaticamente Nome Chiclete" ganhou "nome da função" e "nome do acontecimento"; `exemplos/exemplo-comentado.md` ganhou o caso 5; a Etapa 0 trata como descritivo um nome da função que a dissecação marque como chiclete.
- **Regra:** `034-function-mechanism.md` (R-FUNCTIONMECHANISM-03); `027-sticky-name.md` (R-STICKYNAME-01 e R-STICKYNAME-06).
- **Efeito esperado:** antes: "Reset do GLP-1" com o referente "reativar a produção natural de GLP-1" (a função) podia passar. Depois: o mesmo nome só passa com o referente "a receita caseira que faz o corpo voltar a produzir GLP-1" (o MS); e um nome que cobre só a fase 1 de um protocolo de quatro fases é marcado como parte, ou trocado por um que cubra o protocolo.

## A4. O veto do produto e da compra, na leitura ampla

- **O que era:** só "nome do produto ou protocolo comercial" não é nome chiclete (`SKILL.md:185` da 1.1.0).
- **O que ficou:** o veto V1 inteiro (o formato do produto pronto, a loja ou marca, a palavra de compra, o nome do produto da VSL), com as exceções (o jeito de usar em casa, a solução dominante que o núcleo imita, a loja com preço baixo, o preço sozinho) — `referencias/mesa-moldes-e-filtros.md`, seção 3; Etapa 0 recupera o nome e o formato do produto, se já existem (sem pergunta nova); `exemplos/exemplo-comentado.md`, caso 4.
- **Regra:** `027-sticky-name.md` (R-STICKYNAME-01, veto V1, partes a a d).
- **Efeito esperado:** numa VSL de goma de vinagre de maçã, antes "Truque da Goma" passava (não é o nome do produto). Depois cai no V1a, e o nome vai pela receita caseira: "Truque do Vinagre de Maçã".

## A5. Os outros vetos: dinheiro, piada, fora da ideia, só o que a pessoa já sente

- **O que era:** não existiam. A 1.1.0 só tinha testes de qualidade, sem eliminação clara.
- **O que ficou:** V2, V3, V5 e V6 em `referencias/mesa-moldes-e-filtros.md`, seção 3, cada um com o que não conta; a Etapa 4 do `SKILL.md` manda rodar os vetos em cada nome sozinho, antes de comparar.
- **Regra:** `027-sticky-name.md` (R-STICKYNAME-11, R-STICKYNAME-03, R-STICKYNAME-05, R-STICKYNAME-12; a tabela das camadas: "uma pergunta de sim ou não por veto, para cada nome sozinho, antes da comparação").
- **Efeito esperado:** saem da mesa, antes de qualquer comparação: "Truque do Sal de $200" em saúde (V2b, valor alto), "Oração dos 10 Mil" na lei da atração (V2a), "Bactéria Gulosa" (V3a, traço de caráter), "Intestino Peneira" (V3c, o órgão vira objeto) e "Pele de Vidro" (V6, é só o resultado que a pessoa já quer).

## A6. A palavra que o público talvez não conheça vai para o usuário

- **O que era:** o teste 3 ("as palavras são reconhecíveis e faláveis para o público?") era julgado pelo modelo.
- **O que ficou:** o veto V4 é checagem do usuário: o modelo marca a palavra em dúvida e não corta; conta como conhecida a palavra que o público ouve no dia a dia do nicho, mesmo técnica (`referencias/mesa-moldes-e-filtros.md`, seção 3; Etapa 4 e Etapa 6 do `SKILL.md`; coluna própria no modelo da entrega; campo `palavra_para_usuario_julgar` no esquema).
- **Regra:** `027-sticky-name.md` (R-STICKYNAME-04, `check: human`: nos testes do método, o modelo derrubou nomes bons por achar que o público não conhecia a palavra).
- **Efeito esperado:** numa VSL de diabetes, "Truque da Berberina" não some sozinho; vai para o usuário com a pergunta "o seu público conhece 'berberina'?". Se não conhece, o usuário corta, e a comparação já tende a preferir "Truque da Canela" (item comum).

## A7. Escolher comparando dois a dois, e não julgando cada nome sozinho

- **O que era:** os testes de qualidade T0 a T8 eram aplicados a cada nome sozinho para "recomendar os melhores" (`SKILL.md:168-180` e `referencias/metodo-completo.md` §6 e §10 da 1.1.0).
- **O que ficou:** T0 e T1 viraram vetos; T2 a T8 e as forças F1 a F9 entram só na comparação dos nomes que passaram nos vetos, dois a dois, nas duas ordens, somando as vitórias; mesmo núcleo → decide a construção; núcleos diferentes → decide o que dá mais vontade de saber, é mais fácil de lembrar e é mais crível como descoberta (`referencias/mesa-moldes-e-filtros.md`, seção 4; `referencias/metodo-completo.md` §6 e §10). Quem compara é o próprio modelo, com os critérios escritos.
- **Regra:** `027-sticky-name.md` (R-STICKYNAME-21 e 22; R-STICKYNAME-07 e 13 a 20; "um nome isolado só passa pelos vetos; as forças não se aplicam a um nome sozinho").
- **Efeito esperado:** entre "Egg Trick" e "Bedtime Egg Trick" (mesmo núcleo), antes os dois ganhavam notas parecidas nos testes; agora a construção decide: "Bedtime" é um detalhe de uso que trabalha (F1, F5), e o nome de três palavras ganha. O número de palavras deixa de decidir.

## A8. O item comum e acessível, como força da comparação

- **O que era:** não existia.
- **O que ficou:** as definições de item comum, detalhe de uso e segundo elemento forte (`referencias/mesa-moldes-e-filtros.md`, seção 2, "As palavras do método"); a seção 4 do mesmo arquivo; a tendência medida na Etapa 5 (em saúde, quando a solução é um item comum, o nome dele com um detalhe de uso costuma ganhar de um nome de vilão). **Na ontologia isto é força, e não veto:** pesa na comparação e não derruba um nome.
- **Regra:** `027-sticky-name.md` (camada 1, definições; R-STICKYNAME-07, R-STICKYNAME-16, R-STICKYNAME-20, R-STICKYNAME-21).
- **Efeito esperado:** numa VSL americana de emagrecimento, "Bedtime Egg Trick" (o ovo que a pessoa tem em casa, com a hora de uso) ganha de "Natto Trick" (um item que o público não reconhece nem sabe onde comprar), e de "Kitchen Trick" (a categoria no lugar do item, F9).

## A9. A saturação, à parte e com período

- **O que era:** só a colisão com nome de concorrente ativo e o teste T8 (época/contexto).
- **O que ficou:** cada finalista leva o campo "saturado: sim/não" com o período, tirado da tabela do método (`referencias/mesa-moldes-e-filtros.md`, seção 6); a saturação não muda a comparação; o usuário decide se o nome saturado fica de fora (Etapas 4 e 6 do `SKILL.md`; coluna no modelo da entrega; campos `saturado` e `saturado_periodo` no esquema). A tabela traz o modificador específico que entra no lugar do saturado.
- **Regra:** `027-sticky-name.md` (R-STICKYNAME-08 e a tabela "O que está saturado").
- **Efeito esperado:** "Mounjaro Natural" continua podendo aparecer (a forma é boa), mas sai marcado "saturado: sim (2025 a 2026)", e a mesa traz o modificador específico como alternativa ("$2 Walmart Mounjaro", com preço e lugar).

## A10. O nome nunca toma o lugar do mecanismo

- **O que era:** "Ele não substitui o mecanismo. Ele o embala." (`referencias/metodo-completo.md` §1 da 1.1.0), sem dizer o que isso muda no registro; a Etapa 7 salvava "mecanismo→nome".
- **O que ficou:** `SKILL.md`, seção 1 e Etapa 7: o mecanismo continua registrado pela descrição; o nome vai à parte e nunca entra nas premissas, na conclusão ou na linha causal; o mesmo no modelo da entrega e em `referencias/metodo-completo.md` §1.
- **Regra:** `035-solution-mechanism.md` (propriedade `core`: "o nome chiclete só batiza o núcleo e nunca o substitui"); `027-sticky-name.md` (`distinct_from` e a relação `names`).
- **Efeito esperado:** depois de aprovado o nome, a premissa 2 continua "a única forma de estimular o GLP-1 é uma combinação de 3 ingredientes que…", e não "a única forma é o [nome chiclete]"; o nome fica só no campo do nome.

## A11. Outros acertos menores

- **A língua do país (R-STICKYNAME-10):** o nome se julga na língua do país onde a VSL roda (Etapa 0 registra país e língua; teste 3 da Etapa 4). Efeito: para os EUA, "Water Rice Trick" é julgado em inglês, e não pela tradução "Truque da Água de Arroz".
- **A big idea (`027-sticky-name.md`, definição e relação `big_idea`; `026-big-idea.md`, R-BIGIDEA-03):** o nome sai da Big Idea (elemento-chave + ângulo = posicionamento), e não de uma ideia solta (Etapas 0 e 2; `referencias/metodo-completo.md` §1 e §8). Efeito: numa VSL de ângulo de conspiração sobre a indústria do açúcar, o nome do MP vem desse ângulo ("Bactéria Diabética"), e não de uma imagem solta.
- **Renda extra (`027-sticky-name.md`: "renda extra ainda segue as regras anteriores"):** os vetos e a comparação foram aprovados para saúde e lei da atração; em renda extra valem T0, T1, V1, o protocolo inteiro, a saturação, a grafia fixa e a língua, e o resto serve de guia (`referencias/metodo-completo.md` §3). Entrou também a regra de renda extra do método (teste 7 do vault, 10/10/2026): o nome é feito sobre o que trabalha pela pessoa, e não sobre uma profissão (§3). Efeito: "Estoque Oculto" em vez de "Revendedora Online".
- **O que não é veto (`027-sticky-name.md`, "O que não é veto"):** a lista entrou em `referencias/mesa-moldes-e-filtros.md`, seção 3, para nenhum nome cair por ter três palavras, um número, um órgão ou uma pessoa famosa.
- **O termo popular que é cultura:** "Fonte da Juventude" entrou na lista do que não é nome chiclete (lição de escrita do método, 10/10/2026; ainda não é regra da ontologia).
- **"Número fixo de palavras"** entrou na lista do que foi revogado (`027-sticky-name.md`, histórico da v0.6.0: saiu a antiga regra 02 do 027, a do número de palavras).
- **As peças do método:** a seção 3 do `SKILL.md` lista as peças `conceitos/…` que a skill pede com `consultar_metodo`, cada uma no passo em que entra; o que elas exigem também está escrito em `referencias/metodo-completo.md` e `referencias/mesa-moldes-e-filtros.md`, para a skill não depender de memória.

## O que não mudou

O fluxo (Etapas 0 a 7), os portões A, B e C, o que a skill pergunta ao usuário, a regra de não nomear o MP em renda extra, a âncora principal
por consciência e Big Idea, a mesa diversa de 6 a 12 candidatos, as três técnicas (Mecanismo Viral, Paradoxo, Timing), o amplificador,
a colisão e a ressonância, e os campos obrigatórios do esquema (`mecanismos`, `candidatos`, `status`).

---

# A fusão (rodada B4): o padrão ouro e as correções do caso de saúde

**Fontes:** a base é a 1.1.0 dos membros; do padrão ouro (a versão do Mac, que nunca foi para os membros) entrou só o método que funciona e não contraria a ontologia; as 22 correções do nome chiclete numa campanha de saúde (`analise/correcoes-case002.md`, checagens K22 e K30 a K34) viraram regra escrita com o exemplo errado e o certo. Nada de nome de cliente nem de especialista: os nomes aprovados na campanha aparecem pela forma ([veneno] + [neural]).

## F1. A mesa do mercado antes de gerar (padrão ouro; K22 corrigida; COR-046)
- **O que era (1.1.0):** "repertório é fonte de ressonância", sem um passo próprio; gerava-se a partir das três técnicas.
- **O que ficou:** a Etapa 2 começa pela mesa do mercado (`referencias/mesa-moldes-e-filtros.md`, seção 1), com núcleo, modificador, fonte e período. **A fonte é o mesmo tipo de nicho:** em saúde, beleza e relacionamento, VSLs desses nichos (renda extra não serve de base); em renda extra e outros nichos de ganhar dinheiro, minerar VSLs de renda extra é obrigatório; biblioteca de anúncios de DTC não é fonte.
- **Regra:** `027-sticky-name.md` R-STICKYNAME-18 e R-STICKYNAME-21; K22 (corrigida em 14/10/2026). A regra do padrão ouro "nunca use renda extra" valia para todos os nichos e ficou só para saúde, beleza e relacionamento.
- **Efeito:** antes, a rodada de uma VSL de dor crônica saiu de metáforas inventadas ("Fogo Escondido"); depois, ela parte dos padrões do mercado de saúde ([vilão] + [onde age]).

## F2. Gerar só nos moldes que convertem (padrão ouro; COR-043, 044, 053, 065 a 067)
- **O que ficou:** a tabela de moldes por alvo (MP, MS com um ativo, MS protocolo, oportunidade, metáfora) como núcleo + modificador (seção 2), com: analogia solta não é nome; não forçar "remédio famoso + qualificador" num protocolo; o nome do protocolo cobre o protocolo inteiro; não levar para o nome um ingrediente que o usuário tirou (COR-045); variar a ideia, e não só a forma.
- **Regra:** R-STICKYNAME-01, 06, 07; 038, 039.
- **Efeito:** "Selagem Intestinal" (uma fase), "Morfina Brasileira" e "Ozempic Intestinal" (molde errado para protocolo) não chegam à mesa; entra um nome que diz o que o protocolo inteiro faz ([reset] + [neural]).

## F3. Os filtros eliminatórios, sem as "duas palavras" (padrão ouro; COR-051, 052, 055, 056, 057, 059, 061, 063)
- **O que ficou:** os vetos da seção 3, com os exemplos reais reprovados ("Pele de Vidro", "Bactéria Gulosa", "Intestino Peneira", "Bactéria Furadeira"; "reumática", "dessensibilização", "microfonia" como palavras em dúvida). As palavras simples, fáceis e que soam bem orientam a geração e pesam na comparação ("Fio Desencapado", "Termostato", "Fusível", "Sentinela" perdem por som e tamanho).
- **Contradições resolvidas pela ontologia:** o padrão ouro e as checagens K30/K31 diziam "duas palavras" / "no máximo 2 ou 3 palavras" e um "teste dos 10 brasileiros" cortado por código ou pelo modelo. O 027 v0.6.0 retirou o número de palavras (saiu a antiga regra 02 do 027; R-13: decide cada palavra trabalhar) e fez da palavra desconhecida uma checagem humana (R-STICKYNAME-04, `check: human`). Ficou: o modelo marca a palavra em dúvida e o usuário decide; o tamanho pesa na comparação.

## F4. O julgamento comparando dois a dois, feito pelo próprio modelo (padrão ouro; K33)
- **O que era no padrão ouro:** um modelo juiz externo, com notas por nome; o membro não tem esse juiz.
- **O que ficou:** a comparação da seção 4, nas duas ordens, com os critérios escritos, feita pelo modelo da conversa; os vetos antes, nome a nome.
- **Regra:** R-STICKYNAME-21 e 22.

## F5. Nunca encher a mesa com nome fraco (padrão ouro; COR-053, 054, 058, 062, 065)
- **O que ficou:** seção 5: só os nomes fortes vão ao usuário; rodada sem acerto volta com ideias novas, e não com sinônimos; a linha que o usuário aponta guia a rodada seguinte; nenhuma técnica atribuída ao usuário; todas as opções antes da recomendação.
- **Efeito:** depois de "legalzinho, mas ainda não é marcante", a próxima rodada troca o núcleo, em vez de trazer variações da mesma palavra.

## F6. A saturação não corta o nome (K32; COR-050)
- **O que ficou:** "já existe" é colisão, e "gasto" é saturação: os dois são sinalizados, e nenhum corta (seção 6). Na campanha, a IA tinha cortado como "saturado" justamente o nome que o autor do método escolheu.

## O que não entrou
- **COR-064 ("deixa que eu decido o que vai acontecer na VSL", K48):** retirada pelo autor do método; não vira regra. O portão B (a escolha é do usuário) já cobre o essencial.
- A cópia da ontologia de 25/09, as regras inteiras do padrão ouro como leitura obrigatória, o modelo juiz externo, nomes de cliente e de especialista, e o exemplo `tipos-de-sticky-name` (taxonomia antiga, que o servidor deixou de servir).
- O "~60% já estava escrito" do padrão ouro: o número certo é 29% (47% contando o que já tinha sido dito na conversa), e é esse que a seção 0 do `SKILL.md` usa.

---

# As decisões do Derick (14/10/2026, itens 1 a 9 da página "Decisões da 1.0.50")

Valem acima do que a 1.3.0 fazia até aqui (fonte: `system/releases/derickai-1.0.50/analise/decisoes-respostas-derick.md`).

- **D1. A palavra em dúvida (B):** o nome com palavra que o público pode não conhecer sai da mesa direto, como ele fez com "reumática". Desfaz a A6 (a pergunta ao usuário). Onde: V4 em `referencias/mesa-moldes-e-filtros.md`, seção 3; Etapas 4 e 6 e o checklist do `SKILL.md`; `referencias/metodo-completo.md` (lista do revogado); a coluna saiu da tabela de finalistas do `templates/entrega.md`; `palavra_para_usuario_julgar` ficou no esquema só como legado (null). Contraria o `check: human` da R-STICKYNAME-04 no 027: a decisão dele vale acima.
- **D2. O tamanho (A):** a comparação decide; cada palavra precisa trabalhar ("Bedtime Egg Trick" pode ganhar de "Egg Trick"). Já era assim (A7, F3); nada mudou.
- **D3. "Fonte da Juventude" (A):** é cultura, e não nome chiclete. Já estava na lista (A11); nada mudou.
- **D4. VSL sem nome chiclete (A):** nome não é obrigatório; o usuário decide. Etapa 1 do `SKILL.md`: a skill não cria um nome por padrão.
- **D5. Marca de empresa (B, com a regra dele):** "'Vicks VapoRub Trick' é ok, pois está falando de algo comum, popular, que a pessoa conhece e já usa. 'Natural Mounjaro' também, pois fala de um medicamento caro, mas de qualidade, insinuando uma alternativa natural. O que não pode é falar algo que envolva o nome do produto que será vendido ou a ideia de que vai vender algo." **Regra nova no V1** (`referencias/mesa-moldes-e-filtros.md`, seção 3; lista "O que não é automaticamente Nome Chiclete" do `SKILL.md`): marca conhecida pode estar no nome quando é (a) algo comum e popular que o público já usa, ou (b) algo de qualidade, caro, reposicionado como alternativa barata, natural ou diferente ("$2 Korean Mounjaro"). O veto continua para o nome do produto vendido e para qualquer ideia de venda.
- **D6. Dinheiro no nome em renda extra (A):** é veto. V2 passa a valer para renda extra ("Sistema de R$ 500 por Dia" cai); `referencias/metodo-completo.md`, seção 3.
- **D7. "Truque da banana" (A):** entra na tabela de saturação, a partir de 2026 (`referencias/mesa-moldes-e-filtros.md`, seção 6). Continua não cortando o nome: o campo é à parte.
- **D8. Outros nichos (A):** relacionamento e os outros fora de saúde, lei da atração e renda extra seguem os mesmos vetos e a mesma comparação (Etapa 4 do `SKILL.md`; `referencias/mesa-moldes-e-filtros.md`, seção 6).
- **D9. "Em jejum" (A):** é detalhe de uso e pesa a favor (definição de "detalhe de uso", `referencias/mesa-moldes-e-filtros.md`, seção 2). Fecha a pergunta em aberto do 027 ("em jejum é detalhe de uso ou lembra esforço?").
