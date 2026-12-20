# Fontes, entrega e recuperação

## Corpo semântico e envelope

Schemas deste pacote definem a análise; o backend gera/valida usuário, conversa, projeto opcional, execução, destino, registro/revisão, hash e recibo. Uma chave local de ficha/trecho não é ID existente no banco. Não escrever “aprovado” para conceder autorização. Usar IDs recebidos e preservar dados realmente disponíveis; ausência de ingestão não autoriza IDs inventados.

Uma referência contém origem, fonte/versão, localização e o que permite consultar. Citação literal é a fala da fonte, não microesqueleto/paráfrase. Endereço público não autoriza publicar arquivo/análise privada no global. Consulta semântica filtra acesso antes de expor nomes/trechos; mesmo hash de arquivo não concede acesso entre usuários.

## Identidades e ligações

Banco/runtime relaciona: dono → contexto de projeto/chat → funil/peça → execução audiovisual → arquivo/versão → transcrição/visual → ficha/revisão → bloco/trecho/família. Não impor projeto fictício em chat avulso nem duplicar mídia ao vincular a outro projeto autorizado. Fonte externa tem ID/origem distintos de arquivo armazenado e de URL temporária.

Schema de autoria não cria tabelas/APIs. Mapear à infraestrutura existente na integração. Caso haja storage em uso, preservar em vez de criar armazenamento paralelo. Cloudflare foi discutida como opção de storage, não está instalada/selecionada por este pacote. URLs temporárias devem ser emitidas pelo backend após permissão, com referência durável separada.

## Consulta econômica

ID conhecido → leitura direta da revisão/localizador; descrição → candidatos específicos autorizados → trechos pertinentes → contexto ampliado sob demanda. Não carregar todo repertório/corpus para cada resposta. A fonte integral permanece recuperável; um ID sem descrição concreta não ajuda a escolher.

Trecho útil do corpo é item consultável ligado ao bloco inteiro. Preservar micro/família e condições (ex.: [MOSTRAR PROVA]), não somente frase solta. Mercado e tipo de peça registram origem; não proíbem consulta para outro nicho ou micro-lead. A nova escrita não herda fatos/provas/autorizações do projeto original. Recombinação posterior tem proveniência de criação, não observação na referência.

## Edição e extrações automáticas

Extração automática é recuperável sem revisão humana obrigatória; revisão, cobertura, incerteza e evidência continuam identificáveis. Edição autorizada usa revisão esperada, mantém fonte original e deve refletir na próxima leitura do editor/LLM. Índice velho não é revisão vigente; derivados ficam obsoletos/reconciliados. Conflito concorrente não sobrescreve silenciosamente.

Privado continua privado. Publicação global de catálogo/arquivo é ação separada. Classificação local candidata não instala taxonomia pública. Não excluir material não revisado da busca por política inventada.

## Durabilidade, falhas e entrega

“Salvo” exige recibo verificável; texto válido ou hash computado não prova publicação. Se só publicação falhar, retomar publicação preservando coleta concluída. Estados separados para cobertura de texto/visual, persistência, seleção e desempenho. Falha de ferramenta não prova ausência no mercado. Cancelamento impede novos gastos e conserva checkpoint real.

Para o usuário: síntese curta, ficha e referências; termos concretos, sem despejar telemetria. Para runtime: corpo semântico no schema, fonte/versionamento, cobertura e pendências. Templates Markdown são visualizações da mesma revisão; não criar dois originais divergentes. O JSON schema não é prompt, e seus campos vazios não obrigam completar informações inexistentes.
