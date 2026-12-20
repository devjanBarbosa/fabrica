definition: A técnica em que os bônus vão saindo da oferta, um a cada resposta do Q&A, para premiar quem decide primeiro. A pessoa vê a oferta encolher enquanto assiste, e cada bônus sai colado à pergunta do mesmo tema. Termina com a perda total e o downsell do close.
properties:
- name: id
  type: string
  required: true
  pattern: ^bw_[a-z0-9_]{3,}$
- name: rule_statement
  type: text
  required: true
  description: O anúncio da regra ("Eu gosto de dar uma vantagem a mais pra quem decide agir…").
- name: fairness_reason
  type: text
  required: true
  description: O motivo ("não acho justo que quem decidiu no começo receba o mesmo que quem esperou").
- name: withdrawal_order
  type: text
  required: true
  description: A ordem em que os bônus saem, com o favorito segurado até o fim.
rules:
- id: R-BW-01
  statement: Cada bônus sai colado à pergunta do mesmo tema.
  check: llm
  severity: warning
- id: R-BW-02
  statement: O bônus favorito é segurado até o fim.
  check: llm
  severity: warning
- id: R-BW-03
  statement: Há um CTA antes da primeira pergunta ("você pode entrar agora, enquanto eu ainda não respondi a primeira pergunta").
  check: llm
  severity: error

# Retirada de bônus

Os bônus vão saindo, um a cada resposta do Q&A, para premiar quem decide primeiro. É a urgência em forma de drama: a oferta encolhe diante da pessoa.

## Os passos (Protocolo Reset)

1. **Anunciar a regra:** *"Eu gosto de dar uma vantagem a mais pra quem… decide agir enquanto essa vantagem ainda está aqui."*
2. **Dar o motivo:** *"Não acho justo que a mulher que tomou a decisão logo no começo receba exatamente a mesma condição de quem esperou."*
3. **Declarar a ordem de saída**, com o favorito por último: *"eu vou segurar até a última pergunta"*.
4. **CTA antes da 1ª pergunta:** *"Você pode entrar agora… enquanto eu ainda não respondi a primeira pergunta."*
5. **A cada resposta:** aviso → reforço do benefício → contagem → *"Pronto. O Guia do Intestino Preso saiu desta condição"* → o que ainda resta.
6. **Segurar o favorito:** *"vou ser mais bonzinho e vou segurar ele por mais duas perguntas"*.
7. **Perda total:** *"Você perdeu todos os presentes que eu tinha pra você."*
8. **Downsell do close:** *"Não é justo você pagar o valor cheio… sendo que você não vai mais receber os presentes"*, por R$ 197 à vista, com a mesma garantia.

## Relações

- Usa os bônus
- Realiza a urgência do tipo "bônus sai"
- Acontece no Q&A, depois do fechamento, e leva ao downsell do close
