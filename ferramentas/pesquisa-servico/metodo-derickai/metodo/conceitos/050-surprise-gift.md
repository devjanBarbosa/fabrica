definition: 'Um bônus que não é revelado. Funciona pela curiosidade: a copy diz o que ele não é, mostra a cena da entrega e declara um valor alto, e o loop só é pago dentro do produto.'
properties:
- name: id
  type: string
  required: true
  pattern: ^gift_[a-z0-9_]{3,}$
- name: negation
  type: text
  required: true
  description: O que ele não é ("Não é um livro… não é um curso…").
- name: delivery_scene
  type: text
  description: A cena da entrega ("chegou uma mensagem no seu WhatsApp").
- name: declared_value
  type: text
  required: true
  description: O valor, por comparação ("tão valioso quanto o próprio treinamento") e/ou declarado ("por aproximadamente R$ 1.200").
- name: condition
  type: text
  description: A condição para receber, quando houver (por exemplo, só no kit de 6 frascos).
rules:
- id: R-GIFT-01
  statement: O presente surpresa nunca revela o que é; diz o que ele não é.
  check: llm
  severity: error
- id: R-GIFT-02
  statement: O presente tem valor declarado ou por comparação com o produto.
  check: llm
  severity: error

# Presente surpresa

Um bônus que **não é revelado**. Funciona pela curiosidade, e o loop só é pago dentro do produto.

## Como é montado (molde do Frases da Paixão)

1. **"Ainda tem mais":** *"E olha só que interessante… eu também quero te dar acesso a um 'presente surpresa'."*
2. **Promessa ligada ao desejo:** *"Algo incrível que pode te ajudar a fazer o homem da sua vida correr atrás de você ainda mais rápido."*
3. **Negação:** *"Não é um livro… não é um curso… absolutamente nada do que você está pensando."*
4. **Cena da entrega:** *"Você ficará chocada… ao ver que chegou uma mensagem no seu WhatsApp."*
5. **Valor por comparação:** *"Tão valioso quanto o próprio treinamento."*
6. **Valor declarado + exclusividade:** *"Vendido individualmente APENAS para algumas pessoas… por aproximadamente R$ 1.200."*
7. **Somar à oferta:** *"Eu acabei de oferecer mais R$ 1.200 em valor a essa oferta."*
8. **Apelo + CTA:** *"Não FAÇA isso por mim. Faça isso por VOCÊ."*

## Contraexemplos

- **"Bônus surpresa: o e-book Receitas Detox."** Revelou o que é; virou bônus comum (R-GIFT-01).
