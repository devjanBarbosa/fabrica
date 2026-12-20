definition: A relação semântica e persuasiva reutilizável que está por baixo de uma construção da copy, independente das palavras, do domínio e da forma gramatical em que ela aparece. Ela diz que papéis os elementos da construção exercem uns em relação aos outros (por exemplo, alguém que passou por uma transformação com resultado mensurável, num prazo) e como essa relação é enquadrada.
properties:
- name: family
  type: string
  description: O id da família da estrutura (uma family ACTIVE do registro, com prefixo isf-), quando a construção se encaixa numa. Sem família adequada, a classificação fica sem correspondência e pode gerar uma proposta.
- name: canonical_representation
  type: text
  description: 'A representação canônica da construção analisada, com os slots e os operadores (por exemplo, "[undergoer] → [transformation] → [measurable-result] + [timeframe]; operator: time-compression"). O formato completo de uma construção analisada está em system/ontology/_meta/invisible-structure/construction.schema.json.'
rules:
- id: R-IS-01
  statement: A estrutura invisível é definida pela relação semântica entre os elementos, e não pelas palavras específicas.
  check: llm
  severity: error
- id: R-IS-02
  statement: Trocar só o domínio, o vocabulário, o personagem, o gênero ou a forma gramatical não cria uma família nova.
  check: human
  severity: error
- id: R-IS-03
  statement: Uma família nova só é criada quando a relação não cabe numa família existente com os seus slots, os seus slots opcionais e os operadores.
  check: human
  severity: error
- id: R-IS-04
  statement: 'Quem analisa usa só os ids oficiais do registro: os de status active e, enquanto um teste os confirma no corpus, os de status reviewed (marcados como tal na saída). Um id novo nunca é criado em silêncio; vira uma proposta, que só passa a valer depois da revisão humana.'
  check: code
  severity: error
- id: R-IS-05
  statement: Slot e conceito são dimensões diferentes. Um conceito da ontologia (nome chiclete, mecanismo da solução, produto, prova, qualificador) não vira slot automaticamente, e não existe mapeamento fixo de conceito para slot.
  check: human
  severity: error
- id: R-IS-06
  statement: A ligação de um trecho à ontologia (ontology grounding) reutiliza os conceitos e as relações que já existem, sem redefini-los.
  check: llm
  severity: error
- id: R-IS-07
  statement: 'Nem todo trecho precisa de slot. Quando nenhum slot ativo representa o papel, o papel fica não resolvido (unresolved), e não se inventa um slot para cobrir o texto: desconhecido é melhor que uma taxonomia errada.'
  check: llm
  severity: error
- id: R-IS-08
  statement: Slots são papéis semânticos, e não classes gramaticais. A mesma relação pode aparecer com verbo, substantivo ou só com números ("Ela perdeu 8 kg" e "De 94 kg para 71 kg em 90 dias").
  check: human
  severity: warning
- id: R-IS-09
  statement: 'A função (gancho, prova, benefício, qualificador, loop, CTA…) vai no menor trecho contínuo que a cumpre por inteiro: parte de uma frase, uma frase, uma construção de 2 ou 3 frases ou um bloco. Quem decide o tamanho é o efeito em quem assiste. Para achar o trecho: (1) sozinho, ele já faz o efeito? (2) falta alguma coisa para o efeito ficar completo? Junte os vizinhos até completar. (3) sobra alguma coisa? O que sai sem mudar o efeito não é desta função. Um sinal isolado (um número, um elogio, uma palavra forte) não recebe a função só por estar ali, e funções diferentes podem se sobrepor (uma frase pode ser o gancho dentro de um bloco que é prova).'
  check: llm
  severity: error
- id: R-IS-10
  statement: 'A estrutura invisível guarda só a FORMA da frase: o molde com lacunas (papéis, operadores, relações entre frases). O que o trecho FAZ ou CITA (future pacing, garantia, escassez, CTA, uma dor, o Mounjaro) é ontologia e fica nela. Um item de estrutura só existe se passa nos três testes: (1) dá para escrever o molde sem usar o nome da função; (2) o mesmo molde serve a mais de uma função; (3) ele existiria mesmo que o conceito da ontologia não existisse. A regra completa, com a tabela de cada função e das formas que a servem, está em registries/invisible-structure/fronteira.md.'
  check: llm
  severity: error
- id: R-IS-11
  statement: 'A unidade que se reaproveita (em outro nicho, no mesmo nicho ou na análise de desempenho) é a construção com três coisas juntas: (1) a FUNÇÃO, o que ela é ou faz na ontologia (um gancho, uma quebra de objeção, uma pergunta que antecipa uma dúvida); (2) o MOLDE COMPLETO, os papéis e os operadores na ordem; (3) o TIPO de cada lacuna, tirado da ontologia ou da classe do valor (por exemplo, [meio caro: superestrutura · solução dominante, com o nome que o público conhece]). Sem o tipo, a forma vai junto, mas a força se perde; sem a função, juntam-se frases que só se parecem no esqueleto. O molde base, só com os papéis, serve para estatística e nunca como chave para reaproveitar.'
  check: llm
  severity: error

# Estrutura invisível

## Definição

A **relação semântica e persuasiva** que está por baixo de uma construção da copy. Ela sobrevive à troca de palavras, de nicho e de forma gramatical: *"Essa mulher perdeu 8 quilos em apenas 8 semanas"* e *"John aumentou as vendas em 137%"* têm palavras, nichos e personagens diferentes, mas a mesma relação: alguém passou por uma transformação com um resultado que dá para medir.

O objetivo da análise não é só dizer *"isto é um gancho"* ou *"isto é uma prova"* (isso é a função do trecho, que a ontologia já define), mas descobrir **quais construções** foram usadas para cumprir essa função e **qual relação abstrata** existe por baixo delas.

## O que a estrutura invisível não é

- **Não é o texto literal.** O texto é a realização; a estrutura é a relação.
- **Não é um esqueleto gramatical** (sujeito, verbo, objeto). A gramática pode ser outra camada de análise, mas não é a base.
- **Não é um template.** *"Essa mulher perdeu X quilos em Y semanas"* é um molde de frase; a estrutura invisível é o que esse molde e outros moldes diferentes têm em comum.
- **Não é uma categoria de objeto.** A família classifica a **relação** (transformação mensurável), e não o tipo de coisa citada (produto, ingrediente, pessoa).

## As peças

| Peça | Responde a | Onde fica | Exemplo |
| --- | --- | --- | --- |
| **Conceito** | O que isto É no universo do DerickAI? | `system/ontology/concepts/` | Nome chiclete, qualificador |
| **Slot** | Que papel este elemento exerce nesta relação? | `registries/invisible-structure/slots.yaml` | `agent` (quem age), `undergoer` (quem muda), `transformation`, `measurable-result`, `timeframe` |
| **Operador** | Como a relação é modificada ou enquadrada? | `registries/invisible-structure/operators.yaml` | `time-compression` ("apenas 8 semanas") |
| **Família** | Que tipo recorrente de relação é esta? | `registries/invisible-structure/families/` | `isf-measurable-transformation` |
| **Representação canônica** | Qual é a abstração desta construção? | Saída da análise (não vira arquivo na ontologia) | `[undergoer] → [transformation] → [measurable-result] + [timeframe]` |
| **Construção** | Onde e como isto aparece numa copy real? | Saída da análise | *"Essa mulher perdeu 8 quilos em apenas 8 semanas."* (linha 1) |
| **Ontology grounding** | Com que conhecimento da ontologia este trecho se liga? | Dentro da construção | *"Iogurte Bariátrico"* → instância de `sticky-name` |
| **Proposta** | Falta um slot, operador ou família? | `registries/invisible-structure/proposals/` | Um papel que nenhum slot ativo representa |

**Slot não é conceito.** O mesmo conceito pode exercer papéis diferentes em construções diferentes (*"Ela tomou o Iogurte Bariátrico…"*, *"O segredo é o Iogurte Bariátrico"*, *"Ao contrário do Mounjaro, o Iogurte Bariátrico…"*), e o mesmo slot pode ser preenchido por instâncias de conceitos diferentes. Por isso, a relação entre slots e conceitos é contextual e muitos-para-muitos, e o grounding fica separado do papel estrutural.

## Como reconhecer

1. Há uma construção concreta (um trecho, em geral uma frase ou um par de frases).
2. Os elementos dela exercem papéis uns em relação aos outros, e esses papéis continuam os mesmos se as palavras, o nicho ou a gramática mudarem.
3. A relação pode ser escrita como representação canônica com os slots e os operadores do registro, e comparada com as famílias.

## Contraexemplos

- **"Essa mulher tentou emagrecer durante 8 semanas."** Tem prazo, mas não tem transformação mensurável realizada. Não é a família da transformação mensurável.
- **"Mounjaro custa mais de R$ 1.000."** Tem magnitude mensurável, mas não é transformação de uma entidade.
- **Slot `sticky-name` para *"Iogurte Bariátrico"*.** Mistura identidade (o que o trecho é) com papel (o que ele faz na construção) (R-IS-05).

## Relações

- **O registro** (`system/ontology/registries/invisible-structure/`) guarda o vocabulário controlado desta análise: slots, operadores, famílias e propostas. O `manifest.yaml` aponta os caminhos e a versão.
- **Os schemas** ficam em `system/ontology/_meta/invisible-structure/`. O validador do registro (`validate_registry.py`) confere o registro e os exemplos; o `validate.py` continua conferindo só os conceitos.
- **O grounding** liga trechos a conceitos já existentes com o meta-predicado `instance_of` (de `relations.yaml`), e a uma categoria de taxonomia do jeito de `classified_as`, sem predicado novo.
- **A estrutura invisível analisa o que já está dentro dos blocos** da VSL (lead, tese, Big Offer…) e dos elementos que eles usam (gancho, prova, grande promessa).

## Perguntas de competência

- Que relação está por baixo desta construção, sem olhar para as palavras?
- Que papel cada elemento exerce, e algum ficou sem slot ativo que o represente?
- A relação cabe numa família existente com slots opcionais e operadores, ou é realmente nova?
- Com que conceitos da ontologia os trechos se ligam, independentemente do papel?

## A fronteira e o esqueleto transferível (v0.2.0)

**R-IS-10, a fronteira.** A estrutura é a forma; a ontologia é a função e o conteúdo. O mesmo trecho tem as duas camadas: "ela não precisou passar horas na academia" **é uma** quebra de objeção e **se refere a** uma solução comum (a academia), que é ontologia; e **tem a forma** "[quem age] não precisou [meio]", que é estrutura. Detalhes e tabela em `registries/invisible-structure/fronteira.md`.

**R-IS-11, o esqueleto transferível.** Para levar uma construção a outro nicho, vão a forma e o tipo de cada lacuna. No teste de transferência (03/10/2026), a versão escrita pelo esqueleto manteve a construção em 8 de 8 casos. Ela só ganhou força quando as lacunas passaram a levar o tipo: o "meio caro" do original é o Mounjaro, uma superestrutura do tipo solução dominante, com nome conhecido. Sem o tipo, o escritor pôs "mentoria de influenciador" no lugar, e a força se perdeu.
