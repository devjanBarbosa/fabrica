---
name: nome-chiclete
summary: Cria, compara e seleciona nomes chiclete para Mecanismo do Problema e/ou Mecanismo da Solução depois de mecanismos e conceito suficientemente definidos.
description: Use quando o usuário pedir nomes chiclete, nomes de mecanismo, batismos curiosos/memoráveis ou quando mecanismos e conceito já estiverem aprovados e o próximo passo for naming. Não use antes de o mecanismo existir, não transforme promessa/benefício em nome por conveniência e não aplique regras rígidas antigas como par obrigatório MP+MS ou nome obrigatório em toda VSL.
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

# Skill 08 — Nome Chiclete

## 1. Objetivo e seleção

Nome Chiclete é uma embalagem curta, memorável, visual e curiosa para um mecanismo já pensado.

Pode nomear:

- **MP — Mecanismo do Problema**;
- **MS — Mecanismo da Solução**.

MF continua na explicação do trio, mas a função isolada não é um terceiro alvo de nome chiclete. Termo técnico literal e nome de produto não são nomes chiclete. Todo candidato deve identificar explicitamente qual MP ou MS ele batiza.

Não existe obrigação atual de nomear os dois, nem de nomear qualquer mecanismo em toda VSL. O objetivo é criar nomes quando eles aumentam curiosidade, compreensão, memorização ou força de comunicação.

### Acione quando

- o trio MP/MF/MS já existe e o MP e/ou MS precisam de batismo;
- o usuário quer alternativas de naming para um mecanismo;
- existe um conceito aprovado e precisamos escolher qual mecanismo/nome será a âncora principal;
- um nome antigo precisa ser avaliado/refinado.

### Não acione quando

- mecanismo ainda não foi desenvolvido: volte para `mecanismo`;
- conceito principal ainda está em definição e a escolha do nome depende dele: `conceito-correlacao` primeiro;
- o pedido é headline, gancho ou anúncio: isso pertence ao briefing/escrita, embora possa consumir nomes aprovados.

### Regra especial de renda extra

No método atual, **não trabalhar nome chiclete de MP em renda extra**. O naming nesse nicho batiza o MS, preservando a relação com a função e a oportunidade.

---

## 2. Entradas

### Obrigatórias

- MP/MF/MS aprovados ou suficientemente definidos;
- conceito principal aprovado ou direção conceitual clara;
- nicho/mercado e país;
- pesquisa/repertório suficiente para reconhecer linguagem e associações do mercado.

### Opcionais

- nível de consciência pelo qual Lead/Ads devem entrar;
- emoção dominante do mercado;
- nomes vencedores próprios/externos;
- termos culturais/tendências relevantes;
- restrições do usuário (idioma, tom, evitar colisões etc.).

### Consciência e âncora

A consciência **não determina qual mecanismo pode ser nomeado**, mas ajuda a escolher qual nome ganha protagonismo:

- entrada problema-consciente pode favorecer MP;
- entrada solução-consciente pode favorecer MS;
- a função ajuda a explicar e escolher o batismo do MP/MS; não recebe um nome chiclete independente.

Isso é decisão contextual, não fórmula fixa.

---

## 3. Recursos

- `referencias/metodo-completo.md` — **obrigatório sempre**. Inclui definição, técnicas de criação, arquitetura de slots, filtros qualitativos, ressonância/colisão e exemplos de raciocínio sem reativar regras rígidas legadas.
- `templates/entrega.md` — obrigatório.
- `schemas/saida.schema.json` — registro privado opcional.
- `exemplos/exemplo-comentado.md` — consultar para calibrar nome versus promessa/descrição.
- `integracao/dependencias.md` — somente para fontes/ambiente.

---

## 4. Etapas

### Etapa 0 — Recuperar mecanismo, conceito e decisões já aprovadas

1. Leia MP/MF/MS.
2. Leia conceito principal.
3. Identifique nomes já aprovados/provisórios.
4. Registre nicho e, se disponível, consciência de entrada.
5. Não rebatize automaticamente um mecanismo que já tem nome aprovado.

**Resultado:** objetos reais a nomear e contexto de uso.

---

### Etapa 1 — Decidir o que merece nome

Avalie separadamente MP e MS. Use o MF para conferir a ligação entre eles.

Pergunte:

- o mecanismo é comunicativamente importante?
- um nome abriria curiosidade útil?
- o nome ajudaria a visualizar/comprimir algo técnico?
- o público precisa lembrar/repetir essa ideia ao longo da VSL?
- existe risco de o nome complicar mais do que simplificar?

### Regras atuais

- pode nomear nenhum, somente MP, somente MS ou ambos;
- não existe “par obrigatório” universal;
- a âncora principal precisa apontar para MP ou MS;
- nome chiclete não é obrigatório em toda VSL;
- em renda extra, não criar chiclete de MP.

**Resultado:** lista de mecanismos que realmente serão nomeados.

---

### Etapa 2 — Gerar matéria-prima

Use três famílias úteis de criação quando forem congruentes:

#### 1. Mecanismo Viral

Usa um elemento popular/reconhecível já associado de alguma forma à função/mecanismo/benefício.

Exige **associação real ou estrategicamente defensável**, não simples troca de ingrediente em fórmula antiga.

#### 2. Paradoxo

Combina elementos que parecem incompatíveis e abrem a pergunta “o que isso sabe que eu não sei?” ou “como isso é possível?”.

#### 3. Timing

Usa mudança/evento/momento histórico ou atual como parte do batismo, quando a temporalidade realmente adiciona força.

Essas técnicas são fontes de matéria-prima, não moldes obrigatórios.

Também pode usar analogias, objetos cotidianos, lugares, papéis, ingredientes, comportamentos, animais, rituais, sistemas, fenômenos ou referências culturais quando forem congruentes com o mecanismo.

---

### Etapa 3 — Gerar candidatos por mecanismo

Para cada mecanismo selecionado, produza uma mesa diversa de candidatos.

Padrão recomendado:

- 6–12 candidatos por mecanismo quando há exploração real;
- menos quando o usuário quer rodada curta;
- não gerar dezenas de sinônimos da mesma cabeça.

Cada candidato deve apontar para **uma coisa/conceito nomeável**, não apenas ser uma frase promocional.

---

### Etapa 4 — Filtrar qualitativamente

Use estes testes como **filtros de qualidade**, não como um sistema rígido que substitui juízo:

1. **Batismo** — parece nome de uma coisa/mecanismo ou é só descrição/promessa?
2. **Imagem** — forma uma imagem ou categoria mental rápida?
3. **Cotidiano/compreensão** — as palavras são reconhecíveis e faláveis para o público?
4. **Referente** — fica claro o que está sendo nomeado: causador, função, método, sistema, ingrediente, ritual etc.?
5. **Associação** — existe elo real/defensável com mecanismo, tendência, crença, paradoxo ou conceito?
6. **Forma oral** — é fácil de falar, repetir e lembrar?
7. **Equilíbrio da curiosidade** — revela categoria suficiente sem explicar tudo nem parecer aleatório?
8. **Época/mercado** — conversa com o mercado atual sem virar escravo de moda passageira?
9. **Colisão** — é idêntico/quase idêntico a nome ativo conhecido? Se sim, sinalizar; não matar automaticamente por sinonímia.

### O que não é automaticamente Nome Chiclete

- termo técnico literal, mesmo quando central na explicação;
- nome do produto ou protocolo comercial, sem um batismo curioso específico do MP/MS;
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

- conceito principal;
- consciência de entrada;
- emoção dominante do nicho;
- o que já venceu no mercado;
- qual mecanismo abre a curiosidade mais forte;
- congruência com Lead/Ads futuros.

Heurísticas possíveis, nunca leis:

- saúde dominada por medo pode favorecer MP;
- weight loss/rejuvenation dominados por vergonha/desejo de transformação podem favorecer MS;
- exceções são normais.

**Resultado:** recomendação de âncora + candidatos secundários.

---

### Etapa 6 — Portão do usuário

O nome sai **provisório** até o usuário martelar.

Apresente:

- candidatos por mecanismo;
- top 1–3 recomendados de cada grupo;
- âncora principal sugerida;
- rationale curto;
- colisões/riscos relevantes.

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
2. Salve estrutura privada com mecanismo→nome e âncora principal.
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
3. candidatos separados por MP/MS, cada um com seu referente explícito;
4. rationale curto;
5. filtros qualitativos dos finalistas;
6. âncora principal recomendada;
7. relação com consciência/conceito quando relevante;
8. colisões/riscos;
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
- [ ] Cada nome aponta explicitamente para MP ou MS, sem confundir função isolada, termo técnico e nome de produto?
- [ ] Não tratei chiclete como obrigatório em toda VSL?
- [ ] Em renda extra, evitei chiclete de MP?
- [ ] Cada finalista nomeia uma coisa/mecanismo e não apenas uma promessa?
- [ ] Há imagem/compreensão/associação suficientes?
- [ ] O nome abre curiosidade sem ser totalmente obscuro ou autoexplicativo?
- [ ] Considerei conceito e consciência para recomendar a âncora?
- [ ] Sinalizei colisões sem proibir sinonímia automaticamente?
- [ ] O usuário aprovou antes de tornar o nome canônico?
- [ ] Salvei a decisão e preservei a grafia exata?
