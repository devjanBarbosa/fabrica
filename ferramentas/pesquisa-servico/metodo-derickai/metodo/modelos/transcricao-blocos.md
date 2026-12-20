# Modelo: arquivo de bloco da transcrição (01.1, 02.x, 03.3, 04.x, 05.1, 06.1)

## Forma

```
## Status
- **source:** [[o arquivo de onde o bloco foi modelado]]
- **performance:**
	- conversion_rate: […]
	- revenue: […]
	- status: […]
	- contexto:
		- […]
## Estrutura
- Família: [nome] · `[id da família]`
- Bloco: [tipo do bloco: lead, background-story, emotional-story, discovery-story, transformation-story, product-build-up, big-offer, close, qa]
- Variante: `[id da variante]`
- Versão alternativa: `[o que muda] · Cnnn–Cnnn (fora da sequência das fases)` (só quando o roteiro traz duas versões do mesmo trecho, uma depois da outra; as fases dessa versão levam no rótulo o sufixo " (versão alternativa)"; decisão do Derick, 08/10/2026, P7)
- Fases:
	1. [nome da fase] · `[id da fase]`
## Copy
### Fase 1: [nome da fase] · `[id da fase]`
#### [Classe | Tipo] ou [Classe sobre X]
- Speaker:
	- [nome, igual a um personagem ou a um apelido dele na 2.1]
- Texto: "[a frase da copy]"
	- Classe: [id do conceito na ontologia, ou condução]
	- Tipo: [o tipo]
	- Ângulo: [quando houver]
	- Função: [o que a frase faz]
	- Também cita: [outros conceitos]
- Estrutura Invisível:
	- [o molde, com as lacunas entre colchetes: [Slot: tipo de valor · "trecho"], [Operador · "trecho"]]
		- [notas: Relação **Nome da relação**; Família do molde: **Nome**; números; entidades]
```

## O que cada rótulo vira

| Rótulo | Objeto · campo |
| --- | --- |
| Status · source | `derived_from` do bloco (a linhagem) |
| Status · performance | `performance` do bloco |
| Família, Variante, Fases | o objeto do bloco (o conceito vem do registro: `block-families.yaml`) |
| Bloco | o conceito do bloco quando a família ainda é HIPÓTESE (fora do registro); com a família registrada, vale o `block` dela |
| ### Fase N | `construction.source.phase` |
| #### Título | `construction.title` |
| Speaker | `construction.speaker` (o id do personagem) e `speaker_name` |
| Texto | `construction.text` |
| Classe, Tipo | `ontology_grounding` (`instance_of`, o conceito); a frase ganha o `instance_id` do objeto da ficha que ela executa |
| Ângulo | `ontology_grounding` → `angle` |
| Função | `construction.local_function` |
| Também cita | `ontology_grounding` (`refers_to`) |
| O molde | `canonical_representation` e `elements`: cada colchete vira slot, tipo de valor, operador (com subtipo), família ou relação, pelos ids do registro |
| Relação **X** | `construction_relations` (os ids `crel-…`) |
| Família do molde: **X** | `family` (o id `isf-…`) |

## Regras

- **Os rótulos dentro dos colchetes são os do registro**, em português ("Agente: autoridade", "Totalização", "Marcador do discurso · reformulação"). O que não bate aparece no relatório.
- **"HIPÓTESE:"** marca um item que ainda é proposta.
- **"condução"** não é conceito da ontologia: a frase fica sem grounding, só com o título.
