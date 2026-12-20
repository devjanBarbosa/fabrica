# Ficha-briefing, seções 3.1 a 3.3: Mecanismo, Conclusão Inevitável e Tese

Peça do método (DerickAI 1.0.50). Uma parte da ficha-briefing (`app/briefing/ficha-briefing` tem as regras gerais): os rótulos da seção, o que a operação decide e as checagens antes de entregar.

## O que a operação decide

**Tese.** Venda da Esperança: instalar as crenças para a pessoa concluir que o MF precisa acontecer e que o MS é a **única** forma de
realizá-lo. Decide a cadeia causal explícita, o desejo primário do nicho, a Conclusão Inevitável na forma fixa, o ponto de contato que
abre a tese sem acusar, os argumentos A# em `afirmação → prova/justificativa → conclusão`, as soluções convencionais a contrastar, a
espinha e onde a Big Idea entra e é paga. Peça as regras da ficha da tese e das fronteiras (`app/contexto/regras-derick~2`).
- **Regra de prova:** quando um ponto novo importante exige prova, o briefing decide qual suporte entra ali antes de avançar. Uma
  "explicação" que é só um nome criativo volta para a etapa de mecanismo.
- **Alternativas:** nenhuma; o briefing representa a tese que vai ser escrita.
- **Saída:** a pessoa tende a acreditar na cadeia MP → MF → MS e quer saber como a solução virou algo que ela pode usar.
- **Quando a tese vai ser escrita pela `escrita-marketing-thesis`**, entregue junto o "pacote da tese" (peça `app/briefing/pacote-da-tese`).

### 3.1 Mecanismo (rótulos de `modelos/03.1-mecanismo`)

Os mesmos rótulos (Problema, Ponto de Contato, Mecanismo do Problema, da Função, da Solução, Lógica Causal), com três mudanças:

```
- **Base do mecanismo:** (só no briefing; é o primeiro item da 3.1)
	- Tipo de desejo: [resolução | realização]
	- Base: [problema (Mecanismo do Problema) | oportunidade (Mecanismo da Oportunidade)]
	- Vantagens sobre as soluções comuns/dominantes: [sim: a solução de comparação, a vantagem concreta e as referências | não]
	- Na ficha de mecanismo: [a proposta escolhida e a construção registrada lá: causa raiz | nova oportunidade | + solução superior]
	- Questão dominante do nicho: [a pergunta que domina o mercado agora, com a evidência]
	- Fonte: etapa · mecanismo, proposta […]
- **Ponto de Contato:**
	- Direção: (no lugar de "Transcrição") [o que a pessoa já aceita sem raciocinar, e de que frase a tese vai partir]
	- Modelo: "[…]" / Fonte: … / Origem / Posição / Os três pontos de contato da causa (como no modelo)
- **Mecanismo da Oportunidade:** (só no briefing; no lugar do Mecanismo do Problema, quando a base é oportunidade)
	- Contexto: [o que já existia] / Acontecimento: [a mudança] / Oportunidade: [o que agora ficou possível para a pessoa]
	- Por que as alternativas perdem força: […]
	- Nome: [o nome da oportunidade | Não se aplica] (nunca o nome do acontecimento)
```

- **A construção da ficha de mecanismo, na ontologia:** o mecanismo tem um Mecanismo do Problema **ou** um da Oportunidade, mais a
  Função e a Solução (R-MECHANISM-01).

  | Na ficha de mecanismo | Na 3.1 |
  | --- | --- |
  | causa raiz | Base: problema; preenche o Mecanismo do Problema (032) |
  | nova oportunidade | Base: oportunidade; preenche o Mecanismo da Oportunidade (033) |
  | + solução superior | preenche as `Vantagens sobre as soluções comuns/dominantes` do MS (035), com a solução de comparação e a vantagem concreta; a Premissa 2 continua de **unicidade** ("só é possível através de"), e não de superioridade (R-THESIS-05, R-SOLUTIONMECHANISM-04) |

  A oportunidade aparece sobretudo no desejo de realização de ganhar dinheiro, mas não é obrigatória nele (R-OPPORTUNITYMECHANISM-03).
  O briefing preserva a base que a etapa de mecanismo aprovou; não reabre a escolha.
- **Um MP (ou uma oportunidade), um MF e um MS centrais**, concretos, literais e ligados por causa (R-MECHANISM-02, 03). O núcleo do
  MP é o que a função resolve; o MF pode ter várias ações em sequência quando a causa é sequencial, uma para cada elo, com a ordem
  justificada (R-PROBLEMMECHANISM-04, 05; R-FUNCTIONMECHANISM-01, 02).
- **Teste sem embalagem:** tire o nome chiclete, as metáforas e as analogias; se não sobra o que acontece, por que acontece, o que
  precisa mudar e como a solução produz a mudança, o briefing volta para a etapa de mecanismo.
- **Nome chiclete** batiza só o MP, o MS ou o mecanismo da oportunidade (ou uma parte deles); nunca a função, o acontecimento da
  oportunidade, um sintoma ou o produto (R-STICKYNAME-01, R-FUNCTIONMECHANISM-03). O nome vem da etapa de nome chiclete.
- O Nome do Mecanismo da Função é sempre `Tipo: descritivo` (o modelo da 3.1 deixa "chiclete" como opção; vale a
  R-FUNCTIONMECHANISM-03).
- A 3.1 e a 3.2 não têm diretriz própria: a da tese fica no fim da 3.3.

### 3.2 Conclusão Inevitável (rótulos e regras de `modelos/conclusao-inevitavel`)

- As premissas repetem os campos ao pé da letra; a Premissa 2 é de unicidade; a Conclusão é a Premissa 1 e a Premissa 2 juntas; o
  nome chiclete nunca entra; o Desejo Primário é o do nicho, nas palavras do nicho, com as condições que a copy vai prometer
  (R-THESIS-07). *(só no briefing)*: a `Fonte` embaixo do Desejo Necessário (a escrita da tese usa essa origem).

### 3.3 Tese de Marketing (rótulos de `modelos/03.3-tese-de-marketing`)

Os argumentos ficam no próprio documento, e não em arquivos ligados:

```
### 3.3. Tese de Marketing:
- ##### Premissa 1:
	- ##### Argumento do Problema
		- **A1.** [a crença que o argumento instala, numa frase curta]
			- Fonte: …
			- **Ponto de contato:** [quando o argumento abre com um] (só no briefing)
			- **Afirmação #1:** [a direção do que a copy vai afirmar]
				- **Objetivo:** [o efeito na crença da pessoa]
				- **Justificativa:** [tipo de prova | N/A]
					- [o material que existe] [F#]
			- **Conclusão:** [a frase que fecha, em direção]
				- **Objetivo:** […]
				- **Justificativa:** não é necessário.
	- ##### Argumento da Função
		- **[Discovery Story Of Solution: história dentro da tese, não é argumento]** (quando há)
- ##### Premissa 2:
	- ##### Argumento do Solução
- **[Ponte para o Product Build-Up: loop, não é argumento]**
- **Espinha da tese:** (só no briefing) 1. [o movimento] …
- **Big Idea na tese:** (só no briefing) [onde o elemento-chave entra e onde ele é pago]
- ##### Diretriz de escrita
```

- Numeração contínua (A1 a An) na tese inteira; a história dentro da tese fica fora da numeração (R-ARGUMENT-04). Todo argumento
  sustenta uma premissa (R-ARGUMENT-01); as seções não voltam (R-THESIS-08); a seção da solução começa onde a solução é explicada
  (R-THESIS-09). A tese abre com um ponto de contato (R-CONTACTPOINT-02). Toda afirmação tem justificativa, salvo as 2 ou 3 primeiras
  do ponto de contato e as imediatamente aceitáveis (R-CLAIM-01). O Objetivo diz o efeito na crença e usa reforçar ou ressignificar,
  nunca quebrar (R-CLAIM-04, 06). A justificativa é outro trecho (R-PROOF-04).
- Os tipos de prova são os do conceito 030 (estudo, fatos, argumento lógico, reason why, analogia, exemplo, demonstração, depoimento,
  estudo de caso, especificidade, apoio de especialista, celebridade, publicação…).
- **Uma direção só:** a tese não leva alternativas até a escrita. Ela não apresenta nem vende o produto (R-THESIS-02); a frase que
  nomeia o método ou o mecanismo da solução continua sendo tese.

## Solução comum × solução dominante (decisão do método, 14/10/2026)

Nos **Pontos falhos** e nas **Vantagens**, "solução dominante" é só a solução realmente popular no nicho, a que todo mundo conhece (o
remédio mais famoso, a caneta do emagrecimento). Um remédio que só alivia e não é o mais popular é **solução comum**. Nomeie cada uma
pelo que ela é.

## Checagens antes de entregar

- **As premissas e a conclusão na forma fixa** (R-THESIS-05, R-THESIS-07): "Para [Desejo Primário], eu preciso [Desejo Necessário]." /
  "Isso só é possível através de [núcleo do MS]." / as duas juntas, sem o nome chiclete.
- **As seções da tese não voltam** (R-THESIS-08): problema → função → solução, sem retomar o problema depois da função.
- **A tese começa no ponto de contato** (R-CONTACTPOINT-02), e não antes nem depois.
- **Cada A# tem as afirmações, e cada afirmação tem objetivo e justificativa** (R-CLAIM-01, 06; R-PROOF-04): a justificativa é outro
  trecho, com o tipo de prova; sem ela, "N/A"; o objetivo é o efeito na crença.
- **Antes da novidade, o que a pessoa já reconhece** (R-ARGUMENT-05). Certo: "o cérebro controla tudo → ele tem regiões → existe uma
  região só para a dor, o córtex somatossensorial, ou, como eu gosto de chamar, o nosso sensor de dor". Certo: "o intestino é o segundo
  cérebro → tem milhões de neurônios → e trilhões de bactérias, umas boas e outras ruins → só então os nomes técnicos".
- **Toda pesquisa citada tem quando e quem**, e todo termo novo diz o que é e por que importa. Errado: "Anos depois, uma médica de um
  instituto na Suécia… encontrou substâncias de inflamação." Certo: "Dez anos depois, em 2012…", o que é o líquido (o líquor), por que
  ele mostra a inflamação, qual substância apareceu e o que ela faz. Sem nome de pesquisador (salvo famoso), sem nome de revista.
- **A solução é algo que se faz em casa** (R-SOLUTIONMECHANISM-02): transplante, cirurgia e procedimento não são MS; o que é forte
  demais para fazer em casa vira prova (R-PROOF-03).
- **Todo "lembra que eu te falei…" tem o referente antes** (R-THESIS-04); se não tem, vira afirmação com prova.

## Para consultar quando a decisão depender

- Conceitos: `conceitos/022-marketing-thesis`, `032-problem-mechanism`, `033-opportunity-mechanism`, `034-function-mechanism`, `035-solution-mechanism`, `002-primary-desire`, `029-argument`, `001-claim`, `002-proof`, `030-proof-type`, `031-contact-point`.
- O exemplo da forma: `app/briefing/exemplo-tese`. O exemplo do padrão (formato antigo, em revisão): `app/exemplos/briefing-vsl/brief-marketing-thesis-case002`; onde ele escreve a Premissa 2 com o nome chiclete, vale o modelo da conclusão (o núcleo do MS).
