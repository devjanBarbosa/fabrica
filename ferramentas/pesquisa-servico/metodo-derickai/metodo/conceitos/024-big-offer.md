definition: 'O bloco da VSL onde a oferta é comunicada: as 11 partes, da apresentação do produto até a revelação do preço e o primeiro CTA. Não confundir com a percepção de Big Offer, que é quando o produto parece valer infinitamente mais que o custo.'
properties:
- name: id
  type: string
  required: true
  pattern: ^bo_[a-z0-9_]{3,}$
- name: text
  type: text
  description: O texto do bloco.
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

# Big Offer (bloco)

O bloco da VSL onde a oferta é comunicada: as 11 partes, da apresentação do produto até a revelação do preço e o primeiro CTA de compra.

"Big Offer" tem dois sentidos:

| Sentido | O que é |
| --- | --- |
| **Bloco** (esta ficha) | O trecho da VSL onde a oferta é comunicada |
| **Percepção** (percepção da oferta) | Quando o produto parece valer infinitamente mais que o custo, e a pessoa sente que o vendedor sai na desvantagem |

O bloco leva a pessoa até a percepção de fair offer. O fechamento, que vem depois, a transforma em Big Offer.

## Como reconhecer

1. **Começa** quando o produto é apresentado (em geral, quando o nome dele é dito pela primeira vez).
   - Na maioria das vezes, a frase que diz o nome do produto pela primeira vez já é Big Offer, mesmo quando ela fecha o raciocínio do PBU. Por exemplo, *"Eu finalmente consegui criar o que eu chamo de Programa ACTIVE."* (ACTIVE) e *"A única coisa que você precisa fazer pra receber acesso a tudo isso… É passar pela nossa Formação Creator AI."* (MVM).
   - É um indicador forte, e não absoluto: pode haver exceções. Por ser fácil de achar (a primeira vez que o nome aparece), é o primeiro sinal a procurar.
2. **Termina** na revelação do preço com o primeiro CTA.

## Relações

- Comunica a oferta
- Termina no primeiro CTA de compra
- Vem depois do PBU e antes do fechamento

## Contraexemplos

- **"E se você garantir a sua vaga agora, vai ganhar 3 bônus…"** Bônus é fechamento (R-BIGOFFER-02).
- **FCC: preço revelado, depois "Bônus 1: Aulão de Ideias pro seu Nicho…", e só então o CTA.** O bloco deveria ter terminado no preço com o CTA.

## Perguntas de competência

- Onde o bloco começa e onde termina?
- As 11 partes da oferta estão no bloco?
