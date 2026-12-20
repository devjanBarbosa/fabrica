---
name: mecanismo
summary: Desenvolve e seleciona o trio Mecanismo do Problema → Mecanismo da Função → Mecanismo da Solução para campanhas VSL, usando pesquisa aprovada, engenharia reversa bidirecional, a régua de 7 critérios e um gate de congruência lógica.
description: Use quando o usuário pedir para criar, avaliar, escolher, refinar ou comparar mecanismos para uma VSL/campanha, ou quando a pesquisa já estiver aprovada e o próximo passo for transformar evidências em MP/MF/MS. Não use para pesquisa ampla inicial (Skill01), extração de VSL (Skill03), correlação/conceito (Skill07), naming (Skill08), briefing (Skill09) ou escrita (Skill10).
version: 1.1.0
tools:
  - listar_arquivos
  - ler_arquivo
  - buscar_web
  - buscar_artefatos
  - consultar_google_trends
  - listar_tendencias_google
  - consultar_repertorio
  - ler_do_repertorio
  - salvar_artefato
  - salvar_resultado_estruturado
  - atualizar_tarefa
---

# Skill 06 — Mecanismo

## 1. Objetivo e seleção

Esta skill transforma a pesquisa e o conhecimento disponível da campanha em uma arquitetura causal/comercial clara:

**Mecanismo do Problema (MP) → Mecanismo da Função (MF) → Mecanismo da Solução (MS).**

Ela não escreve copy e não cria conceito. Seu trabalho é decidir **qual explicação do problema, qual função necessária e qual solução específica** formam a cadeia mais forte para sustentar a Marketing Thesis.

### Acione quando

- a pesquisa principal já existe e o usuário quer definir o mecanismo;
- já existe um produto/MS e precisamos descobrir qual função ele pode exercer e qual problema torna essa função necessária;
- já existe um MP e precisamos derivar MF e encontrar MS congruentes;
- há vários mecanismos possíveis e o usuário quer comparação/seleção;
- o usuário pede auditoria de um trio MP/MF/MS existente.

### Não acione quando

- ainda é necessário pesquisar o mercado de forma ampla e não há base suficiente: encaminhar ao fluxo de pesquisa;
- a tarefa é gerar correlação/conceito depois do trio aprovado: Skill07;
- a tarefa é criar nomes chiclete para mecanismos aprovados: Skill08;
- a tarefa é montar a Thesis/Storyline/Offer: Skill09;
- a tarefa é redigir: Skill10.

### Continuidade versus trabalho novo

Se houver um artefato de mecanismo já aprovado no projeto, **não reinicie**. Leia-o e só altere o que o pedido atual exige. Uma revisão não autoriza trocar silenciosamente o trio já aprovado.

---

## 2. Entradas

### Obrigatórias

Pelo menos uma destas bases precisa existir:

1. **Pesquisa aprovada da campanha**; ou
2. **um MP já estabelecido**; ou
3. **um MS/produto já estabelecido**.

Também identificar, quando disponível:

- nicho/mercado;
- público/cluster principal ou provisório;
- país/idioma;
- produto existente, se houver;
- tipo de campanha ou contexto da oferta;
- campanhas/VSLs relevantes já extraídas;
- evidências internas relatadas pelo usuário.

### Opcionais

- resultados históricos da própria operação;
- estudos/cases/provas fornecidos pelo usuário;
- referências do repertório;
- mecanismos usados por concorrentes;
- restrições de produto/formato;
- hipótese inicial do usuário.

### Se faltar informação

Faça **somente as perguntas que bloqueiam a decisão**. Não reabra questões já respondidas na mesma tarefa. Se a pesquisa estiver suficientemente rica para formular candidatos, avance e marque lacunas.

---

## 3. Recursos

- `referencias/metodo-completo.md` — **obrigatório sempre**. Contém definições, engenharia reversa, tipos de Thesis e régua de avaliação.
- `templates/entrega.md` — obrigatório na entrega humana.
- `schemas/saida.schema.json` — referência para o registro privado estruturado; não alegar validação automática pelo runtime.
- `exemplos/exemplo-comentado.md` — consultar quando houver ambiguidade de aplicação; exemplos não são fatos da campanha atual.
- `integracao/dependencias.md` — consultar somente para dependências/fontes e regras do ambiente.

Leia recursos longos por partes até o fim quando forem necessários à etapa ativa.

---

## 4. Etapas

### Etapa 0 — Recuperar estado e identificar o que já está fixo

**Entrada:** pedido atual + arquivos do projeto.

**Ação:**

1. Liste documentos pertinentes.
2. Leia pesquisa, extrações e decisões já aprovadas.
3. Registre explicitamente:
   - MP já fixo? sim/não;
   - MF já fixo? sim/não;
   - MS já fixo? sim/não;
   - produto/veículo já existe? sim/não;
   - tipo de Thesis já foi decidido? sim/não.
4. Não trate materiais legados como autoridade quando contradisserem decisões recentes.

**Ferramentas/capacidades:** `listar_arquivos`, `ler_arquivo`; `buscar_artefatos` somente quando o usuário pedir recuperação explícita de outra conversa.

**Resultado:** mapa de estado da etapa.

**Avança quando:** há base suficiente para escolher a direção de engenharia reversa.

---

### Etapa 1 — Escolher a direção de engenharia reversa

Existem três caminhos válidos.

#### Caminho A — MP conhecido

1. Defina o problema/causa/obstáculo com precisão.
2. Pergunte: **o que precisa acontecer para esse problema deixar de impedir o desejo?**
3. Essa necessidade é o MF.
4. Procure soluções/MS capazes de exercer esse MF.

#### Caminho B — MS conhecido

1. Liste **múltiplas funções reais/plausíveis** que o MS pode exercer.
2. Compare quais funções são estrategicamente relevantes para o desejo e para a pesquisa.
3. Selecione o MF mais promissor.
4. Procure/derive um MP que torne justamente esse MF necessário.

> Não assumir que um MS só possui uma função. A escolha do MF é estratégica.

#### Caminho C — nada está fixo

1. Parta dos padrões da pesquisa: causas, mudanças, soluções dominantes, resultados, tendências e evidências.
2. Gere alguns trios coerentes, não dezenas de combinações soltas.
3. Leve os melhores para a régua de avaliação.

**Resultado:** candidatos MP/MF/MS coerentes o bastante para avaliação.

---

### Etapa 2 — Definir o tipo de Marketing Thesis

Use somente estes tipos atuais:

1. **Causa Raiz** — a nova explicação causal reorganiza a compreensão do problema.
2. **Solução Superior** — a tese demonstra por que um MS/forma de resolver é superior às alternativas.
3. **Nova Oportunidade** — **algo mudou**, essa mudança criou uma nova condição/oportunidade, e essa oportunidade é apresentada como melhor/mais atraente que os caminhos anteriores.

Para **Nova Oportunidade**, o MP segue a lógica:

**mudança → nova condição/oportunidade → superioridade frente às oportunidades anteriores**.

O MF define o que precisa ser feito/aproveitado nessa nova condição; o MS é o método/sistema/técnica que faz isso.

**Resultado:** tipo de Thesis compatível com o trio.

---

### Etapa 3 — Levantar evidências por candidato

Para cada candidato relevante, identifique o suporte disponível. Não reduzir “prova” a ensaio científico.

Tipos possíveis de suporte:

- científico;
- empírico/operacional;
- casos/resultados;
- demonstração;
- autoridade;
- social;
- lógica apoiada em fatos;
- tendência de conteúdo;
- tendência de consumo;
- marketing interno;
- marketing externo.

Se precisar preencher uma lacuna objetiva, use `buscar_web`. Resultado de busca não equivale a leitura integral de uma página; preserve URL/fonte e não invente conteúdo ausente.

**Resultado:** evidência rastreável suficiente para aplicar a régua sem transformar hipótese em fato.

---

### Etapa 4 — Aplicar a régua dos 7 critérios

Cada critério vale 1 ponto quando há suporte real suficiente.

1. **Posicionamento** — é congruente com produto, especialista, história, autoridade e veículo?
2. **Prova** — existe sustentação concreta suficiente para defendê-lo sem depender apenas de achismo?
3. **Tendência de Conteúdo** — existe conteúdo/notícia/discussão relevante em torno do mecanismo ou de seus elementos?
4. **Tendência de Consumo** — há demanda/consumo/adoção relevante associada?
5. **Tendência de Marketing Interna** — já funcionou ou mostrou força em campanhas da própria operação?
6. **Tendência de Marketing Externa** — existe sinal de que mecanismos semelhantes funcionam em campanhas externas?
7. **Hipótese Fundamentada** — existe raciocínio defensável baseado em fatos mesmo quando os sinais anteriores são parciais?

**Hipótese não fundamentada/achismo = 0.**

### Leitura do score

- 0–2: fraco/incompleto;
- 3–4: utilizável apenas com ressalvas ou reforço;
- 5–7: forte.

Referência do método: idealmente **pelo menos um dos dois polos principais, MP ou MS, chega a 5+**. Isso é régua de força, não veto matemático automático.

**Resultado:** tabela comparativa dos candidatos.

---

### Etapa 5 — Gate de congruência da cadeia

O score não basta. Teste a cadeia inteira:

1. **MP → MF:** se o MP for verdadeiro/aceito dentro da argumentação, o MF realmente é uma função necessária/relevante?
2. **MF → MS:** o MS realmente exerce ou entrega o MF escolhido?
3. **Posicionamento:** o produto/veículo consegue entregar o MS de modo congruente?
4. **Argumentabilidade:** há caminho lógico para ensinar isso numa Thesis sem salto absurdo?
5. **Evidência:** os suportes usados pertencem ao mesmo encadeamento ou estão apenas justapostos?

Um MP forte e um MS forte que não pertencem à mesma cadeia **não formam um bom trio**.

**Resultado:** aprovação lógica ou motivo de descarte/refino.

---

### Etapa 6 — Selecionar e apresentar ao usuário

Apresente **um trio recomendado** e, somente quando realmente úteis, até **duas alternativas**.

Para cada opção, mostre:

- MP;
- MF;
- MS;
- tipo de Thesis;
- score e evidências principais;
- por que a cadeia fecha;
- principais lacunas/riscos;
- por que recomenda ou não.

### Portão obrigatório

O usuário escolhe/aprova o trio antes de avançar para correlação/conceito.

Se ele aprovar a proposta imediatamente anterior com “sim”, “segue”, “é isso”, continue sem repetir a pergunta.

---

### Etapa 7 — Persistir

Depois da aprovação:

1. Salve o documento humano com `salvar_artefato`.
2. Salve o registro estruturado com `salvar_resultado_estruturado` quando os campos estruturados forem úteis ao downstream.
3. Atualize a tarefa com `atualizar_tarefa`, apontando **Correlação/Conceito** como próximo passo.
4. Salve em memória apenas a decisão estratégica confirmada, quando isso for necessário para continuidade do projeto — não despeje toda a pesquisa na memória.

---

## 5. Portões

### Portão A — informação insuficiente

Pergunte somente o que bloqueia o trio. Se é possível formular candidatos com lacunas explícitas, faça isso em vez de parar por perfeccionismo.

### Portão B — escolha do trio

Não avançar automaticamente para conceito/naming sem aprovação do trio quando a tarefa for uma campanha nova.

### Portão C — alteração de decisão já aprovada

Se nova evidência exigir mudar MP/MF/MS já aprovado, **apresente a revisão**. Não sobrescreva silenciosamente.

---

## 6. Saída

Use `templates/entrega.md`. Nenhuma destas seções pode sumir silenciosamente:

1. **Estado da decisão** — recomendado / alternativas / aguardando aprovação.
2. **Trio recomendado** — MP, MF, MS.
3. **Tipo de Marketing Thesis**.
4. **Engenharia reversa utilizada** — MP→MF→MS ou MS→funções→MF→MP.
5. **Régua dos 7 critérios** — score e justificativa.
6. **Tipos de evidência** — científica, empírica, cases etc., sem equipará-los indevidamente.
7. **Gate de congruência**.
8. **Alternativas** — se houver.
9. **Lacunas** — quando existirem.
10. **Próximo passo** — aprovação ou Skill07.

Ausência de evidência deve ser declarada como ausência/lacuna; não preencher com suposição silenciosa.

---

## 7. Persistência e continuidade

- Salve parcial útil antes de uma rodada longa de pesquisa adicional.
- Ao receber “continue”, leia o checkpoint e execute somente o que falta.
- Reutilize fontes já salvas em vez de repetir buscas.
- Preserve URLs completas e distinção entre fato observado, resultado próprio relatado, hipótese e inferência.
- Não transformar exemplo de referência em dado da campanha atual.

---

## 8. Checklist final

- [ ] Li `referencias/metodo-completo.md` integralmente?
- [ ] Identifiquei o que já estava fixo antes de gerar algo novo?
- [ ] Usei corretamente MP, MF e MS?
- [ ] Se parti do MS, levantei múltiplas funções antes de escolher o MF?
- [ ] Apliquei os 7 critérios sem reduzir “prova” a ciência?
- [ ] Diferenciei tipos de evidência?
- [ ] Testei MP→MF e MF→MS como cadeia?
- [ ] Defini corretamente Causa Raiz / Solução Superior / Nova Oportunidade?
- [ ] Declarei lacunas sem inventar evidência?
- [ ] Apresentei o portão de escolha?
- [ ] Salvei o artefato/checkpoint e confirmei o retorno da ferramenta antes de afirmar que foi salvo?
