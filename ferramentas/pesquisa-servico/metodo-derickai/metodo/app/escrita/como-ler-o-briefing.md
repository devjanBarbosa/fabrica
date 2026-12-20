# Como a escrita lê o briefing (a ficha-briefing)

Peça do método (DerickAI 1.0.50), para a `escrita-vsl` 2.0.0. O briefing chega na forma da ficha-briefing: as seções da ficha da VSL
preenchidas como decisões, cada uma com a Fonte, e uma Diretriz de escrita no fim de cada seção de bloco. **O briefing decide o QUE; a
escrita decide o COMO.** Nenhuma escolha de estilo reabre o mecanismo, a Big Idea, o nome chiclete, o produto, o preço, as provas, a
estrutura ou a sequência decididos.

## 1. Que seção ler para cada bloco

| Bloco | A seção dele | Leia também |
| --- | --- | --- |
| Tese | 3.3 (os A#, a espinha, a diretriz) | 3.1 e 3.2; a 2.5 quando a discovery entra na tese |
| Product Build-up | 4.1 | 4.2 `##### Produto`; a ponte do fim da 3.3 |
| Background, Emotional, Discovery | 2.2 a 2.6 | 2.1 (formato, Characters, Story Points, fatos que ficam de fora) |
| Big Offer | 4.2 (Produto, Oferta 1 a 11, Primeiro CTA) | 3.1 e 3.2 |
| Close | 5.1 (e 5.2) | 4.2 (os preços e os kits) |
| Lead | 1.2, Lead N | 1.1; 3.1 (para saber o que é mistério da tese) |
| Anúncio | 1.2, Anúncio N | 1.1; a Lead que ele vende |
| Micro-lead | 1.2, Micro-lead | a Lead 1 e o anúncio-fonte |

Sempre: a `# 06 - Pontos em Aberto` (as pendências do bloco) e a diretriz do bloco anterior e do próximo (Ponto de saída e Passagem).

## 2. O pacote de escrita

Antes da primeira linha, junte: as decisões da seção · o contexto (3.1, 3.2, 1.1) · o Ponto de saída e o texto aprovado do bloco
anterior · a Passagem para o próximo · os `Modelo:`, as `Fonte:` e a tabela Modelagem · as Restrições (deve dizer, não deve dizer,
fixos, regras de escrita citadas) · os loops que o bloco recebe, abre e paga.

## 3. Como abrir as Fontes

`Fonte: tipo · nome (id) · onde`. Abra só as que a diretriz manda modelar, e só a parte citada:
- **repertório** ou **pesquisa:** `ler_secao_repertorio(funil_id, secao="dissecacao")` (a ficha da VSL-fonte; vá até a seção citada,
  como "3.3, A4") ou `secao="transcricao"` (o texto), seguindo `proximo` só até a parte certa;
- **etapa:** o documento citado (`ler_arquivo`); **usuário** e **criação:** nada a abrir.

Preserve a função e a construção (a ordem das partes, a relação entre elas, os conectores, a posição da prova) e adapte o conteúdo
(E10 a E16). Nunca copie as alegações, os números ou as provas da fonte como fatos desta campanha: fato é o que o briefing marcou `[F#]`.

## 4. Pendência e "Não se aplica"

- **Não se aplica:** o elemento não entra; não escreva para completar.
- **Pendência estratégica** (mecanismo, produto, preço, fato do especialista, prova): pare o trecho e pergunte. **Pendência de
  material** (escolher um relato, conferir uma referência): escreva o resto e marque `VALIDAR`, sem virar fato.
- Duas decisões que não fecham entre si são pendência do briefing, e não ajuste da escrita.

## 5. A tese pela `escrita-marketing-thesis`

Quando o usuário escreve a tese com essa skill, entregue a ela o "pacote da tese" (peça `app/briefing/pacote-da-tese`), montado da 3.1,
da 3.2 e da 3.3.
