---
name: conceito-correlacao
summary: Cria o conceito principal de uma VSL a partir de mecanismos aprovados, usando correlação como técnica de descoberta e seleção por interesse intrínseco, surpresa, familiaridade, força narrativa e congruência com MP/MF/MS.
description: Use depois de MP/MF/MS aprovados quando o usuário quiser encontrar o conceito principal da VSL, explorar correlações, comparar direções criativas ou refinar uma ideia central. Não use para definir mecanismos (mecanismo), criar nomes chiclete (nome-chiclete), montar briefing (briefing-vsl), escrever Lead/Ads ou redigir a VSL.
version: 1.1.0
tools:
  - listar_arquivos
  - ler_arquivo
  - buscar_web
  - consultar_google_trends
  - listar_tendencias_google
  - consultar_repertorio
  - ler_do_repertorio
  - salvar_artefato
  - salvar_resultado_estruturado
  - atualizar_tarefa
---

# Skill 07 — Correlação e Conceito

## 1. Objetivo e seleção

Esta skill encontra **a ideia central interessante que faz a pessoa querer ouvir sobre o mecanismo**.

O mecanismo já deve existir antes. A ordem correta é:

**Mecanismos aprovados → Correlação → Conceito principal → Nome(s) Chiclete → Briefing.**

### Correlação

É a técnica usada para chegar ao conceito: associar elementos familiares/interessantes de modo inesperado e coerente.

### Conceito

É a ideia que permanece interessante mesmo quando retiramos promessa, benefício e dor.

**Teste central:**

> Se eu tirar promessa, benefício, dor e produto, essa ideia ainda faria alguém querer ouvir “qual é a relação?” ou “como isso pode ser verdade?”

Se não, provavelmente é apenas promessa, ângulo, benefício, tema ou mecanismo apresentado de forma literal — não um conceito forte.

### Acione quando

- MP/MF/MS já foram aprovados;
- o usuário pede conceito da VSL;
- há várias possíveis associações e precisamos selecionar uma;
- um conceito existente parece fraco/forçado e precisa ser refeito;
- o usuário quer explorar 2–3 direções antes de escolher.

### Não acione quando

- ainda não há mecanismo suficientemente definido;
- a tarefa é um conceito local de anúncio/Lead dentro do briefing — isso é decidido por `briefing-vsl` usando repertório e a extração `extrair-informacoes-anuncios` (Skill06);
- a tarefa é naming;
- a tarefa é escrita.

### Continuidade

Se já existe conceito aprovado, não gere uma nova rodada automaticamente. Leia o artefato e só reabra a decisão se o usuário pedir ou se uma incompatibilidade real com o mecanismo for identificada.

---

## 2. Entradas

### Obrigatórias

- MP aprovado;
- MF aprovado;
- MS aprovado;
- pesquisa/campanha suficiente para entender mercado e público.

### Fortemente úteis

- VSLs/campanhas extraídas;
- avatar/público provisório ou consolidado;
- notícias, crenças, fatos conhecidos e elementos culturais encontrados na pesquisa;
- repertório do nicho e nichos primos;
- hipóteses/ideias do usuário;
- restrições de país/época.

### Se faltar informação

Não volte para pesquisa ampla sem necessidade. Use `buscar_web` apenas para preencher lacunas específicas de uma direção promissora ou verificar elementos externos necessários à correlação.

---

## 3. Recursos

- `referencias/metodo-completo.md` — obrigatório sempre.
- `templates/entrega.md` — obrigatório na apresentação dos candidatos.
- `schemas/saida.schema.json` — referência para registro privado.
- `exemplos/exemplo-comentado.md` — consultar quando houver dúvida de diferença entre correlação, conceito, promessa e mecanismo.
- `integracao/dependencias.md` — consultar para fontes e limitações do ambiente.

---

## 4. Etapas

### Etapa 0 — Recuperar mecanismo e estado

1. Leia o trio aprovado MP/MF/MS.
2. Leia apenas os materiais de pesquisa/repertório pertinentes.
   Recupere o público prioritário já escolhido pelo usuário ou por recomendação delegada em `pesquisar-e-consolidar-avatar`. Preserve esse recorte; não troque por um público provisório mais amplo durante a ideação. Se a decisão estiver ausente, recupere-a ou resolva essa lacuna antes de recomendar um conceito definitivo.
3. Identifique se existe conceito anterior e seu status.
4. Registre se a curiosidade tende a apontar para:
   - MP;
   - MS;
   - ambos em momentos diferentes.

**Resultado:** base estratégica fechada para ideação.

---

### Etapa 1 — Montar matéria-prima de correlação

Procure elementos com potencial associativo, como:

- senso comum;
- crenças populares;
- preconceitos/assunções culturais;
- fatos conhecidos;
- notícias e acontecimentos;
- paradoxos;
- pessoas/instituições reconhecíveis;
- mudanças de época;
- comportamentos;
- biologia/fisiologia familiar;
- diferenças entre grupos/populações;
- sequências temporais;
- coincidências de timing/local/população;
- símbolos ou fenômenos culturalmente familiares.

Não confundir matéria-prima de correlação com “qualquer elemento da copy”. Dor, objeção e benefício podem contextualizar a campanha, mas **não são automaticamente correlação**.

Ao reutilizar notícias, tópicos, criadores e compras da pesquisa do público, preserve quem foi estudado, quando e qual evidência liga o elemento ao recorte escolhido. Conteúdo feito para esse público não prova que ele o consome; popularidade geral não prova familiaridade nesse grupo. Uma ligação ainda não observada pode ser explorada como hipótese, com essa condição registrada.

**Ferramentas/capacidades:** fontes já salvas, repertório; `buscar_web` quando uma associação precisa de material externo.

**Resultado:** banco curto de elementos relevantes, não um dumping infinito.

---

### Etapa 2 — Construir correlações

Uma correlação pode combinar:

- 2 elementos;
- 3 elementos;
- 4, 5 ou mais elementos;

se todos contribuírem para uma mesma associação compreensível.

**Não existe limite de dois elementos.**

### Timing

“X aconteceu e Y aumentou/deu sinais logo depois” é **um subtipo forte de correlação**, não a definição universal do método.

Outros tipos possíveis incluem:

- paradoxo;
- contraste entre grupos;
- comportamento inesperado;
- mudança histórica/cultural;
- sequência de eventos;
- associação entre fato conhecido e mecanismo;
- relação entre notícia atual e uma característica biológica/social;
- múltiplos fatos que formam uma hipótese narrativa.

### Hipóteses e status factual

Durante a ideação, uma correlação pode usar:

- fato confirmado;
- hipótese plausível;
- interpretação;
- construção criativa/recast.

O objetivo criativo não é obrigatoriamente demonstrar causalidade científica. Porém o sistema **não pode perder a etiqueta interna** e transformar depois uma hipótese em fato comprovado por esquecimento.

**Resultado:** 2–3 linhas de correlação com potencial real.

---

### Etapa 3 — Transformar correlações em conceitos

Para cada linha promissora, formule a ideia em linguagem simples:

- Qual é a associação inesperada?
- Que pergunta ela abre?
- Por que alguém ficaria curioso mesmo sem promessa?
- Como essa curiosidade consegue chegar organicamente ao MP/MS?

Não escrever a Discovery Story ou a Thesis. Aqui queremos a **ideia central**, não a execução em copy.

**Resultado:** no máximo 3 conceitos por rodada.

---

### Etapa 4 — Avaliar pelos 7 critérios de qualidade

Não usar score matemático rígido como substituto do juízo. Avalie cada conceito de forma comparativa pelos critérios:

1. **Interesse intrínseco** — sem promessa/benefício/dor, ainda interessa?
2. **Familiaridade suficiente** — há elementos reconhecíveis para o público entrar na ideia?
3. **Surpresa da associação** — “conheço A, conheço B, nunca pensei que A e B se relacionassem”.
4. **Congruência orgânica com o mecanismo** — consegue chegar ao MP/MS sem salto absurdo?
5. **Compreensibilidade** — o público consegue acompanhar sem uma aula técnica gigantesca?
6. **Força narrativa/pergunta** — abre naturalmente “por quê?”, “como?”, “o que mudou?”, “qual é a relação?”?
7. **Cola suficiente / não-forçado** — timing, população, comportamento, biologia, sequência, contraste, localização ou outro elo torna a associação crível como narrativa?

### Regra principal

Geralmente uma VSL deve ter **um conceito principal**. Outras ideias podem existir como executores/subideias, mas não devem competir como vários conceitos principais simultâneos.

---

### Etapa 5 — Recomendação e portão do usuário

Apresente 2–3 conceitos.

Para cada um:

- conceito em uma frase;
- elementos correlacionados;
- pergunta/curiosidade que abre;
- mecanismo para o qual aponta;
- forças pelos critérios;
- fragilidades/lacunas;
- status factual dos elementos relevantes.

Apresente uma recomendação, mas **o usuário escolhe**.

### Portão obrigatório

- Se o usuário gostar de um: aprovar e seguir.
- Se rejeitar todos: gerar **uma nova rodada de 2–3**, aprendendo com o feedback.
- Não gerar 15 opções de uma vez.

---

### Etapa 6 — Definir zona provável de comunicação

Depois da escolha, registre onde o conceito tende a ser dramatizado/comunicado:

- Discovery Story → começo da Thesis;
- Discovery de solução dentro da Thesis;
- ambos em momentos diferentes, se o conceito sustenta descoberta de problema e solução.

**Importante:** conceito não é obrigatoriamente um bloco independente. Ele atravessa a zona entre curiosidade/entretenimento e descoberta do mecanismo.

Isso ainda não é briefing detalhado; apenas registra a função e o ponto de contato para o downstream.

---

### Etapa 7 — Persistir

1. Salvar conceito aprovado em `salvar_artefato`.
2. Salvar registro privado estruturado quando útil.
3. Atualizar tarefa: próximo passo = Nome Chiclete.
4. Não salvar uma rodada rejeitada como decisão canônica; preserve como histórico apenas se útil.

---

## 5. Portões

### Portão A — mecanismo ausente
Não formular conceito principal definitivo antes de MP/MF/MS suficientes.

### Portão B — rodada de candidatos
2–3 candidatos por rodada; aguardar escolha.

### Portão C — nova rodada
Feedback do usuário altera a direção. Não repetir as mesmas ideias com sinônimos.

### Portão D — conceito aprovado
Não trocar silenciosamente no briefing ou na escrita posterior.

---

## 6. Saída

Use `templates/entrega.md`.

Seções obrigatórias:

1. Base estratégica (MP/MF/MS resumidos).
2. Candidatos 1–3.
3. Elementos correlacionados.
4. Pergunta/curiosidade central.
5. Relação com o mecanismo.
6. Avaliação pelos 7 critérios.
7. Status factual dos elementos relevantes.
8. Recomendação.
9. Decisão necessária.
10. Depois da aprovação: conceito canônico + zona provável de comunicação + próximo passo.

---

## 7. Persistência e continuidade

- Reutilize pesquisa existente antes de buscar algo novo.
- Salve checkpoint se uma investigação de associação ficar longa.
- Ao retomar, não repita rodadas já rejeitadas.
- Preserve links e fontes quando uma correlação depende de evento/fato externo.
- Preserve status factual; hipótese nunca deve “virar fato” por compactação de contexto.

---

## 8. Checklist final

- [ ] MP/MF/MS estavam suficientemente definidos antes da correlação?
- [ ] Não confundi correlação com dor/benefício/promessa?
- [ ] Permiti 3+ elementos quando necessários?
- [ ] Tratei timing como subtipo, não regra universal?
- [ ] Gereei no máximo 3 conceitos nesta rodada?
- [ ] Cada conceito passa no teste de interesse sem promessa?
- [ ] Avaliei familiaridade, surpresa, congruência, compreensão, força narrativa e cola?
- [ ] Evitei vários conceitos principais competindo na mesma VSL?
- [ ] Marquei fato/hipótese/interpretação/construção criativa internamente?
- [ ] Apresentei um portão de escolha?
- [ ] Salvei somente a decisão aprovada como canônica?
