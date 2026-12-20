definition: A ação (função) que precisa ser feita para resolver o problema ou aproveitar a oportunidade. Responde "o que precisa ser feito?" e completa a premissa 1 da tese ("Para [desejo primário], eu preciso [mecanismo da função]"). Responde ao núcleo do mecanismo do problema, e não a um elo intermediário.
properties:
- name: id
  type: string
  required: true
  pattern: ^fm_[a-z0-9_]{3,}$
- name: actions
  type: text
  required: true
  description: A ação ou as ações necessárias. O número depende da causa (pode ser uma só).
- name: sequence_rationale
  type: text
  required_if: mais de uma ação em sequência
  description: Por que a ordem é essa, ou seja, o que acontece se pular ou inverter (por exemplo, "enquanto houver buraco, qualquer bactéria boa que entrar é desperdício").
- name: name
  type: string
  description: Um nome dado à função, quando houver (por exemplo, "resistência celular forte"). Não é nome chiclete.
- name: causal_chain
  type: text
  description: A cadeia causal da função, ou seja, por que fazer essa ação resolve o núcleo do problema (por exemplo, "quem tem a resistência celular forte não inflama e emagrece fácil; quem tem fraca inflama e engorda; por isso, é preciso fortalecer a resistência celular").
rules:
- id: R-FUNCTIONMECHANISM-01
  statement: Cada ação responde a uma parte da causa explicada no mecanismo do problema (ou da oportunidade).
  check: llm
  severity: error
- id: R-FUNCTIONMECHANISM-02
  statement: Quando há mais de uma ação em sequência, a ordem é justificada.
  check: llm
  severity: error
- id: R-FUNCTIONMECHANISM-03
  statement: A função não recebe nome chiclete. Pode ter um nome descritivo, mas nome chiclete só batiza o M.U.P, o M.U.S e o mecanismo da oportunidade.
  check: llm
  severity: error
- id: R-FUNCTIONMECHANISM-04
  statement: A função responde ao núcleo do M.U.P (um elo só ou uma causa sequencial, com uma ação para cada elo). Uma ação dita enquanto a linha causal ainda está sendo construída, e que responde a um elo intermediário, faz parte da construção do mecanismo do problema. Por isso, na tese, a seção da função começa onde a ação que responde ao núcleo é dita.
  check: llm
  severity: error
- id: R-FUNCTIONMECHANISM-05
  statement: Todo mecanismo tem uma função, mas nem toda tese tem uma seção da função. A função pode ficar implícita, ou seja, dá para identificá-la pela análise (o que o núcleo exige, o que cada etapa da solução faz), mas a copy não a diz nem a constrói. Nesse caso, a divisão não marca uma seção da função.
  check: llm
  severity: error
- id: R-FUNCTIONMECHANISM-06
  statement: Função ou solução se decide pelo que o trecho instala. É função quando o trecho instala o que precisa acontecer (por exemplo, reativar a produção natural, e não substituir), mesmo usando a solução como exemplo ou veículo. É solução quando o trecho explica o que a solução é e por que essa forma específica é a única. Por isso, só há função implícita quando nenhum trecho instala o que precisa acontecer.
  check: llm
  severity: error

# Mecanismo único da função (M.U.F)

## Definição

**O que precisa ser feito** para resolver o problema. Completa a premissa 1: "Para [desejo primário], eu preciso [mecanismo da função]".

O número de ações depende da causa: pode ser uma só ou várias em sequência.

## Como reconhecer

1. Diz **o que** precisa acontecer, e não com o quê (isso é o M.U.S).
2. Responde ao **núcleo** do M.U.P (R-FUNCTIONMECHANISM-04). Se o núcleo é uma causa sequencial, há uma ação para cada elo.
3. Com frequência, vem logo depois do núcleo, como consequência dele ("Logo… tudo que você precisa fazer é…").
4. **Pode ficar implícita** (R-FUNCTIONMECHANISM-05). No Programa ACTIVE, a copy vai do núcleo (*"…as bactérias ruins acabam eliminando as bactérias boas"*; *"sem resolver isso… não consertam a causa raiz"*) direto para a solução (*"A boa notícia? Esse Iogurte Bariátrico age justamente aqui."*). A função (desinflamar o intestino → aumentar a Akkermansia) se identifica pela análise, mas não é dita nem construída, e por isso a tese não tem seção da função.

## Função ou solução? Pelo que o trecho instala

Às vezes a copy usa a própria solução para mostrar o que precisa acontecer. O que decide é o que o trecho inteiro instala (R-FUNCTIONMECHANISM-06):

| O trecho instala… | É | Por exemplo |
| --- | --- | --- |
| **O que precisa acontecer**, mesmo usando a solução como exemplo ou veículo | **Função** | A copy apresenta a solução e usa o efeito dela para martelar a ação que o núcleo pede, em contraste com a solução comum ("a solução comum só faz X por fora; o que você precisa é fazer Y por dentro, e é por isso que o resultado dura"). O que fica na cabeça da pessoa é a ação (Y), e não o que a solução é |
| **O que a solução é e por que essa forma específica é a única** | **Solução** | A proporção exata, os ingredientes, as fases, o preparo. No Programa ACTIVE, *"A boa notícia? Esse Iogurte Bariátrico age justamente aqui… estimula a produção da bactéria Akkermansia"* já explica o que a solução faz, e segue até o Protocolo de Reativação Hormonal |

Por isso a função só é implícita quando **nenhum** trecho instala o que precisa acontecer, como no ACTIVE. Uma menção da solução ("E se eu te dissesse que existe uma forma…") pode abrir a seção da função, quando o que vem depois instala a ação.

Uma frase do tipo "tudo que você precisa fazer é…" no meio da construção do problema não abre a seção da função se a copy ainda vai perguntar "por que?" e ir mais fundo. Por exemplo, no Prosperity, "tudo que você precisa fazer é… acessar a Frequência da Fé" ainda é construção do problema, porque a copy depois explica que a pessoa está fora dessa frequência porque o cérebro opera na Onda Beta. A função é "alterar sua frequência cerebral para Onda Theta", que responde ao núcleo.

## Relações

- Responde ao M.U.P ou ao mecanismo da oportunidade
- O M.U.S o realiza
- Parte do mecanismo único

## Contraexemplos

- **"Reset Neural."** É a solução.
- **"Resistência celular forte" tratada como nome chiclete.** É o nome da função, e não nome chiclete (R-FUNCTIONMECHANISM-03).
- **"Acessar a Frequência da Fé" (Prosperity).** Responde a uma etapa intermediária; é construção do mecanismo do problema (R-FUNCTIONMECHANISM-04).
- **"A chave para emagrecer é estimular seu corpo a produzir GLP-1 e GIP por conta própria" (Programa ACTIVE).** Também responde a um elo intermediário. O núcleo é o intestino desregulado, que derruba a produção da Akkermansia, e a função é desinflamar o intestino e aumentar a Akkermansia (R-FUNCTIONMECHANISM-04).

## Perguntas de competência

- O que precisa ser feito, e em que ordem?
- Cada ação responde a que parte da causa?
- A ação responde ao núcleo ou a um elo intermediário?
