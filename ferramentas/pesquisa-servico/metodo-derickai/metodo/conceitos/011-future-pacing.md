definition: 'Levar a pessoa a viver mentalmente o futuro em que ela já tem o resultado (ou, no tipo negativo, o futuro em que não agiu), numa cena concreta do dia a dia dela, antes de comprar. Vem da PNL: a mente reage à cena imaginada quase como à real, e por isso o desejo e a motivação para agir sobem. Em vez de dizer o benefício ("você vai emagrecer"), coloca a pessoa dentro dele ("como você vai se sentir no momento que vestir aquela blusa e ver que ela não está mais apertada?").'
properties:
- name: id
  type: string
  required: true
  pattern: ^fp_[a-z0-9_]{3,}$
- name: fp_type
  type: enum
  values:
  - positive
  - negative
  required: true
  description: positive = a vida com o resultado ("como vai ser quando você se olhar no espelho…"); negative = a vida daqui a um tempo sem agir ("daqui a um ano, se nada mudar…"), o lado ruim das duas escolhas do fechamento.
- name: invitation
  type: string
  description: O convite para imaginar (por exemplo, "Você consegue imaginar…", "Imagina…", "Como vai ser quando…").
- name: scenes
  type: text
  required: true
  description: As cenas concretas e sensoriais (o que ela vê, sente e ouve, e o que os outros dizem). Por exemplo, o espelho, a blusa, a loja de biquíni, os amigos elogiando.
- name: text
  type: text
  description: O texto do trecho.
rules:
- id: R-FP-01
  statement: A pessoa já está com o resultado (ou, no negativo, já sofre as consequências de não agir), numa cena concreta, falando com "você".
  check: llm
  severity: error
- id: R-FP-02
  statement: A cena usa os benefícios na vida e o sonho, e não benefícios funcionais (por exemplo, "vestir a blusa e ela não estar apertada", e não "regula seus hormônios").
  check: llm
  severity: warning
- id: R-FP-03
  statement: 'Narrar a própria rotina já com o resultado (''hoje eu acordo sem dor, desço a escada e saio para caminhar com os meus netos'') faz quem assiste imaginar a vida dele assim: é future pacing positivo. Projetar o futuro ruim se nada mudar (''daqui a 5 anos vai estar pior'') é future pacing negativo, e o que ele cita é um medo (fear), e não uma dor.'
  check: llm
  severity: error

# Future pacing

## Definição

Levar a pessoa a **viver mentalmente o futuro em que ela já tem o resultado**, numa cena concreta do dia a dia dela, antes de comprar.

**Por que funciona:** vem da PNL. A mente reage à cena imaginada quase como à real, e quanto mais viva a cena, maior a motivação para agir (Daniel Levis: *"the more vividly those outcomes are imagined, the more motivated he will become"*).

Em vez de **dizer** o benefício (*"você vai emagrecer"*), coloca a pessoa **dentro** dele (*"como você vai se sentir no momento que vestir aquela blusa e ver que ela não está mais apertada?"*).

## Como reconhecer

| Sinal | Exemplo |
| --- | --- |
| **Convite para imaginar** | *"Você consegue imaginar…"*, *"Imagina…"*, *"Como vai ser quando…"* |
| **A pessoa já está com o resultado** | A cena é no futuro, mas ela já chegou lá |
| **Cena concreta e sensorial** | O espelho, a blusa, a loja de biquíni; *"seus amigos te elogiando"* (FCC) |
| **Benefícios na vida e sonho** (parte 5 da oferta) | Não fala em hormônio nem em mecanismo; fala na vida dela |

## Tipos

| Tipo | O que mostra | Onde costuma aparecer |
| --- | --- | --- |
| **Positivo** (`positive`) | A vida com o resultado | Na entrada da ancoragem, na oferta e na tese |
| **Negativo** (`negative`) | A vida daqui a um tempo sem agir (*"daqui a um ano, se nada mudar…"*) | O lado ruim das duas escolhas do fechamento |

## Contraexemplos

- **"Você vai ter mais energia e menos inflamação."** Diz o benefício, mas não coloca a pessoa numa cena (R-FP-01).
- **"Imagine o seu intestino se regenerando célula por célula."** É uma cena, mas de benefício funcional, e não da vida dela (R-FP-02).

## Relações

- Usa o sonho, os benefícios e o desejo primário
- Porta de entrada mais comum da ancoragem
- No tipo negativo, aparece nas duas escolhas do fechamento
