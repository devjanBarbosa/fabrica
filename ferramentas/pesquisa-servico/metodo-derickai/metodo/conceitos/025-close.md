definition: 'O bloco da VSL que vem depois do primeiro CTA de compra. Ele transforma a fair offer em Big Offer (é onde a oferta fica "desleal") e dá motivos para agir agora a quem ficou depois do preço: quem ainda tem uma objeção ou acha a oferta boa mas está em cima do muro. Cada elemento faz uma de cinco coisas: tirar a fricção da compra, encolher o preço, aumentar o valor, tirar o risco ou empurrar a decisão.'
properties:
- name: id
  type: string
  required: true
  pattern: ^close_[a-z0-9_]{3,}$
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

# Fechamento (close)

## Definição

Tudo o que vem **depois do preço revelado e do primeiro CTA**. Ele tem dois trabalhos:

1. **Transformar a fair offer em Big Offer.** É onde a oferta fica "desleal": a pessoa sente que está passando a perna em você. Por isso a oferta já precisa ser boa sem ele (R-OFFER-01).
2. **Dar motivos para agir agora** ao público que ficou depois do preço. Quem saiu não ia comprar; quem clicou já comprou. Quem ficou tem uma objeção ou está em cima do muro. É o público que importa.

## As cinco funções

| Função | Elementos | O que mexe na oferta |
| --- | --- | --- |
| **1. Tirar a fricção da compra** | Segurança do checkout, acesso, discrição (campos do fechamento) | Esforço necessário |
| **2. Encolher o preço** | Reforço de preço: por dia ("menos de 1 real por dia"), comparado com o que ela já gasta (campo do fechamento) | Dimensão de valor |
| **3. Aumentar o valor** | Bônus, presente surpresa, empilhamento express | Dimensão de valor |
| **4. Tirar o risco** | Garantia | Alcançabilidade (o medo) |
| **5. Empurrar a decisão** | Escassez, urgência, duas escolhas (campo do fechamento), CTAs de compra | Tempo de decisão |

Depois do fechamento vêm o Q&A (com a retirada de bônus) e o downsell do close.

## Drama: a oferta ficando melhor ou indo embora

A pessoa dá mais valor ao que pode perder do que ao que pode ganhar (Jason). O fechamento usa isso em duas direções:

- **A oferta fica melhor** ("isso não é minha forma final"): o presente surpresa depois do "é isso, até logo" (LipoGummies).
- **A oferta vai embora:** a retirada de bônus no Q&A (Protocolo Reset).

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
