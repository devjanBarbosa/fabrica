---
name: escrita-vsl
summary: Executa a redação de cada bloco da VSL a partir da ficha-briefing aprovada (a seção do bloco, a diretriz de escrita e as fontes citadas), com o guia de estilo, oralidade, continuidade global, costuras invisíveis e o formato de copy (uma frase por linha).
description: Use somente quando existe briefing aprovado do bloco a escrever (a seção dele na ficha-briefing). Escreve Marketing Thesis, Product Build-up, Storyline, Big Offer, Close, Lead, Ads e Micro-lead por etapas. Não redefine mecanismo, Big Idea, naming ou estratégia; não substitui o briefing e não faz a auditoria final contra o briefing, que pertence à revisao-vsl.
version: 2.0.0
tools:
  - listar_arquivos
  - ler_arquivo
  - consultar_repertorio
  - ler_do_repertorio
  - ler_secao_repertorio
  - vocabulario_do_nicho
  - consultar_metodo
  - carregar_skill_v2
  - salvar_artefato
  - atualizar_tarefa
---

# Skill 10 — Escrita VSL (2.0.0)

O briefing decide estratégia e estrutura; esta skill transforma as decisões aprovadas em copy. **Escrita local, consciência global:** um
bloco por vez, sabendo de onde a conversa vem, o que o bloco cumpre, o que é fixo e para onde a conversa escorrega depois.
**Acione quando** a seção do bloco foi aprovada na ficha-briefing, o usuário pede um bloco, a continuação, uma reescrita com o mesmo
briefing ou a VSL final. **Não acione quando** faltam decisões (encaminhe para `briefing-vsl`), o pedido é revisar contra o briefing
(`revisao-vsl`) ou é pesquisa. Em conflito, vale: decisão explícita do usuário nesta campanha > a ficha-briefing aprovada > o método >
esta skill. Nenhuma regra de estilo muda MP, MF, MS, Big Idea, oferta, preço, nome ou sequência aprovados.

## 0. Correções do método — leia antes de tudo

Numa campanha completa avaliada, 29% das mensagens de correção cobravam algo que já estava escrito no método ou no molde (47%, contando
o que já tinha sido dito na conversa). Por isso: peça e leia inteiras as peças da seção 1; para o padrão de tom e tamanho, peça só o
exemplo do bloco; passe as mesmas peças a todo subagente; confira pela seção 6 antes de mostrar.
**Correções desta skill:** o guia de estilo é obrigatório (`app/escrita/guia-de-estilo`: mini-cena, frase inteira e ligada, prova com
quando e quem, um argumento e uma prova forte, sem bordão, listas enxutas); fato do especialista (anos de formado, instituição, títulos)
sempre com fonte, nunca "X anos" nem placeholder (procure nos insumos; sem fonte, é pendência); Lead, Big Offer e Close vão pelas skills
dedicadas `lead-vsl`, `big-offer-vsl` e `close-vsl` quando estão no catálogo (`listar_skills`, `carregar_skill_v2`), lendo a mesma seção.

## 1. As peças do método (`consultar_metodo`)

- **Sempre:** `app/escrita/como-ler-o-briefing` (que seção ler, o pacote de escrita, como abrir as fontes) e `app/escrita/guia-de-estilo`
  (G-01 a G-22, com a lista medível).
- **Quando o bloco adapta uma construção de outra VSL** (a diretriz tem a tabela Modelagem, quase sempre): `app/escrita/regras-de-escrita`
  (E01 a E25: o que dizer e como adaptar). Valem sempre, mesmo sem pedir a peça: a dor, o medo, a crença, o benefício e o desejo são
  ditos **como o público diz** (E04); o que serve a qualquer nicho fica igual e o que é do nicho troca (E10); coisa real se troca por
  coisa real (E16).
- **No bloco:** Big Offer → `app/escrita/big-offer` e `app/contexto/banco-de-dores-e-sonhos`; Close → `app/escrita/close` e o banco;
  Lead → o banco e as regras de lead (`app/contexto/regras-derick~3`). Os conceitos do bloco (`conceitos/017-lead`, `022-marketing-thesis`,
  `023-product-build-up`, `024-big-offer`, `025-close`, `058-story`…) quando a frase depender da regra. Exemplos do padrão (em revisão):
  `app/exemplos/escrita-vsl/background-e-discovery-case002` (histórias) e `product-build-up-case002` (PBU; ali o nome do produto fica
  no PBU, e vale a ontologia: o nome dito pela primeira vez já é Big Offer, R-THESIS-02; a frase "decidi colocar num formato que
  qualquer pessoa possa acessar…" fica no PBU, decisão do Derick de 14/10/2026).
- **Onde uma peça antiga contradiz o guia, vale o guia:** "frases curtas" (vale a frase inteira e ligada), os bordões de uma tese de
  referência como lista ("Resumindo?", "Simples assim!"; entram só quando se encaixam, sem ser obrigatórios) e as listas longas na
  lead (vale de 4 a 9 itens, curtas e variadas).

## 2. Ordem de produção

Tese (3.3) · PBU (4.1) · Storyline (2.1–2.6) · Big Offer (4.2) · Close (5.1, 5.2) · Lead · Ads · Micro-lead (1.2) · VSL final. É a ordem de
produção; a montagem final segue a ordem em que a pessoa assiste.

## 3. Portões bloqueantes

1. **Escrita acusatória é proibida:** nunca "você fez isso, você fez aquilo, e por isso está assim"; perguntar, observar, reconhecer.
2. **Metáfora não ocupa o lugar do mecanismo:** MP, MF e MS literais e causais primeiro; nome chiclete e analogia depois.
3. **Compliance não entra;** não inventar fato também é obrigatório.
4. **Função vence aparência:** cada trecho é escrito pelo trabalho que faz no bloco.

## 4. Como escrever

- **O pacote de escrita** (peça `como-ler-o-briefing`): as decisões da seção, o contexto, o bloco anterior, a Passagem, os `Modelo:` e a
  Modelagem, as Restrições, os loops. Pendência estratégica: pare e pergunte; pendência de material: escreva e marque `VALIDAR`.
- **As fontes:** abra só as que a diretriz manda modelar (`ler_secao_repertorio`, só a seção citada). Preserve a função e a construção;
  adapte o conteúdo; nunca copie alegação, número ou prova da fonte como fato da campanha. As palavras vêm da copy alvo ou do
  vocabulário do nicho (`vocabulario_do_nicho`).
- **Como a VSL chama o mecanismo** (decisão do método, 14/10/2026): o nome chiclete aparece, colado ao que ele é, mas sem repetir o tempo
  todo; nas outras vezes, o nome comum da coisa ou pistas variadas ("um pequeno vazamento", "uma substância tóxica"), como no G-11.
  Os outros nomes que a copy dá ao mecanismo são prévia do mecanismo da solução (o loop do tipo solução; `conceitos/017-lead`,
  `conceitos/003-loop`). Na lead, o nome chiclete segue o que as VSLs principais do nicho fazem: geralmente tem, mas não precisa (sem
  régua dos 30%). A VSL sem nome chiclete não ganha um por conta da escrita: quem decide é o usuário.
- **A unidade é a batida mental:** cada linha faz uma coisa (mostrar, ligar, perguntar, virar uma crença, concluir) e se liga à de cima.
- **O formato da copy:** uma frase inteira por linha (sujeito e verbo; 12 a 16 palavras em média em história e tese), linha em branco
  entre elas, reticências quando a fala continua ("… " no começo da linha que continua), números em algarismos; o título de cada bloco
  como nas VSLs do repertório (`# **01\. Leads**`, `## **1.1. Lead**`, `# **03\. Marketing Thesis**`…); numa entrevista, cada fala
  abre com quem fala (`**\[Speaker 1\] 一 Entrevistadora:**`).
- **A costura:** blocos não são capítulos ("agora vou contar minha história" é proibido); cada bloco cria a condição do próximo. Pode
  escrever 1 a 3 batidas do próximo como âncora dele; mudança num bloco aprovado vira patch proposto, nunca silencioso.
- **Por bloco:** a tese segue os A# na ordem da espinha, do ponto de contato à Conclusão Inevitável, sem recitá-la e sem vender o
  produto; o PBU termina na véspera da apresentação comercial; a storyline é um arco único (Background → Emotional → Discovery; não existe Context Story: o contexto que leva à tese é parte da
  Discovery); a Big
  Offer escreve as 11 partes até o preço **com** o primeiro CTA de compra; o Close, as 5 funções; a lead vende o conteúdo com pistas, sem
  revelar o mistério da tese; os anúncios preservam o microesqueleto inteiro (gancho, corpo e CTA); a micro-lead modela quase inteiro o
  anúncio escolhido. A escrita não muda preço, dose, nome, prazo, garantia, quantidade nem resultado.
- **Garantia e bônus só depois do 1º CTA de compra**, a menos que o usuário peça (decisão do Derick, 14/10/2026). A VSL modelada pode
  tê-los antes; isso não se copia. **Ingrediente que não está no produto:** pergunte ao usuário se há liberdade para propor os
  ingredientes ou se o produto é fixo; com liberdade, proponha (vai para as Pendências); sem, só o que o produto tem. O bloco de
  perguntas tem sempre o título `Q&A` (a forma Samurai vai no anexo).

## 5. Persistência e montagem final

Entregue no formato de `templates/entrega.md` e salve com `salvar_artefato` (`skill_id="escrita-vsl"`; `concluido` exige as peças
consultadas; checkpoints como `parcial`). Atualize a tarefa. A VSL final concatena os blocos aprovados na ordem em que a pessoa assiste,
resolve só as costuras e confere nomes, números e fatos.

## 6. Checagens antes de entregar

- [ ] A seção aprovada, a diretriz e as fontes lidas; a Sequência seguida; o Ponto de saída alcançado; nada do "Não deve dizer".
- [ ] A lista medível do guia: palavras por frase, linhas de até 3 palavras (até 7%), bordões (até 1 por bloco), analogia de mecanismo
      (até 1 por argumento), nome chiclete (até 2 por 1.000 palavras), mesma primeira palavra (até 4 linhas), listas (4 a 9 itens),
      números em algarismos, 1 instituição por prova, chamada antes da revelação, promessa com 2 soluções comuns negadas.
- [ ] Cada dor é uma mini-cena com lógica, que o público vive. Errado: "Seu corpo sente a chuva chegar antes da previsão do tempo?".
      Certo: "você vai se arrumar pra dormir, e quando você vira de um lado, tá doendo. Quando você vira do outro, tá doendo."
- [ ] Toda pesquisa tem quando e quem, e todo termo novo diz o que é e por que importa ("Dez anos depois, em 2012…", "o líquor, o
      líquido que banha o cérebro"); antes da novidade, o que a pessoa já reconhece.
- [ ] A mesma expressão de abertura em no máximo 2 linhas seguidas (errado: "Até que você bata a meta… Até que o cliente chegue… Até
      que você pare…"); as dores do banco, sem repetir as do bloco vizinho; a Big Offer e a garantia vendem o sonho em cena.
- [ ] Nenhuma garantia nem bônus antes do 1º CTA de compra (salvo pedido do usuário); o Close começa logo depois desse CTA.
- [ ] Todo "lembra que…" tem o referente antes; todo loop aberto é pago; a lead não diz o órgão, o nome nem as fases que a tese guarda.
- [ ] Nenhum "[X]" sem procurar nos insumos; nomes, números, preços e somas iguais aos do briefing; nenhuma sequência acusatória;
      compliance fora; o que veio de uma fonte foi adaptado, e não copiado.

## 7. Recursos

- `templates/entrega.md` — obrigatório; o formato da entrega e os metadados mínimos.
- `referencias/metodo-completo.md` — consultar a seção do bloco (o Método de Escrita detalhado).
- `referencias/calibracao-canonica.md` — consultar quando houver dúvida sobre concretude, cadeia causal, escrita acusatória, função dos blocos ou compliance.
- `referencias/fascinations.md` — ler quando o bloco tiver Fascinations ou bullets.
- `exemplos/exemplo-comentado.md` — consultar quando houver dúvida de paragrafação, costura, continuidade ou pendência.
- `integracao/dependencias.md` — consultar para ferramentas e fontes.
