---
name: close-vsl
summary: Constrói e escreve o Close e o Q&A da VSL pelo método do Derick — tudo depois do preço real e do primeiro CTA de compra — cobrindo as cinco funções do fechamento, com checkout, reforço do preço, escassez, acesso, bônus, empilhamento, garantia escalonada, dois caminhos, urgência, retirada de bônus no Q&A e downsell.
description: Use quando a Big Offer (até o preço real e o primeiro CTA) já estiver aprovada e o usuário pedir para estruturar ou escrever o Close, a garantia, os bônus, o empilhamento, os dois caminhos, a urgência, o Q&A/Samurai Q&A ou o downsell. Não use para a Big Offer nem para leads.
version: 1.1.0
tools:
  - listar_arquivos
  - ler_arquivo
  - salvar_artefato
  - consultar_metodo
---

# Close e Q&A — método do Derick

## 0. Correções do Derick e o método (leia antes de tudo)

As regras desta skill vêm das correções do copy chief num case aprovado e da ontologia do método. Antes de escrever, leia inteiros os dois recursos obrigatórios abaixo (a sequência dos blocos do Close com a função e as regras de cada um, e as checagens e o estilo). O resto se pede com `consultar_metodo` **na etapa em que é usado**:

| Etapa | Peças (`consultar_metodo`) |
| --- | --- |
| 1. Briefing | O exemplo de briefing `app/exemplos/close-vsl/brief-close-case002` (em 2 partes; pode ter trechos antigos, como "5 presentes": a versão final é o exemplo aprovado). O molde de cada bloco que o usuário escolheu (veja a sequência) |
| 2. Matemática | Quando precisar da regra inteira: `conceitos/014-bonuses`, `conceitos/015-stacking`, `conceitos/047-price`; com kits ou planos, `conceitos/067-purchase-option` |
| 3. Banco de dores e sonhos | `app/contexto/banco-de-dores-e-sonhos`; exemplo: `app/exemplos/close-vsl/banco-de-dores-e-sonhos-case002` |
| 4. Escrita | O exemplo aprovado, para o padrão do trecho que está escrevendo: `app/exemplos/close-vsl/close-case002` (em 2 partes; a 2ª tem o Q&A e o downsell). As cinco funções e o que cada elemento pede, em detalhe: `app/escrita/close`. Regras inteiras, quando precisar: `conceitos/025-close`, `conceitos/013-guarantee`, `conceitos/051-scarcity`, `conceitos/052-urgency`, `conceitos/050-surprise-gift`, `conceitos/056-qa`, `conceitos/017-samurai-qa`, `conceitos/015-bonus-withdrawal`, `conceitos/016-close-downsell` |
| 5. Passe final | `referencias/estilo-e-checagens.md` (já lido) |

**Em conflito, vale:** decisão explícita do usuário nesta campanha > o método (a ontologia, nas peças de conceitos e de escrita) > os exemplos > esta skill. Os exemplos vêm de um case de saúde: copie o padrão (formato, concretude, tom, tamanho), e não as dores, as provas, os números nem o nicho.

## 1. Fronteira
O Close é **tudo o que vem depois do preço revelado e do primeiro CTA de compra** (o primeiro CTA ainda é Big Offer; R-CLOSE-01, K03). O preço por dia, a escassez e o motivo dela, "o valor sobe", o acesso, a garantia e os bônus são Close. **A fronteira é sempre o primeiro CTA de compra** (decisão do Derick, 14/10/2026): numa VSL analisada que tem garantia ou bônus antes do primeiro CTA, o Close continua começando depois do CTA (o que veio antes fica registrado como está); sem CTA de compra, o Close começa no primeiro momento em que o preço real (não ancorado) é revelado. **Na escrita**, garantia e bônus só vêm depois do primeiro CTA de compra, a menos que o usuário peça. O **Q&A** é bloco próprio no fim (056; o título é sempre "Q&A", e a forma, Samurai ou tradicional, vai no anexo); o downsell do close só vem depois da perda total dos bônus (R-CDS-03).

## 2. O que o Close faz (as cinco funções)
Transforma a fair offer em Big Offer (é onde a oferta fica "desleal") e dá motivos para agir agora a quem ficou depois do preço (025). Cada elemento faz uma de cinco coisas, e **nenhuma das cinco pode faltar**: F1 tirar a fricção da compra (checkout, acesso); F2 encolher o preço (preço por dia, comparação com o que a pessoa já gasta); F3 aumentar o valor (bônus, empilhamento, presente surpresa); F4 tirar o risco (garantia, objeções finais); F5 empurrar a decisão (escassez, urgência, duas escolhas, custo da inação, retirada de bônus, CTAs). A ordem dos blocos da sequência é da skill (R-CLOSE-06); o mapa bloco → função está na sequência.

## Recursos
- `referencias/sequencia-e-moldes-do-close.md` — obrigatório; a sequência dos blocos do Close, a função de cada um, o molde, o movimento e as regras de cada elemento.
- `referencias/estilo-e-checagens.md` — obrigatório; as checagens antes de mostrar e as regras de estilo do método.

## 3. Processo
1. **Briefing primeiro**, bloco a bloco, citando o molde, o trecho e **a função de cada um** (F1 a F5). O usuário escolhe os moldes; sem molde, pergunte, e mostre todas as opções antes de recomendar uma (K54). Mostre e aprove. Ao adaptar o molde: o que serve em qualquer nicho fica; o que é do nicho troca pelo equivalente funcional; coisa real se troca por coisa real; nunca copie a atenuação do molde.
2. **Matemática antes de escrever:** valor oficial (o mesmo da Big Offer), promocional, parcelas, valor de cada bônus, soma do empilhamento, preço do downsell. Tudo num quadro no anexo. Os valores são os mesmos em todos os pontos da VSL (K49, R-CLOSE-03); a soma dos bônus supera o valor do produto (R-BONUS-04); no empilhamento, o produto entra pelo valor da âncora (R-STACK-03).
3. **Banco de dores e sonhos:** cada bloco puxa dores e sonhos diferentes dos vizinhos (garantia ≠ Big Offer ≠ dois caminhos; K40), nas palavras do público, cada um numa mini-cena (G-01). Assunto sensível (estatística de suicídio, cena íntima negativa): pergunte ao usuário antes de usar.
4. **Escrever** seguindo `referencias/sequencia-e-moldes-do-close.md`. O CTA de compra se repete depois de cada argumento (R-CTA-02); toda escassez e toda urgência têm o motivo dito na copy (R-SCARCITY-01, R-URGENCY-01); nada de argumento do caridoso (R-CLOSE-05).
5. **Passe final** antes de mostrar: as checagens e a lista de conferência de `referencias/estilo-e-checagens.md`; as cinco funções cobertas; os benefícios que os anúncios da campanha prometeram reaparecem no Close, quando os anúncios estiverem no briefing ou nos arquivos (R-CLOSE-04); bônus e valores iguais em apresentação, empilhamento, Q&A e downsell; loops pagos; sem anáfora. Quando alguma falha, refaça o trecho e só depois mostre. **Piloto:** uma versão primeiro (K52, K55).

## 4. Entrega
Um documento com `salvar_artefato`, no formato da VSL escrita (o mesmo da `escrita-vsl`, para a revisão e a montagem):
- `# Escrita — Close — [Campanha]`;
- `## Metadados de trabalho`: Briefing-fonte (o documento e a seção, ex.: "5.1 Close" e "5.2 Q&A"), Versão, Bloco anterior usado (a Big Offer), Próximo bloco considerado, Fontes abertas para modelar (tipo · nome · onde);
- `## Copy`: `# **0N\. Close**` e, quando houver, `# **0N\. Q\&A**` (o bloco é sempre Q&A; a forma Samurai vai no anexo; K10), uma frase por linha com linha em branco entre elas, quem fala (`**\[Speaker 1\] 一 [papel]:**`), notas de produção `[NA TELA: …]`;
- `## Pendências de validação`: "nenhuma" ou a lista, com os trechos marcados `VALIDAR`;
- `## Próximo passo`: revisão contra o briefing ou consolidação;
- `## Anexo`: quadro de preços e somas; detalhes de bônus que precisam existir no material; números reais com fonte; o que precisa ser configurado na plataforma de pagamento (garantia, segundo link do downsell, retirada de bônus na página); o efeito na oferta (de fair offer para Big Offer, nos três critérios); a forma do Q&A (tradicional, Samurai ou misto).
