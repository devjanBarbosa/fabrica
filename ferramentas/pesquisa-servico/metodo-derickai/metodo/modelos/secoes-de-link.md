# Modelo: seções que apontam para a transcrição (1.2, 2.2 a 2.6, 3.3, 4.1)

## Forma

```
### 1.2. Leads:
- ### Lead 1:
	- [[01.1-lead-lipogummies]]
### 2.2. Background Story:
- Estrutura
	- [[02.1-background-story]]
### 4.1. Product Build-Up
- Estrutura
	- [[04.1-transformation-story]]
	- [[04.2-product-build-up]]
```

## O que vira

Nada novo: o objeto do bloco sai do próprio arquivo da transcrição (ver [transcricao-blocos.md](transcricao-blocos.md)), e o link só diz em que parte da ficha ele entra. "Escrever aqui" é ignorado.

## A numeração dos arquivos da transcrição

O número segue a ordem dos blocos na VSL: 01 micro-lead e lead, 02 histórias, 03 tese (com a discovery que entra no meio), 04 PBU (com a transformation story), 05 Big Offer, 06 close, 07 Q&A.

**Os nomes dos arquivos** (decisão B10 do Derick, 09/10/2026, na linhagem das seis VSLs):
- **a micro-lead:** `01.0-microlead-<funil>.md`, com `- Bloco: microlead` (o conceito `018-microlead`). O `01.0` é só da micro-lead;
- **a lead:** `01.1-lead-<funil>.md`. Quando a VSL tem várias leads (a Esponjosa tem quatro), elas seguem em `01.1`, `01.2`…;
- **a discovery da solução que o original põe antes da tese** (o título "Discovery Story Of Solution" antes de "Marketing Thesis"): `02.4-discovery-story-of-solution.md`. O `02.3` fica para a discovery do problema;
- **a discovery da solução dentro da tese** (o "5.1 Discovery Story of Solution" do original): `03.3-discovery-story-of-solution.md`. Uma VSL pode ter as duas (a Banana Drops, a MounjaBurn e a Prozenith têm);
- **o PBU que vem antes da transformation story:** `04.0-product-build-up.md`, quando um trecho que é PBU vem antes da transformation story, mesmo que o original o chame de outra coisa (decisão B12, 09/10/2026: na LipoVive e na Prozenith, o original chama de "5.1 Discovery Story of Solution" o laboratório atraído pela divulgação, e o Derick decidiu "Isso não é discovery. Isso é no PBU"). O PBU de depois continua em `04.2`.

**As fronteiras seguem o roteiro original** (Derick, 08/10/2026): a tese começa onde o `00-vsl-original.md` marca `Marketing Thesis` e termina onde começa o Product Build-Up. Dentro dela, o que é explicação ou estudo de outros vira argumento (03.1, 03.2, 03.4); o que é história de verdade, com o herói, fica dissecado frase a frase, num arquivo próprio dentro da tese:
- `03.0-discovery-story-of-problem.md`: a história da seção do problema (o estudo do próprio herói, quando o original o põe dentro da tese);
- `03.3-discovery-story-of-solution.md`: a história da seção da solução (entre a função e a solução);
- `03.5-transformation-story.md`: a transformação contada no fim da seção da solução, quando o original a põe dentro da tese.

Quando o original põe a história fora da tese, ela fica no bloco dela: `02.3` (a discovery do problema, antes da tese) e `04.1` (a transformation story, no começo do PBU). Na ficha, a 2.4 e a 2.6 apontam para o arquivo que existir. O Q&A, quando há, é o `07.1`.
