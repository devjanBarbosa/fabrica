---
name: conceito-correlacao
summary: Cria a Big Idea de uma VSL (elemento-chave + ângulo = posicionamento) depois de mecanismo, tese e história aprovados, por um caminho curto, partindo do que já está aprovado e usando a correlação só como uma das formas de achar o ângulo.
description: Use depois de o mecanismo, a tese e a história estarem aprovados, quando o usuário quiser a Big Idea da VSL, comparar direções de posicionamento ou refazer uma Big Idea fraca. Não use para definir mecanismos (mecanismo), criar nomes chiclete (nome-chiclete), montar briefing (briefing-vsl), escrever lead ou anúncios, nem para o conceito de um anúncio.
version: 1.3.0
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

# Skill 07 — Big Idea (conceito e correlação) — 1.3.0

## 0. O que mudou e por quê — leia antes de tudo

Até a 1.1.0, esta skill procurava a ideia central fora do mecanismo (um banco de correlações com fatos de vários assuntos) e
depois tentava ligá-lo ao mecanismo, antes da tese e da história. Numa campanha completa de referência, esse caminho foi lento e
difícil, trouxe ideias de fora do nicho e terminou num slogan, e não num posicionamento. O que funcionou foi o contrário: partir de uma
descoberta que já estava na tese e pôr um ângulo em cima dela.

Por isso a 1.3.0 segue a definição do método (`conceitos/026-big-idea`):

> **Big Idea = elemento-chave + ângulo = posicionamento ("posicionar que…").** O elemento-chave vem do Mecanismo do Problema, do
> Mecanismo da Solução ou de uma história de descoberta, sempre ligado ao mecanismo. Uma por VSL. Criada **depois** dos mecanismos, da
> tese e da história, e nunca antes (R-BIGIDEA-01, 02, 04).

"Conceito principal", nas versões antigas, é esta mesma peça: aqui ela se chama Big Idea.

Em conflito, vale: decisão explícita do usuário nesta campanha > o método > esta skill.

## 1. Objetivo e seleção

Encontrar **o posicionamento que faz a pessoa querer ouvir sobre o mecanismo**, a partir de um elemento que a VSL já tem.

A ordem é: **mecanismos aprovados → tese e história → Big Idea → nome chiclete → headlines, ganchos, leads, anúncios.**

### Acione quando

- mecanismo, tese e história já estão aprovados (no briefing, as operações Marketing Thesis e Storyline);
- o usuário pede a Big Idea (ou "o conceito") da VSL;
- uma Big Idea existente parece fraca ou forçada e precisa ser refeita;
- o usuário quer comparar direções antes de escolher.

### Não acione quando

- falta o mecanismo: volte para `mecanismo`;
- falta a tese ou a história: faça antes as operações Marketing Thesis e Storyline da `briefing-vsl` (Etapa 0);
- a tarefa é o conceito de um anúncio ou de uma lead (é do briefing, com o repertório e a extração de anúncios), naming ou escrita.

### Continuidade

Se já existe Big Idea aprovada, não gere nova rodada sozinha. Leia o artefato e só reabra se o usuário pedir ou se houver
incompatibilidade real com o mecanismo, a tese ou a história.

## 2. Entradas

**Obrigatórias:** o mecanismo aprovado (MP ou mecanismo da oportunidade, MF e MS); a tese aprovada (a cadeia causal e os argumentos;
no briefing, a 3.1 e a 3.3); a história aprovada (a storyline, 2.1, com a discovery story). **Fortemente úteis:** o avatar (crenças,
superestruturas, assuntos em alta, comunidades, linguagem do público; a decisão de público), as fichas das VSLs do repertório do mesmo
tipo de nicho, as ideias do usuário, o país e a época.

**Se faltar algo:** não volte à pesquisa ampla. Use `buscar_web` só para conferir um fato de que um ângulo depende (uma notícia, um
estudo, um povo, uma figura pública) ou preencher uma lacuna específica de uma direção promissora.

## 3. Recursos e peças do método

- `referencias/metodo-completo.md` — obrigatório sempre (o caminho, os ângulos, os exemplos errado × certo).
- `templates/entrega.md` — obrigatório na apresentação das direções e na Big Idea aprovada.
- `schemas/saida.schema.json` — o registro estruturado.
- `exemplos/exemplo-comentado.md` — consulte quando houver dúvida entre Big Idea, ângulo, gancho, nome chiclete e mecanismo.
- `integracao/dependencias.md` — ferramentas e limites.

Peças do servidor (`consultar_metodo`), pedidas no passo em que entram:

| Peça | Para quê | Etapa |
| --- | --- | --- |
| `conceitos/026-big-idea` | a definição, as regras e os exemplos de Big Idea | 0 |
| `conceitos/032-problem-mechanism`, `conceitos/033-opportunity-mechanism`, `conceitos/035-solution-mechanism` | de onde sai o elemento-chave | 1 |
| `conceitos/021-discovery-story` | quando a descoberta é discovery story (do herói ou do narrador) e quando é argumento da tese (R-DISC-04) | 1 |
| `conceitos/022-marketing-thesis` | onde a Big Idea entra e é paga na tese | 5 |
| `conceitos/002-proof` | prova forte não vira Big Idea (R-PROOF-03) | 2 |
| `conceitos/017-lead` | a abertura de lead de teste só dá prévias (R-LEAD-03, 04) | 3 |
| `modelos/01.1-big-idea` | a forma da seção 1.1 da ficha, que a entrega segue | 6 |

Se o servidor não devolver uma peça, diga isso ao usuário: o trabalho segue pelo `referencias/metodo-completo.md`, mas a entrega só
pode ser salva como parcial até a peça ser consultada. Não invente o conteúdo da peça.

## 4. Etapas (o caminho curto)

### Etapa 0 — Recuperar mecanismo, tese, história e estado

1. Peça `conceitos/026-big-idea`.
2. Leia o mecanismo aprovado, a tese e a história (do briefing, do repertório ou dos artefatos da conversa). Recupere o público
   prioritário já decidido no avatar; não troque por um público mais amplo.
3. **Portão da ordem (R-BIGIDEA-02).** Sem a tese ou sem a história aprovadas, não crie a Big Idea: diga ao usuário o que falta e
   ofereça fazer antes, na `briefing-vsl`, as operações Marketing Thesis e Storyline. Se o usuário decidir explicitamente seguir assim
   mesmo, siga só com o mecanismo, marque a entrega como **"Big Idea provisória (antes da tese e da história)"** e diga que ela precisa
   ser conferida quando a tese e a história ficarem prontas.
4. Veja se já existe Big Idea e qual o status.

**Resultado:** a base fechada (mecanismo, tese, história, público).

### Etapa 1 — Listar os elementos-chave possíveis

Tire de 3 a 6 elementos-chave **só do que já está aprovado**, cada um numa frase, com a fonte:

- do **Mecanismo do Problema** (ou, em VSL de oportunidade, do **mecanismo da oportunidade**, que ocupa o lugar dele), incluindo as
  descobertas e os estudos que a tese usa para explicá-lo;
- do **Mecanismo da Solução**;
- de uma **discovery story** (do problema ou da solução) contada pelo herói ou pelo narrador.

Um elemento é **uma informação**, não um tema: "as brasileiras produzem até 8x mais GLP-1 por causa de uma receita de 3 ingredientes",
e não "o intestino". Nada de fora entra como elemento. A pesquisa de fora (notícias, povos, figuras públicas, conspirações) entra na
Etapa 2, como ângulo ou como prova do elemento.

### Etapa 2 — Achar o ângulo e escrever o posicionamento

Para cada elemento, escolha o ângulo que mais combina (às vezes dois) entre os sete do método: **comparação, causa, curiosidade,
paradoxo (pergunta paradoxal), conspiração, revelação, medo** (definições em `referencias/metodo-completo.md`). Escreva o
posicionamento: **"posicionar que…"**.

- O ângulo não muda a informação; só a perspectiva (R-ANGLE-01).
- Quando o ângulo precisa de algo de fora (o povo do paradoxo, a figura pública, a notícia, o "quem esconde" da conspiração), ele
  tem de ser **do universo do nicho**: o público deste nicho liga isso ao problema, ao desejo ou à solução? Se não liga, não entra.
  - Errado (dor crônica): o fim das apostas online como paradoxo ("o governo proibiu um vício e deixou o outro na prateleira").
  - Certo (dor crônica): um remédio, um alimento, um exame, uma doença conhecida, um povo ou uma figura pública ligados à dor.
  - Certo (renda extra): uma plataforma que o público vê como jeito de ganhar dinheiro, uma mudança no mercado de trabalho.
- **Correlação** é uma das formas de achar o ângulo (um contraste entre grupos, um "isso aconteceu e logo depois aquilo"), e não uma
  etapa obrigatória. Use quando um fato real do nicho dá força ao paradoxo, à causa ou à conspiração; não monte um banco de correlações.
- Prova forte não vira Big Idea (R-PROOF-03): um estudo ou um procedimento impressionante prova o elemento; não é o elemento.

### Etapa 3 — Mostrar as direções e recomendar

1. **Primeiro, todas as direções** numa tabela curta: elemento · fonte · ângulo · "posicionar que…". Nenhuma escondida.
2. **Depois, 2 ou 3 Big Ideas completas** (as mais fortes da tabela), cada uma com:
   - a **linha concreta**, em que um passo leva ao seguinte, com ano, lugar e o que se achou quando a linha usa fatos; nada de lista
     compacta de itens soltos;
   - as **entidades da ideia** (o que o público já conhece e a ideia junta) e as **crenças** sobre elas, tiradas do avatar;
   - **execuções de teste** para julgar pelo resultado: 2 ganchos e uma abertura de lead (só prévias: o mecanismo é dito, e não
     explicado; nada do que a tese guarda como mistério; R-LEAD-03, 04). São ilustrações, não aprovações;
   - a **conferência rápida**, sim ou não: (1) o elemento está ligado ao mecanismo? (2) tudo é do universo do nicho? (3) sem promessa,
     benefício, dor e produto, a ideia ainda faz alguém querer saber "como isso pode ser?" (o teste de remoção)? (4) saem dela vários
     ganchos, headlines e leads diferentes? Um "não" derruba ou refaz a direção antes de mostrar.
3. **Recomendação:** qual e por quê. Se duas empatarem, compare pelos critérios de desempate da referência. **O usuário escolhe.**

Não gere 15 opções; não escreva a discovery, a tese nem a lead.

### Etapa 4 — Portão do usuário

- Aprovou uma: siga. Só registre como aprovada quando o usuário disser que aprovou; "parcialmente aprovado" ou "calma, ainda não"
  não é aprovação.
- Rejeitou todas: uma nova rodada de 2 ou 3, aprendendo com o que ele disse (outro elemento, outro ângulo), sem repetir as mesmas com
  sinônimos.
- Pediu um ajuste (outro ângulo, outra pergunta paradoxal, uma camada de conspiração): ajuste a mesma Big Idea; não abra outra rodada.

### Etapa 5 — Zona provável de comunicação

Registre onde a Big Idea tende a ser dramatizada e paga: discovery story → começo da tese; discovery da solução dentro da tese; ou os
dois. A Big Idea não precisa ser dita na copy nem é um bloco; ela é o contexto da VSL (`conceitos/022-marketing-thesis`).

### Etapa 6 — Persistir

1. Peça `modelos/01.1-big-idea` e salve a Big Idea aprovada com `salvar_artefato`, na forma da seção 1.1 (`templates/entrega.md`):
   **Núcleo**, **Entidades da Ideia**, **Crenças sobre as entidades**, **Ângulo**, **Linha da Ideia** (o "posicionar que…"), mais a
   zona de comunicação. O nome chiclete e a headline chegam depois.
2. Salve o registro estruturado (`salvar_resultado_estruturado`, `schemas/saida.schema.json`).
3. Atualize a tarefa: próximo passo = nome chiclete.
4. Rodada rejeitada não vira decisão; guarde como histórico só se for útil.

## 5. Portões

- **A — base ausente:** sem mecanismo, não há Big Idea; sem tese e história, só a provisória, por decisão explícita do usuário.
- **B — rodada:** todas as direções na tabela, 2 ou 3 completas, e esperar a escolha.
- **C — nova rodada:** o retorno do usuário muda a direção; nada de repetir com sinônimos.
- **D — aprovada:** uma por VSL; não trocar em silêncio no briefing ou na escrita.

## 6. Saída

Use `templates/entrega.md`: base (mecanismo, tese, história, público); a tabela de direções; as 2 ou 3 Big Ideas completas; a
recomendação; a decisão necessária. Depois da aprovação: a Big Idea na forma da seção 1.1, a zona de comunicação e o próximo passo.

## 7. Persistência e continuidade

- Reutilize a pesquisa e o avatar antes de buscar algo novo; preserve link, data e recorte de cada fato de fora.
- Ao retomar, não repita rodadas rejeitadas.
- Fato, hipótese, interpretação e construção criativa ficam marcados no registro, para a escrita não transformar uma hipótese em fato
  por perda de contexto.

## 8. Checklist final

- [ ] Mecanismo, tese e história estavam aprovados (ou a entrega está marcada como provisória, por decisão do usuário)?
- [ ] Cada elemento-chave saiu do MP (ou da oportunidade), do MS ou de uma discovery, com a fonte, e é uma informação, não um tema?
- [ ] Cada direção tem um ângulo dos sete e um "posicionar que…"?
- [ ] O que veio de fora é do universo do nicho e entrou como ângulo ou prova, nunca como elemento?
- [ ] Mostrei todas as direções antes de recomendar?
- [ ] Cada Big Idea completa tem a linha concreta (um passo leva ao outro), as entidades, as crenças e as execuções de teste?
- [ ] A abertura de lead de teste só dá prévias?
- [ ] Uma Big Idea por VSL; registrada só quando o usuário disse "aprovado"?
- [ ] A entrega segue a forma da seção 1.1 (Núcleo, Entidades da Ideia, Crenças sobre as entidades, Ângulo, Linha da Ideia)?
