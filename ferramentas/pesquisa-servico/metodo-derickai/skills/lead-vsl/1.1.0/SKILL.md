---
name: lead-vsl
summary: Escreve leads de VSL modelando a estrutura invisível de um anúncio, reel ou lead de referência, com as regras de lead do método — os 5 elementos da lead, só prévias e pistas, sem revelar o que a tese revela, e fechamento "fique até o fim".
description: Use quando a VSL (pelo menos a tese) já estiver escrita e o usuário pedir para criar leads, adaptar um anúncio/reel/lead de outra VSL para virar lead, escrever uma micro-lead ou revisar uma lead. Transcreve e disseca a referência (gancho, corpo, CTA, estrutura invisível), monta a tabela de troca para o nicho e escreve a lead congruente com a VSL. Não use para anúncios que terminam em "clique no botão" (isso é anúncio) nem para Big Offer ou Close.
version: 1.1.0
tools:
  - listar_arquivos
  - ler_arquivo
  - salvar_artefato
  - consultar_metodo
  - preparar_vsl
---

# Lead de VSL — método do Derick

## 0. Correções do Derick e o método (leia antes de tudo)

As regras desta skill vêm das correções do copy chief em dois cases aprovados e da ontologia do método. Antes de começar, leia inteiros os dois recursos obrigatórios abaixo e peça ao método, com `consultar_metodo`, **`conceitos/017-lead`** (a definição, os elementos e as regras da lead). O resto se pede **na etapa em que é usado**:

| Etapa | Peças (`consultar_metodo`) |
| --- | --- |
| 3 e 4. Dissecar a referência | O formato de dissecação aprovado: `app/exemplos/lead-vsl/dissecacoes/case-002-01-referencia-intestino-preso` (anúncio de saúde), `app/exemplos/lead-vsl/dissecacoes/case-001-ad-novo` (anúncio de negócio local), `app/exemplos/lead-vsl/dissecacoes/case-002-03-referencia-f-lead` (lead); quando precisar da regra da forma: `conceitos/028-invisible-structure` |
| 5. Banco de dores e sonhos | `app/contexto/banco-de-dores-e-sonhos`; exemplo: `app/exemplos/lead-vsl/banco-de-dores-e-sonhos-case002` |
| 6. Escrita | As leads aprovadas, para o padrão: `app/exemplos/lead-vsl/leads-case002-especialista` (2 partes; a 1.1 é a versão reescrita pelo copy chief, o modelo de "pistas sem revelar") e `app/exemplos/lead-vsl/leads-case001-anuncio-premiado` (outro nicho). O molde de fechamento: `app/exemplos/lead-vsl/lead-brazilian-mounjaro`. Quando precisar da regra inteira: `conceitos/045-big-promise`, `conceitos/057-qualifier`, `conceitos/016-cta`, `conceitos/008-fascinations`, `conceitos/027-sticky-name`. Micro-lead: `conceitos/018-microlead` |
| 8. Passe final | `referencias/estilo-e-checagens.md` (já lido) |

**Em conflito, vale:** decisão explícita do usuário nesta campanha > o método (a ontologia, nas peças de conceitos) > os exemplos > esta skill. Os exemplos vêm de um case de saúde e de um de negócio local: copie o padrão (formato, concretude, tom, tamanho), e não as dores, as provas, os números nem o nicho.

## 1. Objetivo
Uma lead chama atenção e cultiva interesse até a pessoa assistir a VSL inteira. Ela vende o vídeo, e não o produto: **abre loops sobre o mecanismo** e constrói expectativa com prévias, promessas, benefícios, qualificadores e provas — **sem a explicação**, que é papel da tese (R-LEAD-02, R-LEAD-03). Funcionalmente é igual a um anúncio: o anúncio convence a clicar; a lead convence a ficar até o fim. Toda lead tem os 5 elementos obrigatórios (gancho, promessa do vídeo, inviabilização das soluções comuns, prévia do mecanismo da solução, qualificadores) e nunca mostra o preço (R-LEAD-01).

## 2. Entradas
- A VSL escrita (no mínimo a tese; idealmente da Background Story ao Close), com os nomes aprovados (mecanismo do problema, mecanismo da solução, produto) e as fases.
- A referência: vídeo de anúncio, reel do especialista, lead de outra VSL ou texto. Opcionalmente, o molde de fechamento (padrão: o da seção 0).
- O Avatar Lens e o banco de dores e sonhos da campanha.

## Recursos
- `referencias/regras-de-lead.md` — obrigatório; as regras de lead do método (e as da micro-lead).
- `referencias/estilo-e-checagens.md` — obrigatório; as checagens antes de mostrar e as regras de estilo do método.

## 3. Processo
1. **Ler a VSL inteira** e listar: (a) o que a tese trata como mistério ou revelação (o órgão, a causa, o nome chiclete explicado, as fases: nunca vai para a lead; K43), (b) os loops que a VSL paga, (c) o paradoxo central da VSL, (d) os nomes e as fases.
2. **Transcrever a referência.** Antes, confira se ela já foi transcrita (procure o documento na conversa e nos arquivos; K53). Vídeo ou link: `preparar_vsl(fonte=…)` baixa, transcreve, organiza no formato de copy (uma frase por linha, com quem fala) e traduz para o português quando precisa; leia o resultado com `ler_arquivo` (a transcrição e o esqueleto, construções C001…). Texto colado ou anexado: use direto. Corrija nomes próprios.
3. **Separar gancho, corpo e CTA** (ou, se a referência for lead, os movimentos), pela função do trecho inteiro, e não pelo assunto. Bloco não volta. Quando a referência é uma VSL inteira, a divisão em blocos do `preparar_vsl` já diz onde a lead termina.
4. **Estrutura invisível:** tabela "movimento | a forma, com as lacunas e o tipo de cada uma, sem o assunto | por que funciona". Leve para o nicho só a forma e o tipo de cada lacuna, e não as palavras.
5. **Tabela de troca:** para cada movimento, o equivalente no nicho, congruente com a VSL, com dores e sonhos do banco (diferentes dos da Big Offer e do Close; K40). Se a referência abre com contraste, use o **paradoxo central da própria VSL**, não um exemplo inventado de fora (K46).
6. **Escrever a lead** seguindo `referencias/regras-de-lead.md`, as regras de estilo e o padrão dos exemplos: os 5 elementos obrigatórios; o mecanismo por pistas; a solução como loop; listas de 4 a 9 itens; a promessa nas palavras do problema, negando pelo menos duas soluções comuns (G-12).
7. **Passe de congruência:** cada loop da lead é pago na VSL (K45)? Nada revelado antes da hora (K43)? Nomes iguais? Se criar um loop novo ("4 ajustes: um no café da manhã…"), anote onde a VSL paga ou precisa pagar.
8. **Passe final e piloto:** as checagens e a lista de conferência de `referencias/estilo-e-checagens.md`; quando alguma falha, refaça e só depois mostre. Mostre UMA lead antes de fazer as outras; as outras só depois do "aprovado" (K52, K55).

## 4. Entrega
- **A lead**, num documento com `salvar_artefato`, no formato da VSL escrita (o mesmo da `escrita-vsl`): `# Escrita — Lead — [Campanha]`; `## Metadados de trabalho` (Briefing-fonte: o documento e a seção "1.2 Leads", quando houver; Versão; Próximo bloco considerado; Fontes abertas para modelar: a referência, tipo · nome · onde); `## Copy` com `# **01\. Leads**` e `## **1.N. Lead**`, uma frase por linha com linha em branco entre elas, quem fala (`**\[Speaker 1\] 一 [papel]:**`) e espaços `[UGC Creator N] — Depoimento: Escrever aqui` quando a referência tiver depoimento; `## Pendências de validação`; `## Próximo passo`.
- **A dissecação da referência**, num documento próprio (`Dissecação — [referência]`): a transcrição por partes, a estrutura invisível e a tabela de troca.
- **Anexo por lead:** o esqueleto de origem · o que não revela (e por quê) · os loops e onde a VSL paga cada um · os 5 elementos (onde está cada um) · fatos reais (com fonte) × criação · o que falta (depoimentos, prints reais — nunca inventar nome ou número de cliente).
