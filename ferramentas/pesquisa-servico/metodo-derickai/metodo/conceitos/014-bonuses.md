definition: 'Um produto entregue de graça junto com o principal, vendido como se fosse um produto novo, para deixar a oferta desleal. Vem de algo que o mercado já comprou ou está comprando (um produto escalando, um best-seller, um produto que escalou no passado). Cada bônus tem uma função: derrubar uma objeção específica, complementar o que a pessoa está comprando ou acelerar o resultado dela. É sempre de consumo fácil, e quanto mais feito para você, melhor. Também pode ser um sorteio, em que o prêmio não é garantido e depende da compra (bonus_type draw).'
properties:
- name: id
  type: string
  required: true
  pattern: ^bonus_[a-z0-9_]{3,}$
- name: name
  type: string
  required: true
  description: O nome, com o benefício no título (por exemplo, "Como Deixar Um Homem Sexualmente Obcecado por Você!").
- name: format
  type: text
  required: true
  description: O formato (sistema, funcionalidade, ferramenta, protocolo, aplicativo, suplemento a mais, gadget, livro digital, aula rápida…).
- name: promise
  type: text
  required: true
  description: A promessa do bônus, em forma de fascination.
- name: declared_value
  type: text
  required: true
  description: O valor declarado e o motivo dele ("geralmente é vendido por R$ 297").
- name: objection
  type: text
  required_if: function = objection
  description: A objeção específica que o bônus derruba.
- name: exclusivity
  type: enum
  values:
  - anywhere
  - expert-only
  - rare
  - never-sold
  - now-only
  description: O quanto é difícil conseguir o bônus fora da oferta, do mais fraco ao mais forte. anywhere = vende em qualquer lugar; expert-only = só o expert vende; rare = não é mais vendido ou é raro; never-sold = nunca foi vendido ao público; now-only = só existe agora e vai sumir.
- name: bonus_type
  type: enum
  values:
  - gift
  - draw
  required: false
  description: 'Como o bônus chega a quem compra (desde a v0.2.0; sem o campo, vale gift). gift = o bônus comum, entregue de graça a todo mundo que compra; draw = sorteio: o prêmio não é garantido e depende da compra (só quem compra concorre, e só quem é sorteado ganha), como os vales-presente sorteados entre quem garante o acesso no dia (Segredo das Aeromoças).'
rules:
- id: R-BONUS-01
  statement: Todo bônus tem uma função (derrubar uma objeção, complementar ou acelerar o resultado).
  check: llm
  severity: error
- id: R-BONUS-02
  statement: Todo bônus é vendido como um produto novo, com nome, promessa, valor declarado e, se possível, bullets.
  check: llm
  severity: error
- id: R-BONUS-03
  statement: Nada que dê trabalho entra como bônus. O consumo é fácil pela natureza do bônus (ferramenta, app, feito para você) ou pela forma de apresentar (um livro digital vendido por fascinations, uma aula "rápida", "direto ao ponto").
  check: llm
  severity: error
- id: R-BONUS-04
  statement: A soma dos valores declarados dos bônus supera o valor do produto principal. Se os bônus valem tanto, o principal vale ainda mais.
  check: code
  severity: warning
- id: R-BONUS-05
  statement: O bônus vem de algo que o mercado já comprou ou está comprando, e não de um material qualquer do produtor.
  check: human
  severity: warning

# Bônus

## Definição

Um produto entregue **de graça** junto com o principal, **vendido como se fosse um produto novo**, para deixar a oferta desleal. Fica no fechamento, sempre depois do preço.

## De onde vem

De algo que o mercado **já comprou ou está comprando**. Se o mercado já pagou por aquilo, a pessoa enxerga valor sem você precisar convencer. Ver origem do bônus:

| Origem | Exemplo |
| --- | --- |
| Produto escalando agora | Uma VSL de "protocolo para preservar a massa muscular" escalando; você vende Mounjaro via telehealth, e o protocolo de massa muscular vira bônus |
| Best-seller | "Desvendando a Mente Masculina", *"best-seller em seu ano de lançamento"* (Frases da Paixão) |
| Produto que escalou no passado | O Truque das Lésbicas, VSL validada no Brasil, entrou como bônus em ED |

## Para que serve

Ver função do bônus:

| Função | Exemplo |
| --- | --- |
| Derrubar uma objeção específica | "Cardápio da Família Sem Açúcar" responde ao "eu cozinho pra família" (Protocolo Reset) |
| Complementar | "Sinais da Paixão" (saber se ele está apaixonado) complementa as frases |
| Acelerar o resultado | "Protocolo Anti-Crise de 24 Horas" (Protocolo Reset) |

## Formato: consumo fácil

Nada que dê trabalho. Horas de conteúdo parecem tarefa, e não presente (o Hormozi diz o mesmo: ferramenta e checklist valem mais que horas de gravação).

- **Pela natureza:** sistema, funcionalidade, ferramenta, protocolo, aplicativo, suplemento a mais, gadget. Quanto mais **feito para você**, melhor.
- **Pela forma de apresentar:** o livro digital vira consumo fácil quando é vendido por fascinations; a aula, quando é "rápida" e "vai direto ao ponto".

## Tipo: presente ou sorteio

Ver a propriedade `bonus_type` (desde a v0.2.0):

| Tipo | O que é | Exemplo |
| --- | --- | --- |
| gift (presente) | O bônus comum: todo mundo que compra recebe | "Sinais da Paixão", de graça junto com o programa (Frases da Paixão) |
| draw (sorteio) | O prêmio **não é garantido** e **depende da compra**: só quem compra concorre, e só quem é sorteado ganha | *"Se você garantir o seu acesso ao Burn App hoje… Nós vamos sortear um 3 vales presente US$ 3 mil na Nordstrom."* (Segredo das Aeromoças) |

No sorteio, a copy costuma somar os prêmios (*"são US$ 9 mil em prêmios"*), dizer que a chance é alta e explicar por que aquele prêmio (o guarda-roupa que deixa de servir depois de emagrecer).

## Como é vendido (molde do Frases da Paixão)

1. **Nome com benefício:** "Como Deixar Um Homem Sexualmente Obcecado por Você!"
2. **Formato rápido:** *"meu 'treinamento rápido' de 3 aulas"*
3. **Promessa em fascination:** *"existe uma frase de 5 palavras que se você ouvir saindo da boca de um homem… pode ter certeza que o coração dele é SEU"*
4. **Bullets:** *"7 mensagens de texto que funcionam melhor que viagra! (… com a número #5)"*
5. **Valor declarado com motivo:** *"É um dos meus treinamentos mais vendidos… por isso que eu vendo ele a R$ 597"*
6. **"100% de graça" + CTA**

O Protocolo Reset acrescenta o **detalhe de página**: *"Na página 4, eu te mostro o chá feito com 2 ingredientes."*

## Exclusividade (critério do Jason, expandido)

Quanto mais difícil de conseguir fora da oferta, mais o bônus vale.

| Nível | O bônus… | Exemplo |
| --- | --- | --- |
| anywhere | Vende em qualquer lugar | Um livro qualquer da Amazon |
| expert-only | Só o expert vende | *"Eu vendo ele a R$ 597"* |
| rare | Não é mais vendido ou é raro | *"NÃO é comercializado há mais de 2 anos… cópias raras vendidas por 240 reais"* |
| never-sold | Nunca foi vendido ao público | *"Vendido individualmente APENAS para algumas pessoas"* |
| now-only | Só existe agora e vai sumir | O bônus que sai a cada pergunta do Q&A (Protocolo Reset) |

## Contraexemplos

- **Um ingrediente extra que resolve SOP.** É componente, e não bônus.
- **"100 horas de gravações das nossas mentorias."** Dá trabalho (R-BONUS-03).
- **FCC: "Aulão de Ideias pro seu Nicho" sem valor declarado.** Falta o valor (R-BONUS-02).

## Perguntas de competência

- De onde vem a ideia do bônus? Qual é a função?
- É de consumo fácil?
- Tem nome, promessa, valor e bullets?
- A soma supera o valor do produto?
