# Famílias, microesqueletos e construções internas

## Três camadas

**Verbatim/análise da execução:** palavras e acontecimentos específicos da referência, preservando ASR e alegações.
**Família estrutural:** sequência funcional e relações, transferível entre nichos.
**Microesqueleto:** construção verbal, com campos semânticos funcionais em vez de nomes particulares; não resumo do que o trecho faz.

Não fixar a família a “Explorar/Instagram/seguidores” só porque a fonte trata disso. Não trocar Instagram por [PLATAFORMA] quando o papel é mais geral e manter “algoritmo”, “alunos”, “clicar na interface” por inércia. A análise específica continua guardando tudo isso. Campos semânticos não são [ALGO]/[COISA] genéricos: devem dizer qual função/condição precisam preencher.

## Caso central aprovado de abstração

Inadequado como família reutilizável: “Experiência familiar no Explorar → pergunta sobre como o Instagram entende conteúdo”. Isso é descrição da execução.

Família adequada para o primeiro trecho: experiência familiar ligada ao comportamento de uma superestrutura que faz parte do cotidiano do avatar → resultado familiar associado à experiência.

Microesqueleto fornecido pelo autor:

> Você já parou pra pensar que [COMPORTAMENTO FAMILIAR DE UMA SUPERESTRUTURA QUE FAZ PARTE DO COTIDIANO DO AVATAR]? Você [AÇÃO OBSERVÁVEL] e, do nada, [RESULTADO FAMILIAR].

“Superestrutura” é aqui o campo semântico usado pelo autor para algo reconhecível na vida do avatar; não uma exigência de que todo anúncio fale de tecnologia. Conservar o comportamento e a relação entre ação/resultado. O exemplo de adaptação entre nichos está preservado nos materiais de autoria, como exemplo criativo, não afirmação médica para publicação.

A família do corpo maior pode continuar: experiência familiar → pergunta sobre a explicação → elemento responsável → mudança pessoal → solução que aplica o princípio → demonstração → facilidade/rapidez. Não reduzir tudo a curiosidade→solução→benefício e apagar as relações.

## Substituição não é prisão gramatical

O microesqueleto preserva construção, encadeamento e função; adaptação futura pode ajustar artigos/concordância/conectivos para congruência. Isso não permite modificar o verbatim original. Campos que apontam ao mecanismo da fonte devem mapear para a função pertinente do mecanismo da nova VSL, não qualquer atividade aleatória.

Exemplo: “para pagar as contas”/“para voltar a vestir PP” pode ocupar [BENEFÍCIO]; “ganhar dinheiro” pode ser [DESEJO]. “Gravando vídeos de produtos com o celular” descreve um caminho/recurso, não benefício. “Brecha estranha da Shopee” é nome/loop relacionado à solução quando assim funciona no anúncio; conservar o grau de revelação. Extração sem VSL não declara compatibilidade não verificada; adaptação futura exige os insumos de destino necessários.

Duas abstrações, geral e mais contextual, foram consideradas, não impostas. Priorizar a versão transferível; a execução contextual continua exemplar associado, não segundo molde “universal” preso ao nicho. Não duplicar todas as fichas por obrigação.

## Mesma família, microesqueletos diferentes

A: “Por que duas [PESSOAS/ENTIDADES] fazem [MESMA AÇÃO], mas só uma [RESULTADO]?”
B: “Duas [PESSOAS/ENTIDADES] fazem [MESMA AÇÃO]. Uma [RESULTADO]. A outra, não. E existe um motivo pra isso.”

Mesma família: condições aparentemente iguais → resultados diferentes → curiosidade sobre a causa. Pergunta versus afirmações não cria automaticamente outra família/ramificação. Os microesqueletos são diferentes. Mudança relevante de progressão pode justificar família relacionada; sem limiar matemático ou IDs inventados.

## Partes menores recuperáveis

Aprovação explícita: consultar um pedacinho do corpo sem carregar o corpo inteiro. Exemplo em giullya1: “Agora eu não fico gastando tempo pensando no que eu vou falar. Eu só adapto o conteúdo e gravo.”

Família: eliminar esforço anterior → mostrar o que agora basta fazer.
Microesqueleto: “Agora eu não fico [ESFORÇO ANTERIOR]. Eu só [AÇÃO OU PASSOS SIMPLIFICADOS].”

Guardar como construção interna ligada a bloco/peça/fonte/revisão/localizador, não outra cópia autoritativa. A delimitação é por utilidade funcional, não uma ficha obrigatória por frase. Uma referência de anúncio pode servir a micro-lead, lead, CTA ou outro uso pertinente; origem de formato/nicho não é restrição universal. Consultar o contexto quando referência/pronome/prova depender de fora do recorte.

Cada parte preserva: família; microesqueleto; trecho literal/localizador; posição/função na peça; condições de reuso; dependências visuais; ligação ao mecanismo quando houver. Nova recombinação ganha vínculo aos componentes e estado de criação/hipótese; não vira campanha observada nem prova de escala. Não presumir que sucesso da peça valida cada microesqueleto causalmente.

## Teste de revisão

1. O campo força o nicho de origem ou descreve uma função transferível?
2. As relações da frase sobreviveram ou virou instrução vaga?
3. O original continua recuperável sem perda?
4. O trecho exige informação/prova visual externa que precisa acompanhá-lo?
5. Uma aplicação em outro nicho preservaria função, sem inventar mecanismo/prova?

Esse teste é editorial; regex/hash/JSON não certificam qualidade criativa nem compatibilidade comercial. Exemplos de aplicação são sintéticos, não resultados.

## Cobertura integral e procedimento de abstração

1. Fixar os limites dos blocos a partir da fonte; cortes já aprovados permanecem. Enumerar o texto integral de cada bloco em trechos consecutivos, sem pular passagens.
2. Para cada trecho, substituir elementos específicos por variáveis funcionais, preservando a formulação, pessoa verbal, ordem, condicionais, negações, comparações, limiares e circunstâncias.
3. Reunir os microesqueletos dos trechos na ordem. Esse é o microesqueleto integral do bloco. O campo `microesqueleto_segmentos` guarda cada par `verbatim`/`microesqueleto`; a concatenação dos verbatims deve reproduzir o bloco e a dos microesqueletos deve reproduzir o microesqueleto integral, ignorando apenas espaços de apresentação.
4. Conferir cada trecho fonte contra seu molde: algum argumento, transição, analogia, convite ou condição desapareceu? Se sim, completar antes de concluir. Nenhum teto de linhas ou “núcleo” substitui a cobertura. Se faltar espaço, persistir em partes e entregar parcial até terminar.
5. Microesqueleto do CTA conserva sua construção falada até o fim. Lista de argumentos é um campo adicional. Construções internas são recortes recuperáveis, não substitutos do corpo.

Exemplo didático: “Se você precisa passar o papel higiênico mais de 4 vezes depois de fazer cocô, aqui está o motivo.”

Microesqueleto: “Se você precisa [AÇÃO] mais de [QUANTIDADE] vezes depois de [SITUAÇÃO], aqui está o motivo.”

Não reduzir a “Se [SINTOMA], descubra [CAUSA]”: isso elimina a ação, o limiar e a circunstância. `[AÇÃO]` não é `[AÇÃO INTESTINAL]`: a função pode ser transferida para outro nicho.

Teste didático de transferência, não anúncio real: “Se você precisa conferir a mesma planilha mais de 4 vezes depois de fechar o caixa, aqui está o motivo.” Mantém ação + limiar + frequência + circunstância + convite à explicação. Não é proposta de nova copy na entrega; é conferência da extração.

Família pode dizer “comportamento recorrente acima de um limiar → pergunta causal”. Só isso no campo microesqueleto é erro. Não reescrever a peça para melhorar fluidez; manter o modo como a construção foi feita. Dependência visual é anotada separadamente.

## Não esconder uma construção inteira dentro de uma variável

Variáveis substituem participantes, objetos, resultados e condições particulares. Não substituem orações inteiras que têm uma construção reutilizável. `[ANALOGIA]`, `[EXPLICAÇÃO DO MECANISMO]`, `[HISTÓRIA]` ou `[ARGUMENTOS DO CTA]` usados no lugar dessas passagens são resumos, mesmo num bloco longo.

Exemplo didático: “É como duas pessoas tentando passar juntas numa porta estreita.”
- Incompleto: “É como [ANALOGIA COTIDIANA].”
- Preservado: “É como [QUANTIDADE] [PARTICIPANTES] tentando [AÇÃO] juntos numa [PASSAGEM COM RESTRIÇÃO].”

Preservar dentro de comparações e analogias a mesma ordem, ações, quantidade, simultaneidade, impedimento e consequência presentes na fonte. A adaptação futura escolhe os novos participantes, sem perder essas relações.

Dependências de imagem e texto na tela ficam em anotação própria do roteiro/construção; não anexar à fala abstraída uma nova frase como se fosse dita. Microesqueleto falado e molde de texto na tela, quando solicitado, têm fontes separadas.
