# Dependências — Skill11 Revisão

## Ferramentas registradas

- `listar_arquivos`, `ler_arquivo` — briefing/texto/versões/fronteiras.
- `consultar_repertorio`, `ler_do_repertorio` — verificar modelagem quando a fonte estiver no repertório.
- `salvar_artefato`, `salvar_resultado_estruturado`, `atualizar_tarefa` — relatório/findings/checkpoint.
- `consultar_metodo` — as peças do método (fronteiras, Big Offer, Close e as de cada bloco; veja a seção 0 do `SKILL.md`).
- `ler_secao_repertorio` — só a parte citada de uma Fonte do briefing (a ficha da VSL-fonte ou a transcrição).
- `medir_escrita` — palavras por linha e linhas curtas de um bloco (use os números contra os alvos de `referencias/estilo-medivel.md`;
  o veredito da ferramenta é de outra régua).
- `conferir_congruencia_vsl` — a conferência por código do passe de congruência (executa `scripts/conferir_congruencia.py`; veja abaixo).

## Conferência por código (o passe de congruência)

`scripts/conferir_congruencia.py` é a referência do que dá para contar sem modelo: os loops candidatos e, dada a lista, os pagos; os
"lembra que" com os termos sem ocorrência anterior; a lead contra o que a tese revela; os valores e as somas por bloco; a quantidade de
bônus; as dores em blocos vizinhos; a maior sequência com a mesma abertura; o nome chiclete por mil palavras; as medidas de estilo.
Quando `conferir_congruencia_vsl` estiver na sessão, chame-a com o texto montado da VSL (ou do bloco), os nomes chiclete, a lista do que a
tese revela, as dores do banco e a lista de loops. Sem a ferramenta, faça as mesmas contas lendo o texto; nunca diga que a conferência
por código rodou quando ela não rodou.

## Audiovisual

O ambiente possui análise audiovisual integrada, mas esta skill não precisa chamá-la por padrão. Quando o pedido de revisão inclui visual, consumir a extração audiovisual já vinculada à peça ou encaminhar à etapa de extração correspondente. Sem observação visual suficiente, declarar cobertura parcial; transcrição não prova visual e frames amostrados sustentam apenas os instantes observados.

## Regra de correção

Esta skill não reescreve arbitrariamente. Quando o usuário autoriza correções, aplicar Skill10 com findings + briefing + texto-fonte.
