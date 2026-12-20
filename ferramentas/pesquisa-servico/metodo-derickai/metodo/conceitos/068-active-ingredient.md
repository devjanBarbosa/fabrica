definition: A substância (um ingrediente, uma planta, um nutriente, um peptídeo) como um nó que se repete entre produtos e VSLs. O componente é a substância dentro de um produto, com a ação que a copy dá a ela ali; o ativo é a substância em si, a mesma em todas as VSLs que a usam.
properties:
- name: id
  type: string
  required: true
  pattern: ^E[0-9]{4,}$
  description: O id do cadastro único de entidades (system/ontology/registries/entidades.yaml), E + número, sem o tipo dentro (Derick, 10/10/2026). A mesma entidade pode ter mais de um papel (a cúrcuma é ativo e pode ser cultura), e os papéis ficam no cadastro, e não no id.
- name: name
  type: string
  required: true
  description: O nome da substância (por exemplo, "berberina", "espirulina", "vinagre de maçã").
- name: other_names
  type: text
  description: Outros nomes e apelidos (por exemplo, "Ozempic Natural", para a berberina; "spirulina").
rules: []

# Ativo

A **substância** como um nó só, que se repete entre produtos e VSLs. É o que permite perguntar "quais VSLs usam a berberina, e com que ação?".
