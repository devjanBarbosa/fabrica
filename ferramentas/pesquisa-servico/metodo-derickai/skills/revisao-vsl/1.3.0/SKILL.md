---
name: revisao-vsl
summary: Audita blocos e VSL consolidada contra o briefing aprovado, continuidade e Método de Escrita, classificando problemas sem reescrever arbitrariamente a copy.
description: Use depois que um bloco foi escrito ou quando a VSL consolidada precisa ser auditada. Compara texto versus briefing, detecta omissões/invenções, inconsistências, loops, costuras, oralidade e falhas de função. Não redefine estratégia e não produz automaticamente uma nova versão; correções de redação devem voltar à Skill10 quando o usuário autorizar.
version: 1.3.0
tools:
  - listar_arquivos
  - ler_arquivo
  - consultar_repertorio
  - ler_do_repertorio
  - salvar_artefato
  - salvar_resultado_estruturado
  - atualizar_tarefa
  - consultar_metodo
  - ler_secao_repertorio
  - medir_escrita
  - conferir_congruencia_vsl
---

# Skill 11 — Revisão VSL

## 0. Correções do método (1.3.0) — valem antes de qualquer passagem

Vêm das correções reais de uma campanha completa, em que a VSL final saiu com um loop sem pagamento ("dois ajustes antes de ir ao
banheiro"). Em conflito, vale: decisão explícita do usuário nesta campanha > o método (as peças `conceitos/…`) > esta skill. O que
mudou e por quê está em `ALINHAMENTO.md`.

1. **O passe de congruência é obrigatório** em todo bloco e na VSL montada (`passe-de-congruencia.md`): os 11 itens, um por vez, cada
   um com `ok` ou `falha` e o trecho literal. Quem confere é você, item a item; a conferência por código (`conferir_congruencia_vsl`, quando
   existe na sessão) e `medir_escrita` dão a evidência, e não o veredito.
2. **As duas listas antes de julgar:** os loops abertos (o trecho que abre e o que paga) e os fatos fixos (nomes, fases, números,
   preços, garantia, bônus), tirados do briefing aprovado. Elas vão na entrega.
3. **O briefing nos dois formatos.**
   - **A ficha-briefing** (a da `briefing-vsl` 2.0.0, quando o documento da escrita traz `Briefing-fonte:` com o documento **e a
     seção**): leia a seção do bloco (Tese 3.3; PBU 4.1; histórias 2.2 a 2.6; Big Offer 4.2; Close 5.1 e 5.2; Lead, Anúncio e
     Micro-lead na 1.2) e o contexto (3.1, 3.2, 1.1), a **Diretriz de escrita** da seção (Função do bloco, Ponto de entrada, Sequência,
     Ponto de saída, Passagem para o próximo bloco, Restrições), os `Fonte:` e `Modelo:` que a diretriz manda modelar (com
     `ler_secao_repertorio`, só a parte citada) e a `# 06 - Pontos em Aberto`. Fato é o que o briefing marcou `[F#]`. A tabela do que
     ler para cada bloco está na peça `app/escrita/como-ler-o-briefing`.
   - **O briefing da 1.2.0** (Função do bloco, Ponto de entrada, Decisões, Handoff): como antes. "Handoff" e "Passagem para o próximo
     bloco" são a mesma coisa.
4. **Big Offer e Close pelas peças do método:** na revisão da Big Offer, confira as 11 partes da oferta (peça `app/escrita/big-offer`,
   R-BIGOFFER-04); no Close, as funções do fechamento (peça `app/escrita/close`). A Big Offer começa na apresentação do produto (o nome
   dito pela 1ª vez já é Big Offer; "decidi colocar num formato que qualquer pessoa possa acessar…" ainda é PBU) e termina no preço
   revelado com o 1º CTA colado nele; tudo o que vem depois é Close (R-BIGOFFER-01, R-CLOSE-01, R-CTA-01). Na VSL escrita, garantia
   ou bônus antes do 1º CTA de compra é falha do item 9, a menos que o usuário tenha pedido (decisões do Derick de 14/10/2026).
5. **As peças do método que esta skill pede** (`consultar_metodo`): sempre `conceitos/024-big-offer` e `conceitos/025-close`
   (as fronteiras da oferta e a regra dos valores iguais); por bloco, as de `metodo_quando_aplicavel` no `manifest.json`
   (fronteiras: a tabela do item 9 do passe; lead: `conceitos/017-lead` e `018-microlead`; tese: `022-marketing-thesis`, `029-argument`, `001-claim`; PBU: `023-product-build-up`;
   Q&A: `056-qa` e `017-samurai-qa`; nome chiclete: `027-sticky-name`; dores: `app/contexto/banco-de-dores-e-sonhos`). Peça grande vem
   em partes: leia todas.
6. **Revisão complementa, e não apaga.** A orientação de correção acrescenta ou troca o trecho apontado; nunca remove o que o usuário
   escreveu ou aprovou sem ele pedir.
7. **Nada de compliance**, também no item 10 do passe: ele só confere se a escrita inventou um fato que o briefing não decidiu (vai como
   `VALIDAR`); não julga se o estudo ou o número é verdadeiro (R-THESIS-10).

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
- `referencias/calibracao-canonica.md` — obrigatório sempre; concretude, cadeia causal, linguagem pessoal, proibição de escrita acusatória, função dos blocos e exclusão de compliance. Prevalece em caso de conflito.
- `referencias/fascinations.md` — ler quando a etapa ativa envolver Fascinations/bullets em Lead, Big Offer ou bônus/Close; não usar este recurso como processo de gancho/headline.
- `templates/entrega.md` — obrigatório.
- `passe-de-congruencia.md` — obrigatório sempre; os 11 itens em todo bloco e na VSL montada.
- `referencias/estilo-medivel.md` — obrigatório sempre; as regras de estilo com teste de sim ou não e os alvos medidos (item 11 do passe).
- `schemas/saida.schema.json` — registro privado opcional.
- `exemplos/exemplo-comentado.md` — consultar para severidade/comportamento.
- `integracao/dependencias.md` — ambiente, repertório e a conferência por código (`scripts/conferir_congruencia.py`, a referência da ferramenta; não é leitura).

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

Classificar pelo trabalho realizado, não pela forma superficial. Uma narrativa usada para sustentar a Thesis pode ser prova da Thesis; mencionar produto não transforma automaticamente o trecho em Product Build-up; uma prova não cria um bloco autônomo. O contexto e a função dominante decidem.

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

**Escrita acusatória é proibida e constitui BLOCKER.** Não basta suavizar uma sequência de culpa com “talvez”; a passagem inteira precisa ser reconstruída como conversa pessoal, casual e respeitosa.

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
- a paragrafação do método foi respeitada (uma batida por linha, linha em branco entre elas)?
- existe escrita acusatória, inclusive a cadência “você fez isso, depois fez aquilo, e por isso fracassou”?
- a fala interage de modo pessoal, casual e respeitoso, ou coloca o prospect no banco dos réus?
- ações, plataformas, valores, dores, benefícios e cenas foram nomeados concretamente quando havia base?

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

### Passagem 11 — Concretude do mecanismo e exclusões

- existe um MP central, um MF central e um MS central?
- retirando nomes chiclete, metáforas e analogias, ainda se entende o que acontece, por que acontece, o que precisa mudar e como a solução produz essa mudança?
- MP torna o MF necessário, MS executa o MF e o MF altera o MP ou aproveita a oportunidade?
- a Thesis parte de um ponto de contato aceito e avança um degrau por vez?
- cada degrau importante contém afirmação, prova/justificativa e conclusão/benefício?
- entrou auditoria, ressalva, suavização, nota ou restrição de compliance? Se entrou, remover: compliance não faz parte do DerickAI.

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
- qualquer trecho de escrita acusatória;
- mecanismo central sustentado apenas por nome, metáfora, analogia ou abstração;
- mais de um MP, MF ou MS central competindo na mesma tese;
- cadeia MP→MF→MS que não fecha causalmente;
- Thesis sem ponto de contato compreensível antes do mecanismo;
- classificação de bloco feita pela aparência quando a função observável é outra;
- conteúdo, ressalva, filtro ou nota de compliance.

## MAJOR

Não destrói a peça, mas enfraquece significativamente:

- proof/objection mal posicionada;
- repetição forte;
- passagem mecânica;
- oralidade artificial recorrente;
- benefício importante sem concretização;
- linguagem vaga que apaga plataformas, ações, valores, tentativas, dores, benefícios ou cenas disponíveis na base;
- excesso de conteúdo técnico que não move a crença nem torna o mecanismo mais claro;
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

## Etapa 1 — Rodar passagens 1–11 e o passe de congruência

Depois das passagens, rode o passe de congruência (`passe-de-congruencia.md`), com as duas listas (loops e fatos fixos) e a conferência por código quando ela existir. Cada item do passe que falha vira um achado com a severidade que o passe indica.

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
2. costuras na ordem em que a pessoa assiste: Micro-lead → Lead → histórias (Background, Emotional, Discovery) → Marketing Thesis → PBU → Big Offer → Close → Q&A (bloco ausente é permitido; bloco que volta, não: R-VSL-03);
3. nenhum bloco aprovado foi mutilado na consolidação;
4. duplicações de handoff;
5. nomes/números/provas globais;
6. loops plantados na Lead pagos no corpo;
7. dores plantadas reaparecem como benefícios/decisão quando previsto;
8. a Big Idea (o elemento-chave com o ângulo, que dá o posicionamento) permanece reconhecível sem competir com ideias locais;
9. Big Offer começa na apresentação comercial e Close depois do primeiro CTA;
10. a experiência parece uma conversa contínua, não documento montado de peças;
11. o passe de congruência inteiro na VSL montada (os 11 itens), com a lista de loops pagos e sem pagamento.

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
- passe de congruência (os 11 itens, com status e trecho) e as duas listas;
- medidas de estilo (os alvos de `referencias/estilo-medivel.md`);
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
- [ ] Classifiquei passagens pela função real, não pela aparência?
- [ ] Verifiquei costura anterior/próxima?
- [ ] Comparei nomes, mecanismos, números, preço e produto?
- [ ] Mapeei loops abertos/pagos/esquecidos, com o trecho que paga cada um?
- [ ] Rodei os 11 itens do passe de congruência, cada um com status e trecho?
- [ ] Preços, somas, bônus e nomes iguais em todos os blocos?
- [ ] A lead não revela o que a tese guarda? Todo "lembra que" tem o referente antes?
- [ ] Nenhuma sequência de mais de 2 linhas com a mesma abertura? Dores diferentes em blocos vizinhos?
- [ ] Medi o estilo contra os alvos (palavras por frase, linhas curtas, bordões, nome chiclete por mil palavras)?
- [ ] Revisei batidas, referências e repetição?
- [ ] Revisei oralidade/paragrafação?
- [ ] Bloqueei toda escrita acusatória?
- [ ] Confirmei um MP, um MF e um MS centrais, concretos e causalmente ligados?
- [ ] Confirmei que o mecanismo permanece claro sem nome chiclete, metáfora ou analogia?
- [ ] Confirmei ponto de contato e Afirmação → Prova/Justificativa → Conclusão/Benefício?
- [ ] Verifiquei concretude de plataformas, tentativas, ações, valores, dores, benefícios e cenas?
- [ ] Removi qualquer análise, ressalva, trava ou nota de compliance?
- [ ] Revisei modelagem quando aplicável?
- [ ] Evitei reescrever arbitrariamente?
- [ ] Dei orientação objetiva de correção?
- [ ] Salvei/checkpoint e confirmei retorno?
