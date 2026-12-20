definition: Uma parte do produto (uma etapa, aula, funcionalidade, ingrediente da formulação ou peptídeo) que faz uma ação específica. Juntas, as ações dos componentes realizam o trabalho do mecanismo da função.
properties:
- name: id
  type: string
  required: true
  pattern: ^comp_[a-z0-9_]{3,}$
- name: name
  type: string
  required: true
  description: O nome do componente (por exemplo, "agonista de GLP-1"; "Módulo 2").
- name: component_type
  type: enum
  values:
  - step
  - lesson
  - feature
  - script
  - ingredient
  - peptide
  - other
  required: true
  description: step = etapa ou fase; lesson = aula; feature = funcionalidade (inclui biblioteca, ferramenta e IA); script = frase ou roteiro pronto para copiar e usar; ingredient = ingrediente da formulação; peptide = peptídeo sintético.
- name: action
  type: text
  required: true
  description: A ação específica que o componente faz (por exemplo, "retarda o esvaziamento gástrico").
rules:
- id: R-COMPONENT-01
  statement: Todo componente tem uma ação específica, e a ação contribui para o mecanismo da função.
  check: llm
  severity: error

# Componente do produto

Uma parte do produto que faz uma **ação específica**. Juntas, as ações dos componentes realizam o mecanismo da função.

Cada componente vira uma linha da matriz de benefícios: componente → benefício funcional → benefício emocional → benefício dimensional.

| Componente | Tipo | Ação |
| --- | --- | --- |
| Agonista de GLP-1 | Peptídeo | Retarda o esvaziamento gástrico e sinaliza saciedade ao cérebro |
| Agonista de GIP | Peptídeo | Ajuda na distribuição das células de gordura |
| Vitaminas do complexo B | Ingrediente | Desinflamam o ovário (quebra a objeção de quem tem SOP) |
| 12 aulas, uma por tipo de frase | Aula | Ensina um molde de frase para copiar e mandar |

## Contraexemplos

- **"Livro Como Curar Seu Metabolismo, de graça se comprar hoje."** É bônus.
- **"Livro Metabolismo Acelerado" (LipoGummies) e "Aulão de Ideias pro seu Nicho" (FCC).** São bônus do fechamento, e não componentes.
- **"As gummies têm uma taxa de absorção 4x maior."** É o formato do produto, e não um componente.
