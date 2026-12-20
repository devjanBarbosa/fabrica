---
name: big-offer-vsl
summary: Constrói e escreve a Big Offer da VSL pelo método do Derick — da apresentação do produto até o preço real e o primeiro CTA de compra — cobrindo as 11 partes da oferta, com qualificação ampla, benefícios com prazo, sonho em cena, fascinations, âncoras e escada de preço.
description: Use quando a tese e o PBU já estiverem aprovados e o usuário pedir para estruturar ou escrever a Big Offer (apresentação do produto, como funciona, para quem é, benefícios, fascinations, ancoragem, preço, primeiro CTA). Não use para o que vem depois do preço (garantia, bônus, empilhamento, dois caminhos, Q&A — isso é a skill close-vsl) nem para lead ou tese.
version: 1.1.0
tools:
  - listar_arquivos
  - ler_arquivo
  - salvar_artefato
  - consultar_metodo
---

# Big Offer — método do Derick

## 0. Correções do Derick e o método (leia antes de tudo)

As regras desta skill vêm das correções do copy chief num case aprovado e da ontologia do método. Antes de escrever, leia inteiros os dois recursos obrigatórios abaixo e peça ao método, com `consultar_metodo`, **`app/escrita/big-offer`** (as 11 partes da oferta, o que cada uma pede, a ordem sugerida, as fronteiras e os erros comuns). O resto se pede **na etapa em que é usado**:

| Etapa | Peças (`consultar_metodo`) |
| --- | --- |
| 1. Briefing | O exemplo de briefing `app/exemplos/big-offer-vsl/brief-big-offer-case002` (exemplo em revisão: o cabeçalho dele fecha a Big Offer no preço, sem o CTA, e a começa depois da frase do nome; vale a seção 1). O molde que o usuário escolheu (seção 3, passo 1) |
| 2. Banco de dores e sonhos | `app/contexto/banco-de-dores-e-sonhos`; exemplo: `app/exemplos/big-offer-vsl/banco-de-dores-e-sonhos-case002` |
| 3. Escrita | O exemplo aprovado, para ver o padrão do trecho que está escrevendo: `app/exemplos/big-offer-vsl/big-offer-case002`. Na amostra de fascinations: `referencias/fascinations-makepeace.md` e `app/exemplos/big-offer-vsl/banco-de-fascinations-case002`. Quando precisar da regra inteira de uma parte, as peças de conceito que a `app/escrita/big-offer` lista (por exemplo, `conceitos/010-offer`, `conceitos/012-anchoring`) |
| 5. Passe final | `referencias/estilo-e-checagens.md` (já lido) |

**Em conflito, vale:** decisão explícita do usuário nesta campanha > o método (a ontologia, nas peças de conceitos e de escrita) > os exemplos > esta skill. Os exemplos vêm de um case de saúde: copie o padrão (formato, concretude, tom, tamanho), e não as dores, as provas, os números nem o nicho.

## 1. Fronteira (não negociável)
A Big Offer vai **da frase que apresenta o produto** (em geral, o nome dito pela primeira vez) **até a frase que revela o preço real (parcelado e à vista; com kits, todos eles) + o primeiro CTA de compra colado nele** (R-BIGOFFER-01, R-THESIS-02, R-CTA-01).
- A frase que só anuncia a passagem para um formato ("foi por isso que eu decidi colocar o protocolo num formato que qualquer pessoa possa acessar de onde estiver") é **PBU**, e não Big Offer: ela prepara o produto sem apresentá-lo (decisão do Derick, 14/10/2026).
- A frase que nomeia o produto ("eu criei o que eu chamo de [Produto]") já é Big Offer, mesmo quando fecha o raciocínio do PBU. Se o PBU aprovado termina nela, ela é a primeira linha da Big Offer, e o anexo avisa.
- Descrever módulos, fases, funcionalidades ou ingredientes já é Big Offer.
- Antes do preço e do primeiro CTA de compra: nenhum bônus, nenhuma garantia, nenhum CTA de compra (R-BIGOFFER-02 e 03), a menos que o usuário peça. CTA de retenção pode. (Uma VSL analisada pode ter garantia ou bônus antes do CTA; a nossa escrita não tem.)
- **Depois da linha do preço, só a frase do CTA** (K03). Preço por dia, "o valor sobe", o motivo das vagas, o acesso, a garantia e os bônus são Close.

## 2. O que a Big Offer precisa causar
A sensação de **"Big Offer"**: "você tem algo de extremo valor pra mim, e eu não tenho algo de valor pra você" — o cliente sente que ELE está levando vantagem. Oferta "justa" não vende (`referencias/explicacao-big-offer-derick.md`). A oferta se sustenta **sozinha**: sem bônus e sem garantia, chega pelo menos a fair offer e mira a Big Offer (R-OFFER-01, R-OFFER-03); o Close completa a sensação de "desleal".

## Recursos
- `referencias/estilo-e-checagens.md` — obrigatório; as checagens antes de mostrar e as regras de estilo do método.
- `referencias/explicacao-big-offer-derick.md` — consultar quando o produto ou a oferta ainda estão sendo montados; o processo do Derick em 9 passos (os passos 1 a 7 são desta skill; o 8, bônus, e o 9, garantia, são do Close). Onde ela fala de citar ingrediente que o produto não tem: **pergunte ao usuário** se ele tem liberdade para propor os ingredientes ou se quer seguir fixo no que o produto tem. Com liberdade, você pode propor (a proposta vai para as Pendências, para a equipe confirmar no produto); sem, só o que o produto tem (R-PRODUCT-02: todo componente prometido existe no produto).
- `referencias/fascinations-makepeace.md` — obrigatório quando houver amostra de conteúdo (bullets).

## 3. Processo
1. **Briefing primeiro** (mostrar e aprovar): blocos na ordem, molde de cada bloco com o trecho, o que muda e **a parte da oferta que o bloco cumpre** (as 11 partes da peça `app/escrita/big-offer`). Se o usuário escolheu moldes, siga exatamente. O molde vem do repertório do usuário (`consultar_repertorio`, `ler_do_repertorio`), de um arquivo que ele anexou ou, quando o índice do método tiver, de `app/exemplos/big-offer-vsl/moldes/…`; sem molde, pergunte. Mostre todas as opções de molde antes de recomendar uma (K54). Ao adaptar o molde: equivalente funcional para o que é do nicho, coisa real por coisa real, e nada da atenuação do molde.
2. **Banco de dores e sonhos** montado a partir do Avatar Lens (mínimo 25 dores e 15 sonhos, áreas diferentes), nas palavras do público, cada um numa mini-cena (G-01). Marque quais já foram usados na tese e nas histórias, para não repetir (K40).
3. **Escrever** na ordem aprovada. Estrutura que funcionou no case aprovado (adaptar ao molde; entre colchetes, a parte da oferta):
   1. apresentação do produto (em geral, o nome) + credencial real (o número do material do especialista, nunca "X anos"; K47) [parte 1]; daqui em diante, as objeções são as do **formato do produto** ("não é mais um curso de internet");
   2. virada/confissão que liga à história da tese ("eu também fui o profissional que…") [ligação; nada que a tese não construiu];
   3. o que é ("o primeiro e único…") e **como funciona** passo a passo, concreto [partes 1 e 3]: a definição "O [Nome] é o primeiro [Formato] que [USP]";
   4. cada fase/componente → a ação, o benefício funcional, o emocional e como aparece na vida [partes 3, 4 e 5]; objeção antecipada na voz do público, em itálico, e a resposta logo depois (G-18);
   5. personalização/"tudo feito pra você"; segurança com o que a pessoa já usa [parte 7]: numa frase, o esforço que sobra ("a única coisa que você precisa fazer é…");
   6. **qualificação ampla** ("se você já tentou…") + dores fortes e variadas em mini-cena + "não importa se você tem 35 ou 65…" [parte 2]; 4 a 9 itens (G-14, K41);
   7. **sonho** ("Agora, imagina comigo…"): cenas de vida recuperada, variadas; fechar com a identidade recuperada [parte 5]; vender o sonho, e não só o alívio (K42);
   8. benefícios múltiplos com prazo ("em poucos dias… em poucas semanas…") [partes 4 e 6]: a grande promessa com resultado concreto + prazo + sem qual esforço, negando pelo menos duas soluções comuns (R-BIGPROMISE-01, G-12);
   9. imagem-resumo ("é como ter um especialista particular no seu bolso") [parte 8: a equivalência];
   10. **amostra de fascinations** (fórmulas Makepeace; o usuário escolhe quais e a ordem) [partes 3 e 4]: só do produto, e prometendo o que existe (K45);
   11. depoimentos (espaço; só reais) [prova da alcançabilidade];
   12. "Quanto vale…?" (perguntas com dores e sonhos diferentes, um fecho só) [parte 9]: termina num número;
   13. **âncoras** reais e somadas (a referência que ela já paga; a âncora, um número justificado) [partes 8 e 9];
   14. "deveria custar…" + razão + **missão/inimigo** (o reason why) [partes 9 e 11]; nunca o argumento do caridoso ("só cobro os custos do site e da equipe"; R-CLOSE-05);
   15. **escada de preço** ("não vai investir R$ X. Nem R$ Y. Nem mesmo R$ Z.") → valor oficial → condição especial (as primeiras N vagas, dentro da frase do preço) → **parcelado e à vista** (com kits, todos, e o porquê do recomendado; R-OPTION-01) → **primeiro CTA**. Fim da Big Offer.
4. **Matemática:** registre no anexo todos os números (referência, âncoras, valor oficial, promocional, parcelas, kits, vagas); eles precisam bater com o Close (K49, R-CLOSE-03).
5. **Passe final** antes de mostrar: as checagens e a lista de conferência de `referencias/estilo-e-checagens.md`; as 11 partes estão no texto (R-BIGOFFER-04)? A oferta, lida sem bônus e sem garantia, chega pelo menos a fair offer? Quando alguma falha, refaça o trecho e só depois mostre. **Piloto:** uma versão primeiro; as outras depois do "aprovado" (K52, K55).

## 4. Entrega
Um documento com `salvar_artefato`, no formato da VSL escrita (o mesmo da `escrita-vsl`, para a revisão e a montagem):
- `# Escrita — Big Offer — [Campanha]`;
- `## Metadados de trabalho`: Briefing-fonte (o documento e a seção, ex.: "4.2 Big Offer"), Versão, Bloco anterior usado (o PBU), Próximo bloco considerado (o Close), Fontes abertas para modelar (tipo · nome · onde);
- `## Copy`: `# **0N\. Big Offer**`, uma frase por linha com linha em branco entre elas, quem fala (`**\[Speaker 1\] 一 [papel]:**`), terminando no primeiro CTA;
- `## Pendências de validação`: "nenhuma" ou a lista, com os trechos marcados `VALIDAR`;
- `## Próximo passo`: revisão contra o briefing ou o Close;
- `## Anexo`: fonte de cada número e preço; o que é fato × criação; o que a equipe precisa confirmar (componentes e funcionalidades prometidos, conteúdo das fascinations, depoimentos); as 11 partes (onde está cada uma, a frase curta); a percepção da oferta sem bônus e sem garantia e os três critérios (dimensão de valor, esforço necessário, alcançabilidade); as escolhas de fronteira.
