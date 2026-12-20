# Prompt para instalar no DerickAI Local

Estou anexando o arquivo `DerickAI-Skills06-11-v1.1.0.zip`.

Quero que você instale/suba estas versões no DerickAI Local localizado em:

`/Users/derickcarneiro/Documents/DerickAI-Local-Demo`

## Objetivo

Importar e tornar canônicas as versões **1.1.0** destas seis skills, sem alterar o método, o frontend, o backend, as APIs existentes ou as Skills01–05:

- `mecanismo` — 1.1.0
- `conceito-correlacao` — 1.1.0
- `nome-chiclete` — 1.1.0
- `briefing-vsl` — 1.1.0
- `escrita-vsl` — 1.1.0
- `revisao-vsl` — 1.1.0

## Instruções

1. **Não reescreva nem simplifique o conteúdo do ZIP.** Trate o pacote anexado como fonte da verdade desta atualização.
2. Antes de instalar, leia:
   - `package_contract.py`
   - a lógica de `catalog()` em `core.py`
   - o endpoint de importação `/api/skills-pessoais` em `server.py`
3. Valide todos os `SKILL.md` do ZIP usando o mesmo contrato atual (`package_contract.validate`) e o catálogo real de ferramentas (`package_contract.capabilities`).
4. Verifique também:
   - JSON válido em todos os `schemas/saida.schema.json`;
   - todos os caminhos relativos citados nos `SKILL.md` existem dentro do pacote;
   - nenhum `tools:` declara ferramenta inexistente.
5. Instale pelo **fluxo de importação existente** do DerickAI Local sempre que possível, em vez de criar um mecanismo novo. O importador atual aceita ZIP com múltiplos `SKILL.md`.
6. **Não apague as versões 1.0.0.** O catálogo já seleciona a versão semântica mais alta por `id`; preserve as antigas como rollback. Depois da importação, confirme que os seis IDs resolvem para **1.1.0**.
7. Não mexa em nenhuma Skill01–05, nem em arquivos de método delas.
8. Não altere integração de Anthropic, OpenAI, Apify, SerpAPI, TranscriptAPI, Twelve Labs, DeepTube ou qualquer outra API. Esta tarefa é somente instalação/validação das skills.
9. Depois da instalação, faça um smoke **sem chamadas externas pagas**:
   - liste o catálogo;
   - confirme versão e caminho dos seis IDs;
   - carregue cada skill pelo fluxo local existente;
   - leia o `SKILL.md` e os recursos obrigatórios declarados;
   - confirme que os recursos `referencias/fascinations.md` existem nas Skills09, 10 e 11;
   - confirme que Skill10 contém o método de escrita expandido e que Skill08 contém o naming expandido.
10. Atualize apenas documentação/evidência local que estiver objetivamente desatualizada por esta instalação:
   - regenere `evidence/capacidades.json` a partir das capabilities reais atuais se ele ainda estiver antigo;
   - alinhe no `README.md` a lista de ferramentas atuais se a lista estiver desatualizada;
   - registre uma nova evidência de importação, sem sobrescrever evidência histórica.
11. Não declare execução editorial das skills como testada. O smoke desta tarefa prova **importação, carregamento, recursos e contrato**, não qualidade de uma VSL real.
12. Se algo falhar, corrija somente o blocker de instalação/empacotamento. **Não mude regra metodológica para fazer o validador passar.**

## Critérios finais obrigatórios

Ao terminar, me entregue objetivamente:

- status geral: `PASSOU` ou `FALHOU`;
- tabela com os 6 IDs, versão resolvida e path;
- resultado do validador de cada skill;
- confirmação de que Skills01–05 ficaram byte-a-byte inalteradas ou, se você não tiver baseline hash disponível, confirmação baseada em diff de que não foram tocadas;
- confirmação de que nenhuma versão 1.0.0 foi apagada;
- lista dos arquivos de documentação/evidência atualizados;
- limitações reais restantes, se houver;
- hash SHA-256 do ZIP importado e do novo registro de evidência.

Não me peça confirmação intermediária. Faça toda a instalação, validação e smoke em uma única execução.
