---
name: revisao-vsl
summary: Audita blocos e VSL consolidada contra o briefing aprovado, continuidade e Método de Escrita, classificando problemas sem reescrever arbitrariamente a copy.
description: Use depois que um bloco foi escrito ou quando a VSL consolidada precisa ser auditada. Compara texto versus briefing, detecta omissões/invenções, inconsistências, loops, costuras, oralidade e falhas de função. Não redefine estratégia e não produz automaticamente uma nova versão; correções de redação devem voltar à Skill10 quando o usuário autorizar.
version: 1.1.0
tools:
  - listar_arquivos
  - ler_arquivo
  - consultar_repertorio
  - ler_do_repertorio
  - salvar_artefato
  - salvar_resultado_estruturado
  - atualizar_tarefa
---

# Skill 11 — Revisão VSL

## 1. Objetivo e seleção

Esta skill é o **auditor separado** da escrita.

Ela responde:

- o texto executou o briefing?
- alguma decisão foi omitida?
- o writer inventou decisões/fatos que não estavam autorizados?
- a lógica e a continuidade estão intactas?
- as costuras parecem conversa ou capítulos?
- nomes, números, mecanismos, produto e oferta são consistentes?
- loops foram pagos?
- a peça preservou a função do bloco?
- a modelagem preservou estrutura/função sem virar cópia literal?

### Regra-mãe

> **Revisar não é reescrever.**

A skill aponta problemas, evidências e orientação de correção. Só produz nova copy se o usuário pedir explicitamente; nesse caso, encaminhar as correções para Skill10/fluxo de escrita, preservando briefing.

### Acione quando

- um bloco acabou de ser escrito;
- existe nova versão de um bloco;
- usuário pede auditoria/revisão/checagem;
- VSL final foi consolidada;
- uma costura entre blocos parece ruim;
- há suspeita de inconsistência factual ou de nomenclatura.

### Não acione quando

- ainda não há briefing para comparar;
- usuário quer criar estratégia nova;
- usuário pede diretamente uma reescrita sem auditoria e já sabe o que quer mudar: Skill10 pode executar.

---

## 2. Entradas

### Obrigatórias

- texto/bloco a revisar;
- briefing aprovado correspondente.

### Para revisão de continuidade

- bloco anterior;
- próximo bloco;
- briefing consolidado;
- mecanismos/conceito/names/product snapshot quando relevantes.

### Para revisão de Ads/modelagem

- matriz de modelagem;
- peça(s)-fonte disponíveis ou extrações da Skill06 `extrair-informacoes-anuncios` relevantes.

### Se faltar briefing

Não inventar critério estratégico. Recuperar o briefing aprovado. Se não existir, informar que a auditoria de aderência não pode ser concluída e encaminhar para `briefing-vsl`.

---

## 3. Recursos

- `referencias/metodo-completo.md` — obrigatório sempre.
- `referencias/fascinations.md` — ler quando a etapa ativa envolver Fascinations/bullets em Lead, Big Offer ou bônus/Close; não usar este recurso como processo de gancho/headline.
- `templates/entrega.md` — obrigatório.
- `schemas/saida.schema.json` — registro privado opcional.
- `exemplos/exemplo-comentado.md` — consultar para severidade/comportamento.
- `integracao/dependencias.md` — ambiente e repertório.

---

# 4. Princípios de revisão

## Separar passagens

Não tente avaliar tudo ao mesmo tempo. Faça passagens sucessivas; isso reduz “polimento” que esconde erro estrutural.

### Passagem 1 — Aderência estratégica

Compare texto versus briefing:

- decisões obrigatórias presentes?
- sequência respeitada?
- prova entrou onde precisava?
- elemento foi omitido?
- writer acrescentou decisão estratégica não aprovada?
- ponto de saída foi atingido?

### Passagem 2 — Função do bloco

Pergunte se o bloco cumpriu sua venda/trabalho:

- Lead/Ads/Micro-lead vendem conteúdo/atenção?
- Storyline vende confiança e chega naturalmente à descoberta?
- Thesis vende esperança por MP→MF→MS?
- PBU vende productização/necessidade do veículo?
- Big Offer vende valor até primeiro CTA?
- Close reduz risco e impulsiona ação depois do CTA?

### Passagem 3 — Continuidade e costura

- o bloco recebe naturalmente o anterior?
- termina preparando o seguinte?
- existe “cartão de capítulo” artificial?
- há repetição causada por fronteira?
- 1–3 batidas de handoff foram duplicadas?
- alguma transição exige patch no final do bloco anterior?

### Passagem 4 — Consistência factual/semântica

Buscar inconsistências de:

- MP/MF/MS;
- nomes chiclete;
- nome de produto;
- atores/personagens;
- números;
- preços;
- dose/uso;
- prazo;
- garantia;
- quantidade de entregáveis/kits;
- resultados/provas.

Inconsistência factual relevante é blocker.

### Passagem 5 — Loops e pagamento

Mapear:

- loops abertos;
- loops pagos;
- loops esquecidos;
- respostas entregues cedo demais;
- curiosidade aberta que a VSL nunca satisfaz.

### Passagem 6 — Encadeamento mental

Ler por batidas:

- cada batida faz algo claro?
- uma ideia principal por movimento?
- relação com anterior é audível/compreensível?
- salto lógico?
- pronome/referente ambíguo?
- repetição sem desenvolvimento?

### Passagem 7 — Oralidade e naturalidade

- parece uma pessoa falando?
- há fragmento-eco ou metralhadora de micro-linhas?
- existe pivô dramático vazio anunciando importância sem conteúdo?
- paralelismos curtos foram quebrados artificialmente?
- cada detalhe concreto nomeia algo real no briefing/VOC/fonte?
- existe frase acadêmica/literária difícil de falar?
- conectores viraram tique?
- reticências têm função?
- perguntas têm função?
- jargão está traduzido?
- paragrafação Derick foi respeitada?

### Passagem 8 — Imagem, emoção, benefícios e contraste

- abstrações importantes ganharam manifestação concreta quando necessário?
- benefícios chegam de mecanismo/função → situação percebida → significado quando necessário?
- o beneficiário da frase é a pessoa, não o mecanismo/produto por acidente?
- emoção foi apenas rotulada ou sentida pela cena?
- contrastes são úteis ou artificiais?
- analogias ajudam ou desviam?

### Passagem 9 — Fascinations e modelagem

Quando houver Fascinations, ler `referencias/fascinations.md` e verificar: informação real, curiosidade, resposta retida e loop pago.


Quando houver fonte modelada:

- a construção verbal integral do microesqueleto de Gancho, Corpo e CTA foi preservada, incluindo ação, condição, limiar, circunstância e conectores? Um mapa de funções não substitui essa comparação;
- adaptação é congruente?
- elementos de fontes diferentes foram costurados de forma coerente?
- houve clonagem/verbatim desnecessária?
- referência foi usada para função, não para copiar conteúdo incompatível?

### Passagem 10 — Leitor hostil

Pergunte nos pontos críticos:

- “como você sabe?”
- “há outra explicação óbvia?”
- “por que eu acreditaria nessa virada?”
- “essa prova sustenta realmente essa conclusão?”

Registrar a objeção **no ponto onde nasce**, não como FAQ genérico posterior quando o briefing exige resposta imediata.

---

# 5. Severidade

## BLOCKER

Erro que impede aprovação:

- contradiz briefing central;
- mecanismo/fato/número/preço/nome inconsistente;
- omissão de decisão essencial;
- salto lógico que quebra Thesis/Offer;
- bloco cumpre função errada;
- transição quebra continuidade de forma evidente;
- loop central nunca pago;
- conteúdo factual novo apresentado como confirmado sem base no briefing/fonte.

## MAJOR

Não destrói a peça, mas enfraquece significativamente:

- proof/objection mal posicionada;
- repetição forte;
- passagem mecânica;
- oralidade artificial recorrente;
- benefício importante sem concretização;
- modelagem perdeu função;
- ponto de saída incompleto.

## MINOR

Polimento sem impacto estratégico central:

- frase longa/duro de falar;
- pronome pouco claro;
- repetição local;
- pontuação/ritmo;
- formatação/paragrafação pontual.

---

# 6. Fluxo

## Etapa 0 — Recuperar briefing e versões

1. Leia briefing aprovado.
2. Leia texto alvo completo.
3. Leia fronteiras adjacentes quando continuidade importa.
4. Identifique versão e status.

## Etapa 1 — Rodar passagens 1–10

Registrar achados com:

- severidade;
- trecho/local;
- regra/decisão afetada;
- problema;
- orientação objetiva de correção.

Não produzir uma versão alternativa inteira.

## Etapa 2 — Resultado

### APROVADO

Somente quando as verificações obrigatórias do escopo tiverem sido concluídas, não houver blocker e os majors remanescentes forem inexistentes ou explicitamente aceitáveis. Ausência de fonte não significa ausência de erro.

### AJUSTES NECESSÁRIOS

Quando houver qualquer blocker ou majors relevantes.

### PARCIAL

Quando faltar briefing, trecho do texto ou fonte indispensável a uma comparação solicitada. Identificar o que foi lido, a versão auditada, verificações feitas e pendentes. Preservar os achados demonstrados; não dar aprovação global. Fonte que não é necessária ao escopo não cria pendência artificial.

## Etapa 3 — Portão

Apresente auditoria.

Se usuário disser “corrige”, “aplica”, “faz os ajustes”:

- encaminhar findings + texto + briefing para Skill10;
- produzir nova versão;
- revisar novamente se solicitado/fluxo exigir.

Não editar silenciosamente antes desse portão.

Se o pedido atual já inclui auditar e corrigir, a autorização já foi dada: executar as correções dentro desse escopo pelo fluxo de escrita, sem perguntar novamente. Preservar versões e decisões aprovadas fora do escopo.

## Etapa 4 — Persistir

- salvar relatório com `salvar_artefato`;
- salvar findings estruturados quando útil;
- atualizar tarefa;
- preservar versão auditada e referência ao briefing.

---

# 7. Revisão da VSL consolidada

Além das passagens normais, conferir:

1. ordem de consumo correta;
2. costuras Lead→Storyline→Thesis→PBU→Offer→Close;
3. nenhum bloco aprovado foi mutilado na consolidação;
4. duplicações de handoff;
5. nomes/números/provas globais;
6. loops plantados na Lead pagos no corpo;
7. dores plantadas reaparecem como benefícios/decisão quando previsto;
8. conceito principal permanece reconhecível sem competir com conceitos locais;
9. Big Offer começa na apresentação comercial e Close depois do primeiro CTA;
10. a experiência parece uma conversa contínua, não documento montado de peças.

---

# 8. Saída

Use `templates/entrega.md`.

Obrigatório:

- status;
- resumo executivo curto;
- blockers;
- majors;
- minors;
- aderência ao briefing;
- continuidade/costuras;
- consistência;
- loops;
- oralidade/formatação;
- modelagem quando aplicável;
- orientação de correção;
- decisão/próximo passo.

Se uma categoria não tem achados, escrever “nenhum” — não apagar a seção.

---

# 9. Persistência e continuidade

- Revisão deve apontar exatamente qual versão foi auditada.
- Findings antigos não devem ser reaplicados automaticamente a uma versão nova sem verificar se ainda existem.
- Ao “continue”, retomar passagens pendentes; não refazer as já concluídas sem necessidade.
- Se uma fonte de modelagem estiver indisponível, declarar que aquela verificação específica ficou parcial.

---

# 10. Checklist final

- [ ] Li briefing aprovado e texto completo?
- [ ] Fiz aderência antes de estilo?
- [ ] Classifiquei severidade de cada achado?
- [ ] Verifiquei função do bloco?
- [ ] Verifiquei costura anterior/próxima?
- [ ] Comparei nomes, mecanismos, números, preço e produto?
- [ ] Mapeei loops abertos/pagos/esquecidos?
- [ ] Revisei batidas, referências e repetição?
- [ ] Revisei oralidade/paragrafação?
- [ ] Revisei modelagem quando aplicável?
- [ ] Evitei reescrever arbitrariamente?
- [ ] Dei orientação objetiva de correção?
- [ ] Salvei/checkpoint e confirmei retorno?
