definition: A perspectiva usada para compartilhar uma informação, um benefício, um tópico ou um ponto de dor com a audiência. A informação continua a mesma; o que muda é por onde ela entra (por exemplo, o mesmo iogurte apresentado por comparação, por causa ou por curiosidade).
properties: []
values:
- id: comparison
  label: Comparação
  definition: Apresenta a informação comparada a algo que o público já conhece (por exemplo, "a alternativa natural ao Mounjaro").
- id: cause
  label: Causa
  definition: Apresenta a informação pela causa de um problema (por exemplo, "por que mulheres no pós-parto não conseguem emagrecer").
- id: curiosity
  label: Curiosidade / loop aberto
  definition: Entrega uma informação incompleta que a pessoa precisa fechar (por exemplo, "existe uma frase estranha que começa com a letra 'F'…").
- id: paradox
  label: Paradoxo
  definition: Apresenta um resultado inesperado de um grupo que contraria o senso comum (por exemplo, as brasileiras magras e sexy comendo comida gordurosa todos os dias).
- id: conspiracy
  label: Conspiração
  definition: Apresenta a informação como algo escondido ou feito de propósito por alguém poderoso (por exemplo, a "vingança silenciosa" do açúcar).
- id: revelation
  label: Revelação
  definition: Promete mostrar como algo foi feito, ou o que está por trás de um resultado, e a pessoa fica para ver a revelação (por exemplo, "vou te mostrar como eu fiz R$2.433 em 48 horas…").
- id: fear
  label: Medo
  definition: A ideia entra pela consequência temida do problema (por exemplo, "Cegueira, infecções, inflamações, amputações, falência renal, ataque cardíaco e morte.", a abertura das leads da Insutrin e da Bactéria Esponjosa).
rules:
- id: R-ANGLE-01
  statement: O ângulo não muda a informação, só a perspectiva. Se a informação muda junto, não é um ângulo novo, é outra informação.
  check: llm
  severity: error

# Ângulo

A **perspectiva** usada para compartilhar uma informação, um benefício, um tópico ou um ponto de dor. A informação continua a mesma; o que muda é por onde ela entra.

O mesmo Iogurte Bariátrico por três ângulos:

| Ângulo | Formulação |
| --- | --- |
| Comparação | "A alternativa natural ao Mounjaro" |
| Causa | "Por que mulheres no pós-parto não conseguem emagrecer" |
| Curiosidade | "O truque do iogurte que virou febre" |

O ângulo, junto com um elemento-chave do mecanismo ou da história, forma a big idea.

**Medo (desde a v0.3.0):** a ideia entra pela consequência temida. As leads da Insutrin e da Bactéria Esponjosa abrem com a lista *"Cegueira, infecções, inflamações, amputações, falência renal, ataque cardíaco e morte."* e jogam o risco sobre quem assiste.
