definition: 'A técnica de escrever as perguntas do Q&A em tom de depoimento: em vez da dúvida seca ("em quanto tempo o produto chega?"), a pergunta traz o resultado já vivido ("o produto chegou muito rápido na minha casa, é normal?"). Assim ela responde a dúvida e, ao mesmo tempo, funciona como prova.'
properties:
- name: id
  type: string
  required: true
  pattern: ^sqa_[a-z0-9_]{3,}$
- name: question
  type: text
  required: true
  description: A pergunta em tom de depoimento, com quem pergunta e o resultado vivido.
- name: underlying_doubt
  type: text
  required: true
  description: A dúvida frequente que ela responde por trás (por exemplo, "em quanto tempo chega?").
rules:
- id: R-SQA-01
  statement: A pergunta traz um resultado já vivido e, ao mesmo tempo, uma dúvida frequente real.
  check: llm
  severity: error

# Samurai Q&A

A pergunta do Q&A escrita **em tom de depoimento**: ela responde a dúvida e, ao mesmo tempo, prova.

| Dúvida seca (Q&A tradicional) | Samurai Q&A |
| --- | --- |
| "Em quanto tempo o produto chega?" | *"Comprei ontem e já chegou hoje, é normal?"* (no nutra, leva ao "a gente dá prioridade pra quem compra 6 potes") |
| "Em quanto tempo eu vejo resultado?" | *"Doutor, eu tenho 62 anos e, já na primeira semana, a minha barriga desinchou. Isso é normal?"* (Protocolo Reset) |
| "Funciona mesmo?" | *"Enviei a frase pro meu ex e no mesmo dia ele voltou… é normal?"* (Frases da Paixão) |

No workshop do Derick: em vez de "a primeira pergunta que eu recebo é…", use a mensagem de uma cliente que já traz a prova.
