# Ficha-briefing, seções 2.1 a 2.6: Storyline e histórias

Peça do método (DerickAI 1.0.50). Uma parte da ficha-briefing (`app/briefing/ficha-briefing` tem as regras gerais): os rótulos da seção, o que a operação decide e as checagens antes de entregar.

## O que a operação decide

**Storyline.** Venda da Confiança num único arco, **Background → Emotional → Discovery**, com as costuras: Background → Emotional (o fato
que torna natural introduzir o problema), Emotional → Discovery (a dor que cria a necessidade de buscar), Discovery → Tese (a necessidade
de explicar por que aquilo acontece). Peça as regras de storyline (`app/contexto/regras-derick~3`).
- **Storyline é só a linha da história**, do começo até o PBU.
- **Não existe Context Story** (decisão do método, 14/10/2026): o trecho que dá contexto à história recém-contada e leva à tese entra
  na Discovery Story. Onde a peça de fronteiras do contexto ainda cita a Context Story, vale esta regra.
- **História real × prototipada:** com história real, preserve os fatos (as alternativas mudam ponto de vista, seleção e progressão).
  Sem história suficiente, pode modelar a arquitetura de VSLs escaladas e prototipar, marcando como prototipado todo fato novo sobre
  pessoa real.
- **Alternativas:** 2 ou 3, quando houver formas realmente diferentes e úteis; o usuário escolhe antes da escrita.

### 2.1 Storyline (rótulos de `modelos/02.1-storyline`)

- `Formato da VSL` (entrevista | monólogo), `Characters` (cada um com `Papel`, `Na transcrição` = como o Speaker vai se chamar na
  copy, e o que ele é na peça), `Story Points` (por bloco, o que a VSL nova vai contar; marque [tese] ou [PBU] quando a história
  entra nesses blocos).
- *(só no briefing)*: em cada personagem, `História: [real (fatos com fonte) | prototipada (precisa de confirmação)]`; na seção,
  `**Fatos que ficam de fora:**` e `**Alternativas:**` (A, B, e `Escolhida: [A | Pendência: o usuário escolhe]`), só quando há 2 ou 3
  formas realmente diferentes.
- A diretriz da 2.1 cobre o arco inteiro: **Background → Emotional → Discovery → Tese**, com as costuras.

### 2.2 a 2.6 As histórias *(rótulos só no briefing; na ficha de extração, essas seções apontam para os arquivos da transcrição)*

```
### 2.2. Background Story:
- **Apresentação:** / **Credenciais:** [só as que autorizam a tese; fato do especialista sempre com fonte, nunca "X anos"]
- **Peso:** [credibilidade | familiaridade | as duas] (R-BG-01)
- **Fatos que entram:** / **Fatos que não entram:**
- ##### Diretriz de escrita
### 2.3. Emotional Story:
- **Personagem:** [parecido com quem assiste, e em situação pior] (R-EMO-01)
- **Problema vivido:** / **Tentativas:** [a solução comum → por que falhou, sem culpa da pessoa] (R-EMO-02)
- **Fatos e cenas:** / **Consequências:** / **Momento de crise:** / **Decisão:** [o que dispara a busca] (R-EMO-04)
- ##### Diretriz de escrita
### 2.4. Discovery Story Of Problem:
- **Onde fica:** [antes da tese | dentro da tese | Não se aplica: …]
- **Quem descobre:** [o herói ou o narrador] (R-DISC-04)
- **Investigação:** / **Pistas:** / **Obstáculos:** / **Testes e observações:** / **Descobertas intermediárias:**
- **Elemento que emerge:** [ligado à Big Idea] (R-DISC-01) / **Chegada ao mecanismo:**
- ##### Diretriz de escrita
### 2.5. Discovery Story Of Solution:
- (os rótulos da 2.4; quando ela fica dentro da tese, entre a função e a solução, as decisões vão na 3.3, e aqui fica só
  "Onde fica: dentro da tese (3.3)")
### 2.6. Transformation Story:
- **Onde fica:** [no começo do PBU | dentro da tese, no fim da solução | Não se aplica: …]
- **Quem se transforma:** / **Antes:** / **O que fez:** / **Depois:**
- ##### Diretriz de escrita
```

- **Storyline é só a linha da história**, do começo até o PBU. Lead, prévia do mecanismo, argumentação da tese, oferta e close não
  entram. As histórias respondem a "por que eu deveria confiar em você?", "por que você acha que pode me ajudar?" e "como você
  descobriu isso?", e o fracasso do prospect nunca é culpa dele (R-STORY-01, 02). Descoberta só de terceiros é argumento da tese
  (R-DISC-04).

## Checagens antes de entregar

- **A storyline é só a linha das histórias:** background, emotional, discovery (do problema ou da solução), as histórias contadas dentro
  da tese e a transformação no PBU. Errado: a storyline com a lead, a oferta e a VSL inteira. A lead e os depoimentos não entram, salvo
  a credencial dita na lead: ela entra como `Apresentação (no Lead)`, e não como Background Story (decisão do Derick, 14/10/2026).
- **O bloco vem da função do trecho inteiro** (R-VSL-02): um caso contado dentro da tese é elemento da tese, e não Emotional Story; o
  narrador pode explicar ou fazer uma analogia sem abrir outro bloco.
- **Fato do especialista com fonte.** Antes de deixar um "[X]" (anos de formado, instituição, títulos), procure nos insumos (o
  currículo, o perfil profissional, o material do especialista). Errado: "a consolidação de X anos de medicina". Sem fonte, é Pendência.
- **As dores e as tentativas são as que o público vive** (R-EMO-02). Errado: "E a reagir a um calor leve como se estivessem se
  queimando." Certo: "E a sentir dor pelo corpo todo, sem nenhuma lesão, sem nenhum machucado."

## Para consultar quando a decisão depender

- Conceitos: `conceitos/058-story`, `019-background-story`, `020-emotional-story`, `021-discovery-story`, `065-character`.
- Exemplo do padrão (texto escrito, em revisão): `app/exemplos/escrita-vsl/background-e-discovery-case002`.
