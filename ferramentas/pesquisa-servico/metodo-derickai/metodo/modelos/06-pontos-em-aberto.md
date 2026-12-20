# Modelo: Pontos em Aberto (ficha da VSL, seção 06)

O que a construção da copy deixa em aberto. É olhado pela construção da copy, e nunca por compliance (R-THESIS-10, R-OPENITEM-01).

## Forma

```
# 06 - Pontos em Aberto
- **Inconsistência:** [o que não bate].
	- A: "[o primeiro ponto]" ([bloco, fase])
	- B: "[o segundo ponto]" ([bloco, fase])
- **Lacuna:** [o que falta].
	- Parte: [o conceito ou o campo que falta]
	- Fase interpretada: [o que entraria]
- **Loop sem pagamento:** […]
- **Afirmação sem prova:** […]
- **Prova única:** […]
```

## O que cada rótulo vira

Cada item vira um `open-item`, com o tipo pelo rótulo (`inconsistency`, `gap`, `unpaid-loop`, `unproven-claim`, `single-proof`), `description`, `location_a`, `location_b`, `missing_part` e `interpretation`.

As lacunas que aparecem dentro das seções (os campos com "a copy não diz" ou "não tem") também viram `open-item`, sem precisar repetir aqui. Esta seção é para o que atravessa blocos, como as inconsistências.
