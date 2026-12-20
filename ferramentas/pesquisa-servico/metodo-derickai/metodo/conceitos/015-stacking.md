definition: A lista de tudo o que a pessoa leva (produto e bônus), cada item com o seu valor, terminando na soma, no preço, na garantia e no CTA. É o momento em que ela enxerga a distância entre o que recebe e o que paga.
properties:
- name: id
  type: string
  required: true
  pattern: ^stack_[a-z0-9_]{3,}$
- name: items
  type: text
  required: true
  description: A lista do que a pessoa leva, cada item com o seu valor.
- name: total_value
  type: text
  required: true
  description: A soma ("juntos valem aproximadamente R$ 1.271").
- name: text
  type: text
  description: O texto do empilhamento.
rules:
- id: R-STACK-01
  statement: O empilhamento tem a soma dos valores. Sem número, não há distância para enxergar.
  check: llm
  severity: error
- id: R-STACK-02
  statement: Os valores de cada item são os mesmos declarados na apresentação de cada bônus.
  check: code
  severity: error
- id: R-STACK-03
  statement: O produto principal entra na soma pelo valor da âncora, e não pelo preço.
  check: llm
  severity: warning

# Empilhamento express

A lista de tudo o que a pessoa leva, cada item com o seu valor, terminando na **soma, no preço, na garantia e no CTA**. É a versão rápida do stack do Russell Brunson e do Jason Fladlien.

O Hormozi explica por que funciona: separar o núcleo dos extras faz a pessoa sentir que leva 5 coisas, e não 1. "1 faca por $19 + 38 grátis" vale mais que "38 facas por $19".

## Molde (Frases da Paixão)

1. *"Você consegue perceber o quão insana é a proposta que eu tenho pra você aqui hoje?!"*
2. *"Você está levando:"* + a lista (produto + bônus), com o mockup na tela
3. *"São 4 materiais exclusivos que juntos valem aproximadamente R$ 1.271…"*
4. *"Mas, você está investindo apenas: 12x de R$ 13,76 ou… R$ 137 à vista!"*
5. *"E o melhor… uma garantia exclusiva… por 60 dias."*
6. *"Honestamente?! Essa é a melhor proposta que eu posso fazer aqui hoje."*
7. CTA: *"Pare tudo que você está fazendo, clique agora…"*

## Relações

- Usa os bônus, o preço e a garantia
- Termina num CTA de compra
- Faz parte do fechamento
