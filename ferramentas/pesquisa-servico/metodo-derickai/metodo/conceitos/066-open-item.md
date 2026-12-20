definition: 'O que a construção da copy deixa em aberto, visto pela análise: uma parte que a peça não tem e o conceito pede (lacuna), dois pontos que não batem (inconsistência), um loop que não é pago, uma afirmação sem a prova obrigatória ou uma prova só sustentando um argumento inteiro. É olhado pela construção da copy, e nunca por compliance (R-THESIS-10).'
properties:
- name: id
  type: string
  required: true
  pattern: ^open_[a-z0-9_]{3,}$
- name: open_item_type
  type: enum
  values:
  - gap
  - inconsistency
  - unpaid-loop
  - unproven-claim
  - single-proof
  required: true
  description: gap = lacuna, uma parte que a peça não tem e o conceito pede (não tem empilhamento, falta a parte 8 da oferta); inconsistency = dois pontos da peça que não batem ($210 × $199); unpaid-loop = um loop aberto que não é pago; unproven-claim = uma afirmação sem prova onde a prova era obrigatória (R-CLAIM-01); single-proof = uma prova só sustentando um argumento ou a tese inteira.
- name: description
  type: text
  required: true
  description: O que está em aberto, em uma frase.
- name: missing_part
  type: string
  required_if: open_item_type = gap
  description: O conceito ou o campo que falta (por exemplo, "stacking", "offer.reference_value", "offer-benefit-matrix.emotional_benefit").
- name: interpretation
  type: text
  description: Na lacuna, a fase interpretada, ou seja, o que entraria ali.
- name: location_a
  type: string
  required_if: open_item_type = inconsistency
  description: Onde está o primeiro ponto (o arquivo e a fase, ou o campo da ficha).
- name: location_b
  type: string
  required_if: open_item_type = inconsistency
  description: Onde está o segundo ponto, que não bate com o primeiro.
rules:
- id: R-OPENITEM-01
  statement: O ponto em aberto é olhado pela construção da copy, e nunca por compliance. Não entra julgar se um fato, um estudo ou um número é verdadeiro ou tem fonte (R-THESIS-10).
  check: llm
  severity: error

# Ponto em aberto

O que a construção da copy deixa em aberto. Junta numa coisa só o que antes eram notas soltas: as lacunas ("não tem empilhamento") e as inconsistências ("$210 × $199"), além dos tipos que a regra da tese já listava.

## Tipos

| Tipo | O que é | Exemplo (LipoGummies) |
| --- | --- | --- |
| Lacuna (`gap`) | Uma parte que a peça não tem e o conceito pede | Não tem empilhamento; falta a parte 8 da oferta (a referência em valor); os bônus sem valor declarado |
| Inconsistência (`inconsistency`) | Dois pontos que não batem | A âncora de $210 e, logo depois, $199; "Better & You" × "Health & You"; 40 quilos em 3 meses (garantia) × de 2 a 6 meses (Big Offer) |
| Loop sem pagamento (`unpaid-loop`) | Um loop aberto que não é pago | — |
| Afirmação sem prova (`unproven-claim`) | Uma afirmação da tese sem a prova obrigatória (R-CLAIM-01) | "A berberina… consegue reduzir até 86% da inflamação nas células" (sem justificativa) |
| Prova única (`single-proof`) | Uma prova só sustentando um argumento ou a tese inteira | — |

## Relações

- A tese aponta para os pontos em aberto dela (`open_items`).
- Aponta para o loop não pago e para a afirmação sem prova.
