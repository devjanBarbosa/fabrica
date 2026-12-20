# Alinhamento da escrita-marketing-thesis 1.2.0

Base: a 1.1.0 dos membros (as 20 regras, a verificação de entrada, o passo a passo, a saída, o checklist e as lacunas foram mantidos e
ajustados). O que entrou, de onde e por quê.

## Do padrão ouro (a seção "0. Correções" da versão de referência), adaptado

| O que | Onde ficou | Ajuste |
| --- | --- | --- |
| Concretude por argumento (ano, instituição, número com fonte, o que é, por que importa) | SKILL §0; `metodo-da-tese.md` §5 | Com o limite dos pares de estilo: concretude não é desfile de nomes (G-05) |
| Congruência dentro da tese ("lembra que" só se dito antes) | SKILL §0 e regra 18; `metodo-da-tese.md` §6 | R-THESIS-04, R-MECHANISM-03 |
| Estrutura 4.1 a 4.4 | `metodo-da-tese.md` §2 | Com os nomes do método (os arquivos 03.1 a 03.4 do modelo da ficha): Argument Of Problem · Argument Of Function · Discovery Story Of Solution · Argument Of Solution. A 4.3 não se chama Emotional Story (a Emotional é um bloco só, antes da tese). Pela decisão de 14/10, a "Context Story" não existe: o contexto entra na Discovery Story |
| Guia de estilo | `estilo-da-tese.md` | O guia novo (75 pares medidos), e não o guia antigo: o antigo pedia "frases curtas", e os pares mostram 12 a 16 palavras por frase |
| Leitura inteira de `contexto-derick/` e dos exemplos-ouro | Não entra | As peças `conceitos/…`; exemplos pedidos pela parte do trecho; nenhuma leitura obrigatória acima de ~34 KB (a 1.1.0 exigia ~300 KB) |

## Das referências da 1.1.0 que não vieram para o pacote

Estavam cheias de nomes de especialistas, produtos e VSLs de terceiros e de falas atribuídas ao dono do método (regra da seção 9 do
contrato). Foram movidas para `docs/release-1.0.50/_fora-da-1.0.50/B7-copias-da-1.1.0-nao-usadas-na-escrita-marketing-thesis-1.2.0/`
(a 1.1.0 continua intacta). O que valia delas foi reescrito sem nomes:

| Arquivo da 1.1.0 | O que veio, e para onde |
| --- | --- |
| `marketing-thesis.md` (Fase 5) | premissas, fecho silogístico, regras de argumentação → `metodo-da-tese.md` §1, §3, §4 |
| `00-visao.md` | Conclusão Inevitável, Lei Geral → `metodo-da-tese.md` §1, §4; T1 a T4 ficam como histórico (`entrada-da-tese.md`) |
| `metodo-de-escrita.md` (Leis I a VIII) | pontes e conectores, termo técnico traduzido, sintagma real, beneficiário, vocabulário do espectador, partitura → `metodo-da-tese.md` §9 e regra 11; ver os conflitos abaixo |
| `briefing-tese-template.md` | os rótulos de entrada → `entrada-da-tese.md` (a ficha-briefing 3.1 a 3.3; o formato antigo continua aceito) |
| `30-glossario-conceitos-tecnicas.md` | as 5 famílias de prova → `entrada-da-tese.md` (tabela tipo → família) |
| `exemplos/COPY_-_Ac_ai__Trick.md` (§05, molde de saúde) | a cadência de prova → `metodo-da-tese.md` §5, "Quando a campanha é de saúde" |
| `exemplos/EX-001`, `DX-001`, `DX-002`, `21-repertorio/*`, `40-genealogia-do-copywriting.md`, `contratos-dos-blocos.md` | os exemplos do servidor (`app/exemplos/escrita-marketing-thesis/…`) no lugar; a genealogia e o repertório eram observações históricas; os contratos dos blocos valem nas skills de cada bloco |

## Conflitos resolvidos (vale a decisão mais nova e a ontologia)

| Regra antiga (1.1.0) | O que vale agora | Fonte |
| --- | --- | --- |
| Lei 56d e regra 11: "tamborilar o chiclete 5-10× mais que o instinto" | Nome chiclete pouco, sempre com o que ele é (até 2 por 1.000 palavras) | G-11; decisão de 14/10 ("pode ficar dando pistas também") |
| Lei 54: todo mecanismo nosso recebe nome chiclete, sem exceção | Nome chiclete não é obrigatório; a tese usa o nome aprovado no briefing | 027 (R-STICKYNAME), contrato do briefing |
| Molde de saúde: "batismo atribuído" (o nome entra como "os cientistas chamam de…", nunca como invenção do narrador) | O narrador pode batizar: "esse '[nome chiclete]' que é como eu gosto de chamar [o que ele é]" | Pares P39 e K37 (edições do dono do método); decisão A ou B no DIARIO |
| Regra 14: "um resumo de UMA frase basta" | Uma cadeia de causas ou de passos pode fechar com "Resumindo:" + 3 ou 4 tópicos | G-19 (par P36); decisão A ou B no DIARIO |
| Lei 22 e as marcas da tese de referência ("Simples assim.", "Resumindo?", "O xis da questão") | Sem bordão de fecho; no máximo um por bloco | G-08 |
| Lei 48 e 49: linha de 8 a 12 palavras; "frases curtas" do guia antigo | 12 a 16 palavras por frase; até 7% de linhas com até 3 palavras | G-03 e a lista medível |
| Calibração: "MF = uma única função" | Uma função pode ter várias ações em sequência para uma causa sequencial | R-PROBLEMMECHANISM-05, R-FUNCTIONMECHANISM-01/02 |
| Quatro construções (Causa Raiz, Nova Oportunidade, + Solução Superior) | Base do mecanismo: problema ou oportunidade; + Vantagens; Premissa 2 de unicidade | 009, 033, R-THESIS-05 |
| `022-marketing-thesis` (relação `stories`) cita "emotional story of solution" dentro da tese | A 4.3 é Discovery Story Of Solution (fronteiras: Emotional é bloco único, antes da tese; decisão de 14/10 sobre a Context Story) | Pedido do coordenador; anotado para a revisão da ontologia |

## Das correções do CASE-002 (`analise/correcoes-case002.md`)

- K36 (pesquisa com ano, instituição e o que é cada termo): §0 e `metodo-da-tese.md` §5, com o errado e o certo.
- K37 (antes da novidade, o que a pessoa já reconhece): `metodo-da-tese.md` §4, com os dois exemplos.
- K38 (dores e provas que o público vive): `metodo-da-tese.md` §5 e §9.
- K44 (todo "lembra que" com referente): §0, regra 18, `metodo-da-tese.md` §6.
- K45 (todo loop aberto é pago): regra 18 e `metodo-da-tese.md` §6.
- O "~60% já estava escrito" não é citado (o certo é 29%, 47% com o que já tinha sido dito).

## Estilo (`analise/guia-de-estilo-para-skills.md` e os pares da tese em `analise/estilo-case002.md`)

G-03 a G-19 que pesam na tese, com a lista medível, em `estilo-da-tese.md`: uma prova por argumento (G-06), prova em passos com
quando e quem (G-05), no máximo uma analogia de mecanismo (G-07), sem bordão (G-08). Quando o servidor servir
`app/escrita/guia-de-estilo` (o guia inteiro), ele é pedido junto.

## Contrato (`docs/release-1.0.50/contratos/briefing.md`)

A entrada é a ficha-briefing (3.1, 3.2, 3.3, os A#) ou o "pacote da tese"; o formato antigo continua aceito. Resolve a Q10 (a skill
agora pede `app/escrita/como-ler-o-briefing` e lê os rótulos da ficha-briefing) e a Q16 desta skill (a `calibracao-canonica.md` sem
"Nova Oportunidade" como o antigo tipo de tese e sem "Decisão do Derick").

## As decisões do Derick (14/10/2026)

Fonte: `system/releases/derickai-1.0.50/analise/decisoes-respostas-derick.md` (a rodada 2 foi respondida pelo que está validado na ontologia, a pedido do Derick: "responde todas com base no que está validado na ontologia nova").

- **35. Quem batiza o nome chiclete na tese (B):** o narrador batiza, colado ao que é (a edição do Derick no CASE-002; o 027 não exige atribuir à ciência). Já era assim (`referencias/metodo-da-tese.md`, nome chiclete); nada mudou.
- **36. Fecho da cadeia de causas (B):** "Resumindo:" e 3 ou 4 tópicos (G-19). Já era assim (`SKILL.md`, regra 14; `referencias/metodo-da-tese.md`); nada mudou.
- **40. Frase inteira (A):** frase inteira e ligada, que se lê num fôlego. `referencias/estilo-da-tese.md`, G-03.
