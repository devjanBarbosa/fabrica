# Checklist antes de entregar (vale para toda skill)

Origem: avaliação das skills no CASE-002 (29/09/2026). 52% das mensagens do Derick foram correção, e 29% delas cobravam algo que já estava escrito na ontologia, nas regras ou no molde enviado (47% contando o que ele já tinha dito na conversa). Este checklist existe para a skill não entregar sem ter aplicado o que já sabe.

## Antes de começar
1. **Leia as peças `conceitos/…` que a skill pede** (com `consultar_metodo`). As definições delas prevalecem sobre qualquer heurística da skill.
2. **Leia as regras do Derick** (a peça `app/contexto/regras-derick`). Elas vêm de correções reais e valem em toda tarefa.
3. **Leia os exemplos-ouro da skill** (as peças `app/exemplos/…` que a skill indica). Copie o PADRÃO deles (formato, nível de concretude, tom, tamanho). Não invente formato novo quando existe um aprovado.
4. **Se o usuário mandou um molde ou referência, ele manda.** Modele a estrutura do molde; não troque por outra.
5. **Todo subagente recebe o mesmo pacote**: as peças do método que a skill pede (conceitos, regras e exemplos) + o molde. Sem isso, a saída volta genérica.

## Durante
6. **A classificação vem primeiro das ferramentas do app, quando existem** (a divisão em blocos de `preparar_vsl`); o modelo confere depois. Quem decide bloco, categoria e tipo é a FUNÇÃO, não o assunto.
7. **Revisão complementa, não apaga.** Só remover o que o usuário mandou remover. Edições do usuário no arquivo são a versão atual: parta delas.
8. **Zero compliance.** Nada de suavizar promessa, ângulo ou casting; nada de ressalva no corpo. Não julgue se um estudo ou um número é verdadeiro nem exija a fonte (R-THESIS-10: isso é do jurídico do cliente); no anexo, marque como fato o que veio do briefing ou da pesquisa, e o resto como criação.
9. **Piloto antes do lote.** Vários entregáveis parecidos: faça um, mostre, siga depois do OK.

## Antes de entregar (confira cada item quando houver texto ou classificação)
10. **Formato** igual ao exemplo-ouro/template aprovado?
11. **Fronteiras de bloco** corretas (ver regras: bloco não volta; Big Offer do nome do produto até o preço real + 1º CTA; Close depois; Emotional única e antes da tese; o contexto que leva à tese dentro da Discovery Story (não existe Context Story); Q&A seco × Samurai)?
12. **Congruência**: nada contradiz decisões anteriores (nomes, fases, preços, mecanismo); todo "lembra que…" existe antes; todo loop aberto é pago depois; a lead não revela o que a tese revela.
13. **Concretude**: ano, instituição, número, o que é cada coisa e por que importa; nenhuma frase telegráfica ou imagem sem lógica.
14. **Variedade**: sem repetir as mesmas dores/benefícios entre blocos vizinhos; sem anáfora (mais de 2 linhas seguidas com a mesma abertura).
15. **Linguagem da entrega**: PT-BR, direta, concreta; metodologia, contagens e rastreabilidade vão para anexo.
