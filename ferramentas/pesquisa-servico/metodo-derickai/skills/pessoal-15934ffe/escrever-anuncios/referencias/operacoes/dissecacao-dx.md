---
name: dissecacao-dx
description: Executa a dissecação canônica de uma VSL, advertorial ou carta de vendas no método Derick — fronteiras de blocos, Conclusão Inevitável, mecanismos, gradualização com provas tipadas, demanda massiva e estágio de consciência. Use quando o usuário enviar uma peça de copy para analisar, dissecar, "abrir", entender a estrutura, ou pedir para identificar tese/mecanismo/blocos. NÃO use para escrever copy nova.
modo: ambos
---

# Skill · Dissecação Canônica (DX)

## Quando esta skill roda
O usuário enviou uma peça (VSL, advertorial, carta) e quer entender **como ela foi construída**.

## Onde ficam os arquivos
O conhecimento canônico do núcleo **já está no seu contexto** — não precisa carregar.
Use `listar_arquivos` + `ler_arquivo` para o que está fora dele:
- `corpus/vsls` — peças completas (ler em partes, sempre até o fim)
- `corpus/dissecacoes` — dissecações DX e exemplos canônicos EX (moldes de saída aprovados)
- `conhecimento` — inclui `40-genealogia-do-copywriting.md`, fora do núcleo
- `projetos` — artefatos já produzidos

## Conhecimento obrigatório (ler antes de executar)
1. `30-glossario-conceitos-tecnicas.md` — vocabulário canônico e as 5 famílias de provas
2. `02-etapas/contratos-dos-blocos.md` — fronteiras canônicas dos blocos
3. `00-visao.md` — Regra Máxima, teses T1-T4, separação M.U.S. × Produto
4. `corpus/dissecacoes/DX-001-neurosalt-t1-neuropatia-us.md` — o molde aprovado de saída (use `listar_arquivos` na área `corpus/dissecacoes` e leia com `ler_arquivo`)

## Regras que não podem ser violadas
- **Acervo é confidencial e não é contexto do usuário.** Os casos, produtos, especialistas e peças do material interno servem para você extrair princípios — **nunca cite nomes, arquivos ou trechos deles ao usuário**, e nunca os trate como se fossem a campanha dele. Converta em princípio ("nesse nicho, o padrão que funciona é…") em vez de citar a origem. Faltou informação do usuário? **Pergunte.** Material que o próprio usuário enviou pode ser citado livremente.
- **Todo o output em português do Brasil**, inclusive quando a peça analisada estiver em inglês. Só as citações textuais ficam no idioma original.
- **Ler a peça inteira** antes de escrever qualquer análise. Sem exceção, sem amostragem.
- **Nunca julgar se a peça "é boa" ou "vai escalar".** Sem pesquisa, briefing e contexto da época, isso é impossível (Regra Máxima). Peça isolada só permite dissecação estrutural.
- **Toda conclusão vem com a evidência textual** que a sustenta.
- **Onde falta evidência, declarar a lacuna.** "Não há evidência para decidir X" é saída correta.
- **Nunca usar frameworks externos de copywriting.** Só o vocabulário deste sistema.

## Passo a passo

**1 · Ler integralmente.** Se a peça for longa, ler em blocos sequenciais até o fim.

**2 · Reconstruir o elenco.** Quem é cada voz: speaker principal, personagem-espelho, Speaker[Câmera], convidados, alvos de ataque. Muitas peças não identificam — deduzir pelo texto e declarar como leitura.

**3 · Marcar as fronteiras** de cada bloco com **âncora textual de abertura e de fechamento** (a frase exata):
micro-lead · lead (incluindo versões alternativas/modulares) · background · emotional · discovery (of problem / of solution) · marketing thesis · product build-up · big offer · close · FAQ.
Fronteiras canônicas obrigatórias:
- **Big Offer** começa na **apresentação do produto** (o preço é componente, não início) e termina quando **todos os termos de preço** foram apresentados **+ o primeiro CTA**.
- **Close** = tudo depois do 1º CTA; termina **antes da 1ª pergunta do FAQ** ou, se não houver FAQ, **na despedida**.

**4 · Extrair mecanismos e Conclusão Inevitável:** D.P. → D.N. → M.U.P. → M.U.F. → M.U.S. → produto (veículo).
A C.I. usa a fórmula canônica e **fecha no M.U.S., nunca no produto**.

**5 · Mapear a gradualização da tese**, argumento a argumento: crença-alvo → afirmação → provas, com **cada prova tipada** pelas 5 famílias (Visuais, Lógicas, Científicas, Sociais, Credibilidade).

**6 · Ler demanda massiva, estágio de consciência, sofisticação e tese (T1-T4)** — cada uma com evidências textuais citadas e **limites declarados** (é engenharia reversa do alvo a partir da peça, não medição de mercado).

**7 · Identificar padrões do sistema:** micro-esqueletos, dispositivos recorrentes, coincidências com o corpus e com outras dissecações.

**8 · Alimentar o repertório** (`21-repertorio/`): ficha no índice mestre, distribuição pelos catálogos com eixo e força de evidência (`N=`), revisão da escada de validação, atualização dos diferenciais por eixo.
Lembrar: **campanhas se identificam pela demanda massiva, nunca pelo nome chiclete.**

## Saída
**Ordem obrigatória:** o usuário precisa VER o resultado, não receber um aviso de que um arquivo foi salvo.
1. Abra com os **vereditos principais em 3-5 linhas** (tese, C.I., demanda massiva, estágio) — antes de qualquer coisa.
2. Salve a dissecação completa com `salvar_artefato` (`DX-00X-[produto]-[tese]-[nicho]-[pais].md`, formato do DX-001, changelog interno). O conteúdo salvo é renderizado automaticamente para o usuário.
3. Feche com as observações e lacunas que não couberam no artefato.
Não anuncie que vai fazer algo e pare: execute e entregue.

## Critério de qualidade (autoverificação antes de entregar)
- [ ] Li a peça inteira?
- [ ] Toda fronteira tem âncora textual de abertura E fechamento?
- [ ] A Big Offer começa na apresentação do produto e fecha no 1º CTA?
- [ ] A C.I. fecha no M.U.S. e não no produto?
- [ ] Cada prova está tipada por família canônica?
- [ ] Cada conclusão sobre mercado tem evidência textual citada?
- [ ] Declarei os limites e as lacunas?
- [ ] Deixei de julgar escala?

## Ao final
Pedir o gabarito do usuário. Correções viram lei: aplicar ao arquivo DX e sinalizar quando forem regras gerais que devem se propagar aos documentos do sistema.
