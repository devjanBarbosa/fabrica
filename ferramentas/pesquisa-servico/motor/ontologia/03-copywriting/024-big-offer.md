---
id: big-offer
kind: object-type
label: Big Offer (bloco)
aliases: [big offer, bloco de oferta, bloco big offer, apresentação da oferta]
version: 0.1.5
status: draft
parent: null
definition: >-
  O bloco da VSL onde a oferta é comunicada: as 11 partes, da apresentação do produto até a revelação do preço e o primeiro CTA. Não confundir com a percepção de Big Offer, que é quando o produto parece valer infinitamente mais que o custo.
distinct_from:
  - id: offer-perception
    difference: >-
      "Big Offer" também é o nome da percepção em que o produto vale infinitamente mais que o custo. O bloco é onde a oferta é comunicada; a percepção é o que a pessoa sente.
  - id: close
    difference: >-
      O bloco Big Offer termina no preço e no primeiro CTA. Tudo o que vem depois (segurança, garantia, bônus, empilhamento…) é fechamento.
  - id: product-build-up
    difference: >-
      O PBU conta como a solução virou produto; a Big Offer apresenta o produto e o que ele entrega. Descrever módulos, funcionalidades ou ativos do produto já é Big Offer. Apresentar antes outras ferramentas ou ativos como justificativa de por que a pessoa precisa do produto (por exemplo, o certificado que só se obtém pela formação) ainda é PBU.
library: system/references/vsl-funnel-references/07-vsl-big-offer-lib
properties:
  - name: id
    type: string
    required: true
    pattern: "^bo_[a-z0-9_]{3,}$"
  - name: text
    type: text
    description: O texto do bloco.
relations:
  - name: offer
    predicate: uses
    target: offer
    cardinality: "1"
    description: A oferta que o bloco comunica.
  - name: cta
    predicate: has_part
    target: cta
    cardinality: "1"
    description: O primeiro CTA de compra, colado à revelação do preço, que fecha o bloco.
rules:
  - id: R-BIGOFFER-01
    statement: O bloco começa na apresentação do produto e termina na revelação do preço com o primeiro CTA.
    check: llm
    severity: error
  - id: R-BIGOFFER-02
    statement: Bônus e garantia nunca devem aparecer antes do preço; eles são do fechamento.
    check: llm
    severity: error
  - id: R-BIGOFFER-03
    statement: O CTA só aparece depois da ancoragem e da revelação do preço.
    check: llm
    severity: error
  - id: R-BIGOFFER-04
    statement: O bloco comunica as 11 partes da oferta. A ordem é de execução (skill); a ontologia só exige que todas estejam presentes.
    check: llm
    severity: warning
used_by: []
sources:
  - Método próprio (workshop Big Offer)
---
# Big Offer (bloco)

O bloco da VSL onde a [[010-offer|oferta]] é comunicada: as 11 partes, da apresentação do [[041-product|produto]] até a revelação do [[047-price|preço]] e o primeiro [[016-cta|CTA de compra]].

"Big Offer" tem dois sentidos:

| Sentido | O que é |
| --- | --- |
| **Bloco** (esta ficha) | O trecho da VSL onde a oferta é comunicada |
| **Percepção** ([[046-offer-perception|percepção da oferta]]) | Quando o produto parece valer infinitamente mais que o custo, e a pessoa sente que o vendedor sai na desvantagem |

O bloco leva a pessoa até a percepção de fair offer. O [[025-close|fechamento]], que vem depois, a transforma em Big Offer.

## Como reconhecer

1. **Começa** quando o produto é apresentado (em geral, quando o nome dele é dito pela primeira vez).
   - Na maioria das vezes, a frase que diz o nome do produto pela primeira vez já é Big Offer, mesmo quando ela fecha o raciocínio do PBU. Por exemplo, *"Eu finalmente consegui criar o que eu chamo de Programa ACTIVE."* (ACTIVE) e *"A única coisa que você precisa fazer pra receber acesso a tudo isso… É passar pela nossa Formação Creator AI."* (MVM).
   - É um indicador forte, e não absoluto: pode haver exceções. Por ser fácil de achar (a primeira vez que o nome aparece), é o primeiro sinal a procurar.
2. **Termina** na revelação do preço com o primeiro CTA.

## Exemplos de instância (corpus)

| Produto                                           | Começa em                                                         | Termina em (preço + 1º CTA)                                                             | Observação                                                                        |
| ------------------------------------------------- | ----------------------------------------------------------------- | --------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| Programa Frases da Paixão                         | "E juntos criamos o que eu chamo de… Programa Frases da Paixão"   | "Ou um pagamento único de R$ 137 à vista!" + "clique no botão verde abaixo deste vídeo" | Segue a regra: garantia e bônus só depois                                         |
| Protocolo Reset                                   | "O Protocolo Reset não é mais um curso de internet."              | "Ou R$ 297 à vista. Então, clique no botão abaixo deste vídeo agora…"                   | A condição de lançamento ("primeiras 150 vagas") já entra no bloco                |
| LipoGummies                                       | "…essa fórmula que eu apelidei de 'LipoGummies'…"                 | "…sairá por apenas U$49" + "Basta clicar no botão aqui abaixo…"                         | A escassez ("menos de 86 frascos") entra antes do CTA                             |
| Formato Criativo de Conteúdo                      | "…por isso eu resolvi criar o curso Formato Criativo de Conteúdo" | "12 vezes de R$ 29 ou R$ 288 à vista."                                                  | Não há CTA no preço; o 1º CTA só vem depois dos 3 bônus (fere R-BIGOFFER-01 e 02) |
| Fórmula do Anúncio Premiado (rascunho do cliente) | "Por isso nasceu o [nome do produto]."                            | Preço em branco                                                                         | Os bônus vêm antes do 1º CTA (fere R-BIGOFFER-02)                                 |
| Formação Creator AI (Influenciador Oculto, MVM) | "A verdade é que não adianta entregarmos o carro e a pista de corrida… A Formação Creator AI é um treinamento simples…" | "Por apenas 12x de R\$29,70 ou um pagamento único de R\$297 à vista" + "Basta clicar agora no botão verde… 'Reservar Vaga'" | O sistema e o certificado, apresentados antes, são a justificativa de por que a pessoa precisa da formação (PBU) |

## Relações

- Comunica a [[010-offer|oferta]]
- Termina no primeiro [[016-cta|CTA de compra]]
- Vem depois do [[023-product-build-up|PBU]] e antes do [[025-close|fechamento]]

## Contraexemplos

- **"E se você garantir a sua vaga agora, vai ganhar 3 bônus…"** Bônus é fechamento (R-BIGOFFER-02).
- **FCC: preço revelado, depois "Bônus 1: Aulão de Ideias pro seu Nicho…", e só então o CTA.** O bloco deveria ter terminado no preço com o CTA.

## Perguntas de competência

- Onde o bloco começa e onde termina?
- As 11 partes da oferta estão no bloco?

## Pendências
