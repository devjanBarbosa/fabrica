definition: O conjunto das três histórias da VSL (background, emotional e discovery). Elas respondem às três perguntas que todo prospect faz ("por que eu deveria confiar em você?", "por que você acha que pode me ajudar?" e "como você descobriu isso?") e, assim, vendem a confiança. Junto com a tese, fazem a venda da esperança. Cada história vale pelo efeito emocional que o que aconteceu teve no herói, e não pelos acontecimentos.
properties:
- name: story_points
  type: text
  description: Os pontos da história, em ordem (a storyline), um por linha. Cada ponto cai numa fase das famílias de bloco.
rules:
- id: R-STORY-01
  statement: As histórias não precisam de drama extremo. Precisam responder às três perguntas de forma clara e evocar a dor que o prospect já vive.
  check: llm
  severity: warning
- id: R-STORY-02
  statement: O fracasso do prospect nunca é culpa dele. As soluções falham por um motivo, ou por causa de um vilão.
  check: llm
  severity: error

# História

## Definição

As três histórias respondem às três perguntas que todo prospect faz:

| História | Pergunta | O que vende |
| --- | --- | --- |
| Background story | "Por que eu deveria confiar em você?" | Confiança em quem fala |
| Emotional story | "Por que você acha que pode me ajudar?" | Confiança de que funciona até no caso dela |
| Discovery story | "Como você descobriu isso?" | Confiança na descoberta, e a ponte para a tese |

Juntas, elas **vendem a confiança**. Com a tese, fazem a **venda da esperança**.

## Princípio (Derick + Haddad)

- **Não precisa de drama extremo.** Derick: *"Não precisa dessas loucuras absurdas, não."* Haddad: *"Às vezes uma unha lascada é mais poderosa que um acidente de carro."* A dor que o prospect já vive basta.
- **Vale pelo efeito emocional no herói, e não pelos acontecimentos.** Haddad: *"A história nunca é sobre o que acontece. É sobre como o que acontece afeta emocionalmente o herói."*
- **Nunca é culpa do prospect.** As soluções falham por um motivo, e os vilões tiram dele a culpa.

## O herói

O tipo de herói decide o peso da background (credibilidade × familiaridade) e de quem é a emotional story.

## Relações

- Tem como partes a background, a emotional e a discovery, nessa ordem
- Classificada por um tipo de herói
- Usa vilões
- A discovery entrega a big idea para a tese

## Construção dentro da história × blocos separados

Os beats do Haddad depois da descoberta (resultados incríveis, o segredo se espalha, mito da criação do produto, callback emocional) mostram que essas construções podem ser feitas **dentro da história**, como ele faz, ou **em blocos separados**, como o Derick faz: o resultado na tese, a criação do produto no PBU e a volta à crise no close.

Hoje, a maior parte das VSLs que rodam faz do jeito do Derick, então é o que mais funciona agora. O jeito do Haddad pode voltar a funcionar, ou uma nova forma pode surgir. Por isso a ontologia separa os **conceitos** (o que cada construção é e com o que se relaciona) da **posição** em que aparecem. Na hora de escrever, as skills seguem o que mais funciona naquele nicho e mercado.
