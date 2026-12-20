---
id: close
kind: object-type
label: Fechamento
aliases: [fechamento, close, bloco de fechamento]
version: 0.2.1
status: draft
parent: null
definition: >-
  O bloco da VSL que vem depois do primeiro CTA de compra. Ele transforma a fair offer em Big Offer (é onde a oferta fica "desleal") e dá motivos para agir agora a quem ficou depois do preço: quem ainda tem uma objeção ou acha a oferta boa mas está em cima do muro. Cada elemento faz uma de cinco coisas: tirar a fricção da compra, encolher o preço, aumentar o valor, tirar o risco ou empurrar a decisão.
distinct_from:
  - id: offer
    difference: >-
      A oferta vai da apresentação do produto até o preço e precisa ser boa sozinha. O fechamento vem depois e só a transforma em Big Offer. "Se a tua oferta precisou de bônus e garantia para vender, é porque a sua oferta é ruim."
  - id: big-offer
    difference: >-
      O bloco Big Offer termina no preço com o primeiro CTA; o fechamento começa logo depois. O primeiro CTA ainda é Big Offer.
  - id: qa
    difference: >-
      O Q&A é bloco próprio, no fim da VSL, para quem continua assistindo com alguma dúvida. A retirada de bônus acontece dentro dele.
  - id: close-downsell
    difference: >-
      O downsell do close é uma técnica que acontece depois da perda dos bônus, dentro da VSL; o fechamento é o bloco inteiro. Não confundir com o downsell do funil (junto com o upsell), que é um conceito próprio.
library: system/references/vsl-funnel-references/08-vsl-close-lib
properties:
  - name: id
    type: string
    required: true
    pattern: "^close_[a-z0-9_]{3,}$"
  - name: text
    type: text
    description: O texto do bloco.
  - name: checkout_security
    type: text
    group: friction
    description: O que acontece depois do clique (página segura, dados pedidos, formas de pagamento, proteção dos dados, discrição na entrega).
  - name: access
    type: text
    group: friction
    description: Como a pessoa recebe o produto e como começa hoje.
  - name: price_reinforcement
    type: text
    group: price
    description: O preço encolhido ("menos de 1 real por dia… menos que um cafezinho") e comparado com o que ela já gasta (por exemplo, a caixa do remédio).
  - name: two_choices
    type: text
    group: decision
    description: As duas escolhas (o caminho atual, com os pesadelos em escalada, contra a vida com o produto).
  - name: conclusion
    type: text
    description: A despedida ("Eu já fiz a melhor proposta que eu podia pra você…").
  - name: offer_effect
    type: text
    group: evaluation
    description: O que o fechamento faz com a oferta nos três critérios (dimensão de valor, esforço necessário, alcançabilidade).
relations:
  - name: offer
    predicate: uses
    target: offer
    cardinality: "1"
    description: A oferta que o fechamento transforma em Big Offer.
  - name: bonuses
    predicate: has_part
    target: bonuses
    cardinality: "0..n"
    group: value
    description: Os bônus.
  - name: surprise_gift
    predicate: has_part
    target: surprise-gift
    cardinality: "0..1"
    group: value
    description: O presente surpresa.
  - name: stacking
    predicate: has_part
    target: stacking
    cardinality: "0..1"
    group: value
    description: O empilhamento express.
  - name: guarantee
    predicate: has_part
    target: guarantee
    cardinality: "1"
    group: risk
    description: A garantia.
  - name: scarcity
    predicate: has_part
    target: scarcity
    cardinality: "0..n"
    group: decision
    description: Limites de quantidade.
  - name: urgency
    predicate: has_part
    target: urgency
    cardinality: "0..n"
    group: decision
    description: Limites de tempo.
  - name: ctas
    predicate: has_part
    target: cta
    cardinality: "1..n"
    group: decision
    description: Os CTAs de compra repetidos ao longo do bloco.
  - name: perception_after
    predicate: classified_as
    target: offer-perception
    cardinality: "0..1"
    group: evaluation
    description: A percepção da oferta depois do fechamento (em geral, de fair offer para Big Offer).
rules:
  - id: R-CLOSE-01
    statement: Nada do fechamento aparece antes do preço revelado e do primeiro CTA.
    check: llm
    severity: error
  - id: R-CLOSE-02
    statement: Bônus e garantia nunca aparecem antes do preço.
    check: llm
    severity: error
  - id: R-CLOSE-03
    statement: Os valores (de cada bônus, da soma, do preço e do downsell do close) são os mesmos em todos os pontos da VSL.
    check: code
    severity: error
  - id: R-CLOSE-04
    statement: O fechamento cobre os benefícios que os criativos prometeram. Quem chegou por um benefício precisa reencontrá-lo aqui.
    check: llm
    severity: warning
  - id: R-CLOSE-05
    statement: Nada de "argumento do caridoso" ("só cobro os custos do site e da equipe"). As pessoas não acreditam em caridade.
    check: llm
    severity: warning
  - id: R-CLOSE-06
    statement: A ordem dos elementos é decisão de execução (skill). A ontologia só define os elementos e o que cada um faz.
    check: human
    severity: warning
used_by: []
sources:
  - "Mapa da ficha (08/10/2026): campos e ligações para a ficha virar objetos, aprovados pelo Derick depois da verificação de colisões"
  - Método próprio (workshop Big Offer; close aprovado do Protocolo Reset)
  - "Alex Hormozi, curso de oferta (bônus, garantias, escassez e urgência)"
  - "Jason Fladlien, Mastering the Offer (grátis, risco, drama)"
---
# Fechamento (close)

## Definição

Tudo o que vem **depois do preço revelado e do primeiro CTA**. Ele tem dois trabalhos:

1. **Transformar a fair offer em Big Offer.** É onde a oferta fica "desleal": a pessoa sente que está passando a perna em você. Por isso a [[010-offer|oferta]] já precisa ser boa sem ele (R-OFFER-01).
2. **Dar motivos para agir agora** ao público que ficou depois do preço. Quem saiu não ia comprar; quem clicou já comprou. Quem ficou tem uma objeção ou está em cima do muro. É o público que importa.

## As cinco funções

| Função | Elementos | O que mexe na oferta |
| --- | --- | --- |
| **1. Tirar a fricção da compra** | Segurança do checkout, acesso, discrição (campos do fechamento) | Esforço necessário |
| **2. Encolher o preço** | Reforço de preço: por dia ("menos de 1 real por dia"), comparado com o que ela já gasta (campo do fechamento) | Dimensão de valor |
| **3. Aumentar o valor** | [[014-bonuses\|Bônus]], [[050-surprise-gift\|presente surpresa]], [[015-stacking\|empilhamento express]] | Dimensão de valor |
| **4. Tirar o risco** | [[013-guarantee\|Garantia]] | Alcançabilidade (o medo) |
| **5. Empurrar a decisão** | [[051-scarcity\|Escassez]], [[052-urgency\|urgência]], duas escolhas (campo do fechamento), [[016-cta\|CTAs de compra]] | Tempo de decisão |

Depois do fechamento vêm o Q&A (com a [[015-bonus-withdrawal|retirada de bônus]]) e o [[016-close-downsell|downsell do close]].

## Drama: a oferta ficando melhor ou indo embora

A pessoa dá mais valor ao que pode perder do que ao que pode ganhar (Jason). O fechamento usa isso em duas direções:

- **A oferta fica melhor** ("isso não é minha forma final"): o presente surpresa depois do "é isso, até logo" (LipoGummies).
- **A oferta vai embora:** a [[015-bonus-withdrawal|retirada de bônus]] no Q&A (Protocolo Reset).

## Exemplos de instância (corpus)

A ordem muda de VSL para VSL (R-CLOSE-06):

| Frases da Paixão | Protocolo Reset |
| --- | --- |
| 1. Checkout seguro (PayT, LGPD) | 1. Checkout (Payt) |
| 2. Escassez de vagas + CTA | 2. Preço por dia + comparação com a pregabalina |
| 3. Garantia condicional de 60 dias + CTA | 3. Escassez de 150 vagas + motivo |
| 4. 3 bônus, cada um com CTA | 4. Acesso |
| 5. Empilhamento express + CTA | 5. 6 bônus ("presentes") |
| 6. Duas opções + CTA | 6. Empilhamento + CTA |
| 7. Presente surpresa + "faz por você" + CTA | 7. Garantia escalonada |
| 8. Conclusão ("eu já fiz a melhor proposta que podia") | 8. Duas escolhas, custo de não agir, depoimento |
| | 9. Urgência + CTA |
| | 10. Vantagem de quem decide primeiro → Q&A com retirada de bônus → downsell do close |

## Relação com o Hormozi e o Jason

| Derick | Hormozi | Jason |
| --- | --- | --- |
| O fechamento transforma fair offer em Big Offer | Valor percebido muito maior que o preço ("vender dólares com desconto") | Valor percebido, não real |
| Garantia = segurança | Garantia multiplica as vendas por 2 a 4 | Assumir o risco do cliente ganha o mercado |
| Bônus vendido como produto novo | Bônus maiores que o produto; cada um contra uma objeção | O grátis vence sempre; bônus exclusivo e temporário |
| Empilhamento express | Separar o núcleo dos extras | "Isso não é minha forma final" |
| Escassez e urgência | Quantidade × tempo | Queremos o que não podemos ter |
| Duas escolhas | Não aborda | A dor move mais que o ganho |

## Contraexemplos

- **FCC: preço revelado, 3 bônus, e só depois o primeiro CTA.** O primeiro CTA deveria colar no preço; os 3 bônus deveriam ser apresentados depois disso.
- **"Esse é o valor mínimo que eu posso cobrar devido aos custos de site, página e hospedagem."** (Frases da Paixão) É o argumento do caridoso (R-CLOSE-05).

## Perguntas de competência

- O fechamento começa depois do preço e do primeiro CTA?
- Cada uma das cinco funções está coberta?
- Os valores batem em todos os pontos?

## Pendências

- Nenhuma.
