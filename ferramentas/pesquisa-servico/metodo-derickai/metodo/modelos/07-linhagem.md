# Modelo: Linhagem (ficha da VSL, seção 07)

Decisão do Derick (09/10/2026, L5): cada ficha da VSL guarda de onde veio cada peça dela, para que "de onde veio isto?" vire consulta no grafo ("criar é recombinar entidades validadas"). A seção vem depois de `# 06 - Pontos em Aberto`. Os dados vêm da análise de linhagem (`system/ontology/registries/invisible-structure/proposals/linhagem-2026-10-09/`); a linhagem de cada bloco (família e variante) fica no registro, e esta seção guarda a dos elementos.

**As regras:**
- **A ordem do tempo:** nada vem de uma VSL mais nova.
- **A origem:** é a VSL mais antiga conhecida, e muda quando entrar uma mais antiga.
- **Mesmo tema não basta:** a ideia e a visão precisam ser as mesmas.

## Forma

```
# 07 - Linhagem
- **Núcleo do mecanismo do problema:**
	- Veio de: Truque da Banana (`banana-trick`)
	- O quê: o desequilíbrio das bactérias do intestino, agora com o nome técnico (disbiose) e as firmicutes
	- Evidência: Banana A3 × Casca A2 (a mesma linha de raciocínio, reescrita)
	- Força: alta
- **Formato da VSL:**
	- Novo: a primeira entrevista do corpus
- **Produto e veículo da oferta:**
	- Veio de: Segredo das Aeromoças (`segredo-das-aeromocas`)
	- Veio de: Truque da Banana (`banana-trick`) (quando há mais de uma fonte, uma linha por fonte)
		- Força: baixa (quando as fontes têm forças diferentes, cada uma leva a sua, logo abaixo dela)
	- O quê: …
	- Evidência: …
	- Força: [alta | média | baixa | só coincidência possível]
```

## Os elementos (o rótulo em negrito é o campo; use estes, nesta ordem, só os que a VSL tem)

| Elemento | Liga ao objeto (`instance_of`) |
| --- | --- |
| Formato da VSL | a própria VSL (`vsl`) |
| Núcleo do mecanismo do problema | `problem-mechanism` |
| Mecanismo da função | `function-mechanism` |
| Mecanismo da solução | `solution-mechanism` |
| Big Idea e ângulo | `big-idea` |
| Nome chiclete | `big-idea` |
| Gancho e lead | `lead` (a lead 1) |
| Herói e personagens | a própria VSL |
| História | `story` |
| Tese | `marketing-thesis` |
| Product build-up | `product-build-up` |
| Produto e veículo da oferta | `product` |
| Oferta e close | `offer` |

## O que vira

O leitor (`system/tools/ficha_para_objetos.py`) põe, no objeto do elemento na VSL (por exemplo, o `problem-mechanism` da Casca), um campo `lineage`, com uma entrada por fonte:
- `element`;
- `derived_from_vsl`;
- `derived_from`: o id do objeto do mesmo conceito na VSL de origem;
- `what`, `evidence` e `strength`.

Quando o elemento é "Novo", a entrada tem `novelty: novo` e o texto. No grafo, isso vira a ligação "veio de", entre os objetos das duas VSLs.
