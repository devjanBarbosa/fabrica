---
name: nome-chiclete
summary: Cria, compara e seleciona nomes chiclete para o Mecanismo do Problema, o Mecanismo da Solução e/ou o mecanismo da oportunidade depois de mecanismos e Big Idea suficientemente definidos.
description: Use quando o usuário pedir nomes chiclete, nomes de mecanismo, batismos curiosos/memoráveis ou quando mecanismos e Big Idea já estiverem aprovados e o próximo passo for naming. Não use antes de o mecanismo existir, não transforme promessa/benefício em nome por conveniência e não aplique regras rígidas antigas como par obrigatório MP+MS ou nome obrigatório em toda VSL.
version: 1.3.0
tools:
  - listar_arquivos
  - ler_arquivo
  - buscar_web
  - consultar_google_trends
  - listar_tendencias_google
  - consultar_repertorio
  - ler_do_repertorio
  - consultar_metodo
  - salvar_artefato
  - salvar_resultado_estruturado
  - atualizar_tarefa
---

## 0. Correções do método — leia antes de tudo

O nome chiclete foi a etapa mais corrigida numa campanha de saúde (22 correções), e "nome fraco" o erro mais comum de todo o caso; 29% das correções cobravam algo que já estava escrito (47% contando o que já tinha sido dito na conversa). Por isso:

1. Leia inteiros os recursos obrigatórios (seção 3) e, na Etapa 2, o `referencias/mesa-moldes-e-filtros.md`; peça as peças do método (seção 3) no passo em que cada uma entra.
2. Passe as peças, as regras e o molde para todo subagente que usar.
3. Antes de mostrar qualquer resultado, rode o checklist (peça `app/contexto/checklist-entrega`) e o checklist final desta skill (seção 8). Onde ele manda ler a ontologia antiga ou usar uma ferramenta que o app não tem, valem as peças `conceitos/…` e o seu próprio julgamento com os filtros escritos.

Em conflito, vale: decisão explícita do usuário nesta campanha > o método (as peças do servidor e as referências desta skill) > esta skill.

**Em resumo, o processo:** (1) a mesa do mercado primeiro, no mesmo tipo de nicho da campanha; (2) gerar só nos moldes que convertem, como núcleo + modificador; (3) os vetos, para cada nome sozinho; (4) a comparação dois a dois, nas duas ordens, feita por você; (5) a saturação à parte; (6) nunca encher a mesa com nome fraco.

# Skill 08 — Nome Chiclete

## 1. Objetivo e seleção

Nome Chiclete é uma embalagem curta, memorável, visual e curiosa para um mecanismo já pensado. É uma execução da Big Idea: nasce do mesmo elemento-chave, ângulo e posicionamento.

Pode nomear (o mecanismo inteiro ou uma parte dele):

- **MP — Mecanismo do Problema**;
- **MS — Mecanismo da Solução**;
- **o mecanismo da oportunidade**, quando a VSL o usa no lugar do MP (principalmente renda extra): o nome batiza a oportunidade ou a solução que a aproveita, **nunca o acontecimento** que a abriu.

MF continua na explicação do trio, mas a função isolada não é alvo de nome chiclete (pode ter nome descritivo). O nome nunca batiza um sintoma nem o produto. Termo técnico literal e nome de produto não são nomes chiclete. Todo candidato deve identificar explicitamente qual MP, MS ou oportunidade ele batiza, inteiro ou parte.

O nome **não substitui o mecanismo**: o mecanismo é a descrição do que ele é; o nome é só como a copy se refere a ele.

Não existe obrigação atual de nomear os dois, nem de nomear qualquer mecanismo em toda VSL. O objetivo é criar nomes quando eles aumentam curiosidade, compreensão, memorização ou força de comunicação.

### Acione quando

- o trio MP/MF/MS (ou a oportunidade) já existe e o MP, o MS ou a oportunidade precisam de batismo;
- o usuário quer alternativas de naming para um mecanismo;
- existe uma Big Idea aprovada e precisamos escolher qual mecanismo/nome será a âncora principal;
- um nome antigo precisa ser avaliado/refinado.

### Não acione quando

- mecanismo ainda não foi desenvolvido: volte para `mecanismo`;
- a Big Idea ainda está em definição e a escolha do nome depende dela: `conceito-correlacao` primeiro (sem ela, dá para gerar pelo mecanismo, mas a escolha espera);
- o pedido é headline, gancho ou anúncio: isso pertence ao briefing/escrita, embora possa consumir nomes aprovados.

### Regra especial de renda extra

No método atual, **não trabalhar nome chiclete de MP em renda extra**. O naming nesse nicho batiza o MS ou a oportunidade: algo que trabalha pela pessoa, e não uma profissão (`referencias/metodo-completo.md`, seção 3).

---

## 2. Entradas

### Obrigatórias

- MP/MF/MS (ou o mecanismo da oportunidade) aprovados ou suficientemente definidos;
- Big Idea aprovada ou direção clara (elemento-chave, ângulo e posicionamento);
- nicho/mercado e país;
- pesquisa/repertório suficiente para reconhecer linguagem e associações do mercado.

### Opcionais

- nível de consciência pelo qual Lead/Ads devem entrar;
- emoção dominante do mercado;
- nomes vencedores próprios/externos;
- termos culturais/tendências relevantes;
- restrições do usuário (idioma, tom, evitar colisões etc.);
- nome e formato do produto e língua do país da VSL, quando já estão no projeto (Etapa 0; não viram pergunta nova).

### Consciência e âncora

A consciência **não determina qual mecanismo pode ser nomeado**, mas ajuda a escolher qual nome ganha protagonismo:

- entrada problema-consciente pode favorecer MP;
- entrada solução-consciente pode favorecer MS;
- a função ajuda a explicar e escolher o batismo do MP/MS; não recebe um nome chiclete independente.

Isso é decisão contextual, não fórmula fixa.

---

## 3. Recursos

- `referencias/metodo-completo.md` — **obrigatório sempre**. Inclui definição, técnicas de criação, a arquitetura núcleo + modificador, filtros qualitativos, ressonância/colisão/saturação e exemplos de raciocínio sem reativar regras rígidas legadas.
- `referencias/mesa-moldes-e-filtros.md` — ler inteiro quando chegar na Etapa 2: a mesa do mercado, os moldes que convertem, os vetos, a comparação, a saturação e o que tirar de cada exemplo do servidor.
- `templates/entrega.md` — obrigatório.
- `schemas/saida.schema.json` — registro privado opcional.
- `exemplos/exemplo-comentado.md` — consultar para calibrar nome versus promessa/descrição.
- `integracao/dependencias.md` — somente para fontes/ambiente.

Peças do método (pedir com `consultar_metodo`, no passo indicado; nada fica gravado em disco):

| Peça | Quando |
| --- | --- |
| `conceitos/026-big-idea`, `conceitos/033-opportunity-mechanism`, `conceitos/035-solution-mechanism` | Etapa 0 |
| `conceitos/038-sticky-name-core-type`, `conceitos/039-sticky-name-modifier-type` | Etapa 3 |
| `conceitos/027-sticky-name#1` e `#2` (as regras R-STICKYNAME) | Etapa 4 |
| `app/contexto/checklist-entrega` | Etapa 6, antes de mostrar |
| Opcionais: `conceitos/032-problem-mechanism`, `conceitos/034-function-mechanism`; os exemplos `app/exemplos/nome-chiclete/…` (lista e avisos em `referencias/mesa-moldes-e-filtros.md`, seção 7) | quando ajudarem |

Se o servidor não devolver uma peça obrigatória, diga ao usuário: o trabalho segue pelas referências, mas a entrega só pode ser salva como parcial. Não invente o conteúdo da peça.

---

## 4. Etapas

### Etapa 0 — Recuperar mecanismo, Big Idea e decisões já aprovadas

1. Leia MP/MF/MS (ou a oportunidade), cada um pela descrição do que ele é.
2. Leia a Big Idea (elemento-chave, ângulo, posicionamento).
3. Identifique nomes já aprovados/provisórios. Nome da função marcado como chiclete na dissecação vale como nome descritivo.
4. Registre nicho, país e língua da VSL e, se disponível, consciência de entrada; o nome e o formato do produto, se já existem.
5. Não rebatize automaticamente um mecanismo que já tem nome aprovado.

**Resultado:** objetos reais a nomear e contexto de uso.

---

### Etapa 1 — Decidir o que merece nome

Avalie separadamente MP e MS (ou a oportunidade). Use o MF para conferir a ligação entre eles.

Pergunte:

- o mecanismo é comunicativamente importante?
- um nome abriria curiosidade útil?
- o nome ajudaria a visualizar/comprimir algo técnico?
- o público precisa lembrar/repetir essa ideia ao longo da VSL?
- existe risco de o nome complicar mais do que simplificar?

### Regras atuais

- pode nomear nenhum, somente MP, somente MS ou ambos (ou a oportunidade);
- não existe “par obrigatório” universal;
- a âncora principal precisa apontar para MP, MS ou a oportunidade;
- nome chiclete não é obrigatório em toda VSL: se a VSL não tem nome para o mecanismo, o usuário decide se nomeia (a skill não cria um por padrão);
- em renda extra, não criar chiclete de MP;
- protocolo em fases: o nome diz o que o protocolo inteiro faz, e não uma fase (R-STICKYNAME-06).

**Resultado:** lista de mecanismos que realmente serão nomeados.

---

### Etapa 2 — Gerar matéria-prima

**Primeiro, a mesa do mercado** (`referencias/mesa-moldes-e-filtros.md`, seção 1): os nomes que o mercado já usa, no mesmo tipo de nicho da campanha (em saúde, beleza e relacionamento, VSLs desses nichos; em renda extra, minerar as VSLs de renda extra é obrigatório), com núcleo, modificador e padrões. Depois, gere a partir da Big Idea e **só nos moldes que convertem** (seção 2 do mesmo arquivo).

Use três famílias úteis de criação quando forem congruentes:

#### 1. Mecanismo Viral

Usa um elemento popular/reconhecível já associado de alguma forma à função/mecanismo/benefício.

Exige **associação real ou estrategicamente defensável**, não simples troca de ingrediente em fórmula antiga.

#### 2. Paradoxo

Combina elementos que parecem incompatíveis e abrem a pergunta “o que isso sabe que eu não sei?” ou “como isso é possível?”.

#### 3. Timing

Usa mudança/evento/momento histórico ou atual como parte do batismo, quando a temporalidade realmente adiciona força.

Essas técnicas são fontes de matéria-prima, não moldes obrigatórios.

Também pode usar objetos cotidianos, lugares, papéis, ingredientes, comportamentos, animais, rituais, sistemas, fenômenos ou referências culturais quando forem congruentes com o mecanismo. Analogia solta não é nome: a metáfora só entra como objeto concreto que faz o que uma parte do mecanismo faz.

---

### Etapa 3 — Gerar candidatos por mecanismo

Para cada mecanismo selecionado, produza uma mesa diversa de candidatos.

Padrão recomendado:

- 6–12 candidatos por mecanismo quando há exploração real;
- menos quando o usuário quer rodada curta;
- não gerar dezenas de sinônimos do mesmo núcleo: variar a ideia (o item, o povo, a figura, o vilão, a tendência).

Cada candidato deve apontar para **uma coisa nomeável**, não apenas ser uma frase promocional. Registre em cada um: o referente (numa frase), o **núcleo** e o **modificador**, com o tipo de cada um (`referencias/metodo-completo.md`, seção 5).

---

### Etapa 4 — Filtrar qualitativamente

Na ordem do método (`referencias/mesa-moldes-e-filtros.md`, seções 3 a 6):

1. **Vetos primeiro:** uma pergunta de sim ou não por veto, para cada nome sozinho; um SIM derruba (referente; produto ou compra; dinheiro; piada; palavra que o público pode não conhecer; fora da ideia; só o que a pessoa já sente). O nome com uma palavra em dúvida sai da mesa direto; não vira pergunta ao usuário. Os mesmos vetos e a mesma comparação valem em qualquer nicho (saúde, beleza, relacionamento, lei da atração, renda extra e os outros).
2. **Depois, a comparação dois a dois, nas duas ordens**, feita por você com os critérios escritos; os testes abaixo pesam nela e não derrubam um nome sozinho.
3. **A saturação à parte** (sim/não, com período): não muda a comparação e não corta o nome.

Os testes de qualidade (o 1 e o 4 já passaram pelos vetos):

1. **Batismo** — parece nome de uma coisa/mecanismo ou é só descrição/promessa?
2. **Imagem** — forma uma imagem ou categoria mental rápida?
3. **Cotidiano/compreensão** — as palavras são reconhecíveis e faláveis para o público?
4. **Referente** — fica claro o que está sendo nomeado: causador, método, sistema, ingrediente, ritual etc.? (A função sozinha não é referente.)
5. **Associação** — existe elo real/defensável com mecanismo, tendência, crença, paradoxo ou a Big Idea?
6. **Forma oral** — é fácil de falar, repetir e lembrar?
7. **Equilíbrio da curiosidade** — revela categoria suficiente sem explicar tudo nem parecer aleatório?
8. **Época/mercado** — conversa com o mercado atual sem virar escravo de moda passageira?
9. **Colisão** — é idêntico/quase idêntico a nome ativo conhecido? Se sim, sinalizar; não matar automaticamente por sinonímia.

### O que não é automaticamente Nome Chiclete

- termo técnico literal, mesmo quando central na explicação;
- nome do produto ou protocolo comercial, sem um batismo curioso específico do MP/MS;
- nome que soa como o produto ou a compra: o formato do produto pronto, loja, palavra de compra, o nome do produto vendido ou qualquer ideia de venda ("Truque da Goma" numa VSL de goma). Marca conhecida pode ficar quando é algo comum e popular que o público já usa ("Vicks VapoRub Trick") ou algo de qualidade, caro, reposicionado como alternativa barata, natural ou diferente ("Natural Mounjaro", "$2 Korean Mounjaro");
- nome da função, do acontecimento da oportunidade ou só do sintoma ("Pele de Vidro");
- termo popular que é cultura e reforça a eficácia ("Fonte da Juventude");
- slogan;
- promessa/ação frasal;
- benefício solto;
- elogio genérico (“revolucionário”, “gold standard”);
- rótulo vazio de curiosidade (“3 segredos”);
- termo desconectado só porque soa criativo.

---

### Etapa 5 — Escolher âncora principal

Depois de bons candidatos para MP/MS, determine qual **nome** tende a ser a âncora principal da abordagem.

Considere:

- Big Idea;
- consciência de entrada;
- emoção dominante do nicho;
- o que já venceu no mercado;
- qual mecanismo abre a curiosidade mais forte;
- congruência com Lead/Ads futuros.

Heurísticas possíveis, nunca leis:

- saúde dominada por medo pode favorecer MP;
- weight loss/rejuvenation dominados por vergonha/desejo de transformação podem favorecer MS;
- em saúde, quando a solução é um item comum, o nome dele com um detalhe de uso costuma ganhar de um nome de vilão (R-STICKYNAME-21);
- exceções são normais.

**Resultado:** recomendação de âncora + candidatos secundários.

---

### Etapa 6 — Portão do usuário

O nome sai **provisório** até o usuário martelar.

Apresente:

- só os candidatos que passaram nos vetos e ficaram no topo da comparação, por mecanismo, com referente, núcleo e modificador (nunca encher a mesa com nome fraco; se nenhum ficou forte, diga e volte com ideias novas);
- top 1–3 recomendados de cada grupo;
- âncora principal sugerida;
- rationale curto;
- colisões/riscos relevantes e a saturação (sim/não, com período).

O usuário pode:

- aprovar um nome;
- combinar partes;
- pedir nova rodada;
- decidir não nomear aquele mecanismo.

Não inserir nome provisório na escrita final como se estivesse aprovado.

---

### Etapa 7 — Persistir

Depois da aprovação:

1. Salve o documento humano.
2. Salve estrutura privada com mecanismo→nome e âncora principal; no documento, a seção "Nomes canônicos" na forma do `templates/entrega.md`. O mecanismo continua registrado pela descrição; o nome vai à parte, nunca nas premissas, na conclusão ou na linha causal.
3. Atualize tarefa: próximo passo = Briefing.
4. Preserve exatamente a grafia aprovada; não criar sinônimos posteriormente sem pedido.

---

## 5. Portões

### Portão A — mecanismo insuficiente
Não criar naming antes de saber o que está sendo nomeado.

### Portão B — seleção do usuário
Naming é uma decisão de martelo. Não transformar recomendação em aprovação automática.

### Portão C — imutabilidade pós-aprovação
Uma vez aprovado dentro da campanha, preservar o nome na continuidade. Mudança posterior precisa ser explícita.

---

## 6. Saída

Use `templates/entrega.md`.

Obrigatório:

1. mecanismos disponíveis;
2. decisão sobre quais serão nomeados;
3. candidatos separados por MP/MS/oportunidade, cada um com seu referente explícito, núcleo e modificador;
4. rationale curto;
5. vetos e comparação dos finalistas;
6. âncora principal recomendada;
7. relação com consciência/Big Idea quando relevante;
8. colisões/riscos e saturação;
9. decisão necessária;
10. depois da aprovação: nomes canônicos e próximo passo.

---

## 7. Persistência e continuidade

- Não regenerar nomes já rejeitados sem nova razão.
- Não mudar nome aprovado por “variedade literária”.
- Repertório é fonte de ressonância e diferenciação, não prisão a cabeças rígidas.
- Se consultar web para colisão, preserve fonte/URL; ausência na busca não prova inexistência universal.

---

## 8. Checklist final

- [ ] O mecanismo já existia antes do naming?
- [ ] Não apliquei par MP+MS obrigatório?
- [ ] Fiz a mesa do mercado no mesmo tipo de nicho antes de gerar?
- [ ] Cada nome aponta explicitamente para MP, MS ou a oportunidade, sem confundir função, acontecimento, sintoma, termo técnico e nome de produto?
- [ ] Rodei os vetos em cada nome sozinho e comparei os que passaram, dois a dois, nas duas ordens?
- [ ] Registrei núcleo e modificador, marquei a saturação à parte e tirei da mesa o nome com palavra que o público pode não conhecer?
- [ ] Só mostrei nomes fortes, e o nome não tomou o lugar da descrição do mecanismo?
- [ ] Não tratei chiclete como obrigatório em toda VSL?
- [ ] Em renda extra, evitei chiclete de MP?
- [ ] Cada finalista nomeia uma coisa/mecanismo e não apenas uma promessa?
- [ ] Há imagem/compreensão/associação suficientes?
- [ ] O nome abre curiosidade sem ser totalmente obscuro ou autoexplicativo?
- [ ] Considerei a Big Idea e a consciência para recomendar a âncora?
- [ ] Sinalizei colisões sem proibir sinonímia automaticamente?
- [ ] O usuário aprovou antes de tornar o nome canônico?
- [ ] Salvei a decisão e preservei a grafia exata?
