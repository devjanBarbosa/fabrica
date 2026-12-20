# Pipeline da divisão em blocos (V3j)

O pipeline que a skill roda (`scripts/extrair_blocos.py`) foi aprovado pelo Derick em 02/10/2026 ("É a melhor versão até agora"). Ele foi construído no teste 1: `system/ontology/tests/test-1-extrair-blocos-vsl/`. O `registros.md` de lá conta o que foi testado e por quê, e o `telemetria.md` tem os custos e a qualidade de cada execução.

## Modelos

| Modelo | Onde | Para quê | Custo |
|---|---|---|---|
| **Jev** (`jev-latest`, TypeSafe) | `https://api.typesafe.ai/v1/systemone`. Sem a chave da TypeSafe: `typesafe/jev-1.13` pelo OpenRouter (`/api/alpha/decisions`) | Perguntas atômicas (escolha ou sim/não) com probabilidades | Só a entrada, cerca de US$ 0,042 por milhão de tokens (estimado: a API não devolve o custo) |
| **GPT-6 Luna** (`openai/gpt-6-luna`) | OpenRouter, chat completions. `reasoning: medium`, `provider: {sort: throughput}`, `response_format: json_object` | Uma chamada por VSL: a divisão final, com a ontologia | US$ 0,1 / 0,5 por milhão de tokens (entrada / saída) |

**Como o Jev é usado:** o estado (a VSL numerada, e as definições dos blocos na etapa 1) vai uma vez por requisição, e as perguntas vão juntas, 25 por requisição (60 na etapa do CTA). Cada pergunta roda 3 vezes em paralelo, e fica a média das probabilidades.

**Prazos:** uma requisição ao Jev que passa de 8 s sem resposta é repetida, e nenhuma passa de 30 s. Uma chamada ao Luna tem no máximo 180 s. Cada chamada tenta até 5 vezes, com espera maior em 429.

## Etapas

As linhas são contadas só entre as que têm texto: a linha 1 é a primeira linha não vazia do arquivo.

### 1. Jev: classificar e dividir

1. **Janelas de 4 linhas.** Para cada janela, duas perguntas:
   - **a que bloco pertencem** (escolha entre os 10 blocos). As descrições dos blocos são a `definition` de cada ficha, copiada sem edição;
   - **se apresentam o produto** que a pessoa vai poder ter ou comprar (sim/não).
2. **Programação dinâmica (código):** escolhe a sequência de blocos mais provável que respeita a ordem (ver "Regras de ordem"), com uma penalidade a cada troca de bloco. A tese e a Big Offer são obrigatórias, e a VSL termina no close ou no Q&A.
3. **Fronteiras:** para cada fronteira, as linhas a até 8 linhas do começo marcado viram candidatas. Na Big Offer, entra também a primeira janela que apresenta o produto (nota de 0,8 ou mais). Para cada candidata, o Jev responde: "o trecho antes ainda pertence ao bloco A e o trecho depois já começa o bloco B?" (10 linhas de cada lado, mais a primeira frase da definição de cada bloco). Fica a candidata com a maior nota.
4. **Tipo da discovery:** "esta discovery story conta a descoberta de quê?" (problema ou solução).
5. **Frase cortada:** um bloco não começa no meio de uma frase. Se a linha de começo continua a frase da anterior (começa com "… " e minúscula, ou o Jev diz que continua), o começo volta até o início da frase, no máximo 3 linhas.

### 2. Luna: a divisão final, com a ontologia

Uma chamada. O Luna recebe:
- **as instruções:** `references/prompt-luna.md`, universais, sem nada de uma VSL específica;
- **a ontologia como está:** a ficha da VSL e as fichas dos 10 blocos;
- **a divisão do Jev**, como ponto de partida (bloco, linha de começo e nota da fronteira);
- **a VSL inteira**, numerada.

Ele julga a função de cada trecho inteiro e escreve a divisão final, podendo tirar um bloco do Jev que não cumpre a função ou acrescentar um que falta. Para cada bloco, devolve a linha de começo, a função do trecho e o motivo.

**O código confere a divisão do Luna:**
- só chaves de bloco conhecidas;
- começa na linha 1, com micro-lead ou lead (se o Luna marcar outra linha para o primeiro bloco, o código põe na 1);
- começos em ordem crescente;
- transições permitidas pelas regras de ordem.

Se a divisão quebra alguma regra, ficam os blocos do Jev com os começos que o Luna deu a eles, desde que fiquem em ordem. Se o Luna falhar 5 vezes, fica a divisão do Jev, e o relatório avisa.

### 3. Jev: frase cortada nas fronteiras do Luna

As fronteiras que o Luna moveu passam pela mesma checagem de frase cortada da etapa 1.

### 4. Jev + código: o fechamento começa depois do primeiro CTA de compra

Regra do Derick (02/10/2026): o fechamento começa logo depois do primeiro CTA de compra, a primeira vez que a VSL pede para clicar no botão e comprar. Tudo o que vem depois é fechamento.
1. **Preço:** da Big Offer em diante, para cada linha, "a linha revela o preço que a pessoa vai pagar?". Os valores de referência e de âncora não contam. A pergunta leva a definição da ficha de preço (047). Vale a primeira linha com nota de 0,5 ou mais.
2. **CTA:** dessa linha em diante, "o que a linha faz em relação à compra?", com quatro respostas possíveis:
   - pede a compra;
   - descreve a compra sem pedir;
   - CTA de outra ação;
   - nada disso.

   A pergunta leva a definição da ficha de CTA (016). Vale a primeira linha em que "pede a compra" tem nota de 0,7 ou mais.
3. **Código:** o fechamento começa na linha seguinte ao fim da frase desse CTA (as linhas que começam com "… " e minúscula continuam a frase). A troca só vale se o novo começo ficar depois do começo da Big Offer e antes do bloco seguinte ao fechamento.

## Regras de ordem

São as mesmas no código e no prompt do Luna:
- **Abertura:** a VSL começa pela micro-lead, quando houver, ou pela lead. A micro-lead só pode ser seguida pela lead.
- **Histórias e tese:** depois da lead vêm as histórias (background, emotional e discovery) e a tese, em qualquer ordem entre si. Cada uma aparece no máximo uma vez, e uma história pode vir antes ou depois da tese.
- **Discovery dentro da tese:** a discovery da solução contada dentro da tese (`disc_sol_tese`) vem depois da tese e é seguida pela continuação da tese (`tese_cont`).
- **Do PBU ao Q&A:**
  - o PBU vem depois da tese e das histórias;
  - a Big Offer vem depois da tese, das histórias ou do PBU;
  - o close vem depois da Big Offer, e o Q&A depois do close.
- **Sem volta:** depois que um bloco começa, a VSL não volta para um bloco que já terminou (R-VSL-03).

## Formato de saída

A VSL fica intacta, e os títulos entram antes da linha em que cada bloco começa, cada um seguido de uma linha em branco (molde LipoGummies):

```
# **01\. Leads**
## **1.1. Micro-lead**
## **1.2. Lead**
# **02\. Background Story**
# **03\. Emotional Story**
# **04\. Discovery Story Of Problem**      (ou Of Solution)
# **05\. Marketing Thesis**
## **5.1. Discovery Story of Solution**    (a discovery dentro da tese)
## **5.2. Marketing Thesis (continuação)**
# **06\. Product Build-Up**
# **07\. Big Offer**
# **08\. Close**
# **09\. Q\&A**
```

A numeração segue a ordem em que os blocos aparecem na VSL, e só entram os blocos que existem nela.

**Arquivos gravados:**
- `<vsl> - blocos.md`: a VSL dividida;
- `<vsl> - blocos.relatorio.md`: a tabela dos blocos e o que conferir;
- `<vsl> - blocos.meta.json`: os dados completos da execução, com a divisão do Jev, a do Luna (resposta inteira), o primeiro CTA, as notas das fronteiras, os tempos e os custos. Ao lado de cada bloco, `linha_vsl` traz a linha contada só entre as que têm texto e `linha_saida`, a linha do título no arquivo dividido.

## Mudar a skill

Qualquer mudança no prompt, nas perguntas do Jev, nos cortes ou nas regras passa por um teste novo no teste 1, rodado nas VSLs do gabarito e registrado em `registros.md` e `telemetria.md`, e pela aprovação do Derick. Um problema de qualidade se resolve pela causa raiz (o contexto e o prompt que o modelo recebeu), e nunca com uma frase para empurrar o modelo num caso específico. A ontologia é fixa: só muda em último caso, com o diagnóstico apresentado ao Derick antes.
